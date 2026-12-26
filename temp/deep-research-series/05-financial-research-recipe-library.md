---
title: "Deep Research 生产落地系列 05：金融研究 Recipe Library 与 Skills"
date: 2026-12-26
description: "将 Earnings、Peer、Thesis、Valuation、Forecast、Credit、Event 和 Supply Chain 等金融研究任务具体化为可编译的 Recipe。"
tags: [Deep Research, Finance, Earnings, Valuation, Forecasting]
---

# 金融研究 Recipe Library 与 Skills

> 当前实施口径：当前先落地 Earnings Review 和 Peer Comparison 两条高频业务流程，并复用三项核心 Skills。其他 Recipe 只有在业务团队有稳定需求、数据来源和验收标准时才纳入。

## 1. Recipe 的格式

每个 Recipe 都应有：
- 适用 Task Archetype 和排除条件；
- 必要输入；
- 所需 Source Groups / Tools；
- Track 和依赖图；
- Deterministic Operators；
- Evidence / Verification 要求；
- Stop Criteria；
- 输出工件；
- 人工审批点和降级方案。

Recipe 不应该只是一个长 Prompt。它必须能映射到 Method Registry 和 Plan DSL。

## 2. Earnings Review

**适用：** 单家公司或同一报告季多家公司财报复盘。

**Inputs：** Issuer、Fiscal Period、Currency、Comparison Basis、As-of、关注主题。

**来源：**
- Earnings Release；
- 对应 10-Q / 10-K；
- Investor Presentation；
- 有授权的 Transcript；
- 如有授权，使用财报发布前的 Consensus Snapshot。

**执行 Track：**
1. entity_period_resolve：校验公司、财年、季度和发布时间。
2. financial_actuals：从 XBRL / Parquet 取 Actual。
3. consensus_snapshot：取发布前预期，严格保留 as-of 时间。
4. variance_bridge：计算 Beat / Miss、Segment、Margin、Cash Flow Bridge。
5. management_language：抽取指引、需求、定价、库存、订单和风险变化。
6. qa_analysis：抽取分析师问题、管理层答复和未回答主题。
7. thesis_delta：判断结果对既有研究观点有什么变化。
8. validation：核验数字、期间、引用和口径。

**拓扑：** Sequential + Fixed Fan-out；数字通过确定性工具计算，Transcript 子主题可并行。

**停止：** 必需财务数据和披露已覆盖；缺失的 Transcript 不得伪装成未披露；关键差异需要对账或显式标记。

**输出：** Earnings Update、Beat/Miss Table、Management Guidance Delta、Evidence Appendix、Unresolved。

## 3. Peer / Industry Comparison

**适用：** 3 家以上公司、固定 KPI 和期间的可比分析。

**Inputs：** Universe、KPI Set、Periods、Currency、Peer Grouping Rules。

**执行 Track：**
1. Entity Resolution；
2. Peer Inclusion / Exclusion；
3. Metric Definition Normalization；
4. 每家公司独立提取财务和经营数据；
5. DuckDB 统一单位、币种、分母和期间；
6. 生成 Peer Matrix；
7. Outlier Investigation；
8. 行业主题和公司差异综合；
9. 检查来源独立性和覆盖缺口。

**拓扑：** Map-Reduce + Fan-in；当出现新竞争者或产业链实体时，局部升级为 Dynamic Orchestrator。

**关键验证：** 不可比指标必须标记；缺失值不能用行业平均冒充公司数据；Outlier 不得未经解释直接剔除。

## 4. Thesis Validation

**适用：** 一个可证伪的多空观点或多个竞争解释。

**Inputs：** Thesis、Pillars、Invalidation Signals、Time Window、Entities。

**Tracks：**
- Bull / Supporting Evidence；
- Bear / Counter Evidence；
- Financial Data；
- Industry / Customer / Supplier Signals；
- Independent Skeptic。

每个 Track 独立查询和归档证据；Skeptic 应尽可能直接看到原始证据，而不是 Planner 的最终结论。最终按 Claim 处理支持、反对、矛盾、未知和置信状态。

**拓扑：** Parallel Hypothesis Tracks + Skeptic + Bounded DAG。

**关键验证：** 不能按 Agent 投票决定哪个 Thesis 正确；应解决证据差异、期间、口径和独立性问题。高影响结论需要分析师审批。

## 5. Valuation

**适用：** DCF、Trading Comps、Precedent Transactions、SOTP、NAV、DDM、LBO 和 Credit Valuation。

**Inputs：** Valuation Date、Share Count、Capital Structure、Financial Snapshot、Market Inputs、Method Selection。

**执行：**
1. Point-in-Time 财务、价格、利率、FX 和股数；
2. 校验财务历史基线；
3. 选择估值方法和方法适用性；
4. 定向研究 Growth、Margin、CapEx、WACC、终值倍数等假设；
5. 用代码生成 Base / Bull / Bear 现金流或情景；
6. 计算估值和敏感性；
7. 对照 Comps / Precedents；
8. 检查 Terminal Value Share、净债务和稀释；
9. 研究员审批关键假设和限制。

**拓扑：** Deterministic Sequential Chain + Assumption Research + Human Gate。

**原则：** LLM 负责找到可验证假设和解释差异；数学由确定性计算工具完成。报告呈现区间、假设和敏感性，不输出未经授权的投资建议。

## 6. Forecast / Scenario

**适用：** 未来季度收入、利润、CapEx、现金流、市场需求和宏观情景。

**Inputs：** Forecast Target、Horizon、As-of Cutoff、History、Management Guidance、Scenario Assumptions。

