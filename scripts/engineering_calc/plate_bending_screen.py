"""Bounded Kirchhoff–Love plate FEM screen; standard library only."""
from __future__ import annotations

import json
import math
import sys
from functools import lru_cache

MODEL = "four_edges_clamped_uniform_pressure"
FIELDS = ("width_mm", "height_mm", "thickness_mm", "youngs_modulus_mpa",
          "poisson_ratio", "pressure_n_mm2")
MESHES = (4, 8, 16)
# Four-point Gauss–Legendre, mapped to the unit interval.
GAUSS = ((0.06943184420297371, 0.17392742256872693),
         (0.33000947820757187, 0.32607257743127307),
         (0.6699905217924281, 0.32607257743127307),
         (0.9305681557970262, 0.17392742256872693))


def _hermite(s):
    return (
        (1 - 3*s*s + 2*s**3, s - 2*s*s + s**3, 3*s*s - 2*s**3, -s*s + s**3),
        (-6*s + 6*s*s, 1 - 4*s + 3*s*s, 6*s - 6*s*s, -2*s + 3*s*s),
        (-6 + 12*s, -4 + 6*s, 6 - 12*s, -2 + 6*s),
    )


# Local degrees of freedom: w, w_u, w_v, w_uv at each of four corners.
# The derivatives use local element coordinates; all cells have the same size.
DOFS = tuple((dx, dy, sx, sy) for dy in (0, 1) for dx in (0, 1)
             for sx, sy in ((0, 0), (1, 0), (0, 1), (1, 1)))


def _element(hx, hy, nu):
    k = [[0.0] * 16 for _ in range(16)]
    f = [0.0] * 16
    for u, wu in GAUSS:
        h = _hermite(u)
        for v, wv in GAUSS:
            g = _hermite(v)
            area = hx * hy * wu * wv
            shape = [(h[0][2*dx+sx]*g[0][2*dy+sy],
                      h[2][2*dx+sx]*g[0][2*dy+sy]/hx**2,
                      h[0][2*dx+sx]*g[2][2*dy+sy]/hy**2,
                      h[1][2*dx+sx]*g[1][2*dy+sy]/(hx*hy))
                     for dx, dy, sx, sy in DOFS]
            for i, (ni, xi, yi, zi) in enumerate(shape):
                f[i] += area * ni
                for j in range(i + 1):
                    _, xj, yj, zj = shape[j]
                    term = area * (xi*xj + yi*yj + nu*(xi*yj + yi*xj)
                                   + 2*(1-nu)*zi*zj)
                    k[i][j] += term
                    if i != j:
                        k[j][i] += term
    return k, f


def _dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def _solve(rows, load):
    """Jacobi-preconditioned CG with post-solve true residual verification."""
    n = len(load)
    def matvec(v):
        return [sum(a*v[j] for j, a in row.items()) for row in rows]

    d = [row[i] for i, row in enumerate(rows)]
    x = [0.0]*n
    r = load[:]
    p = [ri/di for ri, di in zip(r, d)]
    rz = _dot(r, p)
    norm_f = math.sqrt(_dot(load, load))
    for _ in range(12*n):
        kp = matvec(p)
        denom = _dot(p, kp)
        if not math.isfinite(denom) or denom <= 0:
            break
        alpha = rz/denom
        x = [xi + alpha*pi for xi, pi in zip(x, p)]
        r = [ri - alpha*ki for ri, ki in zip(r, kp)]
        if _dot(r, r) <= (1e-10*norm_f)**2:
            true_r = [fi-ai for fi, ai in zip(load, matvec(x))]
            if math.sqrt(_dot(true_r, true_r))/norm_f <= 1e-8:
                return x
            break
        z = [ri/di for ri, di in zip(r, d)]
        rz_new = _dot(r, z)
        p = [zi + (rz_new/rz)*pi for zi, pi in zip(z, p)]
        rz = rz_new
    raise ArithmeticError("LINEAR_SOLVE_NOT_VERIFIED")


