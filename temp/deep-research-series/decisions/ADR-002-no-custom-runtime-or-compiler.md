---
title: "ADR-002：优先复用 Deep Agents，不重复建设通用执行平台"
date: 2026-12-26
status: Accepted
---

# ADR-002：优先复用 Deep Agents，不重复建设通用执行平台

## 状态

Accepted。适用于当前生产路线。若实际业务出现持续、可量化的能力缺口，可针对该缺口增加最小实现。

## 背景

原始方案曾将 Method Registry、Task Router、Recipe Compiler、Runtime Executor 和 Router Evals 作为独立工程模块。

对当前目标而言，这种拆分会带来多套服务和维护责任。业务团队真正需要的是可复用的方法、稳定的执行流程、可靠的数据工具和可审阅的报告。

## 决策

| 原先规划的模块 | 当前采用方式 | 业务侧仍需负责 |
|---|---|---|
| Method Registry | Markdown 方法目录 + Deep Agents Skills | 方法负责人、版本和完成标准 |
| Task Router | 确定性预检查 + Deep Agents Supervisor | 范围、权限、预算和分派规则 |
| Recipe Compiler | 可审阅的 Markdown Recipe | 流程步骤、输入输出和审批点 |
| Runtime Executor | Deep Agents Runtime；其底层 LangGraph 不单独选型 | 任务记录、报告存档和运营管理 |
| 运行质量评估 | 业务质量验收 + 现有日志；LangSmith 可选 | 数字抽查、引用检查、返工率和节省时间 |
| Provider Adapter | 兼容模型配置 + Deep Agents 内的 Snowflake Tool | 批准的模型、Snowflake 查询范围和数据映射 |
| Evidence Store | Snowflake 来源元数据 + 可选的企业文档存储 | 原始来源、事实数据和报告的版本管理 |

## 当前固定的两项技术选择

- Snowflake 是 POC 必选数据源；DuckDB / Parquet 不作为主数据层。
- Deep Agents 是 POC 必选 Agent Runtime；LangGraph 仅作为其底层实现细节。
- S3、MCP、LangSmith、独立查询服务、向量库和额外调度设施均为可选。

## 当前明确不建设

- 不建设独立 Method Registry 微服务；
- 不开发通用 Task Router 服务；
- 不开发通用 Recipe DSL、Parser、Type Checker 或 Compiler；
- 不重写 Deep Agents 的 Agent Loop、Subagents 和上下文管理；
- 不自建通用 Scheduler、Event Store 或 Checkpoint 服务；
- 不为每家模型供应商开发一套 Agent Runtime Adapter；
- 不为了架构完整而增加多 Agent；
- 不建设与现有企业平台重复的权限、身份和审计系统。

## 保留的业务控制

不重复建设基础设施，不等于取消生产控制。必须明确：

- 用户身份、团队权限和数据访问范围；
- 数据来源许可、As-of 和只读查询；
- Skill 输入、输出、适用条件和完成标准；
- Supervisor 的分派规则、失败处理和停止条件；
- 财务指标、单位、币种、期间和计算公式；
- 原始文件、Evidence、报告和审批记录的存储；
- 工具预算、日志、错误恢复和人工签核。

## 允许增加定制实现的条件

只有当真实业务反复出现具体问题，并且现有 Deep Agents 配置、Skill、Tool、MCP 或企业服务无法解决时，才评估定制实现。

优先级：
1. 调整业务流程或报告模板；
2. 修改 Skill / Recipe / Supervisor 指令；
3. 增加或调整只读 Tool / MCP；
4. 使用现有 LangGraph 能力编排固定步骤；
5. 最后才考虑独立服务或新的平台组件。

## 重新评估条件

当至少两个真实业务流程反复遇到相同问题，且该问题对质量、时延、成本或合规有明确影响时，提交新的架构决策。新组件必须有业务负责人、运维责任、故障处理方式和成本预算。
