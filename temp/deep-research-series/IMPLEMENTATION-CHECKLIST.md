---
title: "金融 Deep Research 生产落地 Checklist"
date: 2026-12-26
description: "按业务场景、Deep Agents 配置、数据工具、报告验收、运营和上线门禁推进。"
tags: [Deep Research, Deep Agents, Production, Checklist, Finance]
---

# 金融 Deep Research 生产落地 Checklist

> 本清单跟踪业务落地，不跟踪自研 Agent 基础设施。完成的定义是业务材料已就绪、实际流程跑通、报告通过验收、团队能够持续使用。

## A. 架构与业务范围

- [x] 建立总体生产架构文档：[Financial Research Workbench](../alpha-sense-like-financial-insights-production-architecture.md)。

- [x] 确定 LangChain Deep Agents 为主要 Agent Harness。
- [x] 确定 LangGraph 用于底层运行状态、Checkpoint、Interrupt 和恢复。
- [x] 确定 LangSmith 用于运行追踪、成本和错误分析。
- [x] 明确 Research Method、Skill、Tool、Recipe、Supervisor 和 Subagent 的边界。
- [x] 明确不自建通用 Agent Runtime、Scheduler、Registry 服务或 Recipe Compiler。
- [x] 建立 ADR-001：采用 Deep Agents 作为主要 Harness。
- [x] 建立 ADR-002：优先复用框架能力，不重复建设通用基础设施。
- [x] 将原有生产架构拆分为业务交付、Agent 分工、数据证据和质量门禁四张图。
- [x] 建立总体生产架构文档，明确业务范围、技术分层、数据架构和安全边界。
- [x] 明确用业务交付质量、分析师节省时间、返工率和单份报告成本衡量成效。

## B. 业务方法与工作资料

- [x] 建立 5 项研究方法目录：一手披露检索、财务指标核验、管理层表述变化、同行可比性、结论与反向证据审查。
- [x] 建立 3 项 Deep Agents Skills：filings-research、financial-metrics-review、evidence-and-contradiction-review。
- [x] 建立 Earnings Review Recipe。
- [x] 建立 Peer Comparison Recipe。
- [x] 建立 Supervisor 任务分派规则。
- [x] 建立 Supervisor 工作指令和 Subagent 角色说明。
- [x] 建立业务运行与岗位职责说明。
- [x] 建立报告交付质量标准和运营指标。
- [x] 建立从内部试用到正式使用的分阶段上线计划。

## C. 架构图与文档

- [x] 建立业务交付流程图（HTML + SVG）。
- [x] 建立 Deep Agents 分工图（HTML + SVG）。
- [x] 建立资料与证据链图（HTML + SVG）。
- [x] 建立生产质量门禁图（HTML + SVG）。
- [x] 建立部署与安全边界图（HTML + SVG）。
- [x] 建立业务任务生命周期图（HTML + SVG）。
- [x] 建立人工审核闭环图（HTML + SVG）。
- [x] 建立业务上线路线图（HTML + SVG）。
- [x] 建立 Deep Research 开放式研究流程图（HTML + SVG）。
- [x] 建立 Generative Grid 批量处理图（HTML + SVG）。
- [x] 建立首期业务场景与交付要求。
- [x] 将 Deep Research 与 Generative Grid 拆分为两类生产业务流程，并明确共用服务。
- [x] 建立来源登记表和财务数据参考表。
- [ ] 完成所有图的浏览器视觉检查、SVG XML 检查和小屏布局检查。
- [ ] 对照实际部署环境复核部署图、网络边界和身份权限细节。

## D. 真实业务任务接入

- [ ] 确认首批使用团队、报告读者、审批人和业务负责人。
- [ ] 将公司、期间、指标口径和报告模板确认成团队标准。
- [ ] 确认实际模型供应商、模型版本、数据处理条款和费用账户。
- [ ] 在 LangSmith Managed Agents 与 Deep Agents SDK / Agent Server 自行托管之间做出部署选择。
- [ ] 核验托管服务的数据处理、部署区域和网络连接，或核验自托管的 Checkpointer、Store、密钥、扩缩容和故障恢复责任。
- [ ] 确认 SEC / 公司 IR / 电话会资料的访问方式和许可边界。
- [ ] 确认 S3 原始文件存储、版本、Hash、加密和保留周期。
- [ ] 确认 DuckDB / Parquet 财务数据的更新和只读查询方式。
- [ ] 配置 Deep Agents Skills、Supervisor 指令和首批只读 Tools / MCP。
- [ ] 确认 LangSmith 项目、访问权限、Trace 保留和成本查看责任。
- [ ] 固定 As-of 检查、来源 allowlist、工具权限和预算上限。
- [ ] 运行首份完整业务报告：从问题输入、来源检索、数字核验到人工审核。
- [ ] 选择一项重复频率高、问题模板固定的业务，评估是否适合 Generative Grid。
- [ ] 若采用 Grid，确认文档版本、问题版本、输出 Schema、缓存键和单元格重跑规则。

## E. 质量与业务验收

- [ ] 由业务分析师逐项核对报告中的关键数字。
- [ ] 抽查所有重要 Claim 的原始引用位置。
- [ ] 核查期间、币种、单位、GAAP / Non-GAAP 和分部口径。
- [ ] 核查 As-of 之后信息没有进入报告。
- [ ] 检查反向证据、来源冲突和未披露项目。
- [ ] 记录报告返工原因和分析师修改时间。
- [ ] 计算单份报告的模型、工具、数据和人工总成本。
- [ ] 根据真实使用情况调整 Skills、Recipe 和路由规则。
- [ ] 由业务负责人签署首批流程验收。
- [ ] 若启用 Generative Grid，抽查单元格完成率、字段有效率、来源定位、缓存命中、重跑率和每千格成本。

## F. 正式上线与日常运营

- [ ] 接入企业身份和团队权限。
- [ ] 在 Tool / MCP / 数据层实施 ACL、来源许可和只读限制。
- [ ] 建立密钥、日志、文件和数据访问的安全配置。
- [ ] 建立预算、并发、超时、有限重试和告警。
- [ ] 验证中断后恢复、部分结果交付和失败原因显示。
- [ ] 建立报告审阅、修改、批准和发布流程。
- [ ] 建立月度质量、成本、节省时间和返工率报表。
- [ ] 明确数据保留、删除、审计和隐私要求。
- [ ] 由业务负责人批准扩大到更多团队和任务类型。

## G. 明确不作为当前任务的事项

- [x] 不一次性覆盖所有研究场景、工作流和检索模式。
- [x] 不自建通用 Method Registry、Task Router 服务和 Recipe Compiler。
- [x] 不自建通用 Scheduler、Event Store 或 Checkpoint 服务。
- [x] 不为了架构完整而增加多 Agent。
- [x] 不以报告篇幅、Agent 数量或 Token 数量单独代表业务价值。
- [x] 代码量不是验收指标；只有真实业务缺口才允许引入少量定制配置或工作流。

## 完成定义

一条业务流程只有在以下条件同时满足时才可标记完成：

1. 真实用户能够提交请求并得到报告；
2. 报告通过数字、引用、来源许可和 As-of 检查；
3. 业务负责人确认可用于日常工作；
4. 成本、交付时间和人工修改量有记录；
5. 失败和未完成事项有明确处理方式；
6. 相关 Skills、Recipe 和运行指引已沉淀下来。
