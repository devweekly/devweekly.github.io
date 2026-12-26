---
title: "Deep Research 方法与 POC 系列 04：Deep Agents Runtime 与 LangGraph 持久化边界"
date: 2026-12-26
description: "梳理 Deep Agents 与 LangGraph 已有的状态、Checkpoint、Interrupt 和恢复能力，区分框架与业务责任。"
tags: [Deep Research, Runtime, Durable Execution, AWS, DuckDB]
---

# Deep Research 方法与 POC 系列 04：Deep Agents Runtime 与 LangGraph 持久化边界

> 当前范围声明：本文保留完整架构设计作为方法论参考；当前 POC 采用 LangChain Deep Agents，不以实现生产级自研基础设施为目标。

## 1. Executor 和 Agent 的边界

Executor 不负责决定研究观点，它负责可靠地运行已经通过 Compiler 校验的 Plan。

它必须解决：
- Run / Track / Node 状态；
- 依赖调度和并发上限；
- 全局与局部预算；
- Retry、Timeout、Backoff 和 Cancel；
- Checkpoint、幂等和恢复；
- Partial Result 和 Unresolved；
- 实时事件、Trace 和报告版本；
- Provider Worker 与应用控制面的状态协调。

不能把模型会话本身当作 Runtime。模型响应只是一次执行输入/输出；运行状态属于应用。

## 2. Run State 与 Node State

建议分开管理 Run、Track 和 Node。

### Run State

- CREATED
- PREFLIGHT
- CLARIFICATION_REQUIRED
- PLAN_REVIEW
- QUEUED
- RUNNING
- PAUSING
- PAUSED
- CANCELLING
- CANCELLED
- NEEDS_REVIEW
- PARTIAL
- BUDGET_EXHAUSTED
- COMPLETED
- FAILED

### Track / Node State

- PENDING
- READY
- RUNNING
- WAITING_TOOL
- WAITING_HUMAN
- RETRY_WAIT
- PAUSE_REQUESTED
- SUCCEEDED
- PARTIAL
- FAILED
- CANCELLED
- SKIPPED

Run 完成不代表每个节点都必须成功。可选节点失败且不影响必要覆盖时可以完成；关键节点缺失时只能 PARTIAL、NEEDS_REVIEW 或 FAILED。

## 3. Event-sourced Control Plane

每次状态变化和控制操作都追加 Run Event：

~~~json
{
  "event_id": "evt_001",
  "run_id": "run_001",
  "sequence": 42,
  "occurred_at": "2026-12-26T10:30:00Z",
  "event_type": "node.succeeded",
  "plan_version": 3,
  "track_id": "track_financials",
  "node_id": "query_facts",
  "attempt": 1,
  "input_hash": "sha256:...",
  "output_artifact_ids": ["artifact_001"],
  "budget_delta": {
    "tool_calls": 1,
    "tokens": 0,
    "cost_usd": 0
  },
  "reason_code": null
}
~~~

Event Stream 是活动历史和审计依据；当前 State 可作为投影缓存。需要单调递增 Sequence 和条件写入，避免两个 Worker 同时覆盖状态。

Run Event 应记录活动、状态和工件引用，不记录模型隐藏思维过程。

## 4. Checkpoint 与幂等

每个可恢复边界必须持久化：
- Node ID、Attempt、Input Hash；
- Plan / Registry / Schema Version；
- 已完成 Tool Call IDs；
- 输出 Artifact IDs；
- 已消耗预算；
- 运行状态和失败分类。

**幂等键示例：**

run_id + plan_version + node_id + input_hash + method_version

相同幂等键再次执行时：
- 如果成功 Artifact 已存在且所有依赖版本一致，复用结果；
- 若结果不完整，按 Failure Policy 恢复；
- 如果输入 Hash 或 Registry Version 变化，视为新执行。

外部 API 调用无法保证 exactly-once；应以幂等请求键、结果去重和状态条件更新实现 effectively-once 的业务效果。

## 5. Retry / Timeout / Backoff

失败要分类，不是所有错误都重试：

| Failure | 处理 |
|---|---|
| 429 / Rate Limit | 按 Provider Retry-After、指数退避和抖动重试 |
| 5xx / 网络错误 | 有限重试，超过上限转 Partial / Failed |
| Schema Validation | 允许一次受控修复；重复失败则停止 |
| Permission Denied | 不重试，不得绕过 ACL |
| License Denied | 不重试，改用授权来源或暂停 |
| No Results | 不是技术错误，交由 Gap / Stop Policy 判断 |
| Worker Stalled | 根据进度和依赖判定取消、重派或部分交付 |
| Budget Exhausted | 停止新任务，优先交付已验证结果 |
| User Cancel | 尽可能取消执行中的 Provider / Tool 请求并持久化状态 |

Retry 必须消耗预算；不能让每个 Worker 都有单独的重试上限，导致全局任务无限膨胀。

## 6. Pause / Resume / Cancel / Steer

### Pause

- 拒绝调度新 Node；
- 给运行中的 Worker 发取消/中断信号；
- 在安全检查点保存结果；
- 标记 PAUSED；
- 不丢弃已经完成的 Artifact。

### Resume

- 检查 Source / Tool / Credential 是否仍有效；
- 读取最新有效 Checkpoint；
- 根据依赖和 Input Hash 重建 Ready Queue；
- 只执行可运行节点。

### Cancel

- 停止创建新工作；
- 尽力中止可取消的 API / Worker；
- 保存部分结果和未完成原因；
- 标记 CANCELLED。

