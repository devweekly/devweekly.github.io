---
title: "Deep Research 生产落地系列 01：研究方法目录与 Deep Agents Skills"
date: 2026-12-26
description: "设计轻量 Method Catalog 与 Deep Agents Skills，组织可复用的金融研究方法。"
tags: [Deep Research, Method Registry, Skills, Architecture]
---

# 研究方法目录与 Deep Agents Skills

> 当前实施口径：当前实施不开发独立 Method Registry 服务。先维护业务方法目录和少量 Skills：方法说明适用条件、输入输出、来源要求和完成标准；Skill 负责让 Deep Agents 按统一步骤执行。Registry 的版本化服务属于规模扩大后的可选治理能力。

## 1. 为什么需要统一的研究方法目录

如果研究方法只存在于个人经验或长 Prompt 中，不同分析师和 Agent 的执行方式就会不一致。Router 需要查询机器可读的能力，Compiler 需要验证输入输出兼容性，Executor 需要预算、重试、幂等和取消语义，Evals 需要知道采用了哪个方法版本。

因此每种常用方法至少要有稳定名称、适用条件、输入输出、来源要求和完成标准。首期先用 Markdown 方法目录和 Skills 管理，不开发独立 Registry 服务。

Registry 与运行状态严格分离：

- Registry 是版本化的静态定义，可以缓存和审计。
- Run / Plan / Track 是动态状态，持久化在 Runtime Store。
- Skill 是可组合的任务说明和方法程序，不是一个特殊 Agent。
- Tool 是有明确权限和 Schema 的能力接口。
- Recipe 是多个 Method 的组合方案。

## 2. Method 的分类命名空间

建议采用多个命名空间，不要把所有能力放入一个扁平 enum：

| Namespace | 内容 | 示例 |
|---|---|---|
| task | 用户任务的结构 | task.multi_entity_comparison |
| workflow | 分解与控制流程 | workflow.map_reduce |
| retrieval | 资料发现和检索 | retrieval.hybrid |
| analysis | 事实和分析算子 | analysis.variance_decomposition |
| verification | 质量与验证 | verification.citation_span |
| topology | 执行拓扑 | topology.bounded_dag |
| stop | 停止和覆盖策略 | stop.required_coverage |
| tool | 可调用数据/计算能力 | tool.financial_metric |
| provider | 模型和 Agent Runtime | provider.openai_responses |
| output | 交付工件 | output.evidence_memo |

推荐所有 ID 使用稳定的 snake_case；显示名称可调整，ID 不因产品文案变化而改变。

## 3. Method Registry Entry 必须包含什么

一个可执行 Method 至少声明：

1. Identity：ID、Name、Version、Description、Owner、Lifecycle。
2. Applicability：适用 Task Archetype、输入特征、排除条件。
3. Capability：需要的 Search、Fetch、Compute、Graph、File、MCP 等能力。
4. Contract：Input Schema、Output Schema、Evidence Requirements。
5. Execution：执行模式、拓扑约束、并发、超时、重试和取消行为。
6. Budget：估算成本、最大步数、最大 Token、文档数和 Wall Time。
7. Safety：读写权限、ACL、License、Prompt Injection 边界。
8. Quality：完成条件、验证器、Stop Condition 和已知失败模式。
9. Version：向后兼容策略、迁移和弃用时间。
10. Observability：必须记录的 Trace 字段和 Evaluation Tags。

### 3.1 MethodManifest 示例

