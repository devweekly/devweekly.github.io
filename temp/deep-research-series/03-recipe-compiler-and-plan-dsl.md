---
title: "Deep Research 实现系列 03：Recipe Compiler 与 ResearchPlan DSL"
date: 2026-12-26
description: "把可组合 Method Recipe 编译成有依赖、可校验、可增量重规划的执行 DAG。"
tags: [Deep Research, Recipe Compiler, DAG, TypeScript]
---

# Deep Research 实现系列 03：Recipe Compiler 与 ResearchPlan DSL

> 当前范围声明：本文保留完整架构设计作为方法论参考；当前 POC 采用 LangChain Deep Agents，不以实现生产级自研基础设施为目标。

## 1. 为什么需要 Compiler

Router 选择的是研究方法组合；Registry 描述的是方法能力；它们都还不是执行计划。

Recipe Compiler 将候选方法组合转换为真正可运行的 ResearchPlan：

- 将 Recipe Template 实例化成 Track / Node；
- 解析依赖关系；
- 验证 Method 输入输出 Schema；
- 检查权限、数据许可和工具能力；
- 分配全局和 Track 预算；
- 确定并行组、重试策略和 Stop Policy；
- 固化 Plan Version、Hash 和 Registry Snapshot。

Compiler 是 Research Runtime 的边界：模型提出方案，Compiler 决定该方案是否能被合法、完整地执行。

## 2. Plan DSL 的设计目标

- Declarative：只描述要做什么，不写模型内部 Prompt 流程细节。
- Typed：每个节点有输入输出 Schema。
- Referenceable：输出通过 Artifact / Evidence / Metric ID 引用。
- Versioned：Plan、Method、Schema 均有版本。
- Bounded：每个节点和全局任务都有明确预算。
- Resumable：节点可持久化、检查点和幂等重跑。
- Auditable：节点记录执行原因、来源和完成条件。
- Provider-neutral：不绑定 OpenAI、Gemini 或 Anthropic 的某一种 Agent API。

## 3. Plan Node 类型

建议最初支持以下 Node Kind：

| Node Kind | 用途 | 执行者 |
|---|---|---|
| resolve | Entity、时间、指标和范围解析 | Code / Service |
| retrieve | 搜索和读取资料 | Search Adapter / Worker |
| extract | 文档结构化抽取 | Model / Batch |
| compute | SQL、公式、统计和估值 | Deterministic Tool |
| analyze | 解释、假设和定性归纳 | Model / Analyst |
| verify | 引用、数字、覆盖、反证验证 | Validator / Model Judge |
| aggregate | Map-Reduce / 跨 Track 合并 | Code / Model |
| human_gate | 审批或研究员判断 | Human |
| publish | 固化报告和工件 | Renderer / Artifact Service |

不需要为每一种 Tool 创建一种 Node Kind；Node Kind 是控制流概念，具体 Tool 在 node config 中指定。

## 4. ResearchPlan DSL 示例

~~~yaml
schema_version: "1.0"
plan_id: "plan_001"
plan_version: 1
registry_snapshot_id: "registry_2026_12_26_01"
run_spec_id: "run_spec_001"
route_id: "route_001"
global_budget:
  max_tool_calls: 90
  max_tokens: 140000
  max_wall_time_seconds: 1800
  max_cost_usd: 20
  max_parallel_tracks: 4

scope:
  entities: ["issuer_A", "issuer_B", "issuer_C"]
  as_of: "2026-12-26"
  source_policy_id: "source_policy_04"
  evidence_policy: "strict"

