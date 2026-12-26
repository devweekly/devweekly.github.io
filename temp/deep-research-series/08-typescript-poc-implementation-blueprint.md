---
title: "Deep Research 实现系列 08：TypeScript POC 纵向实现蓝图"
date: 2026-12-26
description: "把 Method Registry、Task Router、Recipe Compiler 和 Durable Executor 落成可实现的 TypeScript 模块与服务接口。"
tags: [Deep Research, TypeScript, Zod, POC, Architecture]
---

# Deep Research 实现系列 08：TypeScript POC 纵向实现蓝图

## 1. 目标：先实现一条端到端 Vertical Slice

前面的文章分别定义了组件。本篇将其收敛成可执行的 POC 开发蓝图。

第一条 Vertical Slice 建议选择：

> 比较三家上市公司最近八个季度的收入与毛利率，解释主要变化，并检查管理层对需求和订单的表述是否与数字一致。

它能够验证 Task Router、Method Registry、Recipe Compiler、Executor、Evidence / Metric Trace、Budget、Partial 和报告交付。第一版可以先使用 Mock Provider / Mock Tool 测试运行时，不必一开始接所有真实数据源。

## 2. TypeScript 模块结构

按职责组织，不按每一种 Agent 都创建一个 Service：

~~~text
src/
  domain/
    research-request.ts
    task-profile.ts
    method.ts
    recipe.ts
    research-plan.ts
    research-run.ts
    evidence.ts
    metric-trace.ts
    report.ts
  registry/
    method-registry.ts
    skill-registry.ts
    registry-snapshot.ts
    compatibility.ts
  router/
    deterministic-pre-router.ts
    feature-extractor.ts
    llm-task-planner.ts
    route-validator.ts
    route-decision.ts
  compiler/
    recipe-instantiator.ts
    dependency-graph.ts
    type-checker.ts
    policy-checker.ts
    budget-allocator.ts
    plan-compiler.ts
  runtime/
    run-service.ts
    scheduler.ts
    node-executor.ts
    budget-controller.ts
    checkpoint-service.ts
    retry-policy.ts
    event-store.ts
    replan-service.ts
  providers/
    model-provider.ts
    agent-runtime-provider.ts
    openai/
    google/
    anthropic/
    mock/
  tools/
    tool-registry.ts
    tool-gateway.ts
    document-search/
    financial-metrics/
    entity-resolution/
    evidence-reader/
  storage/
    run-repository.ts
    artifact-store.ts
    evidence-store.ts
    duckdb/
    s3/
  evaluation/
    route-evaluator.ts
    method-evaluator.ts
    evidence-evaluator.ts
    financial-evaluator.ts
    datasets/
  api/
    research-routes.ts
    run-events.ts
~~~

领域层不依赖具体 Provider；Router 依赖 Registry 和接口，不直接依赖 OpenAI SDK；Executor 调用标准 Node Handler，由 Provider Adapter 执行模型相关节点。

## 3. Zod Schema：先固定核心合同

第一版 Request Schema 可以从下列结构开始。生产实现应继续补充错误码、数值范围、单位/币种和版本兼容策略。

~~~ts
import { z } from "zod";

export const ResearchRequestSchema = z.object({
  schemaVersion: z.literal("1.0"),
  question: z.string().min(1),
  entities: z.array(z.string()).default([]),
  asOf: z.string().regex(/^\\d{4}-\\d{2}-\\d{2}$/).optional(),
  templateId: z.string().optional(),
  objective: z.string().optional(),
  sourcePolicyId: z.string(),
  evidencePolicy: z.enum(["strict", "balanced", "exploratory"]),
  depth: z.enum(["quick", "standard", "comprehensive", "diligence"]),
  autonomy: z.enum(["plan_only", "supervised", "adaptive"]),
  outputFormats: z.array(z.enum(["markdown", "json"])).default(["markdown"]),
  budgetProfile: z.enum(["quick", "standard", "comprehensive"])
});

export type ResearchRequest = z.infer<typeof ResearchRequestSchema>;
~~~

用户指定的实体、As-of、来源策略和预算是输入事实；Router 不得以模型建议覆盖这些字段。

### 3.1 RouteDecision

~~~ts
export const RouteDecisionSchema = z.object({
  routeId: z.string(),
  routerVersion: z.string(),
  registrySnapshotId: z.string(),
  taskArchetypes: z.array(z.object({
    id: z.string(),
    confidence: z.number().min(0).max(1)
  })).min(1),
  selectedRecipeId: z.string(),
  rejectedAlternatives: z.array(z.object({
    recipeId: z.string(),
    reason: z.string()
  })),
  assumptions: z.array(z.string()),
  clarificationQuestions: z.array(z.string()),
  fallbacks: z.array(z.string()),
  approvalRequired: z.boolean()
});

