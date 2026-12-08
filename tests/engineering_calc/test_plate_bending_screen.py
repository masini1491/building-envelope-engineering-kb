"""Independent global Ritz oracle and bounded public CLI tests."""
import json
import math
from pathlib import Path
import subprocess
import sys
import unittest
from fractions import Fraction

SCRIPT = Path(__file__).resolve().parents[2] / "scripts/engineering_calc/plate_bending_screen.py"
sys.path.insert(0, str(SCRIPT.parent))
from plate_bending_screen import screen

CASE = dict(model="four_edges_clamped_uniform_pressure", units="N-mm-MPa",
            width_mm=100, height_mm=100, thickness_mm=3,
            youngs_modulus_mpa=69000, poisson_ratio=0.33, pressure_n_mm2=0.01)


def _derivative(poly, order):
    for _ in range(order):
        poly = [i*c for i, c in enumerate(poly)][1:]
    return poly


def _inner(a, b):
    # Exact polynomial integration on [-1, 1], not element quadrature.
    return sum(Fraction(2*x*y, i+j+1) for i, x in enumerate(a)
               for j, y in enumerate(b) if (i+j) % 2 == 0)


def ritz(case, terms):
    """Global clamped trial functions (1-s²)^2 s^(2i) on each axis."""
    basis = [[0]*(2*i) + [1, 0, -2, 0, 1] for i in range(terms)]
    deriv = [[_derivative(p, k) for p in basis] for k in range(3)]
    integ = {k: [[float(_inner(x, y)) for y in deriv[k]] for x in deriv[k]]
             for k in range(3)}
    force = [float(_inner(p, [1])) for p in basis]
    a, b = case["width_mm"], case["height_mm"]
    nu, t = case["poisson_ratio"], case["thickness_mm"]
    rigidity = case["youngs_modulus_mpa"]*t**3/(12*(1-nu**2))
    pairs = [(i, j) for i in range(terms) for j in range(terms)]
    # On a fully clamped plate, integrated cross-curvature equals integrated
    # mixed-derivative energy. The normalized total energy is independent of nu.
    sx, sy = 2/a, 2/b
    matrix = [[sx**4*integ[2][i][k]*integ[0][j][l]
               + sy**4*integ[0][i][k]*integ[2][j][l]
               + 2*sx**2*sy**2*integ[1][i][k]*integ[1][j][l]
               for k, l in pairs] for i, j in pairs]
    rhs = [case["pressure_n_mm2"]/rigidity*force[i]*force[j] for i, j in pairs]
    # Dense Gaussian elimination, independent of the FEM sparse CG solver.
    n = len(rhs)
    for i in range(n):
        pivot = max(range(i, n), key=lambda k: abs(matrix[k][i]))
        matrix[i], matrix[pivot] = matrix[pivot], matrix[i]
        rhs[i], rhs[pivot] = rhs[pivot], rhs[i]
        for j in range(i+1, n):
            f = matrix[j][i]/matrix[i][i]
            for k in range(i+1, n):
                matrix[j][k] -= f*matrix[i][k]
            rhs[j] -= f*rhs[i]
    coefficients = [0.0]*n
    for i in range(n-1, -1, -1):
        coefficients[i] = (rhs[i] - sum(matrix[i][j]*coefficients[j]
                                        for j in range(i+1, n)))/matrix[i][i]
    return coefficients[0]  # All basis terms but (0, 0) vanish at the center.


class PlateBendingScreen(unittest.TestCase):
    def test_independent_ritz_and_mesh_contraction(self):
        for a, b, nu in ((100, 100, 0.33), (120, 80, 0.32), (160, 80, 0.49)):
            with self.subTest(width=a, height=b, poisson=nu):
                case = dict(CASE, width_mm=a, height_mm=b, poisson_ratio=nu)
                result = screen(case)
                self.assertEqual(result["execution_status"], "COMPUTED")
                self.assertEqual(result["engineering_acceptance"], "NOT_ADMITTED")
                r5, r6 = ritz(case, 5), ritz(case, 6)
                self.assertLess(abs(r5/r6 - 1), 0.0005)
                self.assertLess(abs(result["center_deflection_mm"]/r6 - 1), 0.005)
                w4, w8, w16 = (result["mesh_centers_mm"][str(n)] for n in (4, 8, 16))
                self.assertLess(abs(w16-w8), abs(w8-w4))
                self.assertLessEqual(result["relative_fine_mesh_change"], 0.005)

    def test_signed_load_scaling_and_axis_swap(self):
        case = dict(CASE, width_mm=120, height_mm=80)
        base = screen(case)["center_deflection_mm"]
        self.assertGreater(base, 0)
        for multiplier in (-2, 0, 3):
            result = screen(dict(case, width_mm=80, height_mm=120,
                                 pressure_n_mm2=CASE["pressure_n_mm2"]*multiplier))
            self.assertTrue(math.isclose(result["center_deflection_mm"], base*multiplier,
                                         rel_tol=1e-13, abs_tol=1e-16))

    def test_rejected_inputs_never_report_a_deflection(self):
        rows = [
            ({}, "INCOMPLETE_INPUT"),
            (dict(CASE, stiffener=True), "INCOMPLETE_INPUT"),
            (dict(CASE, model="simply_supported"), "UNSUPPORTED_MODEL"),
            (dict(CASE, units="SI"), "UNSUPPORTED_MODEL"),
            (dict(CASE, width_mm=201), "UNSUPPORTED_MODEL"),
            (dict(CASE, thickness_mm=6), "UNSUPPORTED_MODEL"),
            (dict(CASE, thickness_mm=0.001), "UNSUPPORTED_MODEL"),
            (dict(CASE, width_mm=0), "INVALID_INPUT"),
            (dict(CASE, width_mm=True), "INVALID_INPUT"),
            (dict(CASE, poisson_ratio=0.5), "INVALID_INPUT"),
            (dict(CASE, youngs_modulus_mpa=float("nan")), "INVALID_INPUT"),
            (dict(CASE, width_mm=10**1000), "INVALID_INPUT"),
            (dict(CASE, pressure_n_mm2=100), "UNSUPPORTED_MODEL"),
            (dict(CASE, pressure_n_mm2=5e-324), "NUMERICAL_FAILURE"),
        ]
        for payload, status in rows:
            with self.subTest(status=status):
                result = screen(payload)
                self.assertEqual(result["execution_status"], status)
                self.assertEqual(result["engineering_acceptance"], "NOT_ADMITTED")
                self.assertNotIn("center_deflection_mm", result)

    def test_public_cli_and_invalid_json(self):
        for text, code in ((json.dumps(CASE), 0), ("{", 2), (" " * 4097, 2),
                           ('{"width_mm":1,"width_mm":2}', 2)):
            with self.subTest(code=code):
                run = subprocess.run([sys.executable, "-I", "-S", str(SCRIPT)],
                                     input=text, capture_output=True, text=True, timeout=15)
                self.assertEqual(run.returncode, code)
                self.assertEqual(run.stderr, "")
                result = json.loads(run.stdout)
                self.assertEqual(result["execution_status"], "COMPUTED" if code == 0 else "INVALID_INPUT")
                self.assertEqual(result["engineering_acceptance"], "NOT_ADMITTED")


if __name__ == "__main__":
    unittest.main()
