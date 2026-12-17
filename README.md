# 建築外殼工程知識庫（Building Envelope Engineering Knowledge Base）

以**台灣帷幕牆與建築外殼工程實務**為核心的公開技術知識庫，主要面向台灣帷幕牆工程專業營造業及相關從業人員，供工程師與 AI（例如 ChatGPT、Codex、Claude Code、Gemini CLI、GitHub Copilot）查詢、交叉驗證、計算審查與持續維護。

範圍包含帷幕牆、玻璃與結構玻璃、鋁板／金屬外牆、石材、採光罩、材料與扣件、表面處理、防蝕、結構耐風／耐震、錨栓、背撐／次結構、性能試驗、水管理、活動窗、建築物理、防火，以及相關 CNS / ASTM / AAMA-FGIA / ISO 與台灣工程實務。

本知識庫採 **AI-assisted engineering knowledge management** 方式維護，由維護者以工程實務判斷主導，並使用 ChatGPT 協助資料整理、交叉查證、知識重構與文件維護；工程結論仍以現行法規、正式標準、政府資料、製造商正式文件與其他可追溯工程證據為依據。**ChatGPT 是知識整理工具，不是工程權威來源。**

本 Repo 採用 [`masini1491/ai-development-playbook`](https://github.com/masini1491/ai-development-playbook) 作為共通 AI workflow 方法論；工程知識與 repository-specific governance 仍以本 Repo 為準，Playbook 僅在需要共通開發治理時條件式啟用。

## 適用對象與使用情境

本知識庫最初以**台灣帷幕牆工程專業營造業及相關建築外殼工程從業人員**的實務需求為主要使用情境，尤其著重帷幕牆系統設計、細部設計、施工圖與材料送審、結構與性能審查、試驗、施工介面協調、品質管理及工程問題查核。

預期使用者包括帷幕牆工程公司的設計、工程、工務、品管與技術管理人員，以及與帷幕牆工程協作的建築師、結構技師、顧問、營造廠、材料與系統供應商、試驗單位及其他建築外殼相關專業人員。

內容以**台灣工程環境與實務**為核心，優先整理台灣法規、CNS，以及台灣帷幕牆工程常引用的 ASTM、AAMA-FGIA、ISO 等標準與工程方法；涉及特定專案時，仍應以該專案契約、設計條件、核定文件及適用法規為準。

本知識庫的目的不是取代專業判斷，而是讓從業人員與 AI 更快完成**查資料、核對依據、找出缺口、審查計算與規範、整理工程知識，以及降低重複查找成本**。

## 核心原則

1. **證據優先（Evidence first）**：先有來源，再下工程結論。
2. **辨識來源權威（Authority aware）**：法規、正式標準、政府資料、專案文件、製造商資料與工程觀察不可混為同一層級。
3. **現行資訊優先（Current before cached）**：標準版本、法規與產品資料可能更新時，重新查證 freshness。
4. **單一 canonical owner**：同一規則、標準版本或工程結論只維護一個 owner，其他頁面用 routing / link。
5. **漸進式讀取（Progressive reading）**：AI 不預設掃完整個 Repo，只讀回答問題所需的最低充分內容。
6. **`INCOMPLETE` 是有效結果**：必要 input、criterion、capacity source、support model 或 provenance 不足時，不得補猜為 PASS。
7. **公開安全（Public-safe）**：不公開未授權施工圖、計算書、可辨識專案條件、私人 provenance 或受版權限制全文。

完整治理規則見 [`AGENTS.md`](AGENTS.md)。AI 精簡啟動與載入策略見 [`CHAT_INIT.md`](CHAT_INIT.md)。跨專案共通 user-facing reporting 由 declared AI Development Playbook baseline 的 `REPORTING.md` 擁有；本 Repo 的工程特定增量見 [`AI_RESPONSE_CONTRACT.md`](AI_RESPONSE_CONTRACT.md)。語言規則見 [`LANGUAGE.md`](LANGUAGE.md)。

## 快速導入人工智慧（AI）

本 repository 已設計為可直接交由 ChatGPT、Codex 或其他可讀取 GitHub repository 的 AI 使用，不需要把整個知識庫複製進 prompt，也不需要人工逐頁指定要讀哪些文件。Claude Code、Gemini CLI 與 GitHub Copilot 另提供 thin host-specific bootstrap adapter，仍共同 hand off 到本 repository 的 canonical `CHAT_INIT.md`。

> **給 ChatGPT：**「若目前可使用已連接的 GitHub repository access，請先用它讀取 `masini1491/building-envelope-engineering-kb` 最新 `CHAT_INIT.md`，再依我的問題使用本知識庫。」

最小導入方式：

1. 將本 repository 提供給 AI。
2. 要求 AI 先讀 [`CHAT_INIT.md`](CHAT_INIT.md)。
3. AI 依 `knowledge-index → domain manifest → canonical leaf page` 漸進式載入最低必要內容。
4. Substantive user-facing engineering reply 依 `AGENTS.md` 宣告的 Playbook baseline direct-leaf 使用 shared `REPORTING.md`；這是 reporting-only exception，不啟用其他 shared governance。工程審查、標準 provenance 等任務只按需載入本 Repo 的對應 local owner；只有 Repository 維護、AI context／retrieval architecture 或其他共通 AI development／repository workflow 治理型任務，才依 `AGENTS.md` 的 adoption state 條件式啟用 shared Playbook。

Host-specific bootstrap adapter：Claude Code 使用 [`CLAUDE.md`](CLAUDE.md)、Gemini CLI 使用 [`GEMINI.md`](GEMINI.md)、GitHub Copilot 使用 [`.github/copilot-instructions.md`](.github/copilot-instructions.md)。這些 adapter 只提供 compatibility handoff，不改變 `Project AI mode` 或 execution authority；目前已有 deterministic static validation，但不宣稱各 host 的 live cross-runtime behavioral conformance 已完整驗證。

因此一般使用者不需要自行管理每一份知識文件，也不需要要求 AI 預先掃描整個 repository。

**目標不是讓 AI 記住整個 Repo，而是讓 AI 能快速找到唯一、最新且足夠的工程權威內容。**

## 快速開始

### 給工程師／一般使用者

先進入 [`knowledge/README.md`](knowledge/README.md)，依主題選擇 domain。

主要入口：

- [`knowledge/structural-design/README.md`](knowledge/structural-design/README.md) — 結構設計／計算審查總 router
- [`knowledge/structural-glass/README.md`](knowledge/structural-glass/README.md) — 結構玻璃
- [`knowledge/water-management/README.md`](knowledge/water-management/README.md) — 雨水侵入、等壓、排水
- [`knowledge/operable-elements/README.md`](knowledge/operable-elements/README.md) — 活動窗／可開啟構件
- [`knowledge/design-management/curtain-wall-design-workflow.md`](knowledge/design-management/curtain-wall-design-workflow.md) — 帷幕設計作業流程
- [`knowledge/performance-testing/curtain-wall-performance-crosswalk.md`](knowledge/performance-testing/curtain-wall-performance-crosswalk.md) — CNS / ASTM / AAMA-FGIA 性能試驗 crosswalk

### 給 AI Agent

新 session 優先讀 [`CHAT_INIT.md`](CHAT_INIT.md) 作為精簡 bootstrap，再依任務條件載入：

1. 一般工程問答：先用 [`indexes/knowledge-index.json`](indexes/knowledge-index.json) 選 domain，再讀該 domain 的 `indexes/knowledge-pages/<domain>.json` manifest 選 canonical leaf；只有題意仍有歧義、跨 subdomain 或需要理解 domain 邊界時，才讀 `entrypoint / router`。
2. 需要標準版本、來源或 provenance：再用 [`indexes/standards-index.json`](indexes/standards-index.json) 找對應 `references/standards/` dossier。
3. 計算書／圖面／規範審查：再讀 [`AI_RESPONSE_CONTRACT.md`](AI_RESPONSE_CONTRACT.md) 的 KB-specific engineering reporting delta 與相關 review methodology；共通 reporting 仍由 declared Playbook baseline 的 `REPORTING.md` 擁有。
4. Repository 維護／新增／修改：先讀 [`AGENTS.md`](AGENTS.md) 取得 current governance／Playbook adoption state並條件式啟用 shared Playbook；人類可讀內容、knowledge mutation與 remote write再分別按需載入 [`LANGUAGE.md`](LANGUAGE.md)、[`KNOWLEDGE_INGESTION.md`](KNOWLEDGE_INGESTION.md)、[`PRE_PUSH_VALIDATION.md`](PRE_PUSH_VALIDATION.md) 及本次修改直接相關的 template／schema／validator。
5. Repository evidence 不足或 freshness 不明時，再查 current primary source。

**一般明確問答不要求無條件完整載入 README、AGENTS 與 AI_RESPONSE_CONTRACT。** Shared `REPORTING.md` 只走 reporting-only direct-leaf，不因此啟用其他 Playbook owners。目標是以最低充分上下文找到正確 canonical owner，降低重複 token 與 instruction dilution。

## 儲存庫（Repository）結構

- [`knowledge/`](knowledge/)：整理後、供工程師與 AI 直接使用的 canonical engineering knowledge。
- [`references/`](references/)：**只保存可公開散布**的 public evidence dossier、版本、scope、限制與 provenance。
  - `references/standards/` 是標準 current-edition / status 的優先 owner。
  - [`references/github-projects/`](references/github-projects/) 是 NON-NORMATIVE 軟體／實作參考。
- [`schemas/`](schemas/)：AI / calculator / spreadsheet 共用的 machine-readable engineering data models。
- `indexes/`：machine-readable routing / lookup index；`knowledge-index.json` 提供 domain aliases 與 entrypoint，index 不複製 knowledge 本體。
- [`templates/`](templates/)：新增 knowledge / reference 時的格式骨架。
- [`scripts/`](scripts/) 與 `.github/`：repository validation / maintenance tooling。

## 關鍵工程防呆

本 Repo 不自行捏造或從不相干資料推算：

- 材料強度／allowable / resistance
- safety factor / hidden multiplier
- test pressure / duration
- bolt proof / torque
- glass capacity / interlayer shear modulus
- structural silicone allowable design stress
- 標準等價關係

Cross-reference 只代表用途相關，不代表 CNS / ASTM / AAMA-FGIA / ISO 等不同體系全文等價。

結構審查特別區分：

`Project Design Basis`
→ `load generation`
→ `member / panel / glass response`
→ `connection / anchor`
→ `secondary support / primary-structure interface`
→ `movement / performance validation`
→ `failure-mode coverage`

任一局部 `PASS` 不自動代表整體系統 `PASS`。

## 自動驗證

`.github/workflows/validate-repo.yml` 是目前的 remote validation baseline。Workflow 使用 Python 3.12。一般驗證 job 依序執行：

- U 型加勁肋與單排植釘幾何測試（`tests/fea_benchmark/envelope_panels/test_u_rib_stud_geometry.py`）
- engineering calculator tests（`tests/engineering_calc/`）
- AI routing tests（`tests/ai_routing/`）
- cross-agent bootstrap adapter check（`scripts/check_cross_agent_adapters.py`）
- knowledge routing manifest check（`scripts/build_knowledge_manifests.py --check`）
- AI fast-path regression check（`scripts/check_ai_fastpath.py`）
- repository integrity validation（`scripts/validate_repo.py`）

獨立的 `thermal_backend` job 安裝 `requirements/thermal-bridge.txt`，並執行 `tests/thermal_bridge/` 的數值回歸。一般驗證的結果不代替該 job。

其中 `scripts/validate_repo.py` 負責 JSON / JSON Schema、Markdown relative links、knowledge verification status / canonical ownership、public-reference privacy、standards dossier metadata / index mapping、繁中 heading lint、architecture / routing integrity 等 repository-level checks。完整 pre-push local recipe 與 shared validation semantics 分別以 [`PRE_PUSH_VALIDATION.md`](PRE_PUSH_VALIDATION.md) 與 declared AI Development Playbook canonical owners 為準。

## 授權與責任

本 repository 採雙授權模型，且只授權 maintainer 有權授權的原創內容：

- 工程知識／文件：CC BY 4.0
- schemas／scripts／code：MIT License

詳見：

- [`LICENSE.md`](LICENSE.md)
- [`LICENSE-DOCS.md`](LICENSE-DOCS.md)
- [`LICENSE-CODE`](LICENSE-CODE)
- [`THIRD-PARTY-NOTICE.md`](THIRD-PARTY-NOTICE.md)
- [`DISCLAIMER.md`](DISCLAIMER.md)

> 本知識庫是工程研究、查核與 AI 輔助工具，不取代專案契約、正式標準原文、製造商 project review 或依法應由合格專業人員承擔的設計責任。