---
name: financial-metrics-review
description: Verify public-company financial metrics, period alignment, units, currencies, reported versus adjusted definitions, and deterministic calculations using approved read-only financial data tools. Use when a research task requires numerical comparison or reconciliation.
---

# Financial Metrics Review

## 目标

使用经批准的只读金融数据工具核对财务指标。语言模型负责提出检查问题和解释结果；关键数值、公式和期间对齐必须由数据工具或独立计算复核。

指标 ID、定义版本和可比性状态遵循 [金融指标字典](../../metric-dictionary.md)；财务事实和计算轨迹字段遵循 [数据契约](../../data-contracts.md)；历史数据过滤遵循 [As-of 与期间语义](../../as-of-and-period-rules.md)。

## 开始前检查

确认：

- issuer 标识和公司主体；
- metric 名称及定义；
- fiscal period 与 period end；
- reporting currency；
- reported / GAAP / non-GAAP / adjusted basis；
- As-of Date；
- 数据来源和 Fact / Query ID。

如缺少口径信息，不要把不同口径的数字直接放在同一列比较。

## 核验步骤

1. 使用授权的只读查询工具读取原始 Fact 或标准化数据。
2. 检查公司主体、合并范围、财年和季度定义。
3. 检查数值单位、币种、比例/绝对值以及 scale（如千、百万、十亿）。
4. 检查财报是否重述、重分类或更改分部定义。
5. 明确指标是公司披露值、标准化值还是自行计算值。
6. 所有增长率、利润率和期间差异都通过确定性计算工具复核。
7. 同行对比前先记录定义差异；不可比时标记不可比较，不要强行归一化。
8. 将计算结果与原始披露 Fact 对照，解释差异和舍入规则。

## 常见计算

- Revenue Growth = Current Period Revenue / Prior Period Revenue - 1
- Gross Margin = Gross Profit / Revenue
- Gross Margin Change = Current Gross Margin - Prior Gross Margin
- Operating Margin = Operating Income / Revenue
- Free Cash Flow：必须明确所采用的公司/分析口径；不要默认所有公司定义相同。

公式只是提示。实际执行前必须确认分子、分母、期间、币种和指标定义。

## Metric Trace 输出格式

每个结果至少包含：

- metric_id / metric_name；
- issuer；
- fiscal_period / period_end；
- value；
- unit / currency / scale；
- basis（GAAP、non-GAAP、reported、calculated 等）；
- formula（如适用）；
- input_fact_ids；
- source_document_ids；
- query_or_calculation_trace_id；
- as_of_instant；
- public_available_at（相关输入 Fact 的公开时间）；
- data_snapshot_id；
- metric_definition_version；
- validation_status；
- comparability_status（COMPARABLE / COMPARE_WITH_NOTES / NOT_COMPARABLE）；
- comparability_notes。

## 校验规则

- 不能把季度值和年度累计值混用。
- 不能将不同币种的金额直接比较。
- 不能把百分比和百分点混淆。
- 不得将公司调整后指标标记为 GAAP。
- 对重述值，要同时保留原始报告期间和重述后的口径信息。
- 缺失值不得自动填零；区分 NOT_REPORTED、NOT_SEARCHED、SOURCE_UNAVAILABLE 和真实数值 0。
- 估算值必须标注为估算，不能伪装成披露值。
- 若工具返回的单位、期间或 Fact ID 不完整，停止给出确定数值。

## 输出给 Supervisor

交付 Metric Table、Metric Trace、不可比事项和仍需人工核验的数值。对每个异常说明是原始披露差异、口径差异、重述、数据缺失还是计算错误。

## 禁止事项

- 不得在没有可复算轨迹的情况下声称数字已核实。
- 不得根据文本摘要推断未披露的精确值。
- 不得让模型输出覆盖只读工具返回的原始数值。
- 不得把不同财年结束日的公司季度不加说明地视为完全同期。
- 不得将公司自定义 KPI 仅凭名称相似映射为通用指标；先核对 metric_id、定义版本和分部范围。
