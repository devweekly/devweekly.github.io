# Recipe：Earnings Review

## 业务目标

分析一家公司的某季度或年度业绩变化，结合管理层表述解释主要驱动因素，并识别缺少证据或需要进一步核实的结论。

## 输入

- 主要读者 / 决策时点：\n- 需要支持的判断：\n- 当前观点 / 待验证假设：\n- 判断基准（公司指引 / 历史 / 同行 / 获准的一致预期 / 无）：\n- Issuer / Ticker / CIK：
- Fiscal Period：
- As-of Date：
- 关注指标：Revenue、Gross Profit、Gross Margin、Operating Income、Cash Flow 等
- 关注主题：需求、订单、价格、库存、产能、指引等
- 来源范围与许可：
- 输出格式 / 报告读者：

## 报告格式

交付使用[研究报告模板](../report-template.md)，其中执行摘要、关键财务指标、管理层表述、重要 Claim、反向证据、来源清单和审批记录均为必填或按任务说明标记不适用。

## 开始前的必读规则

- 财务事实、Evidence 和 Metric Trace 使用 [数据契约](../data-contracts.md)。
- 时间过滤、季度差分和重述处理使用 [As-of 与期间语义](../as-of-and-period-rules.md)。
- 指标定义和计算范围使用 [金融指标字典](../metric-dictionary.md)。
- 验证步骤执行 [报告验证用例](../report-validation-cases.md) 中的 TIME、PERIOD、DATA、EVID 和 METRIC 用例。

## 工作步骤

| 顺序 | 负责能力 | 动作 | 交付 |
|---|---|---|---|
| 1 | 研究问题定义 | 确认读者、决策时点、核心问题、当前假设和主要不确定性 | 一页以内的研究任务说明 |
| 2 | filings-research | 获取 Filing、Earnings Release、Presentation 和相关文本 | 来源清单、原文定位 |
| 3 | financial-metrics-review | 核对指标、单位、币种、期间、GAAP / Non-GAAP | 指标表、计算记录 |
| 4 | 基准与预期差 | 对照公司指引、历史趋势、同行或获准的一致预期；说明基准缺失 | 基准表、预期差 |
| 5 | 指引与表述变化 | 对比上一期间管理层指引、业绩会 Q&A 和本期实际结果；说明变化方向但不把沉默当作立场变化 | 指引变化表、Management Commentary Delta |
| 6 | 驱动与替代解释审查 | 解释关键变化的驱动链，检查竞争性解释、证据权重和反向证据 | 驱动桥、Debate Map、审阅意见 |
| 7 | Supervisor 汇总 | 形成结论、失效信号、限制、资料缺口和待核实事项 | Earnings Memo / 跟踪清单 |

## 关键业务问题

1. 公司本期最重要的经营变化是什么？
2. 收入、利润率和现金流变化分别由哪些披露因素解释？
3. 管理层对需求、价格、订单、库存和指引的表述发生了什么变化？
4. 管理层解释与财务数据是否一致？
5. 哪些结论是披露事实，哪些是计算结果，哪些是分析判断？
6. 哪些关键问题未披露、未检索或来源不可用？

## 最终交付

- 一页式决策简报（核心判断、相对基准的变化、最强反方解释、置信度和观察信号）；\n- Executive Summary；
- Key Financial Metrics（包含期间、单位、币种、basis 和来源）；
- Management Commentary Delta（含指引、Q&A 和实际结果对照）；\n- Thesis Delta（原有观点被增强、削弱、推翻或证据不足）；
- Supported / Partially Supported / Contradicted / Unverified Claims；
- Counter Evidence；
- Unresolved Questions；
- Sources and Calculation Notes。

## 完成条件

- 检索开始前已写明读者、决策时点、原有观点和 3–5 个关键不确定性；\n- 必需文件和期间已覆盖；
- 主要指标可以复算；
- 核心结论已有证据或明确标记待核实；
- 每个重要 Claim 都能回到来源版本和原文定位，计算 Claim 有完整 Metric Trace；
- 所有使用中的来源均通过 public_available_at As-of 检查；
- 重要反向证据已经检查；
- 来源缺口、许可限制和口径差异已经说明；
- 业务负责人完成必要审核。

当新增检索已经不能解决关键缺口，或费用达到上限时，停止扩展范围，先交付已核实内容并说明未完成事项。