@lru_cache(maxsize=32)
def _normalized_center(aspect, nu, n):
    """Dimensionless BFS mesh: short span = 1, pressure = rigidity = 1."""
    k, f = _element(aspect/n, 1/n, nu)

    def node(x, y):
        # Boundary nodal w and all derivatives vanish, enforcing w = dn(w) = 0.
        return 4*((y-1)*(n-1)+x-1) if 0 < x < n and 0 < y < n else None

    count = 4*(n-1)**2
    rows = [{} for _ in range(count)]
    rhs = [0.0]*count
    for y in range(n):
        for x in range(n):
            local = []
            for corner in range(0, 16, 4):
                dx, dy, _, _ = DOFS[corner]
                first = node(x+dx, y+dy)
                if first is not None:
                    local.extend((corner+j, first+j) for j in range(4))
            for i, gi in local:
                rhs[gi] += f[i]
                row = rows[gi]
                for j, gj in local:
                    row[gj] = row.get(gj, 0.0) + k[i][j]
    return _solve(rows, rhs)[node(n//2, n//2)]


def _result(status, reason=None, **extra):
    return dict(execution_status=status, reason=reason,
                engineering_acceptance="NOT_ADMITTED", **extra)


def screen(payload):
    """Accept only the documented idealized model; never issue design acceptance."""
    keys = {"model", "units", *FIELDS}
    if not isinstance(payload, dict) or set(payload) != keys:
        return _result("INCOMPLETE_INPUT", "EXPECTED_ONLY_DOCUMENTED_FIELDS")
    if payload["model"] != MODEL or payload["units"] != "N-mm-MPa":
        return _result("UNSUPPORTED_MODEL", "MODEL_OR_UNITS")
    raw = [payload[key] for key in FIELDS]
    if not all(type(v) in (float, int) for v in raw):
        return _result("INVALID_INPUT", "NUMERIC_FIELDS_MUST_BE_FINITE")
    try:
        values = [float(v) for v in raw]
    except OverflowError:
        return _result("INVALID_INPUT", "NUMERIC_FIELDS_MUST_BE_FINITE")
    if not all(math.isfinite(v) for v in values):
        return _result("INVALID_INPUT", "NUMERIC_FIELDS_MUST_BE_FINITE")
    a, b, t, e, nu, q = values
    if min(a, b, t, e) <= 0 or not 0 <= nu < 0.5:
        return _result("INVALID_INPUT", "NONPOSITIVE_DIMENSION_OR_MODULUS_OR_INVALID_POISSON")
    short = min(a, b)
    aspect = max(a, b)/short
    if aspect > 2 or not 0.0001 <= t/short <= 0.05:
        return _result("UNSUPPORTED_MODEL", "OUTSIDE_VALIDATED_GEOMETRY_ENVELOPE")
    try:
        # w = (q/E) * (L/t)^3 * L * 12(1-nu^2) * normalized_w.
        scale = (q/e)*(short/t)**3*short*12*(1-nu*nu)
        if not math.isfinite(scale) or (q and scale == 0):
            raise ArithmeticError("UNREPRESENTABLE_LOAD_SCALE")
        w = [_normalized_center(aspect, nu, n) for n in MESHES]
        if not all(math.isfinite(v) and v > 0 for v in w):
            raise ArithmeticError("INVALID_NORMALIZED_RESPONSE")
    except ArithmeticError as exc:
        return _result("NUMERICAL_FAILURE", str(exc))
    coarse_change, fine_change = abs(w[1]-w[0]), abs(w[2]-w[1])
    relative_change = fine_change/w[2]
    if not (fine_change < coarse_change and relative_change <= 0.005):
        return _result("NUMERICAL_FAILURE", "MESH_CONVERGENCE_NOT_ESTABLISHED")
    center = [v*scale for v in w]
    if not all(math.isfinite(v) and (not q or v != 0) for v in center):
        return _result("NUMERICAL_FAILURE", "UNREPRESENTABLE_RESPONSE")
    if max(abs(v) for v in center)/t > 0.05:
        return _result("UNSUPPORTED_MODEL", "CENTER_DEFLECTION_EXCEEDS_SCREENING_LIMIT")
    return _result("COMPUTED", model=MODEL, method="KIRCHHOFF_LOVE_BFS_C1",
                   units="N-mm-MPa", center_deflection_mm=center[-1],
                   mesh_centers_mm=dict(zip(map(str, MESHES), center)),
                   relative_fine_mesh_change=relative_change)


def _unique(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise ValueError("DUPLICATE_INPUT_KEY")
        out[key] = value
    return out


def main():
    try:
        source = sys.stdin.read(4097)
        if len(source) > 4096:
            raise ValueError("INPUT_TOO_LONG")
        payload = json.loads(source, object_pairs_hook=_unique)
    except (ValueError, RecursionError):
        result = _result("INVALID_INPUT", "INVALID_JSON")
    else:
        result = screen(payload)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True, allow_nan=False))
    return 0 if result["execution_status"] == "COMPUTED" else 2


if __name__ == "__main__":
    sys.exit(main())
