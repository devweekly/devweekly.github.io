---
author: SW
pubDatetime: 2026-12-09T00:00:00Z
modDatetime: 2026-12-09T00:00:00Z
title: "ReAct 到底是什么？从 Thought-Action-Observation 到现代 Agent Runtime"
featured: false
draft: false
tags:
  - AI
  - LLM
  - Agent
  - Agent Architecture
  - ReAct
  - Tool Calling
  - AI Architecture
  - Agent Engineering
description: "从 ReAct 原始论文出发，梳理 Reflexion、LATS、结构化工具调用和 Agent Runtime 的演进，分析 2026 年 ReAct 的实际价值、业界实现，以及 2027 年之后值得保留的工程思想。"
---

# ReAct 到底是什么？从 Thought-Action-Observation 到现代 Agent Runtime

**研究截止日期：2026 年 12 月 9 日**

ReAct（Reasoning + Acting）是语言模型与外部环境交互的一种模式。它把模型的判断、工具执行和结果反馈放进同一个循环：模型先根据手头的信息决定下一步，Runtime 执行动作，再把实际结果交还给模型。

这件事听起来简单，却改变了 LLM 应用的工作方式。模型不必在第一次回答时就猜出全部事实，也不必拿到一个工具结果就停止。它可以查数据、发现缺口、继续查询，直到有足够证据回答问题，或明确说明任务无法完成。

到了 2026 年，ReAct 的原始 Prompt 写法已经不是生产系统的主流实现。结构化 Tool Calling、Agent SDK、图编排和托管 Runtime 接过了工具执行、状态保存、重试与任务控制。但底层的决策闭环仍然存在。

## 1. ReAct 解决的是什么问题？

假设用户问：

> 某只基金今天为什么下跌？主要风险敞口来自哪里？

模型如果只依赖上下文和训练知识，只能给出一般性的解释。它看不到当前持仓、当日行情和最新风险因子暴露。即使模型推理得再完整，也无法凭空获得这些数据。

给模型一个查询工具也不够。它需要判断先查持仓还是损益，查询结果是否完整，时间口径是否一致，以及是否还要进一步拆解行业、久期或汇率贡献。

ReAct 把这个过程连了起来：

![ReAct 的决策与执行闭环](/diagrams/react-agent-loop/react-loop.svg)

*图：模型根据当前观察决定下一步，工具执行结果再回到模型。可[单独打开 SVG](/diagrams/react-agent-loop/react-loop.svg)或[查看 HTML 版](/diagrams/react-agent-loop/react-loop.html)。*

以基金风险分析为例，模型可以先查询组合持仓，再获取当日损益贡献。如果贡献无法解释组合变化，就继续查询行业或因子风险。数据缺失时补查；快照时间不一致时先处理口径问题。证据足够后再组织结论。

**关键不在于模型写了多少 Thought，而在于它会根据真实的 Observation 改变下一步 Action。**

### 原始论文

Shunyu Yao 等人在 2022 年提交了论文 [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629)，论文发表于 ICLR 2023。

论文在问答和事实验证任务中使用 Wikipedia API，在 ALFWorld 和 WebShop 等交互式环境中让模型执行动作并读取环境反馈。它展示了两种能力的互补：推理帮助模型选择动作，环境返回的结果则能纠正模型原先的判断。

原始实验会把 Thought、Action 和 Observation 以文本形式放在同一条轨迹里。Thought 是当时的提示方式，不是今天实现 Agent 的硬性接口，更不意味着生产环境必须向用户公开完整的内部推理。

## 2. ReAct 不等于 Tool Calling，也不等于 Agent

几个概念经常被混用，实际解决的问题并不相同。

| 概念 | 解决的问题 | 与 ReAct 的关系 |
| --- | --- | --- |
| Chain-of-Thought | 组织模型内部的多步推理 | 可以用于决策，但本身不执行外部动作 |
| Tool Calling | 以结构化方式提出工具请求 | 是 ReAct 中 Action 的一种实现 |
| ReAct | 根据观察决定动作，并根据执行结果继续决策 | 一种交互与控制模式 |
| Workflow | 按预定规则组织步骤和分支 | 可以承载 ReAct，也可以完全不使用模型决策 |
| Agent Runtime | 运行模型循环、工具和任务状态 | 为 ReAct 提供工程执行环境 |

一次 Function Calling 只代表模型发出了一次工具请求。只有当工具结果返回后，模型还能基于结果决定继续调用、改变路线或结束任务，才形成完整的 ReAct 闭环。

同样，一个 Agent 也不一定需要 ReAct。如果下一步完全由固定业务规则决定，用普通代码或 Workflow 执行更简单，也更容易验证。

## 3. 这几年的变化：从单条轨迹到完整运行时

