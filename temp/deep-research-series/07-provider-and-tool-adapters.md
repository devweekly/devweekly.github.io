---
title: "Deep Research 方法与 POC 系列 07：Deep Agents 模型与工具集成策略"
date: 2026-12-26
description: "说明 Deep Agents 如何通过 LangChain 和 MCP 接入模型、检索、文件与金融计算工具。"
tags: [Deep Research, Provider Adapter, OpenAI, Google, Anthropic, MCP]
---

# Deep Research 方法与 POC 系列 07：Deep Agents 模型与工具集成策略

> 当前范围声明：本文保留完整架构设计作为方法论参考；当前 POC 采用 LangChain Deep Agents，不以实现生产级自研基础设施为目标。

## 1. 业务方法不能绑定某个 Provider

Method Registry 定义“需要什么能力”；Provider Adapter 定义“当前服务商如何提供这种能力”。

例如：
- topology.parallel_workers 不等于 OpenAI Multi-agent。
- retrieval.broad_discovery 不等于 Gemini Deep Research。
- workflow.durable_graph 不等于 LangGraph。
- skill.earnings_review 不应该绑定任何特定模型的会话 ID。

Provider 可以被替换，Task Archetype、Method ID、Evidence Contract 和 Financial Metric Definition 不应变化。

## 2. 三类 Adapter

### Model Adapter

负责：
- Structured Output；
- 文本生成和总结；
- Query Expansion；
- 计划建议；
- Claim 归纳和分析；
- Model Metadata、Token 和费用追踪。

### Agent Runtime Adapter

负责：
- 启动 Worker / Agent；
- Subagent 委派；
- 流式事件；
- 异步任务 ID；
- 中断 / 取消；
- 恢复和状态查询；
- Worker 输出转为标准 WorkerResult。

### Tool Adapter

负责：
- Search / Fetch / Read；
- SQL / Financial Data；
- Citation / Evidence；
- Entity Graph；
- File / MCP Connector；
- Permission / License Enforcement。

一个 Provider 可能同时实现多种 Adapter，但在平台 Schema 中仍应分开声明能力。

## 3. Capability Contract

~~~json
{
  "provider_id": "provider.openai.responses",
  "adapter_version": "1.0.0",
  "capabilities": {
    "model_generation": true,
    "structured_output": true,
    "function_calling": true,
    "hosted_web_search": true,
    "multi_agent": {
      "supported": true,
      "status": "beta",
      "max_concurrent_agents": "provider_default",
      "supports_interrupt": true,
      "supports_message_passing": true
    },
    "background_execution": true,
    "streaming": true,
    "resume_after_disconnect": "adapter_managed"
  },
  "constraints": {
    "supported_models": "query_at_runtime",
    "data_regions": ["configured_by_deployment"],
    "tool_access": "declared_per_request"
  }
}
~~~

不要在业务代码中永久硬编码某个模型的能力或并发限制。每次部署从 Provider Capability Registry 获取，并保留 Capability Snapshot。

## 4. 标准 Worker 接口

平台内部将 Worker 输入定义为：
- run_id、plan_version、track_id；
- method_id / version；
- 独立研究问题；
- 输入 Artifact / Evidence IDs；
- 来源范围和权限上下文；
- 工具 allowlist；
- Token / Tool / Time Budget；
- 输出 Schema；
- Stop 和 Cancel 语义。

输出统一为：
- status；
- claims[]；
- evidence_ids[]；
- metric_trace_ids[]；
- partial_findings[]；
- gaps[]；
- source_errors[]；
- budget_used；
- provider_trace_id；
- failure_reason。

Provider 原始 Response 需要保留在 Trace Store，平台用 Adapter 把内容转成上述合同。

## 5. OpenAI Responses Multi-agent

当前官方文档将 Multi-agent 定位为并行执行独立、聚焦的任务。Root Agent 可启动 Subagent、发送消息、等待、继续委派和中断。当前文档标注 Beta，适合在 Provider Adapter 中作为一个可选能力。

重要约束：
- Agent 共享请求中配置的工具；这意味着必须用最小工具集合和服务端校验做限制。
- 应用在执行 Function Call 前检查共享任务预算。
- 默认并发配置是 3 的起点，实际部署要考虑用户规模和 Provider 限额。
- 工具密集的长任务可考虑 WebSocket，以减少等待和续接的请求开销。
- 不适合高度顺序依赖、短任务或共享可变状态争用。

