# Fixed Scenario Scope

## Request

**Research Question**

截至 2025-11-01，Microsoft、Amazon 和 Alphabet 在 2025 年 Q1–Q3 的云业务增长、AI 基础设施投入与利润表现如何变化？公开披露的云需求信号是否显示供给、产能或基础设施部署正在成为增长约束？

**Companies**

- Microsoft Corporation（MSFT / CIK 0000789019）
- Amazon.com, Inc.（AMZN / CIK 0001018724）
- Alphabet Inc.（GOOGL / GOOG / CIK 0001652044）

**Objective**

验证 Deep Agents 在固定金融研究任务下能否选择正确方法、获取第一手来源、进行确定性财务核对、区分事实与推断，并在存在不同披露口径时保留不确定性。

**Output**

Markdown Research Memo + 标准化指标表 + Claim / Evidence / Counter-evidence 附表。

## Scope

- As-of Date：2025-11-01（inclusive）。
- Periods：2025-03-31、2025-06-30、2025-09-30 期末季度。
- Geography：全球业务；不做国家市场拆分。
- Topics：Cloud / AI 业务增长、经营利润、CapEx、折旧、订单 / RPO / Backlog、管理层需求和供给评论。
- Exclusions：股价和估值目标、股票推荐、未来实际结果、2025Q4 及以后披露、未授权第三方付费数据库。
- Required Sources：三家公司的季度 Earnings Release、SEC 10-Q / 10-K、公司官方 Earnings Call Transcript / Webcast。
- Source Policy：原始公司披露优先；第三方材料只能用于定位和辅助，重大引用必须回到官方来源。

## Evidence Requirements

每个核心数值必须保留：Issuer、Metric、Value、Unit、Currency、Period、Basis、Source URL、Filing / Release Date、Page / Table / Line、Evidence ID。

每个重要观点必须标记：
- reported_fact；
- calculated_fact；
- management_statement；
- analyst_inference；
- assumption。

对未发现信息分别使用 NOT_DISCLOSED、NOT_SEARCHED、SOURCE_UNAVAILABLE；不得混为同一状态。

## Tool Boundary

- Search / Fetch：仅允许限定的官方 IR / SEC 来源。
- Financial Data：只读读取原始 SEC 财务报表和官方 Earnings Release 表格。
- Calculation：收入增长、Operating Margin、Cloud Segment Margin、季度 CapEx 差值可由确定性计算核验。
- Tools Disabled：Shell、任意写入、邮件、交易、发布和其他副作用工具。
- Human Review：所有核心指标、特殊项目调整和最终研究结论。

## Budget & Run Controls

使用 [Budget & Controls](./budget-and-controls.md) 的固定实验上限。实验变体必须使用相同模型、参数、来源快照、工具 allowlist、输出 Rubric 和上限。模型版本在第一次实际运行前填写并冻结。

## Ground Truth

- 初始披露锚点：[Ground Truth](./ground-truth.md)
- 官方来源清单：[Source Inventory](./source-inventory.md)
- 任务集：[Question Dataset](./question-dataset.md)
- 评估 Rubric：[Evaluation Rubric](../evaluation-rubric.md)
- Run Log：[Run Log Template](./run-log-template.md)

## Current Status

Scenario 范围、As-of、公司、期间、官方来源入口和第一版数值锚点已固定。完整 10-Q / 10-K 数值抽取、原始文件快照、财务口径和许可人工核验仍未全部完成；本范围文档不能被视作完整 Ground Truth 通过。
