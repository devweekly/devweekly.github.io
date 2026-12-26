---
title: "Deep Research 生产落地系列 08：从首份报告到团队使用"
date: 2026-12-26
description: "按业务验收顺序推进金融研究流程，明确每一步的交付物和放行条件。"
tags: [Deep Research, Finance, Production, Rollout]
---

# 从首份报告到团队使用

## 1. 不要先做平台，再找业务问题

第一条流程应选择分析师经常重复、输入资料相对明确、结果容易核对的任务。当前建议先做 Earnings Review，再做 Peer Comparison。

技术基线已经收敛：Snowflake 是必选结构化数据源，LangChain Deep Agents 是必选 Agent Runtime；通过一个应用内 Tool 读取 Snowflake。S3、DuckDB、Parquet、MCP、LangSmith 和独立工作流服务均按实际需要选用。报告由分析师核对并由业务负责人批准。

这只是设计基线，不代表已经完成真实部署。实际进度以 [生产落地 Checklist](./IMPLEMENTATION-CHECKLIST.md) 为准。

## 2. 阶段一：跑通一份 Earnings Review

范围先收窄到一家公司和一个报告期。

必须完成：
- 指定分析师、报告读者和审批负责人；
- 确认公司主体、财季、As-of 和允许使用的来源；
- 找到原始 Filing、业绩公告和所需的官方材料；
- 核对关键财务数字、单位、币种、期间和口径；
- 为重要 Claim 保存原始引用和计算轨迹；
- 由分析师逐项核对关键数字和重要结论；
- 保存最终报告、人工修改、运行成本和耗时。

**放行条件：** 关键数字可以独立复算；重要 Claim 能回到对应版本和原文；没有 As-of 或许可问题；分析师愿意将报告用于实际工作。

执行细节见 [Earnings Review Recipe](./production-playbook/recipes/earnings-review.md) 和 [报告验证用例](./production-playbook/report-validation-cases.md)。

## 3. 阶段二：再做 Peer Comparison

第一份流程稳定后，再增加多家公司比较。重点不是把公司放进同一个表格，而是验证比较规则是否可靠。

必须完成：
- 为每家公司保留真实财季和期末日期；
- 使用同一套 metric_id 和定义版本；
- 保留各自的原始披露值；
- 对分部范围、会计口径、币种和指标定义作出说明；
- 把不可比指标单独呈现；
- 记录分析师对异常数据和比较结论的修改。

**放行条件：** 每个比较项都有来源或缺失原因；不可比项没有被强行排名；报告通过业务负责人审核。

执行细节见 [Peer Comparison Recipe](./production-playbook/recipes/peer-comparison.md)。

## 4. 阶段三：团队日常使用

只有单份报告已经可用，再扩大到更多分析师和重复任务。

这一阶段需要补齐：
- 企业身份和团队权限；
- 数据来源许可和访问记录；
- 原始文件版本、数据快照和报告版本；
- 预算、超时、并发、有限重试和告警；
- 人工审核、修改和发布流程；
- 运行失败和中断后的恢复；
- 月度成本、节省时间、错误和返工统计。

不要把“接入了 LangSmith”或“任务可以运行”作为团队上线的完成标准。关键是发生错误时有人能够定位、处理和说明影响。

## 5. 阶段四：按真实需求扩展

根据实际使用情况再决定是否增加：
- 固定问题矩阵和批量抽取（Generative Grid）；
- 管理层表述变化跟踪；
- 主题更新或事件跟踪；
- 估值、信用和风险分析。

Generative Grid 适合文档集合、问题和字段固定的任务，使用批量处理、结构化结果、缓存和单元格重跑。开放式研究仍由 Deep Agents 完成，不要把两种任务做成同一套长流程。

扩展前先确认使用者、数据许可、输出、验收人和成本。没有稳定需求就不建设。

## 6. 统一的上线检查入口

以下文件是实施时的唯一细节入口，不在多篇文章中重复维护：

- [总体生产架构](../alpha-sense-like-financial-insights-production-architecture.md)
- [业务落地手册](./production-playbook/README.md)
- [数据与证据契约](./production-playbook/data-contracts.md)
- [As-of 与期间规则](./production-playbook/as-of-and-period-rules.md)
- [指标字典](./production-playbook/metric-dictionary.md)
- [报告验证用例](./production-playbook/report-validation-cases.md)
- [业务验收指标](./production-playbook/acceptance.md)
- [生产落地 Checklist](./IMPLEMENTATION-CHECKLIST.md)

架构图统一从[图册](./diagrams/README.md)查看。不要在本篇复制一份会随架构变化而过期的图表清单。

## 7. 正式上线前必须满足

- 权限和数据许可由服务端执行；
- As-of 和历史版本可以验证；
- 关键数字和引用均可复核；
- 运行失败不会产生重复或互相覆盖的报告；
- 分析师能够修改和退回报告；
- 业务负责人签署验收；
- 真实耗时、人工修改和报告总成本已有记录。

未完成这些条件前，应称为内部试用或受控验证，不应对外宣称已经进入生产运行。