~~~json
{
  "id": "retrieval.hybrid",
  "version": "1.2.0",
  "kind": "retrieval",
  "display_name": "Hybrid Retrieval",
  "lifecycle": "stable",
  "description": "关键词与语义检索并行召回，再进行融合与重排。",
  "applicability": {
    "task_archetypes": [
      "task.document_qa",
      "task.multi_entity_comparison",
      "task.broad_discovery"
    ],
    "preferred_features": {
      "source_heterogeneity": ["medium", "high"],
      "answer_shape": ["explanation", "list", "table"]
    },
    "exclude_when": [
      "single_exact_identifier_lookup"
    ]
  },
  "requires": {
    "capabilities": [
      "search.keyword",
      "search.semantic",
      "search.rank_fusion"
    ],
    "tools": [
      "tool.document_search"
    ],
    "permissions": ["source.read"]
  },
  "contract": {
    "input_schema": "schema://retrieval.hybrid.input@1",
    "output_schema": "schema://retrieval.hybrid.output@1",
    "emits": ["candidate_document_ids", "evidence_ids", "retrieval_trace"]
  },
  "execution": {
    "mode": "bounded",
    "parallelizable": true,
    "max_concurrency": 3,
    "supports_cancel": true,
    "supports_checkpoint": true
  },
  "budget": {
    "default_tool_steps": 8,
    "max_tool_steps": 16,
    "max_documents": 100
  },
  "verification": {
    "required": ["acl_filter_applied", "source_version_present"],
    "stop_policy": "stop.search_saturation"
  },
  "safety": {
    "side_effects": false,
    "data_classifications": ["public", "licensed", "internal"]
  },
  "observability": {
    "trace_events": [
      "query.created",
      "search.completed",
      "results.fused",
      "evidence.created"
    ]
  }
}
~~~

该合同是平台自己的方法描述；不能把某个模型厂商特有的 API 字段直接写成 Method 的业务语义。

## 4. Method、Tool、Skill、Recipe 的边界

| 对象 | 定义 | 示例 |
|---|---|---|
| Tool | 一次可调用操作，输入输出严格结构化 | search_documents、query_metric |
| Method | 解决一种研究子问题的可复用策略 | Hybrid Retrieval、Variance Decomposition |
| Skill | 将相关 Methods / Tools 组织成可执行研究步骤 | Earnings Review Skill |
| Recipe | 解决某一类 Task 的完整方法组合 | Earnings Review Recipe |
| Plan | 某次 Run 根据 Recipe 生成的实际执行图 | A 公司 2026Q3 的计划 |
| Run | Plan 的一次执行和状态历史 | run_2026_... |

Skill 不应与 Method 同义。一个 Skill 可以调用数个 Method；一个 Method 可以复用于多个 Skill。

## 5. Progressive Disclosure：不要一次加载所有能力