**执行：**
1. 冻结历史 As-of 快照；
2. 建立目标变量与驱动树；
3. 检查历史数据质量和可比性；
4. 记录管理层指引和外部预期；
5. 建立预测基线；
6. 分别形成 Base / Bull / Bear 或有校准依据的概率情景；
7. 记录假设来源、变化和置信区间；
8. 在结果发生后计算预测误差并回测。

**Topology：** Compute-first + Scenario Parallelization。

**核心要求：** 回测必须避免 Look-ahead Leakage；不可以用截止日之后的数据构造预测特征。Forecast 的 Pre-cutoff Grounding 和 Post-cutoff Outcome 应分开评估。

## 7. Credit / Liquidity Risk

**适用：** 公司、债券发行人、金融机构和私募信贷风险。

**方法：**
- Debt Maturity Ladder；
- Net Debt / EBITDA；
- Interest Coverage；
- Liquidity Runway；
- Covenant Analysis；
- Refinancing Risk；
- Rate / FX Sensitivity；
- Downside Scenario；
- Rating / Spread Change。

**拓扑：** Deterministic Workflow + Credit Data Research + Risk Review。

**验证：** 债务到期日、债务工具、币种、担保和 Covenant 必须回到原始债券/贷款文件或授权数据；不要只依赖公司摘要。

## 8. M&A / Event Reconstruction

**适用：** 并购、资产出售、管理层变更、监管事件、诉讼、产品事故和重大公告。

**方法：**
- 初始新闻发现；
- 原始公司公告与监管文件回源；
- 交易各方和关联主体解析；
- 事件时间线重建；
- 条款与审批条件抽取；
- 多来源交叉核验；
- 事件状态和后续催化剂监控。

**Topology：** Event-driven DAG + Multi-hop Retrieval + Temporal Source Triangulation。

**验证：** Rumor、Announced、Signed、Approved、Closed、Terminated 是不同事件状态；不能把传闻或意向当成已完成交易。

## 9. Supply Chain / Customer Exposure

**适用：** 客户集中度、供应商依赖、产品替代、CapEx 传导和产业链风险。

**方法：**
1. 从公司文件找已披露客户/供应商关系；
2. 建立带证据的 Entity Graph；
3. 沿客户、供应商、竞争者和产品关系扩展；
4. 查找订单、库存、CapEx 和经营指标；
5. 区分直接披露和间接推断；
6. 用多个独立来源验证关键关系；
7. 分析暴露程度和传导路径。

**Topology：** Dynamic Multi-hop DAG + Parallel Source Tracks。

**安全约束：** Entity Graph 的边必须保留来源和日期；不能因模型推断就把客户关系写成事实。

## 10. Watchlist / Thesis Delta

**适用：** 长期监控公司、主题或既有论点。

**触发：**
- 新财报、公告或监管文件；
- 公司披露版本变化；
- KPI 越过阈值；
- 重要事件；
- 新的反证；
- 估值输入或风险变化。

**执行：**
1. 新数据入库和版本 Hash；
2. Document Diff / Metric Delta；
3. 找到受影响的 Claims / Thesis Pillars；
4. 只重跑依赖发生变化的 Track；
5. 生成变化摘要和证据；
6. 根据重要性和规则通知分析师。

**Topology：** Event-driven Incremental DAG + Human Review。

不要每次新财报到达都重新执行所有公司研究。

## 11. 研究 Recipe 的统一状态与完成条件

所有 Recipe 的 Track 结果必须归一为：
- SUPPORTED；
- PARTIALLY_SUPPORTED；
- CONTRADICTED；
- UNVERIFIED；
- NOT_DISCLOSED；
- NOT_APPLICABLE；
- SOURCE_UNAVAILABLE；
- NOT_SEARCHED。

其中 not_disclosed 只能用于真正检查过应披露位置却未找到披露的情况；not_searched、source_unavailable 不得被合并为“未披露”。

## Deep Agents Skill 映射：从 Recipe 到可复用研究能力

内部业务试用 已提供两个可审阅 Recipe：[Earnings Review](./poc/recipes/earnings-review.md) 和 [Peer Comparison](./poc/recipes/peer-comparison.md)，以及 [三个基础 Skills](./poc/skills/README.md)。

Recipe 是一类研究任务的业务流程模板；Skill 是面向 Deep Agents 的可加载知识包。二者不是同义词：同一个 Recipe 可以被一个 Skill 表达，也可以组合多个已有 Skills 和 Tools。

内部业务试用 优先落地三个跨 Recipe 复用的 Skill：
- **filings-research**：定位并阅读财报、公告和管理层公开表述；
- **financial-metrics-review**：通过 DuckDB / 只读查询核对指标、单位、期间和公式；
- **evidence-and-contradiction-review**：将 Claim 绑定 Evidence，标记支持、反驳、未知和来源冲突。

先验证这些 Skill 是否在 Earnings Review、Peer Comparison、Thesis Validation 等任务中重复使用，再决定是否拆出更专用的技能。估值、预测和风险分析中的公式仍应通过确定性数据工具复核，不应仅依赖 LLM 推理。

## 参考

- [Anthropic Financial Services](https://github.com/anthropics/financial-services)
- [FinanceHarness / FinanceGym](https://aclanthology.org/2026.findings-emnlp.2251/)
- [FinSearchComp — ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/4d42358702dff82e1436550a05ade260-Abstract-Conference.html)
- [DeepSearchQA](https://arxiv.org/abs/2601.20975)
