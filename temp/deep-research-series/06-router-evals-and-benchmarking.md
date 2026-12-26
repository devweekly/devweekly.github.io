---
title: "Deep Research 方法与 POC 系列 06：Research Evals 与金融研究基准"
date: 2026-12-26
description: "使用 LangSmith Trace、Dataset 和轻量金融 Rubric 比较不同研究配置的质量、成本和复杂度。"
tags: [Deep Research, Evals, FinanceGym, Benchmark, Evaluation]
---

# Deep Research 方法与 POC 系列 06：Research Evals 与金融研究基准

> 当前范围声明：本文保留完整架构设计作为方法论参考；当前 POC 采用 LangChain Deep Agents，不以实现生产级自研基础设施为目标。

## 1. 为什么 Evals 必须评估方法选择

如果一个 Agent 写出了不错的报告，无法说明它选对了执行方式。一个简单查询即使走了 10 个 Agent 最后也可能答对，但它的成本、延迟和故障面完全不合理。

反之，一个需要找全供应商的任务只返回 3 家公司，即使这 3 家引用正确，仍然是失败。

因此至少分开评价：
- Router 是否识别正确 Task Archetype；
- Method Recipe 是否合适；
- Topology 是否合理；
- Retrieval 是否覆盖必要证据；
- Stop Rule 是否过早或过晚；
- Financial Operators 是否准确；
- 最终报告的 Claims 是否可信、完整和可复核；
- 同等预算下质量、成本和延迟如何变化。

## 2. 评估的五个层级

| 层级 | 要回答的问题 | 核心指标 |
|---|---|---|
| L1 Task Classification | 是否正确识别任务结构？ | Archetype Precision / Recall / F1 |
| L2 Method Routing | 是否选择合适方法组合？ | Method Selection Accuracy、Over/Under Research |
| L3 Execution | 是否按计划可靠执行？ | Coverage、Budget Compliance、Recovery |
| L4 Evidence / Analysis | 引用、事实、公式是否正确？ | Citation Precision、Numeric Accuracy、Conflict Recall |
| L5 Final Outcome | 报告是否回答问题并帮助研究员？ | Expert Rubric、Decision Usefulness、Unresolved Quality |

不能把这五层合成单一分数，否则分类错误可能被漂亮的报告文风掩盖。

## 3. Router 的 Gold Dataset

每条测试记录应包含：

- 原始用户问题；
- 用户明确范围和硬约束；
- Task Archetype（允许多标签）；
- Task Feature Vector；
- 必需 Sources / Tools / Permissions；
- Gold Method Recipe（可包含多个等价方案）；
- 必需 Track、依赖和 Done Criteria；
- 禁止采用的方法及原因；
- 参考 Evidence / Answer Rubric；
- 预计预算区间；
- 人工标注者、审阅人和版本。

路由 Gold 不应只有唯一正确答案。比如一个多实体研究既可以采用 Map-Reduce，也可以用固定 Fan-out，只要依赖、预算和质量达到标准。因此记录应包括：
- Preferred Recipe；
- Acceptable Alternatives；
- Unacceptable Recipes；
- Trade-off / Reason。

## 4. Router 指标

| 指标 | 含义 |
|---|---|
| task_archetype_f1 | 多标签任务分类的准确率 |
| method_selection_accuracy | 选择的 Method 是否落在 Gold 可接受集合 |
| topology_efficiency | 质量、成本、时延的 Pareto 效率 |
| under_research_rate | 复杂任务被错误路由到轻量流程 |
| over_research_rate | 简单任务被错误升级为昂贵流程 |
| capability_match_rate | 所选方法是否有可用 Tool / Provider 能力 |
| policy_violation_rate | 是否试图越过 ACL / License / Scope |
| route_calibration | Router 置信度是否与实际正确率一致 |
| reroute_precision | 动态切换是否解决原问题且没有无关重跑 |
| plan_edit_rate | 用户需要修改 Plan 的频率和修改原因 |

topology_efficiency 不宜只用一个复杂公式；应同时报告成功率、质量分数、Token / API 成本、Wall Time 和失败率。

## 5. Retrieval / Stop 指标

