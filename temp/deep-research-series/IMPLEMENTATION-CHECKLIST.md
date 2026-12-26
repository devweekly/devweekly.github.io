---
title: "金融 Deep Research 生产落地 Checklist"
date: 2026-12-26
description: "按业务场景、Deep Agents 配置、数据工具、报告验收、运营和上线门禁推进。"
tags: [Deep Research, Deep Agents, Production, Checklist, Finance]
---

# 金融 Deep Research 生产落地 Checklist

> 本清单跟踪业务落地，不跟踪自研 Agent 基础设施。POC 的两项必选技术是 Snowflake 数据源和 Deep Agents Runtime；S3、DuckDB、Parquet、MCP、LangSmith、独立 LangGraph 编排及其他基础设施均为可选。完成的定义是业务材料已就绪、实际流程跑通、报告通过验收、团队能够持续使用。

## A. 架构与业务范围

- [x] 建立总体生产架构文档：[Financial Research Workbench](../alpha-sense-like-financial-insights-production-architecture.md)。
- [x] 确定 Snowflake 是 POC 必选结构化数据源。
- [x] 确定 LangChain Deep Agents 是 POC 必选 Agent Runtime。
- [x] 确定模型供应商可替换，不绑定某家模型厂商。
- [x] 明确 Snowflake 通过 Deep Agents 内的薄 Tool 接入，不要求 MCP 或独立查询服务。
- [x] 明确 S3、DuckDB、Parquet、LangSmith、MCP、独立 LangGraph 编排、向量检索和额外存储均为可选组件。
- [x] 明确 LangGraph 是 Deep Agents 底层实现细节，不作为独立 Runtime 选型。
- [x] 明确身份、最小权限、As-of、来源追溯、审计和人工审批是必须满足的业务控制。
- [x] 明确不自建通用 Agent Runtime、Scheduler、Registry 服务或 Recipe Compiler。
- [x] 建立 ADR-001：Deep Agents 是必选 Agent Runtime。
- [x] 建立 ADR-002：优先复用框架能力，不重复建设通用执行平台。
- [x] 建立 ADR-003：Snowflake 数据源 + Deep Agents Runtime 是 POC 两项必选技术。
- [x] 将原有生产架构拆分为业务交付、Agent 分工、数据证据和质量门禁等十张图。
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
- [x] 建立研究任务说明与一页决策简报模板，明确研究前的问题输入和研究后的判断交付。
- [x] 基于 PC-01 / ER-01 编写 DB-01 一页判断简报样例；仍待目标分析师评审。
- [x] 建立历史任务盲评流程和六项研究判断评分维度；实际盲评尚未执行。
- [x] 将首期目标用户收窄为云与 AI 基础设施上市公司研究分析师，决策场景为财报发布后的观点更新。
- [x] 建立金融研究数据与证据契约（Source Document、Financial Fact、Metric Trace、Evidence、Claim、Run）。
- [x] 明确 As-of 的公开时间、入库时间、重述版本和财务期间语义。
- [x] 建立首期金融指标字典和云业务同行可比边界。
- [x] 建立确定性数据验证用例及 Earnings Review / Peer Comparison 验收方案。
- [x] 建立统一研究报告模板，包含 Claim、Evidence、Metric Trace、来源版本、限制和审批字段。
- [x] 完成 ER-01 Microsoft FY2026 Q1 人工来源核验报告草稿及运行记录。
- [x] 完成 PC-01 Microsoft / Amazon / Alphabet 2025 Q3 人工来源核验比较报告草稿及运行记录。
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
- [ ] 使用 Deep Agents SDK 启动最小 Agent Runtime，并配置一个兼容模型；不要求先部署 Agent Server。
- [ ] 如后续选择托管 Agent 或独立 Agent Server，再核验数据处理、部署区域、网络、费用和运维责任。
- [ ] 确认 Snowflake 中首批财务数据集、来源追溯字段、数据版本和可读取范围。
- [ ] 确认 SEC / 公司 IR / 电话会等外部原文来源的访问方式和许可边界；这些检索能力作为补充，不替代 Snowflake 必选数据源。
- [ ] 如业务要求归档原始 PDF / 网页快照，再选择企业文档平台或对象存储并定义版本、Hash、加密和保留周期；S3 不作为 POC 前置条件。
- [x] 明确查询安全设计：Agent 不获取 Snowflake 凭据、不提交任意 SQL；Deep Agents 内的 Snowflake Tool 只执行固定参数化查询。
- [ ] 配置 Snowflake 最小权限角色及批准的数据库 / Schema / View，并将查询 Tool 接入真实数据，完成权限、As-of、来源策略和数据版本集成测试。
- [ ] 为 SEC / IR / Transcript 来源建立 source_document 与 source_location 样例记录。
- [ ] 明确 SEC accepted_at 与实际公开可获得时间的映射规则；无法判断时标记 TIME_UNCERTAIN。
- [ ] 建立包含原始版本和后续重述版本的 point-in-time 数据快照。
- [ ] 配置 Deep Agents Skills、Supervisor 指令和 Snowflake 只读 Tool；MCP 仅在跨进程复用时选用。
- [ ] 如需要更细粒度的 Agent Trace，再配置 LangSmith；否则先使用现有应用日志。
- [ ] 固定 As-of 检查、来源 allowlist、工具权限和预算上限，并按 as-of-and-period-rules.md 执行时间过滤。
- [ ] 核验 Microsoft / Amazon / Alphabet 首期指标到官方 Filing / XBRL / IR 字段的映射，登记 metric_id 和 definition_version。
- [x] 对 ER-01 / PC-01 涉及的 2025-09-30 季度核心数字进行人工来源核验和独立计算，报告内保留来源与计算轨迹。
- [ ] 如归档原始 Q3 文件有业务需要，再下载并保存原始字节及 SHA-256；此项不是 Snowflake + Deep Agents POC 的启动条件。
- [ ] 逐项核验 financial-data-baseline.md 中 2025 Q1 / Q2 候选数值的原始来源、Fact ID、Source Location 和 Metric Trace；未核验前保持未验证状态。
- [x] 完成 S1–S6 首批来源到表格 / 行 / 列 / 指标的人工字段映射，并提供 JSON 种子样例（仅映射准备，不等于已摄取）。
- [x] 建立 Financial Data Query 输入 Schema（引用统一数据契约）和 Node.js 内置测试 POC；16 项合成夹具测试已通过，不等于生产接入。
- [x] 明确 Run 状态迁移和中断 / 恢复语义；具体持久化后端按部署需要决定，不把独立 LangGraph 层作为 POC 前置条件。
- [x] 明确报告写入幂等键、expected_version 乐观锁和 run_id 工件目录。
- [x] 完成 Source / Fact / Evidence / Claim / Run 全量 JSON Schema，并将其指定为唯一机器字段来源；生产 Tool / ETL 集成校验仍待实施。
- [ ] 将 ER-01 / PC-01 报告中的报告级编号替换为正式数据层生成的 Fact / Evidence / Metric Trace ID，并建立 data_snapshot_id。
- [ ] 将 report-validation-cases.md 全部确定性用例转换为可运行夹具与断言；当前 POC 覆盖 16 项查询与期间规则测试，尚未覆盖完整用例集。
- [ ] 将研究报告模板与首批使用团队的报告要求核对，并确认必填章节。
- [ ] 选取 3–5 个固定 As-of 的历史任务，完成至少两位分析师参与的匿名盲评；记录关键问题召回、非共识洞察、无依据洞察和关键遗漏。
- [ ] 在 Deep Agents + Snowflake Tool 的正式业务链中重跑 ER-01，生成 source_document / source_location / fact / metric_trace 工件和数据版本标识。
- [ ] 在同一 Deep Agents + Snowflake Tool 业务链中重跑 PC-01：Microsoft / Amazon / Alphabet Peer Comparison，保留公司分部定义、不可比状态和数据版本标识。
- [ ] 由覆盖 Microsoft 的分析师签核 ER-01，记录关键数字抽查和报告修改。
- [ ] 由三家公司覆盖分析师共同签核 PC-01，记录口径差异和不可比项目审查。
- [ ] 选择一项重复频率高、问题模板固定的业务，评估是否适合 Generative Grid。
- [ ] 若采用 Grid，确认文档版本、问题版本、输出 Schema、缓存键和单元格重跑规则。