ReAct 之后的研究并不是一条简单的替代关系。不同工作分别补足了单路径循环的局限。

| 时间 | 代表性工作 | 带来的变化 |
| --- | --- | --- |
| 2022—2023 | ReAct、Toolformer、Function Calling | 把外部工具和环境反馈引入模型决策；工具调用逐渐从文本约定转成结构化接口 |
| 2023 | Reflexion | 在执行结果之外加入失败总结和跨尝试记忆 |
| 2023—2024 | Plan-and-Solve、LATS | 引入任务分解、多路径探索和回溯 |
| 2024—2025 | LangGraph 等编排框架 | 将模型循环与确定性节点、状态持久化和故障恢复结合 |
| 2026 | Agents SDK、ADK、托管 Agent Runtime | 工具调度、Session、Checkpoint、Trace、Sandbox 和任务生命周期逐渐成为平台能力 |

### Reflexion：失败结果要能影响下一次尝试

[Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366) 在行动循环上增加自我评估、语言反馈和情节记忆。Agent 不只读取当前错误，也会尝试总结失败原因，为后续尝试提供线索。

对编程 Agent 来说，测试失败后记录“异步边界没有处理”可能比把整段错误日志重新塞进上下文更有用。不过，模型的反思不一定正确。编译器、测试框架、数据库约束和业务校验提供的反馈，通常比模型自我评价更可靠。

### 计划与搜索：不必永远沿一条路走到底

Plan-and-Solve 一类方法强调先拆分任务，再逐步执行。它适合步骤较多、子任务边界清楚的工作，但计划需要随着新观察更新，不能把它当作固定不变的流程。

