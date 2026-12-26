---
title: "Deep Research 生产落地系列 02：任务分派与 Deep Agents Supervisor"
date: 2026-12-26
description: "设计确定性预路由与 Deep Agents Supervisor，让研究方法选择可解释、可复核。"
tags: [Deep Research, Task Router, Routing, TypeScript]
---

# 任务分派与 Deep Agents Supervisor

> 当前实施口径：当前采用轻量确定性预检查 + Deep Agents Supervisor，不建设独立 Router 服务。预检查负责实体、期间、As-of、来源许可、工具和预算；Supervisor 决定使用哪些 Skills、Recipe 和 Subagents，并说明选择理由。

## 1. Supervisor 的职责是分派工作，而不是替用户决定业务结论

Task Router 只负责回答：

- 用户请求属于哪些 Task Archetype？
- 哪些特征会影响方法选择？
- 有哪些硬约束、可用能力和预算？
- 哪个 Method Recipe 最合适？为什么？
- 什么情况下应使用备用方案或向用户澄清？

它不负责运行任务，也不直接调用外部工具。Route 结果交给 Recipe Compiler；Executor 只执行编译后的 Plan。

## 2. 两阶段路由

### Stage A：Deterministic Pre-router

先使用代码和用户输入进行低成本判断：

- 提取已知实体和用户明确给定的公司清单。
- 识别 ticker、CIK、ISIN、财年、日期和市场数据时点。
- 判断请求是否是简单单值查询、单份文件问答、固定 Earnings 模板、批量 Grid、财务公式、估值或既有研究更新。
- 检查必需数据源和工具是否存在。
- 执行 ACL、License、Tenant、预算和模型可用性检查。
- 识别请求中的硬约束和用户选择，不允许模型覆盖。

能确定路由到 SQL、Metric Query、固定 Workflow、Grid 或增量更新的任务，不必启动复杂 LLM Planner。

### Stage B：LLM-assisted Task Planner

对开放式任务调用模型，输出结构化候选：

- Task Archetypes（可多选及置信度）；
- 子问题和依赖；
- 每个 Track 的 Retrieval Methods；
- Analysis Operators；
- Topology；
- Verification 和 Stop Policies；
- 备用方法；
- 路由理由和需要澄清的重大歧义。

模型输出只是 Proposal，不是可执行授权。

## 3. Router 的输入特征

不要按 Prompt 长度、公司数量或模型自信度单指标路由。

| 特征 | 影响 |
|---|---|
| Answer Shape | 标量、列表、比较表、时间线、解释、预测或工件 |
| Scope Cardinality | 单公司、少数实体、大规模 Universe |
| Dependency Depth | 顺序依赖、多跳关系、动态未知依赖 |
| Search Space | 封闭文档集、已知来源、公开 Web、混合来源 |
| Source Heterogeneity | 来源家族和访问机制的复杂性 |
| Novelty | 是否需要 Landscape Scan |
| Exhaustiveness | Precision-first / Balanced / Recall-first / Exhaustive |
| Quantitative Share | SQL / 计算工具的比重 |
| Time Sensitivity | 实时、近期、历史 As-of、严格 Point-in-Time |
| Contradiction Likelihood | 是否要独立核验和 Reconciliation |
| Evidence Stakes | 探索、投研、信用、法规/合规 |
| Reproducibility | 是否需要固定快照和完整重放 |
| Parallel Independence | 子问题是否真正独立 |
| Mutable Resource Contention | 是否会有多个 Worker 写同一状态 |
| Budget / Latency | 用户预算、同步响应和后台运行要求 |

### 3.1 分数不应直接相加成一个“复杂度总分”

例如：
- Quantitative Share 高，不意味着需要更多 Agent；通常意味着更多 Deterministic Compute。
- Scope Cardinality 高，只有每个 Entity 可独立处理时才适合 Map-Reduce。
- Dependency Depth 高，可能适合 Sequential / DAG，不意味着更大并发。
- Contradiction Likelihood 高，适合独立证据验证，不应简单增加支持结论的 Worker。
- Novelty 高，适合先做 Landscape Scan，但不能因此立刻启动深层级多 Agent。

Router 应产生维度向量，再使用硬规则和能力匹配，而不是用单一总分硬套档位。