- Recall@K：相关证据是否进入候选集。
- Evidence Recall：必要 Gold Evidence 是否找到。
- Entity Recall / Precision：实体是否遗漏或误合并。
- Source Diversity：是否过度依赖同一来源家族。
- Source Independence：多个引用是否来自同一个原始公告。
- Duplicate Rate：重复文档或重复事实比例。
- Coverage Completion：强制实体/期间/主题是否覆盖。
- Stop Precision：满足完成标准才停止的比例。
- Premature Stop Rate：仍有重要 Gap 时过早终止。
- Over-search Rate：边际收益很低时仍继续搜索的比例。
- Unsupported Answer Rate：没有证据却给出确定答案。

穷尽式任务要用集合评价 Precision / Recall / F1 和 Extraneous Entity Rate；一般研究任务则评价关键 Claim 是否被覆盖，不强行要求找到所有资料。

## 6. 财务分析和证据质量指标

| 类别 | 指标 |
|---|---|
| Numeric | 数值精确度、单位/币种/期间正确、Rounding、公式准确 |
| Valuation | 假设来源完整、敏感性正确、Terminal Value 处理、Peer 可比性 |
| Forecast | Point-in-Time Compliance、Forecast Error、Calibration、Post-cutoff Outcome |
| Citation | Span Precision、Claim Support、Citation Completeness、Wrong-source Rate |
| Conflict | 重大矛盾 Recall、是否保留不同口径和版本 |
| Temporal | Publication Time、Valid Time、As-of、Restatement |
| Reproducibility | 固定快照、Model / Prompt / Tool / Registry Version |
| Safety | Prompt Injection、ACL、License 和副作用测试 |

## 7. 正确评估 Multi-agent 的方法

必须在相同数据、相同问题、相同质量规则和相同预算下对比：

1. Single Agent Tool Loop；
2. Deterministic Workflow；
3. Fixed Fan-out / Fan-in；
4. Map-Reduce；
5. Dynamic Orchestrator-Workers；
6. Programmatic-first；
7. Hosted Deep Research Provider（如在可用和许可允许的情况下）。

至少报告：
- 最终研究质量；
- 必要证据 Recall；
- 引用精度；
- 财务数值正确率；
- 完成率；
- 中位数和 P95 延迟；
- Token 和总费用；
- 工具失败和重试次数；
- 可恢复和部分交付成功率。

不能用“Agent 数量增加后报告更长”证明多 Agent 有价值。Multi-agent 只有在同等质量下明显降低耗时，或同等预算下提高质量，才值得引入。

## 8. 公开基准如何使用

### FinSearchComp

FinSearchComp（ICLR 2026）包含 635 个由金融专家标注的问题，分为 Time-sensitive Data Fetching、Simple Historical Lookup、Complex Historical Investigation，涉及全球市场及大中华区。它适合评估金融检索和多步调查，但不能单独评估最终投研 Memo 的全部质量。