参考：[OpenAI Responses Multi-agent](https://developers.openai.com/api/docs/guides/responses-multi-agent)。

## 6. Google Gemini Deep Research Agent

Google Cloud 提供托管式 Gemini Deep Research Agent，当前页面将其标注为 Preview / Pre-GA。它适合做完整的托管研究或作为 Broad Discovery Worker，但必须把它的工具能力、数据边界和输出可控度作为部署配置。

适合：
- 公开 Web / Google Search 导向的广泛发现；
- 需要异步运行和研究报告的长任务；
- 有适当权限时连接企业检索和 MCP。

不应外包：
- 平台 ACL / Tenant Policy；
- 金融 Metric Definition；
- Point-in-Time Enforcement；
- Evidence ID / Claim Status；
- 数字与估值的确定性校验；
- 最终的研究质量门禁。

参考：
- [Gemini Deep Research Agent](https://docs.cloud.google.com/gemini/platform/agents/google/deep-research)
- [Use Gemini Deep Research Agent](https://docs.cloud.google.com/gemini/platform/agents/use-deep-research)

## 7. Anthropic Managed Agents

Anthropic 的 Managed Agents 文档区分模型动态委派 Subagents 和程序组织的 Dynamic Workflows。对于平台设计，重要启示是：
- Agent Session / Context 是运行时实现细节；
- Method / Recipe 是平台业务定义；
- 线程隔离不等于数据隔离；
- 文件系统、凭证和共享工作区必须纳入安全审查。

参考：[Anthropic Managed Agents — Multi-agent Orchestration](https://platform.claude.com/docs/en/managed-agents/multiagent-orchestration)。

## 8. LangGraph 与自建 Durable Runtime

LangGraph 的 Persistence 将短期线程状态 Checkpointer 与跨线程 Store 区分开来，支持恢复和长期状态。这种分离很有价值，但 Finance Research 的 Evidence、Metric、Source Snapshot 和 Report Manifest 仍然应由业务平台自己定义。

参考：[LangGraph Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)。

自建 AWS Runtime 可以用：
- SQS：任务队列和重试；
- ECS / Lambda：Worker；
- DynamoDB / PostgreSQL：Run State 和条件更新；
- S3：原文、Evidence、Checkpoint、Trace 和 Report；
- DuckDB：金融分析和 Parquet 查询。

这不是要一开始搭完所有组件；POC 可以从单个 Executor + 持久化存储开始，但接口要支持以后扩展。

## 9. Tool Adapter 的安全合同

每个 Tool 必须声明：
- tool_id、版本和 Owner；
- Input / Output Schema；
- Required Permission；
- Data Classification；
- Side-effect Level；
- Rate Limit / Timeout；
- Idempotency；
- Source License；
- Audit Events；
- Cancellation Capability。

默认 Read-only。写入、发邮件、修改 Watchlist、对外发布、交易或其他副作用必须由单独的 Tool Permission 和 Human Approval Gate 管理。不能因为模型提出 Tool Call 就自动放行。

## 10. Provider Selection Policy

选择 Provider 时比较：
- 研究能力和质量；
- 任务类型适配；
- 工具支持；
- 企业数据连接和地理区域；
- 结构化输出能力；
- 可观察性和可恢复性；
- Latency / Throughput；
- Token / API 价格；
- 数据保留与合规条款；
- Beta / Preview / GA 状态。

Provider 不以“模型排行”作为唯一标准；必须在自建 Task Gold Set 上进行对照实验。

## 当前框架决策：Deep Agents 是基础 Harness，不是普通 Provider Adapter

本系列 POC 已选定 LangChain Deep Agents SDK 作为主要 Agent Harness。原文的 Agent Runtime Adapter / Provider 能力矩阵保留为平台演进参考，但不应把 Deep Agents 仅当作 OpenAI、Gemini 或 Anthropic 旁边的一个可选供应商。

当前分层应为：
- Deep Agents：Agent Loop、Supervisor、Skills、Subagents、Middleware 和文件系统上下文；
- LangGraph：底层状态、Checkpoint、Interrupt、Streaming 和执行恢复；
- LangChain Model Integrations：接入所选模型；POC 先固定一个主要模型，暂不建设多模型抽象平台；
- Tools / MCP：接入检索、S3 文件、DuckDB 计算和证据读取；
- LangSmith：Trace 与 Evaluation。

因此，OpenAI / Anthropic / Google 在当前设计中首先是模型和工具生态的接入选项，不需要每家都实现一套 Agent Runtime Adapter。只有当不同托管式 Deep Research 服务确实作为独立研究 Worker 使用，并通过同一对照实验显示价值时，才考虑为其设计适配层。

Deep Agents 官方同时提供自托管 SDK 与 Managed Agents；本 POC 优先用 SDK 验证能力和数据路径，Managed Agents 作为后续部署选择。参考：[Deep Agents Overview](https://docs.langchain.com/oss/javascript/deepagents/overview)、[Customization](https://docs.langchain.com/oss/javascript/deepagents/customization)。

## 参考

- [OpenAI Responses Multi-agent](https://developers.openai.com/api/docs/guides/responses-multi-agent)
- [Google Gemini Deep Research Agent](https://docs.cloud.google.com/gemini/platform/agents/google/deep-research)
- [Anthropic Agent Workflow Patterns](https://claude.com/resources/articles/common-workflow-patterns-for-ai-agents-and-when-to-use-them)
- [LangGraph Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