export type RouteDecision = z.infer<typeof RouteDecisionSchema>;
~~~

Router 只引用 Registry 中存在的 Recipe 和 Method ID，不直接输出可任意执行的 Node Code。

## 4. 核心服务接口

先定义平台接口，再实现具体 AWS / OpenAI 技术：

~~~ts
export interface MethodRegistry {
  getMethod(id: string, version?: string): Promise<MethodManifest | null>;
  listMethods(filter: MethodFilter): Promise<MethodSummary[]>;
  getSnapshot(snapshotId: string): Promise<RegistrySnapshot>;
}

export interface PolicyService {
  authorizeRequest(request: ResearchRequest, actor: Actor): Promise<PolicyDecision>;
  authorizeNode(node: PlanNode, context: RunContext): Promise<PolicyDecision>;
}

export interface TaskRouter {
  route(
    request: ResearchRequest,
    capabilities: CapabilitySnapshot
  ): Promise<RouteDecision>;
}

export interface PlanCompiler {
  compile(
    request: ResearchRequest,
    route: RouteDecision,
    snapshot: RegistrySnapshot
  ): Promise<CompileResult>;
}

export interface RunRepository {
  create(run: ResearchRun): Promise<void>;
  get(runId: string): Promise<ResearchRun | null>;
  appendEvent(event: RunEvent): Promise<void>;
  compareAndSetState(
    runId: string,
    expectedVersion: number,
    nextState: RunState
  ): Promise<boolean>;
}

export interface DurableExecutor {
  start(runId: string): Promise<void>;
  pause(runId: string): Promise<void>;
  resume(runId: string): Promise<void>;
  cancel(runId: string): Promise<void>;
}
~~~

各接口的数据结构应来自共享 Domain Schema，不要在 API、Router、Executor 之间重复定义相似但不兼容的 DTO。

## 5. 一次研究请求的应用服务

应用服务只串接组件，不在这里实现研究策略：

~~~ts
export async function createResearchRun(
  rawRequest: unknown,
  actor: Actor,
  deps: ApplicationDependencies
): Promise<{ runId: string; plan: ResearchPlan }> {
  const request = ResearchRequestSchema.parse(rawRequest);

  // 首先验证用户、来源授权和预算，不能等到工具调用时才发现越权。
  const policy = await deps.policy.authorizeRequest(request, actor);
  if (!policy.allowed) {
    throw new PolicyDeniedError(policy.reason);
  }

  const snapshot = await deps.registry.getSnapshot("active");
  const capabilities = await deps.capabilities.getSnapshot();

  const route = await deps.router.route(request, capabilities);
  const validatedRoute = RouteDecisionSchema.parse(route);

  if (validatedRoute.clarificationQuestions.length > 0) {
    // 真实 API 可返回 awaiting_user_input 状态和问题列表。
    throw new ClarificationRequiredError(validatedRoute.clarificationQuestions);
  }

  const compiled = await deps.compiler.compile(
    request,
    validatedRoute,
    snapshot
  );

  if (!compiled.ok) {
    throw new PlanCompileError(compiled.errors);
  }

  // 先持久化 Run 和不可变 Plan，再向 Executor 发出调度请求。
  const run = await deps.runService.create({
    request,
    route: validatedRoute,
    plan: compiled.plan,
    actor
  });

  await deps.executor.start(run.runId);

  return { runId: run.runId, plan: compiled.plan };
}
~~~

ClarificationRequired 不一定需要抛 HTTP 错误；真实 API 可以返回 awaiting_user_input 状态。重点是不能在研究范围尚未确认时悄悄执行不同任务。

## 6. Node Handler：大多数节点不需要 Agent

节点执行器根据 Node Kind / Method ID 选择 Handler：

~~~ts
export interface NodeHandler<TInput = unknown, TOutput = unknown> {
  methodId: string;
  inputSchema: z.ZodType<TInput>;
  outputSchema: z.ZodType<TOutput>;
  execute(
    input: TInput,
    context: NodeExecutionContext
  ): Promise<TOutput>;
}

export class NodeHandlerRegistry {
  private readonly handlers = new Map<string, NodeHandler>();

  register(handler: NodeHandler): void {
    if (this.handlers.has(handler.methodId)) {
      throw new Error("Method Handler 重复注册：" + handler.methodId);
    }
    this.handlers.set(handler.methodId, handler);
  }