## E. 质量与业务验收

- [ ] 由业务分析师逐项核对报告中的关键数字，并将结果与 input_fact_ids / Metric Trace 对照。当前报告内的 Fact / Evidence / Metric Trace ID 仅是人工核验草稿编号，正式系统运行时须重新生成并验证数据库关联。
- [ ] 抽查所有重要 Claim 的原始引用位置，Critical Claim 必须全部核验。
- [ ] 核查期间、币种、单位、GAAP / Non-GAAP 和分部口径。
- [ ] 核查 As-of 之后信息没有进入报告；至少覆盖截止后披露、截止后重述和截止后抓取的负面场景。
- [ ] 检查反向证据、来源冲突和未披露项目，并确认 Claim-Evidence 关联真实存在。
- [ ] 记录报告返工原因和分析师修改时间。
- [ ] 计算单份报告的模型、工具、数据和人工总成本。
- [ ] 根据真实使用情况调整 Skills、Recipe 和路由规则。
- [ ] 根据盲评结果修订 Recipe / Skill，并确认一页简报进入分析师真实工作流。
- [ ] 由业务负责人签署首批流程验收；报告状态必须为 PASS 或经明确接受的 PASS_WITH_ISSUES。
- [ ] 记录 ER-01 和 PC-01 的准确率、引用准确率、报告总成本、交付时长、人工修改时间和失败分类。
- [ ] 若启用 Generative Grid，抽查单元格完成率、字段有效率、来源定位、缓存命中、重跑率和每千格成本。

## F. 正式上线与日常运营

- [ ] 接入企业身份和团队权限。
- [ ] 在 Snowflake 授权对象和 Deep Agents Snowflake Tool 中实施最小权限、来源许可、参数化查询和 As-of 过滤；禁止 Agent 任意 SQL。
- [ ] 建立密钥、日志、文件和数据访问的安全配置。
- [ ] 建立服务端预算计数、并发保护、超时、有限重试、幂等键和乐观锁，并发冲突需可审计。
- [ ] 验证中断后恢复、部分结果交付和失败原因显示。
- [ ] 建立报告审阅、修改、批准和发布流程。
- [ ] 建立月度质量、成本、节省时间和返工率报表。
- [ ] 明确数据保留、删除、审计和隐私要求。
- [ ] 由业务负责人批准扩大到更多团队和任务类型。

## G. 可选组件与明确不作为当前任务的事项

以下组件都不是 POC 的前置依赖；只有出现明确需求后才评估：

- [x] S3 / 其他对象存储、DuckDB、Parquet。
- [x] MCP Server、独立 Financial Data Query 服务。
- [x] LangSmith、独立 LangGraph 编排、额外 Scheduler / Event Store / Checkpointer。
- [x] BM25 / Embedding / 向量数据库及额外数据源。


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