## 4. 路由决策顺序

1. **Hard Constraints**：ACL、License、来源范围、地区规则、数据保留、侧效应权限。
2. **User Intent**：用户的主要问题、目标、实体、时间和输出。
3. **Task Structure**：Archetype、依赖关系、Universe 和答案结构。
4. **Available Capabilities**：Registry 中已注册的 Method、Tools 和 Provider。
5. **Method Recipe**：选择 Workflow、Retrieval、Analysis、Verification、Stop。
6. **Topology**：根据并行独立度、共享资源和顺序依赖确定执行方式。
7. **Budget Fit**：预算足够才执行；不够时降级、拆分或确认。
8. **Plan Approval**：生成 Proposed Plan 和路由解释。

**权限和用户硬约束永远不是模型的优化变量。**

## 5. 推荐 Route Decision 合同

~~~json
{
  "route_id": "route_001",
  "router_version": "1.0.0",
  "registry_snapshot_id": "registry_2026_12_26_01",
  "task_profile": {
    "primary_archetype": "multi_entity_comparison",
    "secondary_archetypes": ["multi_period_trend"],
    "confidence": 0.91,
    "features": {
      "scope_cardinality": "many",
      "dependency_depth": "mixed",
      "quantitative_share": "high",
      "parallel_independence": "high",
      "exhaustiveness": "balanced",
      "time_sensitivity": "point_in_time"
    }
  },
  "selected_recipe": {
    "workflow": ["workflow.map_reduce", "workflow.bounded_dag"],
    "retrieval": [
      "retrieval.structured_data",
      "retrieval.source_diverse",
      "retrieval.point_in_time"
    ],
    "analysis": [
      "analysis.peer_normalization",
      "analysis.metric_calculation",
      "analysis.time_series"
    ],
    "verification": [
      "verification.numeric_reconciliation",
      "verification.source_coverage"
    ],
    "topology": "topology.map_reduce_with_fan_in",
    "stop": ["stop.required_coverage", "stop.budget_cap"]
  },
  "rejected_alternatives": [
    {
      "recipe": "topology.dynamic_multi_agent",
      "reason": "公司范围明确且处理单元可重复；Dynamic Orchestration 不带来足够收益。"
    }
  ],
  "assumptions": [
    "所有公司数据允许按同一历史截点查询。"
  ],
  "clarification_required": false,
  "fallbacks": ["topology.single_worker_per_entity"],
  "estimated_budget": {
    "max_track_count": 5,
    "max_tool_calls": 45,
    "max_tokens": 90000
  },
  "approval_required": true
}
~~~

Router 输出必须保留被拒绝的候选方案和理由，否则无法分析过度研究、研究不足和错误路由。

## 6. TypeScript：路由器的最小实现骨架

下面示例展示确定性预路由和能力校验的边界。生产实现应将每类 Method 的 Schema 放在 Registry 中，并使用 Zod 校验模型提议。

~~~ts
type Archetype =
  | "direct_fact_lookup"
  | "document_qa"
  | "structured_metric_analysis"
  | "multi_entity_comparison"
  | "broad_discovery"
  | "multi_hop_investigation"
  | "thesis_validation"
  | "forecasting"
  | "valuation"
  | "monitoring_delta";

type Topology =
  | "single_tool"
  | "sequential"
  | "map_reduce"
  | "bounded_dag"
  | "orchestrator_workers";

interface RouterInput {
  question: string;
  entities: string[];
  asOf?: string;
  sourcePolicyId: string;
  budgetProfile: "quick" | "standard" | "comprehensive";
  explicitMethods?: string[];
}

interface CapabilitySnapshot {
  methods: Set<string>;
  topologies: Set<Topology>;
  tools: Set<string>;
  providers: Set<string>;
  permissions: Set<string>;
}

interface RouteProposal {
  archetypes: Archetype[];
  workflow: string[];
  retrieval: string[];
  analysis: string[];
  verification: string[];
  stop: string[];
  topology: Topology;
  requiredTools: string[];
  requiredProviders: string[];
  requiredPermissions: string[];
  reasons: string[];
  fallbacks: string[];
}