[LATS（Language Agent Tree Search）](https://arxiv.org/abs/2310.04406) 则把树搜索引入语言 Agent，在多个候选行动路径之间探索、评估和回溯。论文发表于 ICML 2024。它缓解了 ReAct 单路径执行容易走进死胡同的问题，代价是更多模型调用、工具执行和状态管理。

这几种模式并不冲突。一个 Agent 可以先制定计划，在每个步骤中使用 ReAct；失败后参考 Reflexion 的记录；遇到高价值且可验证的决策，再有限地探索其他路径。

## 4. 2026 年的业界实现：循环已经藏进 Runtime

截至 2026 年 12 月，几套主流框架都提供了 ReAct 式循环或相关的运行时能力，但它们的抽象层次不同。

**OpenAI：把循环封装进 API 和 Agents SDK。**

Responses API 的工具调用流程是：模型返回结构化调用请求，应用程序执行工具，再把结果交回模型。这个往返可以重复多轮，直到模型给出最终响应或继续请求工具。Agents SDK 的 Runner 又在此基础上管理工具调用、Agent Handoff、Session、Guardrail 和 Trace。

参考：[Function Calling](https://developers.openai.com/api/docs/guides/function-calling)、[Agents SDK](https://developers.openai.com/api/docs/guides/agents/sdk)、[Running Agents](https://developers.openai.com/api/docs/guides/agents/running-agents)。

**LangGraph：让确定性步骤和 Agent 步骤出现在同一张图里。**

LangGraph 可以把普通代码节点、条件分支和 LLM 驱动的 Agent 节点组合起来。Checkpoint 用于保存图状态，支持中断后恢复、人工介入和执行轨迹检查。它的价值不是把所有东西都交给模型，而是让开发者明确哪些步骤必须按业务规则执行，哪些步骤需要模型判断。

参考：[LangGraph Overview](https://docs.langchain.com/oss/python/langgraph/overview)、[Checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers)。

**Google ADK：以事件循环运行 Agent 和工作流。**

ADK 的 Runner 消费 Agent 产生的事件，处理工具调用和状态变化，再推动执行继续。它也提供 Sequential、Parallel 和 Loop 等 Workflow 模式。模型驱动的循环与预先定义的步骤可以放在同一套运行时中。

参考：[ADK Event Loop](https://adk.dev/runtime/event-loop/)、[Workflow Patterns](https://adk.dev/workflows/patterns/)。

**Anthropic：把 Agent Harness 和执行环境一并托管。**

Claude Managed Agents 提供 Agent、Environment、Session 和 Events 等抽象。开发者配置模型、工具、MCP Server 和 Skills，由托管或自建的 Sandbox 执行文件操作、命令和 Web 工具；任务可以持续运行，并通过事件流接收状态变化。它面向分钟或小时级的长任务，不只是一次模型请求。

截至研究截止日期，该产品仍标记为 Beta。官方文档也注明其托管 Session 不符合 Zero Data Retention 和 HIPAA BAA 的适用条件；对受监管场景，这些限制比是否支持 ReAct 循环更值得先看。

参考：[Claude Managed Agents Overview](https://platform.claude.com/docs/en/managed-agents/overview)。

**MCP：解决工具如何被发现和调用，不负责整个 Agent 的控制。**

MCP 规范定义了服务端如何列出工具、声明输入 Schema，以及处理工具调用。它没有替应用决定任务计划、预算、重试策略、停止条件或业务授权。工具协议和 Agent Runtime 是两个不同层次。

参考：[MCP Tools Specification](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/server/tools.mdx)。

这些产品不都把自己称为 ReAct Framework，也没有必要这么称呼。它们的共同点是：模型可以提出动作，运行时负责执行并返回结果，再由模型决定后续处理。

## 5. ReAct 在 2026 年还有用吗？

有用的是控制思想，不是早期的文本模板。

早期示例经常让模型输出：

~~~text
Thought: 需要查询最新信息。
Action: search[产品价格]
Observation: 搜索结果……
Thought: 信息足够。
Final Answer: ……
~~~

这种写法适合解释概念或做小实验。生产系统不应该依赖解析自然语言中的 Action 字段来执行工具。现在通常由模型返回结构化 Tool Call，Runtime 根据 Schema 找到工具、校验参数、执行调用，再把 Observation 交回模型。

| 原始 ReAct 术语 | 现在常见的实现 |
| --- | --- |
| Thought | 模型内部决策、状态判断或简短决策摘要 |
| Action | Function Call、MCP Tool、代码执行或 Agent Handoff |
| Observation | 工具结果、错误、业务状态变化和验证结果 |
| Scratchpad | 受控的任务上下文与状态 |
| Stop | 完成条件、预算边界和 Runtime 的终止状态 |

不应把完整的 Thought 文本当作接口，也不应把它当作审计证据。更有用的执行记录是：模型请求了什么工具、传入了什么参数、调用者是谁、策略判定是什么、工具实际返回了什么，以及任务为什么结束。

因此，判断系统是否采用 ReAct，不要看日志里有没有 Thought 这一行。要看模型是否能依据真实执行结果调整后续动作。

## 6. 生产环境里，ReAct 应该放在哪里？

生产 Agent 不能只有模型和一组工具。至少要划清模型、运行时、策略和业务系统的边界。

![生产 Agent 中模型、Runtime、Policy 与业务工具的关系](/diagrams/react-agent-loop/runtime-boundaries.svg)

*图：模型提出工具请求，Runtime 执行循环和状态管理，Policy 独立判断权限，业务系统执行实际操作。可[单独打开 SVG](/diagrams/react-agent-loop/runtime-boundaries.svg)或[查看 HTML 版](/diagrams/react-agent-loop/runtime-boundaries.html)。*

模型负责判断下一步应该做什么，但不负责决定自己是否有权限。Runtime 校验工具和参数，Policy 根据调用主体与业务规则做授权，工具服务执行操作。结果再进入任务状态，供下一轮决策使用。

一个简化的循环可以写成这样：

~~~python
async def run_agent(task, principal):
    state = TaskState(task)

    for step in range(MAX_STEPS):
        decision = await model.next(
            state=state.context(),
            tools=tool_registry.for_state(state),
        )

        if decision.is_final:
            return validate_answer(decision, state)

        tool = tool_registry.require(decision.name)
        tool.validate(decision.arguments)
        policy.authorize(principal, tool, decision.arguments)

        result = await tool.execute(
            decision.arguments,
            idempotency_key=state.key_for(step),
        )
        state.add_observation(tool.name, result)
        await checkpoint.save(state)

    return state.finish("step_limit_exceeded")
~~~

代码只保留了关键路径：模型提出动作，Runtime 校验参数和权限，工具执行后返回结果，状态保存，再进入下一轮。真实实现还需要处理超时、重试分类、取消、异常隔离、并行调用和审计；这些属于 Runtime 和业务服务的职责，不应塞进 Prompt。

有几条边界尤其重要：

- **数据权限不能由模型决定。** 查询工具返回什么数据，必须受当前主体的 Entitlement 约束。模型认为某张表“可能有用”，不是扩大访问范围的理由。
- **写操作不能靠模型自我批准。** 创建、修改或提交业务状态，必须由 Policy 和业务服务执行独立校验。高风险操作才进入明确的审批流程，不要把每一步工具调用都变成人工确认。
- **重试不能重复产生副作用。** 对写操作使用幂等键，并保存请求状态。网络超时不代表业务操作一定失败。
- **Observation 要能验证。** 查询结果要包含必要的状态、时间和来源；代码修改要看测试结果；业务操作要看服务端回执。
- **循环必须有硬边界。** 最大步骤数、预算、超时和终止状态由 Runtime 管理。预算耗尽应当返回预算耗尽，而不是伪装成任务成功。

最后一点常被忽略：对话历史不等于任务状态。长任务需要单独保存已完成步骤、当前状态、执行结果、重试次数和检查点。历史消息可以压缩，已经执行的写操作和任务进度不能靠模型“回忆”。

## 7. 哪些任务适合 ReAct，哪些不适合？

| 场景 | 更合适的方式 | 原因 |
| --- | --- | --- |
| 简单问答、摘要、改写 | 单次模型调用 | 没有必要启动执行循环 |
| 固定审批、批量同步、规则计算 | Workflow / 普通服务 | 步骤和规则明确，确定性更重要 |
| 动态研究、复杂检索 | ReAct | 下一次搜索取决于当前证据 |
| 编码、调试、运行测试 | ReAct + 外部验证 | 修改后需要根据编译和测试结果继续处理 |
| 高风险写操作 | Workflow + Policy Gate | 模型可以提议动作，不能自行授予权限 |
| 高价值、需要比较多个方案的任务 | ReAct + 有限搜索 | 有回溯价值，但必须控制额外执行成本 |

不要把所有业务步骤都包进 Agent Loop。固定流程交给代码，只有需要根据当前观察选择后续动作的地方才交给模型。这样通常更快、更容易测试，也更容易解释。

## 8. 2027 年以后，ReAct 会怎样？

下面是基于当前产品和研究方向的判断，不是已发生的事实。

**显式 ReAct Prompt 会逐渐退到幕后。** 模型通过结构化接口发起工具调用，SDK 或托管 Runtime 负责循环、工具执行和终止条件。开发者可能不再写 ReAct Prompt，但系统还在运行同样的闭环。

**执行会更并行，也更程序化。** 多个互不依赖的查询可以并发执行；确定性的数据处理可以交给代码或工作流；只有需要模型判断的节点才返回模型。Runtime 必须处理依赖、部分失败和结果合并。

**长任务会围绕持久化状态运行。** Agent 可能暂停、等待外部事件、恢复执行，甚至跨执行环境运行。此时任务状态、检查点、资源隔离和结果交付与模型推理同样重要。

**复杂任务会混合多种控制方式。** 单路径 ReAct 适合成本敏感的日常任务；Workflow 管理确定性流程；有限搜索用于值得额外计算的分支；外部评估负责判断结果是否通过。

**企业治理不会自动消失。** 更强的模型不等于更大的工具权限。身份、Entitlement、Policy、审计、幂等和业务审批仍然由独立系统负责。

ReAct 这个名称将来可能不再常见，但只要模型还要操作外部系统，就必须处理“提出动作、执行动作、确认结果、决定下一步”这几个环节。它不会因为推理模型变强而失去意义。

## 9. 学 ReAct，应该学到什么？

先把 Thought–Action–Observation 的闭环弄明白，再学习结构化 Tool Calling。之后重点看 Agent Runtime：状态管理、Checkpoint、Timeout、Retry、Interrupt、Trace，以及 Workflow 与 Agent 如何组合。

最值得带走的不是某种 Prompt 格式，而是这条工程原则：

> **模型只负责提出下一步。动作由系统执行，结果由环境确认，后续决策依据真实结果。**

这既是 ReAct 在 2026 年仍然有用的原因，也是它进入下一代 Agent Runtime 后仍会保留下来的部分。

## 参考资料

### 原始论文与研究

1. [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) — Shunyu Yao et al.；ICLR 2023。
2. [Toolformer: Language Models Can Teach Themselves to Use Tools](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d842425e4bf79ba039352da0f658a906-Abstract-Conference.html) — NeurIPS 2023。
3. [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366) — 2023。
4. [Plan-and-Solve Prompting](https://arxiv.org/abs/2305.04091) — 2023。
5. [Language Agent Tree Search](https://arxiv.org/abs/2310.04406) — ICML 2024。

### 框架与产品文档

6. [OpenAI Function Calling](https://developers.openai.com/api/docs/guides/function-calling)。
7. [OpenAI Agents SDK](https://developers.openai.com/api/docs/guides/agents/sdk)。
8. [OpenAI Running Agents](https://developers.openai.com/api/docs/guides/agents/running-agents)。
9. [OpenAI Evaluate Agent Workflows](https://developers.openai.com/api/docs/guides/agent-evals)。
10. [LangGraph Overview](https://docs.langchain.com/oss/python/langgraph/overview)。
11. [LangGraph Checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers)。
12. [Google ADK Runtime Event Loop](https://adk.dev/runtime/event-loop/)。
13. [Google ADK Workflow Patterns](https://adk.dev/workflows/patterns/)。
14. [Claude Managed Agents Overview](https://platform.claude.com/docs/en/managed-agents/overview)。
15. [MCP Tools Specification](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/server/tools.mdx)。

*研究与产品状态以 2026 年 12 月 9 日可查阅的论文和官方文档为准。文中对 2027 年及之后的描述属于趋势判断。*
