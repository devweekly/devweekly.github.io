# 首批金融研究报告

本目录保存按业务 Recipe 编写的真实公司披露研究报告。报告以指定 As-of 还原可用信息，保留 Source Document、Evidence、Fact 和 Metric Trace 标识。

| 编号 | 报告 | 范围 | 运行记录 | 当前状态 |
|---|---|---|---|---|
| ER-01 | [Microsoft FY2026 Q1 Earnings Review](./ER-01-microsoft-fy2026-q1.md) | Microsoft，季度截至 2025-09-30 | [Run Record](../run-records/ER-01-run-record.md) | 来源核验草稿，待分析师签核 |
| PC-01 | [Microsoft / Amazon / Alphabet 2025 Q3 Peer Comparison](./PC-01-cloud-hyperscalers-q3-2025.md) | 三家公司，季度截至 2025-09-30 | [Run Record](../run-records/PC-01-run-record.md) | 来源核验草稿，待分析师签核 |
| DB-01 | [云业务增长与 AI 基础设施投入判断简报](./decision-brief-01-cloud-ai-infrastructure-q3-2025.md) | 基于 PC-01 / ER-01 的一页研究判断示例 | — | 草稿，待目标分析师评审 |

## 阅读说明

- As-of 均为 2025-11-01 23:59:59（America/New_York）。
- 来源为三家公司 Investor Relations 和 SEC 披露，均在该截止时间前公开。
- 报告中的百分比、利润率和同比变化均列出计算依据。
- 公司自定义 KPI、报告分部、RPO / Backlog 和 CapEx 口径分开记录，不强行统一。
- 本轮属于人工按 Recipe 执行的来源核验；没有通过必选的 Deep Agents + Snowflake 端到端 POC 运行，也没有业务分析师签核。MCP、DuckDB、S3 和 LangSmith 均为可选组件，本轮未使用。
- DB-01 仅示范如何把已核验数字组织为基准、驱动、反方解释和失效信号；不代表已完成历史盲评或分析师签核。
- 正式通过状态以报告验证用例和 Checklist 为准。
