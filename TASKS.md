# 目前任務（TASKS）

本檔只記錄已准入的 Hot／critical-path 工作；尚未啟動的候選需求見 [BACKLOG.md](BACKLOG.md)，已完成歷史與驗證證據回 Git history、PR／Issue 或 canonical technical dossier 查詢。

## 目前執行中的工作

### 純 Python 鋁板有限元素初篩（KB-CAND-009）

- **狀態**：實作與本地驗證；全新一般 ChatGPT 實跑待驗。
- **範圍**：獨立標準函式庫工具、合成數值測試、工具文件入口及本項協調紀錄。只計算四邊理想固定、均布面壓、線彈性小撓度矩形鋁平板的中心撓度，不改既有工具入口或 CalculiX 研究。
- **關卡**：獨立 Ritz 參考、網格收斂、荷載比例與拒絕路徑；固定 GitHub revision → 一般 ChatGPT Python byte handoff／實際運算與工具原始輸出。未完成產品實跑前，不視為完整驗收。
