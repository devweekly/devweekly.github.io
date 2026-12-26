# 金融研究 POC：Method Catalog

本 Catalog 是第一轮实验采用的**研究方法目录**，不是软件 Registry 服务。方法描述策略和验收标准；Skill 封装可复用的 Agent 指令；Tool / MCP 执行查询和计算。

## 第一批方法

| Method ID | 方法 | 适用场景 | 对应 Skill / Tool | 主要输出 |
|---|---|---|---|---|
| method.primary_source_research | 第一手披露研究 | 财报、公告、业绩说明会、管理层公开表述 | filings-research + 搜索/文件读取 | Source Inventory、Evidence List |
| method.financial_metric_validation | 财务指标核验 | 收入、毛利率、增长率、利润率、现金流及期间对比 | financial-metrics-review + DuckDB | Metric Table、Metric Trace |
| method.management_commentary_delta | 管理层表述变化分析 | 跨季度比较需求、订单、定价、库存、指引等措辞 | filings-research + 对比检索工具 | Commentary Delta、Evidence |
| method.peer_comparability_review | 同行口径可比性审查 | 多家公司同一指标或主题的横向比较 | financial-metrics-review + filings-research | Peer Matrix、Comparability Notes |
| method.claim_challenge | Claim 与反证审查 | 报告定稿前、重大结论或来源冲突场景 | evidence-and-contradiction-review | Claim Status、Counter Evidence、Review Notes |

## 方法卡片

### method.primary_source_research

- **适用条件：** 问题依赖公司正式披露、期间事实或管理层表述。
- **输入：** issuer、期间、As-of、主题、来源范围。
- **输出：** 一手来源清单、原文定位、Evidence、来源缺口。
- **完成条件：** 关键期间和来源类型已覆盖，未检索与未披露状态有区分。
- **失败模式：** 只看搜索摘要、遗漏更正文件、把媒体转载当作独立来源、混淆管理层目标和历史事实。

### method.financial_metric_validation

- **适用条件：** 结论涉及数值、增长率、利润率、财务期间或公司间指标比较。
- **输入：** issuer、metric 定义、期间、币种、单位、basis、As-of。
- **输出：** 原始 Fact、确定性计算、Metric Trace、口径备注。
- **完成条件：** 核心结果可复算，单位/币种/期间/basis 已确认。
- **失败模式：** 季度值与累计值混用、GAAP 与 Non-GAAP 混用、不同币种/财年强行比较、缺失值补零。

### method.management_commentary_delta

- **适用条件：** 需要识别管理层对经营主题的措辞、风险或指引如何随时间变化。
- **输入：** issuer、topic、当前/历史期间、原始披露文本。
- **输出：** 强化/弱化/不变/新出现/未再次提及等变化标签，以及前后文证据。
- **完成条件：** 变化标签有两个以上时间点的原文支持，且保留语境。
- **失败模式：** 将单次措辞变化解释成经营事实、忽略问答上下文、误读翻译或语气。

### method.peer_comparability_review

- **适用条件：** 用户要求比较多家公司、同业、行业或同一主题的披露。
- **输入：** issuer 集合、统一期间、指标定义、主题和 As-of。
- **输出：** 可比较矩阵、定义差异、缺失项和不可比原因。
- **完成条件：** 每个单元格注明值/状态/来源；不可比项明确标记。
- **失败模式：** 公司财年不同却当成完全同期、分部/合并范围不同、不同指标定义混在一起。

### method.claim_challenge

- **适用条件：** 报告存在重大结论、相反证据可能改变结论或需要独立审阅。
- **输入：** Claim List、Evidence、Metric Trace、As-of 和 Source Policy。
- **输出：** 支持/部分支持/反驳/未核实状态、风险级别和修订建议。
- **完成条件：** 关键 Claim 均有支持关系或明确未核实状态，反证未被隐藏。
- **失败模式：** Reviewer 只复述主 Agent、引用重复来源、把缺失检索误写成不存在。

## 组合规则

- 单公司 Earnings Review：primary_source_research → financial_metric_validation → management_commentary_delta → claim_challenge。
- 多公司 Peer Comparison：每家公司独立执行 primary_source_research / financial_metric_validation → peer_comparability_review → claim_challenge。
- 主题 / Thesis Investigation：先做 primary_source_research 的范围扫描，再根据证据缺口选择 peer_comparability_review 或 claim_challenge。
- 纯数字查询：优先 financial_metric_validation，不要默认调用多 Agent。
- 证据不充分：进入补充检索或 unverified 状态，不得让 Supervisor 自动生成确定结论。

第一轮只试这五项。实际 Trace 显示重复度、稳定收益和明确输入输出后，才拆分更多 Method 或 Skill。
