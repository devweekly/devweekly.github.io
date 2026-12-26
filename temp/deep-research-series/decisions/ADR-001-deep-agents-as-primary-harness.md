---
title: "ADR-001：LangChain Deep Agents 是必选 Agent Runtime"
date: 2026-12-26
status: Accepted
---

# ADR-001：LangChain Deep Agents 是必选 Agent Runtime

## 状态

Accepted。Deep Agents 是 POC 和后续演进的必选 Agent Runtime；Snowflake 数据源要求由 ADR-003 补充。正式上线仍需通过企业安全、数据许可、模型服务和业务验收。

## 背景

目标是让投研、财务和战略团队通过统一流程完成披露资料收集、财务指标核验、同行比较和报告交付。

如果从底层自行开发 Agent Loop、Subagents、上下文管理、Checkpoint 和任务调度，会重复建设现有框架提供的能力，也会增加长期维护成本。

## 决策

1. LangChain Deep Agents 是 POC 唯一指定且必选的 Agent Runtime，负责 Supervisor、Skills、Subagents、工具调用和上下文管理。
2. LangGraph 是 Deep Agents 的底层实现依赖，不作为单独 Runtime 选型或 POC 前置条件。
3. 运行时需要一个 Deep Agents 兼容模型；具体供应商和连接器可替换，不绑定某一家模型或 LangChain Model Integrations。
4. Snowflake 是必选结构化数据源；通过 Deep Agents 内最小参数化 Tool 访问批准的数据库对象 / View，不暴露任意 SQL。Snowflake 的详细约束见 ADR-003。
5. MCP、独立查询服务、LangSmith、S3、DuckDB、Parquet、向量检索和额外调度设施均为可选，不得成为 POC 启动的先决条件。
6. 最小权限、As-of、来源追溯、审计、预算和人工审批属于必须满足的业务控制；可复用 Snowflake 权限、现有企业服务或少量应用代码实现。

## 备选方案

- **自建 Agent Runtime**：不采用。Deep Agents / LangGraph 已覆盖首期需要的任务组织和运行能力。
- **直接使用底层 LangGraph 自建所有流程**：不作为替代 Agent Runtime 的方案。只有 Deep Agents 无法覆盖某个明确的流程控制缺口时，才补充少量编排。
- **每个模型供应商使用独立 Agent 框架**：不采用。模型可替换，业务工作流应保持一致。
- **LangSmith Managed Agents / LangSmith Tracing**：可选部署或可观测性能力，不是使用 Deep Agents 的前置条件。
- **Deep Agents SDK / Agent Server 自行托管**：可选部署方式。POC 可直接使用 Deep Agents SDK，不要求单独部署 Agent Server。

## 影响

正向影响：
- 将开发重点放在业务方法、数据质量和报告可用性；
- 减少重复实现 Agent 基础设施；
- Skills、Subagents、Tools 和业务审批之间职责清楚；
- 模型和数据工具可以逐步替换。

约束和风险：
- Deep Agents / LangGraph 的版本升级需要验证；
- Agent Harness 不会自动保证财务数字、引用和指标口径正确；
- Subagent 的上下文隔离不等于用户数据权限隔离；
- 模型服务的数据处理条款必须符合企业要求；
- 需要在真实业务任务中验证成本、时延和恢复行为。

## 部署方式选择

最小 POC 使用 Deep Agents SDK 即可，不要求先部署 Agent Server 或 Managed Agents。正式生产若选择托管运行环境或独立 Agent Server，再完成数据处理、网络访问、工具连接、权限和费用审查；部署选项不改变 Deep Agents Runtime 的必选地位。

## 上线前必须满足

- 企业身份和数据权限已配置；
- 数据来源许可已确认；
- 只读工具和外部写入审批已验证；
- As-of 在检索或数据层执行；
- 原始文件与 Agent 生成内容分开保存；
- 关键财务数字可以复算；
- 重要结论由业务负责人审核。

## 重新评估条件

满足以下任一条件时重新评估：
- Deep Agents 无法满足明确的执行、恢复或权限要求；
- 自定义 LangGraph 工作流能显著简化实际业务中的固定流程；
- 现有工具和数据后端无法满足企业安全要求；
- 实际运营数据显示成本、时延或失败率持续不符合业务要求。

## 参考

- [Deep Agents Overview](https://docs.langchain.com/oss/javascript/deepagents/overview)
- [LangGraph Checkpointers](https://docs.langchain.com/oss/javascript/langgraph/checkpointers)
- [LangSmith Tracing](https://docs.smith.langchain.com/observability)
