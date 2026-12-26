---
name: evidence-and-contradiction-review
description: Audit research claims against source evidence and calculation traces, identify unsupported statements and conflicting disclosures, and distinguish unknown, not disclosed, not searched, and unavailable information. Use before finalizing a financial research memo.
---

# Evidence and Contradiction Review

## 目标

检查报告中的每条重要 Claim 是否由可定位的 Evidence 或确定性 Metric Trace 支持，并主动寻找反证、来源冲突和口径差异。你的职责是审查，不是替研究者把不完整证据补成确定结论。

Evidence、Claim、Claim-Evidence Link 和 Metric Trace 字段遵循 [金融研究数据与证据契约](../../data-contracts.md)。

## 输入

- Research Question 与明确 Scope；
- Claim List（每条 Claim 有唯一 ID）；
- Evidence List（来源、日期、段落定位和摘录）；
- Metric Trace（公式、输入 Fact 和计算结果）；
- As-of Date 与 Source Policy。

## Claim 分类

每条 Claim 先标记：

- reported_fact：来源直接披露的事实；
- calculated_fact：由确定性工具从已记录输入计算的事实；
- management_statement：管理层的表述或指引；
- analyst_inference：研究者根据多个事实形成的解释或推断；
- assumption：为了分析而采用、但未被来源证实的假设。

不能把 analyst_inference 或 assumption 写成 reported_fact。

## 审查步骤

1. 将 Claim 拆成单一、可核验的陈述，避免一句话包含多个未经验证的事实。
2. 检查 Evidence ID、source_document_id、source_version、source_location_id 和 Metric Trace ID 是否真实存在并可回读。
3. 检查来源是否在用户许可范围内；使用 public_available_at 判断 As-of，不能用 retrieved_at 替代。
4. 检查摘录是否足以支持 Claim，是否被断章取义。
5. 查找反向证据、后续更正、重述和其他口径。
6. 检查引用是否来自独立来源；转载同一公告不等于独立交叉验证。
7. 检查公司主体、分部、期间、单位、币种和指标定义。
8. 对关键 Claim 标记支持状态，记录审查理由和未解决的问题。
9. 每条关联必须注明 supports、contradicts 或 qualifies；检查反向证据不能只靠主 Agent 摘要。
10. 发现来源版本变化、重述或解析定位失效时，将关联 Claim 退回 UNVERIFIED，重新核验后再恢复状态。\n11. 对影响主结论的每条推断，列出至少一个最强替代解释；先用对方最有力的论据表达，不得用稻草人论证。\n12. 比较支持与反向证据的质量、时间、独立性和适用范围，说明为什么某一边权重更高；无法判断时保留分歧。\n13. 为核心判断列出可观察的失效信号、触发条件、数据来源和复核时点。\n14. 与研究开始时的基准和原有观点比较，记录 Thesis Delta：增强、削弱、推翻、未改变或证据不足。

## Claim 状态

只能在以下状态中选择：

- SUPPORTED：当前证据足以支持；
- PARTIALLY_SUPPORTED：仅部分内容得到支持或适用范围受限；
- CONTRADICTED：存在可靠证据直接反驳；
- UNVERIFIED：尚无足够证据确认；
- NOT_DISCLOSED：已检查合理的来源范围，未找到公司披露；
- NOT_SEARCHED：尚未完成必要检索；
- SOURCE_UNAVAILABLE：来源存在但当前无法读取或访问；
- NOT_APPLICABLE：该问题不适用于当前主体或期间。

not_disclosed、not_searched 和 source_unavailable 必须严格区分。

## 风险分级

- Critical：影响核心结论的数字错误、As-of 泄漏、来源许可问题或关键 Claim 无证据。
- High：重大反证遗漏、错误期间、口径混淆、主要结论存在不确定性但未披露。
- Medium：次要来源缺失、比较口径解释不足或支持证据较弱。
- Low：表述、格式或不影响结论的背景性缺口。

## 审查结果格式

| Claim ID | Claim Type | Status | Supporting Evidence | Counter Evidence | Risk | Reviewer Note |
|---|---|---|---|---|---|---|

另附：

- 未解决的关键问题；
- 缺少的来源和数据；
- 需要重算的指标；
- 对最终结论的影响；
- 是否建议进入人工复核。

## 禁止事项

- 不得创造 Evidence、引用或 Metric Trace。
- 不得因为两个来源文字相似就宣称独立验证。
- 不得用多数来源投票掩盖官方披露口径差异。
- 不得把未搜索或不可访问解释成“不存在”。
- 不得隐藏影响核心结论的反证和不确定性。