### Steer

用户添加公司、来源或反方问题时，先创建新的 Plan Revision，再编译增量 DAG。Steering 命令必须执行 ACL、License、预算和输入范围验证。

## 7. 全局预算控制

预算至少分为：

- Model Tokens / API Cost；
- Search Requests；
- Tool Calls；
- Document Reads / Page Fetches；
- Unique Documents；
- Worker Steps；
- Parallel Concurrency；
- Wall Time；
- Retry Budget。

Budget Controller 在派发工作前做预留，在完成后结算，失败时释放未消耗额度。并发 Worker 不能各自读取同一份旧余额后超额运行；预留必须使用原子条件更新。

可设置重要性优先级：
1. 必答 Track 和关键 Claim；
2. 数字和来源验证；
3. 高影响反证；
4. 可选背景研究；
5. 报告格式润色和非必要附录。

## 8. S3 + DuckDB 的参考部署

### S3 数据布局

~~~text
s3://research/
  raw/{source_id}/{document_id}/{version}/
  normalized/{document_id}/{parser_version}/
  evidence/{run_id}/{evidence_id}.json
  artifacts/{run_id}/{artifact_id}/
  checkpoints/{run_id}/{plan_version}/{node_id}/
  traces/{run_id}/events/
  reports/{run_id}/{report_version}/
  manifests/{run_id}/{report_version}.json
~~~

S3 适合存不可变文件、Evidence、Checkpoint Snapshot、Trace 和报告工件；不要把多 Worker 的可变 Run State 当成普通对象覆盖写入。

### Control Store

Run、Node 状态、预算预留、事件 Sequence、幂等键和审批记录应放在支持事务/条件写入的控制面存储，例如 DynamoDB 或 PostgreSQL。POC 可以用 Postgres；若选择 DynamoDB，需要设计 Partition Key、条件更新和 Query 模式。

### DuckDB

DuckDB 适合：
- 只读 Parquet / 财务数据；
- 指标计算和方差分解；
- Peer Normalization；
- 历史时间序列和估值输入；
- 生成 SQL Trace。

不要让并发 Agent 同时写一个共享 DuckDB 文件作为任务锁或 Run State。把写入集中在 Ingestion / Materialization Service；研究 Worker 使用只读快照和受控查询接口。

## 9. Provider Worker 的生命周期

Provider Adapter 将平台 Worker 转为具体 Provider 请求：
- 开始执行；
- 输出流事件；
- Tool Call / Function Call 由应用服务端执行；
- 接收结果或中断；
- 恢复异步任务；
- 将 Provider Response 转成标准 WorkerResult。

平台只依赖统一接口，不依赖特定模型的 Response ID 作为唯一事实标识。

## 10. Partial Result 不是错误报告

Partial Report 要说明：
- 完成了哪些 Track；
- 哪些 Evidence 和 Claim 已验证；
- 哪些节点未运行、失败、被取消或超预算；
- 是否缺少强制来源；
- 未完成内容是否可能改变主结论；
- 当前结论适用范围和限制。

“来源未搜索”“来源无权访问”“来源不可用”“搜索后没有结果”必须区分。

## 11. Durable Runtime 的验收

- 进程重启后能从 Checkpoint 继续；
- 重放 Event 不会重复创建业务结果；
- 同一 Node / Input Hash 不会重复消耗昂贵执行；
- Pause / Cancel 可以阻止新工作；
- Worker 卡住不阻塞其他 Track；
- Budget 不能因并发竞态超支；
- Partial Report 不会将未完成描述为不存在；
- 变更 Plan 不覆盖旧版本；
- 任何结论都能找到 Evidence / Metric Trace / Node Trace。

## Deep Agents 落地方式：复用 Harness 和 LangGraph，不自建 Executor

当前 POC 不实现本篇中的完整状态机、Event Store、分布式 Scheduler 或预算事务服务。它们是面向生产级平台的设计议题，不是验证研究方法的前置条件。

优先复用：
- Deep Agents：Agent Loop、Subagents、Skills、虚拟文件系统、上下文管理和 Middleware；
- LangGraph：Thread State、Checkpoint、Streaming、Interrupt 和恢复；
- LangSmith：运行 Trace、失败诊断和实验对比；
- S3 / DuckDB：保存来源文件、研究工件和执行确定性金融查询。

仍需在业务层明确的事项：
- As-of、ACL、License、数据范围和工具权限；
- Evidence / Claim / Metric Trace 的格式与权威性；
- 预算上限和 POC 停止条件；
- 结果部分完成时如何披露缺口；
- 关键结论的人工审阅门槛。

不要混淆 Thread Checkpoint 和研究档案：Checkpoint 用来恢复 Agent 的图状态；研究 Evidence、财务 Fact 和最终报告应保存为独立、可复核的工件。官方 Checkpointer 文档说明其保存图状态，并支持中断、恢复、时间回溯和容错；这并不会自动定义金融领域的 Evidence 数据模型。参考：[LangGraph Checkpointers](https://docs.langchain.com/oss/javascript/langgraph/checkpointers)。

本篇其余状态机与存储细节保留为未来复杂化时的参考设计，不应作为当前 checklist 的代码任务。

## 参考

- [LangGraph Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
- [LangGraph Fault Tolerance](https://docs.langchain.com/oss/python/langgraph/fault-tolerance)
- [OpenAI Responses Background Mode](https://developers.openai.com/api/docs/guides/background)
- [Google Gemini Deep Research Agent](https://docs.cloud.google.com/gemini/platform/agents/google/deep-research)