  get(methodId: string): NodeHandler {
    const handler = this.handlers.get(methodId);
    if (!handler) {
      throw new Error("找不到已注册的 Handler：" + methodId);
    }
    return handler;
  }
}
~~~

第一版 Handler 类型：
- Code Handler：实体映射、时间处理、去重、SQL、财务公式和对账；
- Search Handler：关键词、Hybrid、Source-native Search；
- Model Handler：结构化抽取、Issue Tree、解释和综合；
- Provider Agent Handler：只有需要委派独立长任务时才调用；
- Human Handler：审批、假设确认和发布复核。

## 7. 标准 Vertical Slice：三家公司八个季度

建议 DAG：

1. Resolve Entities：校验三个公司主体和别名。
2. Freeze Snapshot：记录 As-of、Financial Facts 和文件版本。
3. Retrieve Metrics：读取收入、毛利率、订单等可用指标。
4. Compute Trends：DuckDB 计算 YoY / QoQ、Margin Bridge 和趋势。
5. Fan-out Disclosures：按公司和季度读取 IR / Filings / 有授权的 Transcript。
6. Extract Signals：抽取需求、订单、定价、库存和指引表述。
7. Compare Language：对比管理层措辞变化和数字是否一致。
8. Build Claims：将观察、事实、解释与证据绑定。
9. Validate：数字、引用、期间、口径和覆盖检查。
10. Synthesize：生成报告和 Unresolved。
11. Review：必要时由分析师批准。

前五项可按依赖关系部分并行；Compute 不应该等待所有文本 Track；最终综合等待必需 Claim 和验证器。

## 8. POC 数据表

如果使用 PostgreSQL 作为控制面，可以先有以下表：

| Table | 主要字段 |
|---|---|
| research_runs | run_id、actor_id、state、request_json、route_id、plan_version、budget |
| research_plans | plan_id、run_id、version、plan_hash、registry_snapshot_id、approval_state |
| plan_nodes | node_id、plan_id、method_id、depends_on、state、input_hash、output_artifact_ids |
| run_events | run_id、sequence、event_type、payload_json、occurred_at |
| budget_ledger | run_id、reservation_id、budget_type、reserved、consumed、released |
| artifacts | artifact_id、run_id、artifact_type、s3_uri、content_hash、schema_version |
| checkpoints | run_id、node_id、attempt、input_hash、checkpoint_uri、state |
| route_decisions | route_id、router_version、selected_recipe、alternatives、reason_json |
| approvals | approval_id、run_id、plan_version、actor_id、decision、comment |

S3 保存不可变的大对象和快照；PostgreSQL / DynamoDB 保存需要原子更新和条件写入的控制数据；DuckDB 用于分析读取，不作为多 Worker 共享状态协调器。

## 9. POC 开发阶段

| 阶段 | 代码交付 | 验收 |
|---|---|---|
| P0 | Zod Domain Schema + Registry Loader | 未注册 Method 无法被选择 |
| P1 | Deterministic Pre-router + LLM Planner Adapter | 路由结果可解释、可校验 |
| P2 | Plan Compiler + DAG Validator | 环、Schema、权限和预算错误在执行前拦截 |
| P3 | Sequential + Fan-out + Map-Reduce Executor | 可执行第一条 Vertical Slice |
| P4 | Run Store + Event + Checkpoint + Budget | 进程重启后可恢复 |
| P5 | Evidence / Metric Validator + Report Manifest | 结论可复核、报告可重放 |
| P6 | Router Evals + Finance Evals | 用同等预算评估方法选择 |

不要在 P0 引入所有 Agent SDK，也不要一次性做所有金融 Recipe。

## 10. Definition of Done

第一条 Vertical Slice 完成应同时满足：

- Request、Route、Plan、Run、Evidence 和 Report 均有独立 Schema。
- Method Registry 和 Tool Registry 是显式的；模型不能发明未注册能力。
- Router 对简单任务不会过度启动多 Agent。
- Compiler 在执行前验证依赖、Schema、ACL、License 和 Budget。
- Executor 支持 Run / Node 状态、事件、检查点和幂等。
- 财务事实由受控 SQL / 工具计算。
- 所有关键 Claim 都能回溯到 Evidence 或 Metric Trace。
- 来源不全时报告 Partial，不编造“没有披露”。
- 有测试验证 Pause、Resume、Cancel、Retry、Budget Exhaustion 和动态 Re-route。
- 完整 Run Trace 可以用于 Router Evals。

## 参考

- [Zod](https://zod.dev/)
- [OpenAI Responses API](https://developers.openai.com/api/docs/guides/tools)
- [LangGraph Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
- [FinanceHarness / FinanceGym](https://aclanthology.org/2026.findings-emnlp.2251/)