nodes:
  - id: "resolve_universe"
    kind: "resolve"
    method_id: "analysis.entity_resolution"
    input: { entities: ["issuer_A", "issuer_B", "issuer_C"] }
    output_schema: "schema://entity-set@1"
    depends_on: []
    budget: { max_tool_calls: 1 }
    done_when: ["all_entities_resolved_or_explicitly_ambiguous"]

  - id: "financial_facts"
    kind: "retrieve"
    method_id: "retrieval.structured_financial_facts"
    input:
      entities_ref: "resolve_universe.entities"
      as_of: "2026-12-26"
    output_schema: "schema://financial-facts@1"
    depends_on: ["resolve_universe"]
    budget: { max_tool_calls: 12 }
    done_when: ["period_coverage_recorded"]

  - id: "financial_metrics"
    kind: "compute"
    method_id: "analysis.peer_normalization"
    input:
      facts_ref: "financial_facts.facts"
    output_schema: "schema://peer-matrix@1"
    depends_on: ["financial_facts"]
    budget: { max_tool_calls: 3 }
    done_when: ["all_metric_definitions_applied"]

  - id: "disclosure_tracks"
    kind: "extract"
    method_id: "analysis.disclosure_language_delta"
    fan_out:
      over_ref: "resolve_universe.entities"
      key: "entity_id"
    input:
      entity_ref: "$item"
      periods: ["last_8_quarters"]
    output_schema: "schema://disclosure-signals@1"
    depends_on: ["resolve_universe"]
    budget: { max_tool_calls: 24 }
    done_when: ["required_disclosure_periods_checked"]

  - id: "synthesis"
    kind: "aggregate"
    method_id: "workflow.evidence_synthesis"
    input:
      matrix_ref: "financial_metrics.matrix"
      disclosure_ref: "disclosure_tracks.results"
    output_schema: "schema://research-findings@1"
    depends_on: ["financial_metrics", "disclosure_tracks"]
    budget: { max_tool_calls: 5 }
    done_when: ["all_major_claims_have_evidence_status"]

  - id: "validate"
    kind: "verify"
    method_id: "verification.research_report"
    input:
      findings_ref: "synthesis.findings"
    output_schema: "schema://validation-result@1"
    depends_on: ["synthesis"]
    budget: { max_tool_calls: 5 }
    done_when: ["critical_errors_resolved_or_escalated"]

  - id: "analyst_review"
    kind: "human_gate"
    method_id: "workflow.analyst_approval"
    input:
      validation_ref: "validate.result"
    output_schema: "schema://approval@1"
    depends_on: ["validate"]
    done_when: ["approved_or_rejected"]
~~~

DSL 需要经 parser 和 schema 校验。以上是表达结构的示例，不代表某个现成 YAML Schema 可直接使用。

## 5. Compiler 的编译阶段

### Pass 1 — Parse

将用户和 Router 生成的 Recipe Proposal 转成 AST / 中间结构。禁止节点引用不存在的 Method ID。

### Pass 2 — Resolve Registry

为所有 Method 固定 version，并确认 lifecycle、capability、Tool、Provider 和 Schema。

### Pass 3 — Type Check

对每个数据引用检查：
- 上游输出字段是否存在；
- 数据类型、必需字段和单位是否匹配；
- Evidence ID、Metric Trace ID 是否是正确对象类型；
- 可选字段能否被下游正确处理；
- 是否存在隐式、不安全的字符串转换。

### Pass 4 — Policy Check

检查 ACL、License、数据类别、Tenant、来源限制、外部副作用和 Human Approval。模型生成的 Plan 无权改变这些策略。

### Pass 5 — Graph Validation

检查：
- DAG 是否存在环；
- 依赖节点是否存在；
- fan-out 数量是否超出上限；
- 非法的跨 Tenant 数据引用；
- 多个节点是否竞争同一可变资源；
- Human Gate 是否出现在要求审批的位置；
- Publish 是否依赖通过验证的结果。

### Pass 6 — Budget Allocation

同时控制全局预算和节点预算。子任务预算之和不得超过全局预算；为失败重试预留预算；并发上限按 Provider / Tool 的 rate limit 再取最小值。

### Pass 7 — Scheduling Plan

将节点划分为可并行 Ready Set；为执行器提供优先级、资源需求、超时和取消策略。

### Pass 8 — Freeze

生成不可变的 plan_version、plan_hash、registry_snapshot_id 和审批状态。执行后任何变更均生成新版本。

## 6. TypeScript：图校验骨架

~~~ts
interface PlanNode {
  id: string;
  dependsOn: string[];
  methodId: string;
  inputSchema: string;
  outputSchema: string;
  maxToolCalls: number;
}

interface ResearchPlan {
  planId: string;
  version: number;
  nodes: PlanNode[];
  maxToolCalls: number;
}

interface CompileError {
  code: string;
  nodeId?: string;
  message: string;
}