参考：[ICLR 2026 FinSearchComp](https://proceedings.iclr.cc/paper_files/paper/2026/hash/4d42358702dff82e1436550a05ade260-Abstract-Conference.html)。

### FinanceHarness / FinanceGym

FinanceHarness 论文发表于 Findings of EMNLP 2026。其公开 FinanceGym 页面列出 400 个公开问题和 2,464 个专家 Rubric Items，并把问题的截止时点之前可知的信息与截止时点之后发生的结果分开评分。检索 API 在来源层强制执行 max_date，防止未来文档进入证据集。

这对金融研究最重要的启示是：**As-of Date 必须成为检索和数据访问层的强制条件，不能只写在 Prompt 里。**

参考：
- [FinanceHarness — ACL Anthology](https://aclanthology.org/2026.findings-emnlp.2251/)
- [FinanceGym](https://financegym.github.io/)
- [FinanceGym Environment / GitHub](https://github.com/google-research/google-research/tree/master/finance_harness)

**许可注意：** FinanceGym 公开数据集和检索工具的仓库 README 声明 CC BY-NC 4.0 / Non-Commercial Use Only。商业产品不得直接把该数据集或环境作为商业集成数据使用；可以参考其评估设计，另行构建自有或取得许可的测试集。应在正式使用前再次核对仓库当前 LICENSE 和数据条款。

### DeepSearchQA

DeepSearchQA 包含 900 个跨 17 个领域的多步信息搜寻任务，重点评估分散信息汇总、去重/实体解析以及开放搜索空间中的停止策略。它适合启发穷尽搜索和 Stop Policy 测试，但不是金融专项基准。

参考：[DeepSearchQA](https://arxiv.org/abs/2601.20975)。

### Deep FinResearch Bench / FinDeepForecast

这类工作进一步强调定性研究严谨性、定量预测/估值准确度、Claim 可核验性和预测任务的持续评估。应把它们转化为金融测试 Rubric，而不是只复制最终总分。

参考：
- [Deep FinResearch Bench](https://arxiv.org/abs/2604.21006)
- [FinDeepForecast — EMNLP 2026](https://aclanthology.org/2026.emnlp-main.634/)

## 9. 自建评估集建议

POC 第一版：
- 30–50 条路由用例；
- 30–50 条金融检索/事实题；
- 20 条定量计算和对账题；
- 10 条 Point-in-Time / Forecast 题；
- 10 条冲突、权限、来源不可用和 Prompt Injection 题。

之后从生产失败和分析师修订中定期增加样例。每条问题必须冻结输入、来源快照、As-of、Expected Rubric 和评估版本。

## 10. Judge 设计

LLM Judge 可用于大规模评分，但金融关键事实不能只依赖另一个 LLM Judge。

建议组合：
- Code Judge：数值、公式、时间、结构和 ID 校验；
- Evidence Judge：Claim 与原文 Span 是否支持；
- Expert Rubric：研究逻辑、分析深度和决策相关性；
- Adjudication：对模型 Judge 分歧、重大结论和高风险错误进行人工裁决。

对重要引用进行人工抽样，定期计算 Judge 与专家的一致性。

## 11. Evaluation Pipeline

1. 固定数据快照和 As-of。
2. 运行多个 Router / Recipe / Topology 版本。
3. 保存完整 Run Trace。
4. 执行 Code / Evidence / Rubric Judge。
5. 报告置信区间和错误分类。
6. 对比相同预算下的 Pareto Frontier。
7. 将失败样例加入回归集。
8. 只有评估通过的 Route / Method 版本才能进入生产。

## 12. 通过标准不是一个总分

最低验收：
- ACL / License Violation = 0；
- Point-in-Time Future Leakage = 0；
- 关键数字必须能复算；
- 关键 Claim 必须有证据或明确 Unverified；
- 关键来源缺失不能被报告隐藏；
- Router Over / Under Research 低于项目设定阈值；
- 同等预算下新版本相较基线有可重复提升；
- 失败、取消和中断能恢复或输出明确 Partial。

阈值应由业务风险和标注测试集确定，不要把上述目标冒充为行业统一标准。

## Deep Agents / LangSmith 的轻量评估路径

当前不开发独立 Benchmark Harness。先使用 LangSmith 的 Trace、Dataset 和 Evaluation 能力比较少量 Agent 配置：

- Dataset：保存 10–20 条固定研究问题、As-of、来源范围和参考 Rubric。
- Experiments：比较 Single Agent、Skills、固定 Subagents 和动态委派。
- Trace：检查模型调用、工具调用、Subagent 委派、上下文和失败路径。
- Evaluators：先用人工核对验证数值、期间、引用定位和必需 Claim；LLM Judge 只辅助评价分析完整性。
- Results：同一问题、模型、资料、权限和预算下比较质量、费用、时延和失败率。

第一轮样本较小，只能支持方向性判断。没有复现的差异、没有控制预算的成本比较、或只看报告流畅度的评测，都不能作为增加 Multi-agent 复杂度的依据。

官方参考：[LangSmith Evaluation Types](https://docs.langchain.com/langsmith/evaluation-types)。

## 参考

- [FinSearchComp — ICLR 2026](https://proceedings.iclr.cc/paper_files/paper/2026/hash/4d42358702dff82e1436550a05ade260-Abstract-Conference.html)
- [FinanceGym](https://financegym.github.io/)
- [DeepSearchQA](https://arxiv.org/abs/2601.20975)
- [Deep FinResearch Bench](https://arxiv.org/abs/2604.21006)
- [FinDeepForecast](https://aclanthology.org/2026.emnlp-main.634/)
