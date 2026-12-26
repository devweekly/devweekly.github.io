# Recipe：Peer Comparison

## 业务目标

对多家公司在相同或可解释的可比期间内进行财务和经营主题比较，避免将不同披露口径强行合并。

## 输入

- 主要读者 / 决策时点：
- 需要支持的判断：
- 当前行业观点 / 待验证假设：
- Peer 选择理由与排除标准：
- 判断基准（历史 / 公司指引 / 同行 / 获准的一致预期 / 无）：
- Issuer List：
- Industry / Peer Set：
- Fiscal Periods：
- Common As-of Date：
- Required Metrics：
- Qualitative Topics：
- Source Policy：
- Output Format / 报告读者：

## 报告格式

交付使用[研究报告模板](../report-template.md)，其中必须填写同行指标矩阵和口径差异表；不可比项目不能为了补齐表格而强行排名。

## 开始前的必读规则

- 财务事实和证据关联使用 [数据契约](../data-contracts.md)。
- 历史截止时间和财季对齐使用 [As-of 与期间语义](../as-of-and-period-rules.md)。
- 所有指标先映射到 [金融指标字典](../metric-dictionary.md)；未完成定义核对的字段保留公司原始名称。
- 验证步骤执行 [报告验证用例](../report-validation-cases.md) 中的 DATA、PERIOD、PEER 和 EVID 用例。

## 工作步骤

| 步骤 | 工作 | 负责能力 | 交付 |
|---|---|---|---|
| 1 | 研究问题与同行集合 | 说明决策问题、目标用户、同行选择理由和排除标准 | 研究任务说明、Peer Set 依据 |
| 2 | 分公司收集原始披露 | filings-research | 公司来源包 |
| 3 | 分公司核对共同指标 | financial-metrics-review | 公司指标表 |
| 4 | 比较财年、分部、币种、GAAP / Non-GAAP 和定义差异 | 可比性检查 | 口径矩阵 |
| 5 | 建立业务与 KPI 树 | 拆分核心业务驱动、单位经济、资本投入和盈利能力指标 | Business / KPI Tree |
| 6 | 比较经营主题和管理层表述 | 管理层表述比较 | 披露变化对比 |
| 7 | 比较资本效率和驱动差异 | 对照增长、投入、折旧、利润率和可见度；解释差异来源 | 资本效率与驱动桥 |
| 8 | 独立审查异常数字和重大结论 | evidence-and-contradiction-review | Debate Map、冲突和缺口清单 |
| 9 | Supervisor 汇总 | 形成相对基准的判断、失效信号和后续跟踪 | 一页简报 / Peer Research Memo |

## 并行处理规则

只有每家公司输入资料和预期输出边界清晰时，才按公司并行处理。每个 Worker 只对自己负责的公司输出来源包、指标表、关键结论和资料缺口。

汇总时不能把不可比数据强行归一化；Supervisor 必须保留口径差异和未知项。若公司数量很少或资料之间存在强依赖，按顺序处理通常更稳定；不应默认每家公司都必须启动一个 Subagent。

## 最终交付

- 一页式决策简报；
- Peer Set 选择理由与业务 / KPI 树；
- Peer Overview；
- 资本效率与驱动差异；
- Debate Map（重大分歧和最强反方论证）；
- Common Metric Matrix；
- Comparability Notes；
- Management Commentary Comparison；
- Outliers / Exceptions；
- Counter Evidence；
- Missing / Not Disclosed Items；
- Sources and Calculation Traces。

## 完成条件

- 检索前明确决策问题、读者、基准和同行选择理由；
- 所有目标公司完成必需指标查询；
- 每个比较项有来源或缺失原因；
- 所有不可比项明确标注，不能因表格需要完整而强行排名；
- 同比和财季比较保留真实 period_start / period_end 与 fiscal_period；
- 每个比较值都有原始 Fact 或 Metric Trace；
- 主要异常和冲突已审查；
- 没有为了补齐表格而伪造缺失数据；
- 业务负责人确认结论和使用限制。
