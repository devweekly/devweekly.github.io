# Deep Research 轻量 POC 工作区

本目录用于保存 Deep Research 的**实验方案、运行记录、Trace 导出、评分表和研究结论**。本阶段不把它当成生产级软件项目，也不以开发代码为目标。

## 框架基线

- **Agent Harness：** LangChain Deep Agents SDK。
- **Runtime：** 使用 Deep Agents 底层的 LangGraph 能力；POC 不自建 Scheduler、Event Store 或 Checkpoint Service。
- **Models / Tools：** 通过 LangChain 模型与工具接口接入；外部系统优先考虑现成 MCP Server。
- **Observability / Evaluation：** LangSmith Trace、Dataset、Experiment。
- **Research Data：** S3 保存文件与工件，DuckDB 提供只读查询和确定性金融计算。

## 实验组织

建议按实验编号保存材料：

~~~text
poc/
  README.md
  00-scenario/
    research-question.md
    source-inventory.md
    ground-truth.md
  README.md
  method-catalog.md
  routing-policy.md
  research-scope-template.md
  prompts/
    supervisor.md
    subagent-roles.md
  experiment-matrix.md
  evaluation-rubric.md
  skills/
    filings-research/SKILL.md
    financial-metrics-review/SKILL.md
    evidence-and-contradiction-review/SKILL.md
  recipes/
    earnings-review.md
    peer-comparison.md
  results/
    run-log.md
    comparison.md

../decisions/
  ADR-001-deep-agents-as-primary-harness.md
  ADR-002-no-custom-runtime-or-compiler-for-poc.md
~~~

上面是建议的材料结构。当前已提供 [Method Catalog](./method-catalog.md)、[Routing Policy](./routing-policy.md)、[Supervisor Prompt](./prompts/supervisor.md)、[Subagent 角色 Prompt](./prompts/subagent-roles.md)、[三项 Skills](./skills/README.md)、[Earnings Review Recipe](./recipes/earnings-review.md)、[Peer Comparison Recipe](./recipes/peer-comparison.md)、[实验矩阵](./experiment-matrix.md)、[评估 Rubric](./evaluation-rubric.md) 和 [Scenario Scope 模板](./research-scope-template.md)；运行结果尚待实际 POC 后填写。架构决策见 [ADR-001](../decisions/ADR-001-deep-agents-as-primary-harness.md) 和 [ADR-002](../decisions/ADR-002-no-custom-runtime-or-compiler-for-poc.md)。每个实验只保存足以复现和审阅的输入、模型/工具配置、预算、Trace、结果和人工评价。

## 版本与能力注意\n\nDeep Agents 官方当前 Skills 文档要求 deepagents >= 1.7.0。实际 POC 开始时记录 SDK、LangChain、LangGraph 和模型集成的版本；不要依赖未经核对的示例版本。第一轮 Skill 只使用 Markdown 指令和参考资料，不使用 Skill 内嵌脚本或自定义 Skill Tools。\n\n## 运行原则

1. 先固定一个小型金融研究问题和同一组来源。
2. 先跑 Single Agent Baseline，再逐步增加 Skill、固定 Subagents 和动态委派。
3. 每次只改变一个主要变量；尽量固定模型、工具、输入和预算。
4. 用 LangSmith Trace 观察执行过程，用人工核对和明确 Rubric 评价研究质量。
5. 任何涉及财务数值的结果，都用 DuckDB 或其他确定性计算方式复核。
6. POC 中工具默认只读；As-of、来源许可和数据范围由工具/数据访问层强制约束。
7. 不要把 Thread Memory、文件系统或 Agent 输出当作金融 Evidence 的权威来源。

## 旧实验代码说明

此前目录中可能存在早期探索性代码或接口草稿。它们不是当前目标架构的强制组成，也不代表已经完成可用系统。本轮不继续扩展自建 Registry、Compiler、Executor 或 Provider Adapter；除非 POC 证据明确表明 Deep Agents 的已有能力无法覆盖某个需求，否则不新增业务代码。
