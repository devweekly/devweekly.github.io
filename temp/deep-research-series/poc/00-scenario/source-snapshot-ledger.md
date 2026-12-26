# POC-0：Source Snapshot Ledger

> 本表记录预期要冻结的资料。状态反映当前准备情况，不代表文件字节已被下载或归档。

| Source Group | Required Periods | Authoritative Source | Snapshot Status |
|---|---|---|---|
| Microsoft Earnings Releases | FY25 Q3 / FY25 Q4 / FY26 Q1 | Microsoft Investor Relations | URL 已登记；待保存原始文件快照 |
| Microsoft 10-Q / 10-K | 2025-03-31 / 2025-06-30 / 2025-09-30 | SEC / Microsoft IR | Q1、Q3 SEC URL 已登记；Q2 由 FY2025 Form 10-K 补充，待最终文件定位 |
| Microsoft Earnings Calls | FY25 Q3 / FY25 Q4 / FY26 Q1 | Microsoft Investor Relations | 官方 Transcript URL 已登记 |
| Amazon Earnings Releases | Q1 / Q2 / Q3 2025 | Amazon Investor Relations | URL 已登记；待保存原始文件快照 |
| Amazon 10-Q | 2025-03-31 / 2025-06-30 / 2025-09-30 | SEC EDGAR | Q2、Q3 SEC URL 已登记；Q1 需从 SEC company filings 页定位 |
| Amazon Earnings Calls | Q1 / Q2 / Q3 2025 | Amazon Investor Relations Webcast | Releases 提供 Webcast 信息；需确认历史回放可访问性 |
| Alphabet Earnings Releases | Q1 / Q2 / Q3 2025 | Alphabet Investor Relations | URL 已登记；待保存原始文件快照 |
| Alphabet 10-Q | 2025-03-31 / 2025-06-30 / 2025-09-30 | SEC EDGAR | 三份 10-Q SEC URL 已登记 |
| Alphabet Earnings Calls | Q1 / Q2 / Q3 2025 | Alphabet Investor Relations | 官方 Transcript URL 已登记 |

## Snapshot Record（每个文件一行）

| Snapshot ID | Issuer | Period End | Publication Date | Source URL | File Name | SHA-256 | As-of Pass | Reviewer |
|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

## 冻结规则

- 保存原始 PDF / HTML / XBRL 文件，不仅保存搜索摘要。
- 每个文件记录 source URL、published date、period end、download timestamp、content hash。
- 不把 2025-11-01 之后提交的后续修正、10-K 更新或新 Earnings Release 混进 v0.1。
- 若发现原始文件被替换或链接内容更新，保留旧快照并另建 revision。
- 对无法归档的官方 Webcast，记录访问时间和替代证据；不将未访问来源标为已核验。