interface RouteResult {
  status: "ready" | "needs_clarification" | "unsupported";
  route?: RouteProposal;
  clarificationQuestions?: string[];
  missingCapabilities?: string[];
}

function deterministicPreRoute(input: RouterInput): RouteProposal | null {
  const q = input.question.toLowerCase();

  if (
    input.entities.length === 1 &&
    /revenue|收入|毛利率|eps|fcf/.test(q) &&
    !/why|为什么|compare|比较|trend|趋势/.test(q)
  ) {
    return {
      archetypes: ["direct_fact_lookup"],
      workflow: ["workflow.single_step"],
      retrieval: ["retrieval.structured_data", "retrieval.exact"],
      analysis: ["analysis.metric_lookup"],
      verification: ["verification.numeric_reconciliation"],
      stop: ["stop.evidence_sufficiency", "stop.budget_cap"],
      topology: "single_tool",
      requiredTools: ["tool.financial_metric"],
      requiredProviders: [],
      requiredPermissions: ["source.read"],
      reasons: ["请求单一已知财务指标，优先使用结构化数据和确定性计算。"],
      fallbacks: ["retrieval.primary_filing"]
    };
  }

  if (input.entities.length >= 5 && /compare|比较|同行|peer/.test(q)) {
    return {
      archetypes: ["multi_entity_comparison"],
      workflow: ["workflow.map_reduce"],
      retrieval: ["retrieval.structured_data", "retrieval.source_diverse"],
      analysis: ["analysis.peer_normalization", "analysis.metric_calculation"],
      verification: ["verification.numeric_reconciliation", "verification.coverage"],
      stop: ["stop.required_coverage", "stop.budget_cap"],
      topology: "map_reduce",
      requiredTools: ["tool.financial_metric", "tool.document_search"],
      requiredProviders: [],
      requiredPermissions: ["source.read"],
      reasons: ["多实体比较，且每个实体可独立处理。"],
      fallbacks: ["topology.single_worker_per_entity"]
    };
  }

  return null;
}

function validateCapabilities(
  route: RouteProposal,
  capabilities: CapabilitySnapshot
): string[] {
  const missing: string[] = [];
  const methodIds = [
    ...route.workflow,
    ...route.retrieval,
    ...route.analysis,
    ...route.verification,
    ...route.stop
  ];

  for (const id of methodIds) {
    if (!capabilities.methods.has(id)) missing.push("method:" + id);
  }
  if (!capabilities.topologies.has(route.topology)) {
    missing.push("topology:" + route.topology);
  }
  for (const id of route.requiredTools) {
    if (!capabilities.tools.has(id)) missing.push("tool:" + id);
  }
  for (const id of route.requiredProviders) {
    if (!capabilities.providers.has(id)) missing.push("provider:" + id);
  }
  for (const id of route.requiredPermissions) {
    if (!capabilities.permissions.has(id)) missing.push("permission:" + id);
  }

  return missing;
}

export async function routeResearch(
  input: RouterInput,
  capabilities: CapabilitySnapshot
): Promise<RouteResult> {
  const fastRoute = deterministicPreRoute(input);

  // 确定性规则已经足够时，不调用 LLM Planner。
  if (fastRoute) {
    const missing = validateCapabilities(fastRoute, capabilities);
    if (missing.length === 0) {
      return { status: "ready", route: fastRoute };
    }
  }

  // buildStructuredProposal 只生成候选 Route，不执行工具调用。
  const proposal = await buildStructuredProposal(input, capabilities);

  const missing = validateCapabilities(proposal, capabilities);
  if (missing.length > 0) {
    return {
      status: "unsupported",
      missingCapabilities: missing
    };
  }

  return {
    status: "ready",
    route: proposal
  };
}

// 由具体 Provider Adapter 实现；必须使用结构化输出和 Schema 校验。
declare function buildStructuredProposal(
  input: RouterInput,
  capabilities: CapabilitySnapshot
): Promise<RouteProposal>;
~~~

示例故意没有实现 Prompt，也没有让模型自行执行工具。真正的模型接入、Structured Outputs、超时、重试和 Zod 校验应放在 Provider Adapter 与 Router Service 的边界。

## 7. 置信度与澄清策略

不要让模型给自己打分后直接当事实。置信度应由多种信号产生：

