# 首批报告运行记录

| Run ID | 对应报告 | 执行方式 | 运行 / 报告 / 验收状态 |
|---|---|---|---|
| RUN-ER-01-2026-12-26-MANUAL | [ER-01 Microsoft FY2026 Q1](../reports/ER-01-microsoft-fy2026-q1.md) | 人工按 Recipe 核对公开来源和计算 | COMPLETED / DRAFT / BLOCKED；MANUAL_SOURCE_VERIFIED |
| RUN-PC-01-2026-12-26-MANUAL | [PC-01 三家公司 Q3 2025 比较](../reports/PC-01-cloud-hyperscalers-q3-2025.md) | 人工按 Recipe 核对公开来源和计算 | COMPLETED / DRAFT / BLOCKED；MANUAL_SOURCE_VERIFIED |

## 本轮实际完成

- 核对了 Microsoft、Amazon、Alphabet 2025 Q3 对应的 Investor Relations / SEC 文件发布日期和 SEC Accepted 时间；
- 对照原始财报复核集团收入、营业利润、云分部收入 / 利润、资本投入和重要费用；
- 复算增长率、营业利润率、分部利润率和资本投入变化；
- 保留公司 KPI、报告分部、RPO / Backlog 和现金资本开支之间的定义差异；
- 保存了两份报告草稿和各自的运行记录。

## 尚未完成

- 尚未通过项目内必选的 Deep Agents Runtime 实际执行；
- 尚未连接必选的 Snowflake 数据源，也未建立 data_snapshot_id / 数据版本标识；
- 未归档原始文件和 SHA-256；对象存储归档属于可选能力，不是 POC 启动条件；
- 未生成正式 source_location / fact / evidence / metric_trace 数据记录；
- 未生成 LangSmith Trace（可选组件，未接入不构成阻塞）；
- 未由分析师和业务负责人签核；
- 未测量人工时间、系统耗时和单份报告总成本。

这两次运行只证明：使用现有方法和公开原始披露，可以整理出有计算轨迹的报告草稿。它们不能证明生产应用已经具备相同的数据治理、权限、追踪和恢复能力。


## 运行分类说明

`MANUAL_SOURCE_VERIFIED` 是首批人工来源核验草稿的执行分类，不是 Run Status，也不是报告生命周期或验收结果。它表示人工读取官方资料并复算了关键数字，但没有通过正式 Agent Pipeline、数据快照和分析师签核。运行状态、报告状态、验收结果和执行分类必须分开记录。
