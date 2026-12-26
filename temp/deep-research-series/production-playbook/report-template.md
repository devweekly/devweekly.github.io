# 金融研究报告模板

本模板用于 Earnings Review 和 Peer Comparison。报告正文面向分析师和业务负责人；所有关键数字、重要 Claim 和关键限制都必须保留可回查的 ID。没有核验的数据使用明确状态，不填入估算数字假装完整。

## 报告基本信息

| 字段 | 内容 |
|---|---|
| report_id / version | |
| 任务类型 | Earnings Review / Peer Comparison / 其他经批准流程 |
| 报告标题 | |
| 委托人 / 分析师 | |
| 主要读者 / 决策时点 | |
| 需要支持的判断 | |
| 当前假设 / 主要不确定性 | |
| 公司 / 主体 | |
| 财务期间 | |
| period_start / period_end | |
| As-of 日期和时区 | |
| source_policy_version | |
| metric_dictionary_version | |
| data_snapshot_id | |
| run_id | |
| 报告生命周期状态 | DRAFT / IN_REVIEW / APPROVED / PUBLISHED / ARCHIVED |\n| 验收结果 | PASS / PASS_WITH_ISSUES / FAIL / BLOCKED / 待验收 |
| 审批人 / 审批日期 | |

## 1. 执行摘要

用简洁条目回答用户提出的问题。每条结论必须有 Claim ID，并标明它是披露事实、计算结果、管理层表述还是分析判断。

| Claim ID | 结论 | 类型 | 状态 | 主要证据 | 限制 / 反向证据 |
|---|---|---|---|---|---|
| | | | | | |

不要在执行摘要中加入正文没有证据支持的新结论。

## 2. 研究范围和方法

说明：
- 本次研究要回答的问题；
- 纳入和排除的公司、业务分部及期间；
- 使用的 As-of 时间及其时区；
- 允许使用的来源类型；
- 采用的指标定义和比较方法；
- 尚未覆盖的范围。

## 3. 判断基准与预期差

| 基准类型 | 基准值 / 判断 | 当前结果 | 差异 | 来源 / 限制 |
|---|---|---|---|---|
| 公司指引 / 历史 / 同行 / 获准的一致预期 / 无 | | | | |

没有可用基准时明确说明，不得自行编造一致预期或市场隐含数字。

## 4. 关键财务指标

每一行保留来源和计算轨迹。公司披露值与自行计算值分开标明。

| 公司 / 分部 | metric_id | 指标 | 期间 | 数值 | 单位 / 币种 | 口径 | 状态 | Fact / Metric Trace ID | 来源定位 |
|---|---|---|---|---:|---|---|---|---|---|
| | | | | | | | REPORTED / CALCULATED / ESTIMATED / NOT_REPORTED / NOT_COMPARABLE | | |

计算指标必须附公式、input_fact_ids 和 rounding_rule。缺失值保留 NULL 或明确状态，不填 0。

## 5. 经营变化和管理层表述

| 主题 | 前一期间的表述 | 当前期间的表述 | 说话人 / 文件 | 观察到的变化 | 证据 ID | 分析限制 |
|---|---|---|---|---|---|---|
| 需求 | | | | | | |
| 价格 / 产品组合 | | | | | | |
| 订单 / Backlog / RPO | | | | | | |
| 产能 / 部署 | | | | | | |
| 资本投入 / 成本 | | | | | | |
| 风险 / 指引 | | | | | | |

只描述材料实际显示的变化。没有继续提及某个主题，不等于管理层改变立场。

## 6. 主要结论与证据

| Claim ID | 结论 | Claim 类型 | 核验状态 | 支持 Evidence / Metric Trace | 反向 Evidence | 风险等级 | 审阅意见 |
|---|---|---|---|---|---|---|---|
| | | reported_fact / calculated_fact / management_statement / analyst_inference / assumption | SUPPORTED / PARTIALLY_SUPPORTED / CONTRADICTED / UNVERIFIED | | | Critical / High / Medium / Low | |

每条重要 Claim 只写一个可以单独核验的意思。一个结论需要多条证据支持时，列出所有相关 ID，不要用一段话掩盖证据之间的差异。

## 7. 同行比较和口径差异

仅 Peer Comparison 使用。

| 指标 | 公司 A 定义 | 公司 B 定义 | 公司 C 定义 | 比较状态 | 是否可以排名 | 说明 |
|---|---|---|---|---|---|---|
| | | | | COMPARABLE / COMPARE_WITH_NOTES / NOT_COMPARABLE | 是 / 否 | |

如果分部范围、期间、会计口径或公司自定义 KPI 不一致，保留原始值和定义，不强行归一化。

## 8. 风险、反向证据和未解决事项

### 核心判断的失效信号

| 判断 / Claim ID | 可观测指标 | 触发条件 | 复核时点 | 数据来源 |
|---|---|---|---|---|
| | | | | |


| ID | 问题 | 类型 | 对结论的影响 | 当前状态 | 负责人 / 下一步 |
|---|---|---|---|---|---|
| | | 反向证据 / 来源冲突 / 数据缺失 / 口径差异 / 时间不确定 / 许可限制 | | | |

必须区分：
- NOT_DISCLOSED：已检查规定范围，没有找到披露；
- NOT_SEARCHED：必要检索尚未完成；
- SOURCE_UNAVAILABLE：来源存在但当前不可访问；
- TIME_UNCERTAIN：无法确认资料是否在 As-of 前公开；
- NOT_APPLICABLE：该项目不适用于当前主体或期间。

## 9. 来源清单

| source_document_id | 文件标题 | 来源类型 | 版本 / accession | public_available_at | retrieved_at | content_sha256 / 存档状态 | period_end | source_location_id | URL / URI | 许可状态 |
|---|---|---|---|---|---|---|---|---|---|---|
| | | | | | | | | |

正式报告中的引用必须指向本表中的具体文件版本和原文定位。后续更新的网页不能静默替代历史版本。原始字节没有归档或 Hash 未计算时必须明确填写，不能假定网页 URL 本身就是不可变版本。

## 10. 计算说明

| metric_trace_id | metric_id | 公式 / 查询版本 | input_fact_ids | 结果 | 复核结果 |
|---|---|---|---|---|---|
| | | | | | |

列出季度累计值拆分、单位换算、币种换算、利润率和增长率的计算过程。没有完整输入或来源时，不得将计算结果标记为已核验。

## 11. 审核与交付记录

| 项目 | 记录 |
|---|---|
| 关键数字核对 | 已核对数 / 总数 |
| Critical Claim 核对 | 已核对数 / 总数 |
| 一般 Claim 抽样 | 样本数、范围和发现的问题 |
| As-of / 许可检查 | PASS / FAIL / BLOCKED |
| 未解决 Critical / High 问题 | |
| 分析师修改时间 | |
| 报告总成本 | 模型、搜索、数据许可分摊、人工复核 |
| 交付状态 | PASS / PASS_WITH_ISSUES / FAIL / BLOCKED |
| 审批人和日期 | |

报告只有在质量门槛通过并获得必要审批后，才能标记为可交付。