- 确定性规则是否匹配；
- Entity Resolution 是否有歧义；
- 用户范围是否明确；
- Task Archetype 是否多义；
- Registry 中是否有成熟 Recipe；
- 历史相似任务的路由成功率；
- 关键能力是否缺失。

建议设置三个状态：

- ready：可以生成计划。
- needs_clarification：歧义会实质改变研究范围、来源或答案。
- unsupported：必需工具、权限或来源能力不存在。

不重要的歧义应记录 Assumption 后继续，不要反复向用户提问。

## 8. Router 必须支持多任务分解

一个 Request 可以产生多个 Track Archetype；一个 Track 也可能包含多个 Method。Router 负责输出依赖关系，而不是只输出一个标签。

例如行业需求研究：
- Financial Trend：可并行调用结构化数据。
- Management Language Delta：独立读取多期 Transcript。
- Supply Chain Signals：从新发现实体开始多跳调查。
- Competing Hypotheses：需求转弱与需求维持两组独立证据。
- Synthesis：等待关键 Track 和验证器完成。

## 9. 动态 Re-route

路由可以在执行过程中局部更新：

| Trigger | Re-route |
|---|---|
| 首轮检索低召回 | Hybrid → Query Expansion / Source Pivot |
| 发现新供应商或客户 | 新增 Entity Track |
| 出现相反数字 | 转 Source Reconciliation |
| 发现强反证 | 为 Claim 新建独立 Falsification Track |
| Worker 停滞 | 取消或转单 Worker |
| 预算不足 | 降级低重要性 Track，交付 Partial |
| 用户变更范围 | Plan Revision，只重算受影响分支 |

每次变更记录旧 Route、新 Route、触发 Evidence、原因、预算差异和受影响 Track。

## 10. Router 反模式

- 按 Prompt 长度或“需要写一篇报告”决定是否 Multi-agent。
- 把 Task Archetype 直接映射成某一个 Agent 名称。
- 只让模型返回一个总分，没有候选方法和拒绝理由。
- 忽略工具能力、权限和数据许可。
- 没有备用方案，Provider 暂时不支持就直接失败。
- 用同一套分类标签覆盖金融计算、法律研究和开放式发现。
- 运行时静默改变研究目标或覆盖旧 Route。

## Deep Agents 落地方式：规则预路由 + Supervisor

内部业务试用 路由规则已整理为 [Deep Agents Supervisor Routing Policy](./poc/routing-policy.md)，并提供 [Supervisor Decision Record 所需字段](./poc/routing-policy.md#supervisor-决策记录必须写明)。

当前不开发独立 Task Router 服务。保留两阶段决策思想，但将第二阶段直接交给 Deep Agents Supervisor：

1. **Deterministic Pre-router**：在 Agent 启动前整理用户明确的实体、期间、As-of、来源范围、预算和输出格式，并做最基本的工具可用性检查。
2. **Deep Agents Supervisor**：根据请求和可用 Skills / Tools 决定研究步骤、是否委派 Subagents、如何整合输出，并生成结构化决策记录。

Supervisor 的选择应能被复核，建议记录 Selected Skills、Subagents、Recipe、预算、停止条件、假设、被拒绝的备选方案及原因。不要将模型输出视为权限授权；ACL、License、As-of 和只读访问必须在工具或数据层执行。

内部业务试用 第一轮先固定一个 Supervisor Prompt 和 3 个 Skills；观察路由失败后再更新规则。不要为每个 Task Archetype 建一个 Agent，也不要先实现复杂置信度模型。

Deep Agents 支持同步和异步 Subagents；其任务规划工具需要按需启用。参考：[Deep Agents Overview](https://docs.langchain.com/oss/javascript/deepagents/overview)、[Customization](https://docs.langchain.com/oss/javascript/deepagents/customization)。

## 参考

- [Anthropic: Agent Workflow Patterns（2026-03-05）](https://claude.com/resources/articles/common-workflow-patterns-for-ai-agents-and-when-to-use-them)
- [OpenAI: Responses Multi-agent](https://developers.openai.com/api/docs/guides/responses-multi-agent)
- [DeepSearchQA](https://arxiv.org/abs/2601.20975)
