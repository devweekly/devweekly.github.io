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
  01-single-agent/
    configuration-notes.md
    run-log.md
    evaluation.md
  02-skills/
    skill-catalog.md
    prompt-vs-skill-comparison.md
  03-subagents/
    experiment-matrix.md
    run-log.md
    findings.md
  04-evidence-and-data/
    evidence-checklist.md
    numeric-validation.md
  05-evaluation/
    experiment-matrix.md
    evaluation-rubric.md
    results.md
  research-scope-template.md

../decisions/
  ADR-001-deep-agents-as-primary-harness.md
  ADR-002-no-custom-runtime-or-compiler-for-poc.md
~~~

上面是建议的材料结构。当前已提供 [实验矩阵](./experiment-matrix.md)、[评估 Rubric](./evaluation-rubric.md) 和 [Scenario Scope 模板](./research-scope-template.md)；运行结果尚待实际 POC 后填写。架构决策见 [ADR-001](../decisions/ADR-001-deep-agents-as-primary-harness.md) 和 [ADR-002](../decisions/ADR-002-no-custom-runtime-or-compiler-for-poc.md)。每个实验只保存足以复现和审阅的输入、模型/工具配置、预算、Trace、结果和人工评价。

## 运行原则

1. 先固定一个小型金融研究问题和同一组来源。
2. 先跑 Single Agent Baseline，再逐步增加 Skill、固定 Subagents 和动态委派。
3. 每次只改变一个主要变量；尽量固定模型、工具、输入和预算。
4. 用 LangSmith Trace 观察执行过程，用人工核对和明确 Rubric 评价研究质量。
5. 任何涉及财务数值的结果，都用 DuckDB 或其他确定性计算方式复核。
6. POC 中工具默认只读；As-of、来源许可和数据范围由工具/数据访问层强制约束。
7. 不要把 Thread Memory、文件系统或 Agent 输出当作金融 Evidence 的权威来源。

## 旧实验代码说明

此前目录中可能存在早期探索性代码或接口草稿。它们不是当前目标架构的强制组成，也不代表已经完成可用系统。本轮不继续扩展自建 Registry、Compiler、Executor 或 Provider Adapter；除非 POC 证据明确表明 Deep Agents 的已有能力无法覆盖某个需求，否则不新增业务代码。