FinanceHarness 展示了有价值的方向：通用 Agent 初始只看到少量基础工具，专业工具和 Skill 需要时再从 Catalog 加载。其公开实现将 ticker snapshot、DCF、relative valuation、consensus check 和 equity deep dive 分成不同 Skill，而不是把所有研究步骤放进一个超长 Prompt。参考：[FinanceHarness Repository](https://github.com/Yijia-Xiao/FinanceHarness)。

建议三层发现：

- list_methods(kind, task_archetype)：只返回摘要、ID、能力标签和适用条件。
- load_method(method_id, version)：加载完整合同和操作说明。
- load_skill(skill_id, version)：加载完整 Recipe / Skill 指令和工具依赖。

模型上下文不需要加载所有工具定义；服务端 Registry 仍可做完整的静态校验。

## 6. Registry 的注册与治理

建议采用显式注册，不允许模型运行时发明 Method：

- draft：新建但未验证。
- experimental：允许测试环境或灰度。
- stable：可用于生产路由。
- deprecated：新 Run 不再选择，旧 Run 仍可重放。
- retired：停止执行，仅保留历史定义。

每次 Registry 发布生成不可变 Snapshot。Run 记录 registry_snapshot_id；旧 Run 可以按原定义重现，升级版本不会静默改变历史行为。

### 6.1 版本规则

- Patch：修复文字、监控标签或不改变合同的实现。
- Minor：新增可选字段或向后兼容的能力。
- Major：输入输出、完成条件、工具权限或语义发生不兼容变化。

### 6.2 Compatibility Validator

Compiler 在编译前检查：
- 必需 Tool / Capability 是否存在；
- 输入 Schema 是否能从上游输出映射；
- 上游 evidence / metric reference 是否满足下游要求；
- 所需 License、ACL 和数据分类是否匹配；
- Worker 是否支持 checkpoint / cancel；
- 全局预算是否覆盖 Track 预算；
- 该 Method 是否处于 stable 或允许灰度的状态。

## 7. 内部业务试用 第一版不要实现太多 Method

建议先实现 10–12 个核心条目：

| 类别 | 第一批 Method |
|---|---|
| Workflow | sequential、fixed_fanout、map_reduce、bounded_dag |
| Retrieval | exact_lookup、hybrid、source_diverse、point_in_time |
| Analysis | fact_extract、metric_calculation、variance_decomposition、peer_normalization |
| Verification | citation_span、numeric_reconciliation、coverage_check |
| Stop | evidence_sufficiency、required_coverage、budget_cap |
| Topology | single_agent、parallel_workers、orchestrator_workers |

以上可以表达大部分第一阶段金融 内部业务试用 任务；更多方法先写入 Catalog，等 Evals 证明有收益再实现。

## 8. S3 + DuckDB 的存储建议

S3：
- registry/releases/{snapshot_id}/methods/*.json
- registry/releases/{snapshot_id}/skills/*.md
- registry/releases/{snapshot_id}/schemas/*.json
- registry/releases/{snapshot_id}/manifest.json

DuckDB / 控制面数据库：
- Method Registry 的只读索引；
- method_id、version、lifecycle、kind、capability_tags；
- 每次 Run 的 registry_snapshot_id。

DuckDB 不适合作为高并发的 Runtime 状态写入协调器；Run / Track 状态应放在支持条件更新和并发控制的事务性存储中。

## 9. 设计验收

- 同一个 Method ID 不能出现多个未明确指定版本的解释。
- 未注册 Tool / Method 不得被模型创建或调用。
- Registry Snapshot 固定后，Run 的方法版本不可变。
- 每个 Method 都能说明输入、输出、权限、预算、完成条件和失败处理。
- 无法满足依赖的 Recipe 在编译阶段失败，而不是执行到一半才发现。
- Skill 能组合 Method，但不能突破 Method 的权限和数据许可限制。

## Deep Agents 落地方式：先用 Catalog 和 Skills，不开发 Registry 服务

内部业务试用 现有材料：[Method Catalog](./poc/method-catalog.md) · [Skill 样例](./poc/skills/README.md)。

本节是当前生产路线 的实施口径。前文的 Registry Entry / Snapshot 是长期治理模型，不意味着第一阶段要实现独立 Registry 服务。

- **Method Catalog**：先用 Markdown 表格维护稳定的方法 ID、用途、适用条件、输入输出、证据要求、失败模式。
- **Deep Agents Skill**：把经常复用的方法、流程指令、参考材料和输出模板打包成 Skill，按需加载。
- **Tool / MCP**：查询和计算能力通过只读 Tool / MCP 提供，不把实时数据、权限判断或金融公式只写在 Skill 中。
- **Recipe**：多个 Skill / Method / Tool 的组合模板，不必先实现为数据库实体。

边界关系：Method 是研究策略；Skill 是可加载的执行知识包；Tool 是执行具体操作的接口。一个 Skill 可以组合多个 Method，一个 Method 可以被多个 Skill 使用。

第一轮只需要少量 Skills：财报资料研究、财务指标核对、Evidence / Contradiction Review。只有被重复使用且具有明确输入输出边界的方法才值得独立成 Skill。

官方 Deep Agents Skills 使用渐进式加载：Agent 启动时先读取 Skill 的 name / description，任务匹配后再读取 SKILL.md，所需的 references / assets 再按需载入。当前官方 JavaScript 文档注明 Skills 需要 deepagents >= 1.7.0；内部业务试用 应记录实际使用版本，不要把该版本号永久写死。官方也建议避免过多职责重叠的 Skills，必要时合并成少量边界清晰的能力。参考：[Deep Agents Skills](https://docs.langchain.com/oss/javascript/deepagents/skills)。

## 参考

- [FinanceHarness](https://github.com/Yijia-Xiao/FinanceHarness)
- [Anthropic Agent Workflow Patterns](https://claude.com/resources/articles/common-workflow-patterns-for-ai-agents-and-when-to-use-them)
- [OpenAI Responses Multi-agent](https://developers.openai.com/api/docs/guides/responses-multi-agent)
