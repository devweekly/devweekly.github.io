# Recipe：Peer Comparison

## 目标

对多家公司在相同或可解释的可比期间内进行财务和经营主题比较，避免将不同披露口径强行合并。

## 输入

- Issuer List：
- Industry / Peer Set：
- Fiscal Periods：
- Common As-of Date：
- Required Metrics：
- Qualitative Topics：
- Source Policy：
- Output Format：

## 研究步骤

| 步骤 | 工作 | 方法 / Skill | 交付物 |
|---|---|---|---|
| 1 | 确认公司主体、期间和可比范围 | Scope Preflight | Peer Scope |
| 2 | 分公司并行收集原始披露 | primary_source_research / filings-research | Per-company Source Pack |
| 3 | 分公司核对共同指标 | financial_metric_validation | Per-company Metric Table |
| 4 | 比较财年、分部、币种、GAAP / Non-GAAP 和定义差异 | peer_comparability_review | Comparability Matrix |
| 5 | 比较经营主题和管理层表述 | management_commentary_delta | Disclosure Comparison |
| 6 | 独立审查异常数字和重大结论 | claim_challenge | Conflict / Gap Report |
| 7 | Supervisor 汇总 | Synthesis | Peer Research Memo |

## Fan-out / Fan-in 规则

只有每家公司输入资料和预期输出边界清晰时，才按公司 Fan-out。每个 Worker 只对自己负责的公司输出 Source Pack、Metric Table、Claim List 和缺口。Fan-in 不能把不可比数据强行归一化；Supervisor 必须保留口径差异和未知项。

若公司数量很少或依赖关系很强，使用 Sequential 流程可能更稳定；不应默认三家公司就必须启动三个 Subagents。

## 输出

- Peer Overview；
- Common Metric Matrix；
- Comparability Notes；
- Management Commentary Comparison；
- Outliers / Exceptions；
- Counter Evidence；
- Missing / Not Disclosed Items；
- Sources and Calculation Traces。

## 停止条件

- 所有目标公司完成必需指标查询；
- 每个比较项有来源或缺失原因；
- 所有不可比项明确标注；
- 主要异常和冲突已审查；
- 没有因追求表格完整而伪造缺失数据。
