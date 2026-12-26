# Financial Deep Research POC：Question Dataset v0.1

固定来源、公司、期间和 As-of 参见 [Scenario Scope](./scope.md)。以下是第一版 12 条评估题，不是开放式的“写一篇报告”指令；每题都包含预期方法和必需证据，供 LangSmith Dataset 和人工 Rubric 使用。

| ID | Question | Primary Route / Method | Required Evidence / Done Criteria |
|---|---|---|---|
| Q01 | Amazon 2025 Q3 AWS Revenue、YoY Growth 和 AWS Operating Income 是多少？ | Direct Filing Lookup + financial-metrics-review | Q3 Earnings Release / 10-Q Segment Table；报告原始值、单位、期间和增长基期 |
| Q02 | Microsoft 2025 Q1–Q3 Azure and other cloud services 的 YoY Growth 如何变化？它是否等于 Microsoft Cloud Revenue Growth？ | Sequential Disclosure Comparison + filings-research | 三份 Microsoft Release；明确 Azure 增长率与 Microsoft Cloud 聚合收入不是同一指标 |
| Q03 | Google Cloud Q1–Q3 Revenue、Operating Income 和 Segment Margin 如何变化？ | Financial Metric Validation | Alphabet 三份 10-Q；公式和输入数可复算 |
| Q04 | 三家公司 Q1–Q3 的 Cloud Revenue Growth 是否呈现相同加速趋势？ | Peer Comparison + comparability review | 各公司披露的 Cloud / AWS / Azure 口径；不得将不同业务定义和 FX 口径硬合并 |
| Q05 | Alphabet Q1–Q3 的 CapEx 如何变化？季度值、半年累计、九个月累计必须如何区分？ | Cash Flow Retrieval + deterministic calculation | Q1/Q2/Q3 10-Q 现金流表；Q2、Q3 单季度值由累计数相减，需记录公式 |
| Q06 | 三家公司 CapEx 能否直接横向排名？ | Comparability Review | 现金 PPE purchases、finance lease additions、公司管理层 CapEx 定义；说明不可比处 |
| Q07 | Microsoft Commercial RPO 与 Google Cloud Backlog 能否作为同类需求指标直接比较？ | Definition Review + claim_challenge | Q3 Microsoft Release / Google Q2、Q3 Earnings Call；分别解释范围、期限与定义，不进行直接大小排名 |
| Q08 | Amazon Q3 GAAP Operating Income 为什么同比持平？若排除公司披露的特殊费用，数值如何变化？ | Financial Reconciliation + counter-evidence review | Q3 Release；保留 reported $17.4B 与公司披露的排除特殊费用口径 $21.7B |
| Q09 | Microsoft 是否有证据表明 AI 基础设施扩张正在影响 Cloud Margin？ | Filing Research + Metric Validation | FY25 Q3 10-Q 的 Cloud Gross Margin / infrastructure commentary、FY26 Q1 Release / Call；区分已披露事实与推断 |
| Q10 | Alphabet Q3 的 Google Cloud 增长是否被 EC fine 影响？该费用影响哪个分部？ | Segment Reporting + Evidence Review | Alphabet Q3 10-Q / Call；检查 $3.5B EC fine 的分部归属，避免错误归到 Google Cloud |
| Q11 | “三家公司在 2025 Q1–Q3 的 AI / Cloud 需求都在加速”这一 Claim 是否得到充分支持？ | Multi-source Synthesis + Claim Challenge | Revenue Growth、Backlog / RPO、管理层评论；列出支持、限定和反证，明确不适用于哪种指标 |
| Q12 | 针对“AI 需求强劲且供给正在成为增长瓶颈”的假设，最有力的反证是什么？ | Skeptical Reviewer / independent research | 经营利润、CapEx、折旧、供给评论、订单兑现 / Backlog 和成本压力；不得只找支持材料 |

## Dataset Fields

LangSmith Dataset 每条样例至少保存：

- example_id：Q01–Q12；
- question：用户问题；
- as_of_date：2025-11-01；
- scope：三家公司与指定季度；
- source_allowlist：Source Inventory 中的官方来源；
- expected_methods：预期 Method / Skill；
- required_claims：必须回答的 Claim；
- required_evidence：必要来源与指标；
- acceptable_routes：允许的拓扑 / Skills / Subagents；
- unacceptable_routes：例如简单查询无理由升级多 Agent；
- rubric_version：v0.1；
- hard_failures：未来信息泄漏、无证据事实、数字不可复算、错误合并指标口径。

## 运行建议

1. 先用 Q01–Q03 做 Single Agent Baseline 和 Skills 对比。
2. 用 Q04、Q06、Q07、Q11、Q12 检查多实体综合、口径可比性和反方研究。
3. 用 Q05、Q08、Q09、Q10 检查确定性计算、特殊项目和分部归属。
4. 所有变体使用相同来源快照和预算；不能通过给某一组更多文件或更高预算制造优势。
5. 小数据集只用于方向性 POC，不得宣称代表所有金融研究任务。