function validatePlan(plan: ResearchPlan): CompileError[] {
  const errors: CompileError[] = [];
  const byId = new Map(plan.nodes.map(node => [node.id, node]));

  if (byId.size !== plan.nodes.length) {
    errors.push({ code: "DUPLICATE_NODE_ID", message: "节点 ID 重复。" });
  }

  for (const node of plan.nodes) {
    for (const dependency of node.dependsOn) {
      if (!byId.has(dependency)) {
        errors.push({
          code: "UNKNOWN_DEPENDENCY",
          nodeId: node.id,
          message: "依赖节点不存在：" + dependency
        });
      }
    }
  }

  // Kahn 拓扑排序同时检测有向环。
  const indegree = new Map<string, number>();
  const outgoing = new Map<string, string[]>();

  for (const node of plan.nodes) {
    indegree.set(node.id, node.dependsOn.length);
    outgoing.set(node.id, []);
  }

  for (const node of plan.nodes) {
    for (const dependency of node.dependsOn) {
      if (outgoing.has(dependency)) outgoing.get(dependency)!.push(node.id);
    }
  }

  const ready = [...indegree.entries()]
    .filter(([, degree]) => degree === 0)
    .map(([id]) => id);

  let visited = 0;
  while (ready.length > 0) {
    const id = ready.shift()!;
    visited++;
    for (const child of outgoing.get(id) ?? []) {
      const next = (indegree.get(child) ?? 0) - 1;
      indegree.set(child, next);
      if (next === 0) ready.push(child);
    }
  }

  if (visited !== plan.nodes.length) {
    errors.push({
      code: "CYCLE_DETECTED",
      message: "ResearchPlan 必须是无环有向图。"
    });
  }

  const allocated = plan.nodes.reduce((sum, node) => sum + node.maxToolCalls, 0);
  if (allocated > plan.maxToolCalls) {
    errors.push({
      code: "BUDGET_OVERCOMMITTED",
      message: "节点预算之和超过全局预算。"
    });
  }

  return errors;
}
~~~

生产版本还需要校验 Schema 兼容性、fan-out 上限、并发资源、ACL 和 License；上面的示例只展示基础图不变量。

## 7. 动态 Plan Revision

运行中用户要求“增加台湾地区竞争者”时：

1. 生成变更请求，不直接修改执行中的 Plan。
2. 检查新范围、来源权限和预算。
3. 确定受影响的 Entity Resolution、Retrieval、Peer Normalization 和 Synthesis 节点。
4. 创建 plan_version + 1，保留旧版本。
5. 只重跑受影响节点及其下游依赖。
6. 与旧版报告比较差异。

输入 Hash 可用于判断节点输出是否仍然有效：
- 方法版本未变；
- Source Snapshot 未变；
- 输入 Artifact Hash 未变；
- 权限策略版本未变；
- 计算定义和 Schema 未变。

若任一关键输入发生变化，则失效对应节点，而不是整个 Run 全部清空。

## 8. Plan Compiler 必须输出什么

- 通过/失败及结构化 Compile Errors；
- 已固定的 Method / Tool / Schema 版本；
- 可执行 DAG；
- Ready Set 和依赖关系；
- 每个节点的预算和资源需求；
- 每个节点的完成标准及验证器；
- Stop Policy 和 Failure Policy；
- Plan Hash、Registry Snapshot、审批状态。

## 9. 反模式

- 模型直接生成执行代码并立即运行。
- 将自然语言 Prompt 当作节点之间唯一的数据合同。
- 用一个 max_rounds 控制所有 Worker、工具和预算。
- 运行时修改原 Plan，不保留差异。
- 把 DAG 节点当作 Agent；很多节点应直接用 SQL 或程序执行。
- 只检查有没有环，不检查 Schema、权限、许可和预算。

## Deep Agents 落地方式：Recipe 模板，不开发 DSL / Compiler

前文的 DSL、DAG 和编译校验可作为复杂工作流的设计参考，但不属于当前 POC 的开发任务。

第一阶段用可审阅的 Markdown Recipe 描述：目标、范围、前置条件、步骤、输入、输出、依赖、必需证据、预算提示和完成条件。Supervisor 根据 Recipe 形成计划；需要时使用 Deep Agents 的任务规划能力记录待办和进度。

对并行步骤，只要用一张流程图或依赖表表达清楚即可。Deep Agents Subagents 可处理独立子任务；Fan-in 由 Supervisor 根据统一输出合同整合。不要为了“有 DAG”而实现通用编译器。

只有当实验发现动态计划不稳定、步骤必须严格确定、强依赖需要程序化保证，才进一步评估显式 LangGraph Graph。LangChain 将 Deep Agents 定位为较高层 Harness，将 LangGraph 定位为需要细粒度控制时使用的低层 Runtime。参考：[Frameworks and Harnesses](https://docs.langchain.com/oss/javascript/concepts/products)。

## 参考

- [LangGraph: Thinking in the Graph API](https://docs.langchain.com/oss/python/langgraph/thinking-in-langgraph)
- [LangGraph: Send and Command](https://docs.langchain.com/oss/python/langgraph/use-graph-api)
- [OpenAI Responses Multi-agent](https://developers.openai.com/api/docs/guides/responses-multi-agent)
