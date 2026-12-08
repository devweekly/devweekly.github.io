---
author: SW
pubDatetime: 2026-12-09T00:00:00Z
modDatetime: 2026-12-09T08:00:00+09:00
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
description: "从 ReAct 原始论文出发，梳理 Reflexion、LATS、结构化工具调用和 Agent Runtime 的演进，分析 2026 年 ReAct 的实际价值、业界实践，以及 2027 年之后值得保留的工程思想。"
---

# ReAct 到底是什么？从 Thought-Action-Observation 到现代 Agent Runtime

**研究截止日期：2026 年 12 月 9 日**

## 摘要

ReAct（Reasoning + Acting）是 2022 年提出、2023 年发表于 ICLR 的一种语言模型交互模式。它把模型的推理和外部行动放进同一个循环：模型判断当前还缺什么信息，选择工具执行，读取环境返回的结果，再决定下一步。它解决的不是“让模型多想几步”，而是让模型可以根据真实环境的反馈修正下一步行动。

这几年，Agent 技术已经发生了明显变化。早期 ReAct 常用 Prompt 要求模型输出 Thought、Action、Observation，再由程序解析 Action。今天的主流实现通常改用结构化 Function Calling 或 Tool Calling，由 Runtime 执行工具、管理状态、处理权限和异常。Plan-and-Execute、Reflexion、LATS 等研究又分别补上了任务分解、失败反馈和多路径搜索。到了 2026 年，OpenAI Agents SDK、LangGraph、Google ADK 和 Anthropic Claude Managed Agents 等产品与框架，已经把循环执行、工具调度、持久化、沙箱、审批和追踪做成了运行时能力。

所以，ReAct 依然有用，但需要区分两个层次：

- **作为 Agent 的基本控制循环，ReAct 仍然重要。** 只要模型需要根据外部结果决定下一步，就离不开“决策—行动—观察—再决策”。
- **作为一套固定的 Prompt 模板，经典 ReAct 已经不是默认实现。** 生产系统不应该依靠解析模型写出的 Action 文本来调工具，也不应该把完整的内部推理文本当成接口或审计记录。

2027 年以后，ReAct 这个名字可能越来越少出现在产品架构图里，但它描述的闭环不会消失。它更可能成为 Agent Runtime 的基础机制，与工作流、状态机、搜索规划、工具协议和策略控制结合在一起。

## 1. ReAct 要解决什么问题？

### 1.1 只推理，不够

假设用户问：

> 某只基金今天为什么下跌？主要风险敞口来自哪里？

一个普通 LLM 可以根据训练数据和已有上下文给出看似合理的分析，但它并不知道用户当前持仓、当天的市场行情、最新风险因子暴露，也无法确认数据是否已经更新。

让模型多生成几段推理文本，并不能补上这些缺失的数据。

### 1.2 只行动，也不够

另一种做法是给模型一个工具，让它直接执行搜索或查询。问题在于，模型可能不知道应该先查什么、查询结果是否足够、是否需要换一个查询条件，也可能拿到一个结果就匆忙结束。

外部工具提供了数据，但不会自动替模型完成目标分解和状态判断。

### 1.3 ReAct：把推理和行动交替起来

ReAct 的核心是把两件事放进一个循环：

1. 模型根据当前任务和已有观察，判断下一步应该做什么。
2. 如果需要外部信息或操作，就发起一个 Action。
3. 环境执行 Action，返回 Observation。
4. 模型将 Observation 纳入当前状态，再决定继续行动还是结束任务。

可以把它概括为：

~~~text
                  ┌──────────────────────────────┐
                  │                              │
                  ▼                              │
用户任务 ──> 模型决策 ──> Action ──> 工具 / 环境
                ▲                       │
                │                       ▼
                └────── Observation <──┘
                │
                └── 满足结束条件？── 是 ──> 最终结果
~~~

这张图表达的是一个闭环，不是要求模型必须输出某种固定文本。

例如，基金风险分析可以这样工作：

| 步骤 | 模型当前要解决的问题 | Action / Observation |
| --- | --- | --- |
| 1 | 需要知道组合当天的实际持仓 | 调用组合持仓查询；返回持仓和数据时间戳 |
| 2 | 需要判断哪些资产对当日损益贡献最大 | 查询价格变化和持仓损益；返回各资产贡献 |
| 3 | 资产贡献不能解释全部变化，需要继续拆解 | 查询行业、久期、汇率或因子风险贡献 |
| 4 | 证据已经足够 | 汇总主要驱动因素、数据来源和未解释部分 |

如果第二步返回的数据缺失，模型应该先补查数据，而不是编造一个解释。如果第三步发现市场数据的时间戳落后于持仓快照，也应该处理时间口径不一致的问题。

这就是 ReAct 的价值：**下一步不是在最初就完全写死，而是由当前观察决定；但每一步行动都必须真的执行，并把结果带回来。**

### 1.4 原始论文做了什么？

Shunyu Yao 等人在 2022 年 10 月提交了论文 [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629)，论文发表于 ICLR 2023。

论文将语言模型的推理轨迹与任务相关动作交替生成。在问答和事实验证任务中，模型通过 Wikipedia API 获取外部信息；在 ALFWorld 和 WebShop 等交互式任务中，模型根据环境返回的状态决定下一步行动。

原始论文有两个重要观察：

- 纯推理容易在缺少外部证据时发生幻觉，并将早期错误带入后续步骤。
- 只有动作、没有适当的目标分解和状态推理，也容易在复杂环境中迷失。

论文的贡献并不是发明了 Tool Calling，而是明确展示了：**推理可以指导行动，行动产生的外部观察又可以反过来修正推理。** 两者应当交替发生，而不是各自独立完成。

需要注意，论文中的 Thought 是当时提示模型显式写出的自然语言推理轨迹。它是研究方法的一部分，不意味着今天的生产系统仍然需要把模型的全部内部推理输出给用户或记录到日志里。

## 2. ReAct 和几个相近概念有什么区别？

ReAct 经常与 Chain-of-Thought、Tool Calling、Agent、Workflow 混在一起讨论。它们解决的是不同层次的问题。

| 概念 | 主要解决的问题 | 是否必然调用外部工具 |
| --- | --- | --- |
| Chain-of-Thought（CoT） | 如何组织多步推理 | 否 |
| Tool Calling | 如何以结构化方式请求外部能力 | 是，但不规定完整任务循环 |
| ReAct | 如何交替进行推理、行动和观察 | 通常是 |
| Workflow | 如何按确定规则编排多个步骤 | 不一定 |
| Agent Runtime | 如何运行 Agent、执行工具、维护状态和控制生命周期 | 通常支持 |
| Multi-Agent | 如何把任务分配给多个 Agent 或专业角色 | 不一定 |

几个容易混淆的地方：

**ReAct 不是 Tool Calling。** Tool Calling 解决的是一次工具请求的表达和执行。ReAct 关心的是工具返回结果之后，模型如何继续判断下一步。一个系统可以支持 Function Calling，却只调用一次工具；这不等于实现了完整的 ReAct 循环。

**ReAct 不是完整的 Agent 架构。** 它没有定义长期记忆、权限、数据隔离、任务调度、失败恢复、预算管理、审计和部署方式。这些能力需要由外围 Runtime 或业务系统提供。

**ReAct 也不是 Workflow。** Workflow 的步骤和分支通常由代码预先定义；ReAct 让模型根据运行时观察选择下一步。生产系统往往需要两者结合，而不是二选一。

一个实用的判断方法是：如果系统的下一步完全由固定业务规则决定，就没有必要为了“Agent 化”而加入 ReAct；如果系统需要根据外部返回结果动态选择后续动作，ReAct 才真正发挥作用。

## 3. ReAct 这几年的演进

ReAct 之后的 Agent 研究并不是沿着一条直线发展，而是在几个方向上补足简单循环的短板：工具选择、计划分解、失败恢复、多路径探索，以及工程运行时。

### 3.1 2022—2023：从 CoT 到 ReAct，再到模型学会使用工具

ReAct 出现之前，Chain-of-Thought 已经展示了让模型显式生成中间推理步骤的效果。但 CoT 主要在模型内部处理问题，不能自行获得最新事实或改变外部环境。

ReAct 把外部工具和环境反馈加入推理过程。它让模型不仅能提出下一步计划，还能执行动作并检查结果。

2023 年的 [Toolformer: Language Models Can Teach Themselves to Use Tools](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d842425e4bf79ba039352da0f658a906-Abstract-Conference.html) 从另一个角度推进了工具使用：模型学习何时调用 API、选择哪个 API、传入什么参数，以及如何利用 API 的结果。它研究的是模型如何获得工具使用能力，不是 ReAct 的另一个同义词。

同一时期，模型平台开始提供 Function Calling 能力。开发者不再需要让模型输出一段包含工具名称和参数的自然语言，再用正则表达式解析，而是可以向模型注册函数定义，让模型返回结构化调用请求，由应用程序执行。

这一步很重要：它把工具调用从 Prompt 约定变成了明确的应用接口。

### 3.2 2023：Reflexion 给循环增加失败反馈和记忆

普通 ReAct 循环在一次任务中可以读取观察并调整动作，但它并没有规定如何利用之前失败的经验。

[Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366) 在 ReAct 一类行动机制之上加入了自我评估、语言反馈和情节记忆。Agent 会根据任务执行结果总结失败原因，并把这些反馈保存下来，为后续尝试提供依据。

它的关键变化是：

- ReAct：看当前观察，决定下一步。
- ReAct + Reflexion：不仅看当前观察，还尝试总结过去失败的原因，并在之后的尝试中使用。

例如，代码 Agent 第一次运行测试失败后，不应该只把报错文本原样塞回上下文。它可以归纳出“修改了错误的模块”“忽略了异步边界”或“测试覆盖了空输入但没有覆盖重复调用”等具体问题，再指导下一次修正。

但 Reflexion 也有边界：模型写下的反思不一定正确。真正有价值的反馈应尽可能来自编译器、测试、数据库校验或业务规则等外部信号，而不是模型自己给自己打分。

### 3.3 2023—2024：从单路径循环走向计划和搜索

简单 ReAct 通常沿着一条轨迹前进：

~~~text
思考 → 行动 → 观察 → 再思考 → 再行动
~~~

一旦早期动作选错，它可能继续在错误路径上消耗资源。它没有天然的回溯机制，也不一定会预先考虑多个替代方案。

之后的研究主要补充两类能力。

**Plan-and-Execute：先制定计划，再逐项执行。**

[Plan-and-Solve Prompting](https://arxiv.org/abs/2305.04091) 等研究强调将复杂任务拆分成子任务，再按计划执行。工程上常见的变化是由 Planner 产生任务清单，Executor 逐项完成，必要时再更新计划。

它适合步骤较多、子任务边界比较清楚的工作，但计划也可能因新观察而过时，所以不能把计划当成不可修改的流程。

**LATS：在多个可能路径之间搜索。**

[Language Agent Tree Search（LATS）](https://arxiv.org/abs/2310.04406) 将 Monte Carlo Tree Search 等搜索思想引入语言 Agent，让模型不只沿一条路径行动，而是探索多个候选路径、评估状态，并利用环境反馈和自我反思调整搜索方向。该工作发表于 ICML 2024。

它解决了单路径 ReAct 不容易回溯的问题，但代价是更多模型调用、工具执行和状态管理。对于一次普通查询，搜索多条路径往往不划算；对于高价值、结果可验证、错误代价较高的任务，额外探索才可能值得。

可以把这几个方向的关系理解为：

| 模式 | 在 ReAct 基础上增加了什么 | 主要代价 |
| --- | --- | --- |
| ReAct | 单路径的决策、行动和观察 | 容易沿错误路径继续 |
| Plan-and-Execute | 显式计划和子任务分解 | 计划可能过时，更新计划需要机制 |
| Reflexion | 失败反馈和跨尝试记忆 | 反思可能不准确，记忆可能污染后续任务 |
| LATS / 搜索式 Agent | 多个候选路径、状态评估和回溯 | 模型调用和执行成本明显增加 |

这些不是互斥的产品类型。一个复杂 Agent 可以先制定计划，执行过程中使用 ReAct，在失败后使用 Reflexion，在关键分支上采用有限搜索。

### 3.4 2024—2025：从 Prompt 技巧走向可编排的 Agent 系统

当 Agent 开始执行更长的任务，单靠一段 System Prompt 和一个工具列表就不够了。

工程上逐渐出现了几个明确的分层：

1. 模型负责理解任务、判断下一步和提出工具请求。
2. Agent Loop 负责把模型调用、工具执行和结果回传串起来。
3. State / Memory 负责保存对话之外的任务状态、执行结果和上下文。
4. Workflow / Graph 负责确定哪些步骤必须按固定顺序发生，哪些分支交由模型决定。
5. Runtime 负责超时、重试、暂停、恢复、权限和资源隔离。
6. Tracing / Evaluation 负责观察执行轨迹，并验证修改是否真的改善了结果。

这些能力并不是 ReAct 论文的一部分，而是把 ReAct 用到真实应用之后逐渐暴露出来的工程要求。

### 3.5 2026：Agent Loop 已经成为运行时能力

截至 2026 年 12 月，多个主流平台都提供了 Agent Loop 或与之等价的运行时机制。

**OpenAI：把工具循环封装进 API 和 Agents SDK。**

Responses API 的 Tool Calling 流程是：将工具定义发送给模型，接收结构化工具调用，应用程序执行工具，将结果返回给模型，然后继续请求，直到模型给出最终结果或继续发起工具调用。这个流程可以重复多轮，并不限定只能调用一次工具。

OpenAI Agents SDK 则将循环封装为 Runner：调用当前 Agent 的模型、检查输出、执行工具调用；如果模型委派给另一个 Agent，就切换到对应角色；如果模型给出最终响应，才结束本轮运行。围绕这个 Loop，SDK 进一步提供 Sessions、Handoffs、Guardrails、Tracing 和人工审批机制。

参考：[OpenAI Function Calling](https://developers.openai.com/api/docs/guides/function-calling)、[Agents SDK](https://developers.openai.com/api/docs/guides/agents/sdk)、[Running Agents](https://developers.openai.com/api/docs/guides/agents/running-agents)。

**LangChain：用图编排确定性节点和 Agent 节点。**

LangChain Agents 提供常见的模型与工具循环的较高层抽象；LangGraph 则是更底层的编排 Runtime，可以把确定性代码节点和 LLM 驱动的 Agent 节点放在同一张图中。其持久化和 Checkpoint 能力支持长时间运行、故障恢复、状态检查以及人工介入。

这意味着开发者可以把“必须发生的步骤”放进确定性节点，只在需要动态判断的位置使用模型，而不是把整个业务流程都交给一个无限循环的 Agent。

参考：[LangGraph Overview](https://docs.langchain.com/oss/python/langgraph/overview)、[LangGraph Checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers)。

**Google：以 Event Loop 和 Workflow 组织 Agent 执行。**

Google Agent Development Kit（ADK）使用 Event Loop 驱动 Agent、工具和回调。Runner 接收 Agent 发出的事件，提交状态变化，再让 Agent 继续执行。ADK 也提供 Sequential、Parallel、Loop 等工作流模式；Loop 可以设置最大迭代次数，并根据检查结果决定是否结束。

参考：[ADK Runtime Event Loop](https://adk.dev/runtime/event-loop/)、[ADK Workflow Patterns](https://adk.dev/workflows/patterns/)。

**Anthropic：把更大一部分 Harness 交给托管运行时。**

Claude Managed Agents 展示了另一种路线：开发者不再自己搭建完整的模型循环和工具执行环境，而是把 Agent、工具、MCP Server、Skills 和运行环境配置交给托管 Harness。Session 可以持续运行，支持文件操作、Bash、Web Search、MCP、事件流和中断控制，面向分钟或小时级的异步任务。

需要注意，Claude Managed Agents 截至本文研究截止日期仍处于 Beta 阶段，数据保留和合规资格也有明确限制，不能把它当成所有企业场景都适用的通用运行环境。

参考：[Claude Managed Agents Overview](https://platform.claude.com/docs/en/managed-agents/overview)。

这些平台的产品定位不完全相同，也不都把自己称为 ReAct Framework。但它们反复出现的底层结构是一致的：模型根据当前状态提出动作，Runtime 执行动作并提交结果，再让模型继续处理。

## 4. 2026 年 12 月，ReAct 还有用吗？

有用，但要把“思想仍然有效”和“老式实现方式仍然值得采用”分开。

### 4.1 依然有效的是闭环

只要 Agent 需要和外部系统交互，就会遇到三个基本问题：

- 当前状态是什么？
- 下一步应该做什么？
- 执行后，环境实际发生了什么变化？

这三个问题构成了 ReAct 的核心。模型越是能够调用数据库、搜索、代码执行环境、浏览器、业务 API 或其他 Agent，越需要有机制把实际结果反馈回来。

即使模型已经具备更强的规划或推理能力，也不能仅凭模型生成的文本判断某个外部动作是否成功。是否写入成功、文件是否生成、测试是否通过、权限是否允许，都必须由相应的外部系统确认。

### 4.2 已经不值得照搬的是早期文本协议

早期常见的 Prompt 大致是这样：

~~~text
Thought: 我需要查询最新信息。
Action: search[最新的产品价格]
Observation: 搜索结果……
Thought: 我已经获得足够的信息。
Final Answer: ……
~~~

这种格式适合解释原理和做小型实验，但生产系统不应该依赖自然语言解析来执行动作。

更合理的接口是结构化工具调用，例如：

~~~json
{
  "type": "function_call",
  "name": "get_portfolio_positions",
  "arguments": {
    "portfolio_id": "P-001",
    "as_of_date": "2026-12-09"
  }
}
~~~

Runtime 对工具名称、参数类型、调用身份和权限进行验证，执行后返回结构化结果。模型再根据结果决定后续动作。

今天的 ReAct 可以这样理解：

| 原始术语 | 现代工程实现 |
| --- | --- |
| Thought | 模型内部推理、任务状态判断或简短决策摘要 |
| Action | 结构化 Tool Call、MCP Tool、代码执行或 Agent Handoff |
| Observation | 工具结果、错误、事件、状态变化或验证结果 |
| Scratchpad | 受控的工作上下文和任务状态 |
| Stop | Runtime 的退出条件、完成判定或预算耗尽状态 |

这里有一个重要变化：模型的内部推理不一定以可读文本暴露出来。以 OpenAI Reasoning Models 为例，内部 reasoning tokens 不会作为原始推理文本通过 API 返回；部分模型支持的是推理摘要。Anthropic 也明确区分原始 Chain-of-Thought 和摘要形式的 Thinking。

因此，**不要把可见的 Thought 文本当成 ReAct 是否成立的判断标准。** 判断标准应该是：模型是否根据真实的执行结果调整下一步，系统是否能可靠地完成、停止或恢复任务。

参考：[OpenAI Reasoning Models](https://developers.openai.com/api/docs/guides/reasoning)、[Anthropic Thinking](https://platform.claude.com/docs/en/build-with-claude/thinking)。

## 5. 2026 年业界实践，值得关注什么？

从主流框架和平台的公开实现来看，今天的生产实践已经不再是“给模型一段 ReAct Prompt，再加几个工具”这么简单。它们主要在解决以下问题。

### 5.1 编程 Agent：把测试结果当成真实 Observation

编程 Agent 是 ReAct 思想非常自然的落地场景：

~~~text
读取代码和项目结构
       ↓
判断应该修改什么
       ↓
编辑文件
       ↓
运行测试 / 类型检查 / Lint
       ↓
读取失败输出
       ↓
定位问题并再次修改
       ↓
重新验证
~~~

这里最有价值的 Observation 通常不是模型自己评价“代码看起来正确”，而是编译器、测试框架和运行环境给出的结果。

这种模式也揭示了 ReAct 的一个重要原则：**行动之后必须有反馈，反馈最好来自独立、可重复的验证机制。**

如果测试没通过，Agent 不能因为自己认为“已经修好”就结束。如果测试通过，也不能据此断定整个系统没有回归，还需要检查测试覆盖范围是否足够。

### 5.2 搜索和研究 Agent：让证据决定下一次检索

研究 Agent 通常需要反复执行：

- 搜索资料；
- 打开页面或论文；
- 提取数据和出处；
- 检查是否还有关键证据缺口；
- 换关键词、换来源或验证冲突；
- 整理结论。

它不是简单的“搜索一次然后总结”。新的搜索动作应当由已经找到的证据和未解决的问题决定。

对研究 Agent 来说，Observation 不应只保留一段网页摘要，至少还要关注来源 URL、发布日期、事件发生日期、数据口径、是否为原始来源，以及内容是否过时。否则，模型可能在错误或过期的信息上不断推理。

### 5.3 企业 Agent：模型负责选择动作，系统负责决定动作能不能执行

这是 ReAct 在企业环境中最容易被误用的地方。

假设一个企业 Agent 可以查询客户数据、读取投资组合、创建工单、修改交易指令或更新主数据。模型可以判断某个动作有助于完成任务，但它不应该负责决定当前用户是否有权执行该动作。

合理的边界应该是：

~~~text
                 Agent Runtime
                       │
用户任务 ──> 模型判断下一步动作
                       │
                 结构化 Tool Call
                       │
              Policy / Authorization
                       │
             参数与业务约束校验
                       │
                Tool Execution
                       │
             结果 / 错误 / 状态变化
                       │
                 更新任务状态
                       │
                   模型继续
~~~

有几个原则不能交给 Prompt：

- **身份和数据权限由系统确认。** Agent 只能访问当前主体被授权的数据，不能因为模型推理认为“需要这些数据”就扩大访问范围。
- **写操作要有独立的策略判定。** 是否可以创建、修改或提交，由业务服务和策略层执行校验。
- **工具结果必须可追溯。** 返回结果要能关联到数据来源、执行身份、时间和请求。
- **重试不能重复产生副作用。** 对可能写入状态的工具，需要幂等键、请求状态和明确的重放策略。
- **高风险动作要有明确的批准边界。** 人工审批应当用于确实需要授权或承担责任的动作，而不是把每一步模型调用都变成手工确认。

ReAct 描述的是决策循环，不是安全模型。MCP、Function Calling 或 Agent Framework 也不会自动替代企业自己的授权、数据 Entitlement 和业务 Policy。

### 5.4 长任务 Agent：对话历史不等于任务状态

当任务持续几十分钟甚至数小时，仅仅把全部历史消息不断追加到 Prompt 里，会遇到上下文膨胀、进程中断、工具超时和恢复困难等问题。

成熟 Runtime 会把任务状态独立保存，例如：

~~~json
{
  "task_id": "task-20261209-001",
  "status": "running",
  "current_step": "validate_results",
  "completed_steps": [
    "load_input",
    "retrieve_records",
    "calculate_exposure"
  ],
  "pending_actions": [],
  "attempt": 2,
  "budget_remaining": 18,
  "last_checkpoint": "checkpoint-004"
}
~~~

这是一个示意结构，不是某个框架的标准 Schema。

会话历史记录模型与用户交流了什么；任务状态则记录工作完成到哪里、哪些结果已经落地、失败后从哪里恢复。这两者不应混为一谈。

LangGraph 的 Checkpoint、Google ADK 的 Session State 和 Anthropic Managed Agents 的持久化 Session，都是围绕这类问题提供的工程能力。

### 5.5 MCP 解决工具连接，不负责 Agent 控制循环

MCP 在 2025—2026 年逐渐成为工具和上下文连接的重要协议。它让客户端可以发现服务端提供的工具，并通过标准化的方式调用工具、传递参数和接收结果。

但 MCP 并没有规定整个 Agent 应该怎样规划任务、何时重试、如何管理预算、何时结束或是否允许一次写操作。它解决的是工具接口和连接问题，不是完整的 Agent Runtime。

可以这样区分：

- MCP：工具如何被发现和调用。
- ReAct：模型如何根据观察决定下一步动作。
- Agent Runtime：模型调用、工具执行、状态管理和任务生命周期怎样运行。
- Policy / Authorization：当前主体是否有权执行这个动作。
- Workflow：哪些步骤必须按确定的业务流程执行。

参考：[MCP Tools Specification](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/server/tools.mdx)。

## 6. 真正值得从 ReAct 学习的，是这些工程原则

### 6.1 把模型决策与动作执行分开

模型应该提出动作，而不是直接获得执行环境的全部权限。

模型负责判断调用哪个工具、使用什么参数；Runtime 负责确认工具是否存在、参数是否符合 Schema、调用者是否有权执行，以及是否需要策略审批。

不要让模型通过 Prompt 决定自己的权限。

### 6.2 工具接口要比 Prompt 更可靠

一个好的工具定义至少需要说明：

- 工具能做什么，不能做什么；
- 每个参数的含义、格式和边界；
- 返回数据的字段和语义；
- 什么情况属于业务失败，什么情况属于系统错误；
- 是否可能产生副作用，是否支持幂等重试。

工具返回的数据也应该尽可能结构化。比如查询结果除了数值，还应带上数据口径、时间戳、来源和状态。让模型从一大段模糊文字中猜测查询是否成功，会增加不必要的错误。

### 6.3 Observation 要可信，不能只依赖模型自评

ReAct 最有价值的部分是外部反馈。编译器、测试框架、数据库约束、风控计算、业务服务和策略引擎提供的结果，通常比模型自己说“我认为已经完成”更适合作为验证依据。

如果任务没有任何可观察的完成信号，Agent 就很难知道自己是否真的完成了目标。

### 6.4 循环一定要有边界

一个 ReAct Loop 至少需要以下控制：

- 最大步骤数或最大执行时长；
- 模型调用和工具执行预算；
- 工具超时和有限重试；
- 重复动作或重复错误检测；
- 明确的完成条件；
- 预算耗尽、权限拒绝和无法继续时的终止状态。

不要只在 Prompt 里写一句“完成任务后停止”。结束条件应当由 Runtime 一起管理。

### 6.5 任务状态必须独立于对话

对话上下文可以被压缩、截断或重新组织。任务状态不能因此丢失。

任务状态应该记录已完成步骤、当前阶段、已产生的制品、失败原因、重试次数、预算、数据版本和检查点。模型可以根据这些状态继续工作，但不应该成为这些数据唯一的存储位置。

### 6.6 评估执行轨迹，而不只是最终答案

最终答案正确，不代表执行过程可靠。需要检查：

- 是否调用了正确的工具；
- 参数是否正确；
- 是否遵守授权和策略；
- 是否遗漏了必要的验证；
- 是否重复调用、陷入循环；
- 工具失败后是否正确恢复；
- 是否在满足条件后及时停止；
- 最终结果是否覆盖了任务要求。

OpenAI 的 Agent Evals 指南也强调从 Trace 入手，检查模型调用、工具调用、Guardrail 和 Handoff，再把实际失败案例转化成可重复的评估用例。

参考：[Evaluate Agent Workflows](https://developers.openai.com/api/docs/guides/agent-evals)。

## 7. 哪些情况下不要使用 ReAct？

ReAct 不是所有 LLM 应用的默认架构。

| 任务类型 | 更合适的方式 | 原因 |
| --- | --- | --- |
| 简单问答、摘要、改写 | 单次模型调用 | 不需要外部交互循环 |
| 固定的企业审批或数据处理流程 | Workflow / State Machine | 流程和规则可预先定义，应由确定性逻辑控制 |
| 数据库批量同步、规则计算 | 传统服务与批处理 | 结果要求确定、可重复，不需要模型逐步决定 |
| 动态研究、复杂检索 | ReAct | 下一步检索取决于当前证据 |
| 编码、调试和测试 | ReAct + 外部验证 | 每次修改都需要根据真实执行结果调整 |
| 高风险写操作 | Workflow + Policy Gate，必要时由 Agent 提议动作 | 不能把执行授权交给模型自行决定 |
| 需要探索多个备选方案的高价值任务 | ReAct + 有限搜索 / 评估 | 单路径决策可能不足，但搜索成本需要控制 |

一个常见的错误是把所有业务步骤都包进 Agent Loop。这样做不但没有提升灵活性，反而让原本确定的流程增加了模型调用、延迟、成本和不可预测分支。

更合理的设计通常是：

**确定性的部分由代码执行，只有需要根据当前观察作出判断的部分才交给 Agent。**

例如，数据处理任务可以固定为“权限检查 → 参数校验 → 查询数据 → 结果格式化”，只在发现数据缺口、异常或冲突时调用 Agent 进行分析和选择补查动作。这样既保留了模型的适应能力，也不会把确定性逻辑变成不必要的自主决策。

## 8. 一个现代 ReAct Loop 应该长什么样？

下面是一个简化的伪代码，用来说明模型、Runtime 和工具之间的职责边界。它不是可以直接部署的完整 Agent 实现。

~~~python
async def run_agent(task, state, principal):
    for step in range(MAX_STEPS):
        decision = await model.decide(
            task=task,
            state=state.to_model_context(),
            tools=tool_registry.available_tools(state),
        )

        if decision.type == "final":
            return await validate_final_result(decision, state)

        if decision.type != "tool_call":
            return AgentResult(
                status="invalid_model_output",
                state=state,
            )

        tool = tool_registry.get(decision.name)

        # Runtime owns validation and authorization.
        tool.validate_arguments(decision.arguments)
        policy.authorize(
            principal=principal,
            tool=tool,
            arguments=decision.arguments,
        )

        # Side-effecting tools should use idempotency keys.
        observation = await tool.execute(
            arguments=decision.arguments,
            idempotency_key=state.idempotency_key(step),
        )

        state.append_observation(
            tool_name=decision.name,
            observation=observation,
        )
        await state.checkpoint()

    return AgentResult(
        status="step_limit_exceeded",
        state=state,
    )
~~~

这里有几个刻意的设计：

1. 模型只能从 Runtime 提供的工具集合中选择工具。
2. 工具参数由 Schema 校验，权限由独立 Policy 判定。
3. 工具执行结果作为 Observation 回到状态中。
4. 每轮结束后保存检查点，避免进程中断后丢失进度。
5. 超过执行预算时返回明确的终止状态，而不是假装任务已经完成。

真实系统还需要处理并行调用、工具超时、重试分类、取消请求、异常隔离、任务恢复、审计记录和输出验证。这些都不是 ReAct Prompt 能解决的。

## 9. 2027 年和将来，ReAct 还会有用吗？

这是一个对未来的判断，不是已经发生的事实。

我认为 **ReAct 的名称可能逐渐退居幕后，但它表达的控制思想会长期存在。** 原因很简单：只要模型要影响外部环境，就需要知道动作是否执行、执行结果是什么，以及接下来是否应该改变计划。

接下来有几种可能的演进方向。

### 9.1 显式 ReAct Prompt 会越来越少

模型会更自然地发起结构化工具调用，Agent SDK 和托管 Runtime 会负责重复调用、工具执行、上下文传递以及任务终止。开发者可能不再专门写一个 ReAct Prompt，但系统依然在运行同样的决策循环。

这类似于今天的应用开发很少需要手写 HTTP 协议解析，但请求—响应机制并没有消失。

### 9.2 单轮工具调用会向并行和程序化调用扩展

简单循环经常是一次选择一个工具，执行后再判断下一步。面对大量独立查询或复杂数据处理，模型可能一次规划多个工具调用，或者在受控执行环境中组合多个调用、循环和条件分支。

这会减少不必要的模型往返，但也要求 Runtime 管理并发、依赖关系、部分失败和结果合并。并行并不意味着可以忽略每个动作的权限和执行结果。

### 9.3 长任务会更依赖持久化状态和异步 Runtime

未来的 Agent 不一定在一次用户请求中完成全部工作。它可能持续运行、等待外部事件、暂停后恢复，甚至在不同执行环境之间转移。

这时，核心问题不再只是“模型下一步想做什么”，还包括任务状态如何保存、资源如何隔离、失败如何恢复，以及运行结果如何交付。ReAct 仍然负责动态决策，但它只是更大运行时的一部分。

### 9.4 复杂任务会采用混合控制方式

简单任务使用单路径 ReAct；需要明确步骤的工作使用 Workflow；有明确验证信号的任务增加外部评估；高价值且允许额外计算的任务再采用有限搜索或多个候选方案。

模型可以决定局部下一步，但系统不应该让所有控制权都集中在模型中。

### 9.5 企业治理不会因为模型更强而消失

模型推理能力提升，不会自动解决数据权限、身份认证、交易授权、审计、可追溯性、幂等和风险控制。模型能够提出一个合理动作，与该动作是否被授权执行，是两件不同的事。

在受监管环境中，ReAct 之外仍然需要独立的 Policy、Entitlement、Workflow 和审计机制。模型能力越强，工具权限和执行边界反而越需要明确。

## 10. 最后：学习 ReAct，应该学什么？

如果是为了理解和构建现代 Agent，建议按下面的顺序学习：

1. **先掌握 Thought-Action-Observation 闭环。** 能够解释模型为什么需要外部观察，以及观察结果如何改变后续动作。
2. **再学结构化 Tool Calling。** 理解 Schema、参数验证、错误返回、并行调用和工具结果回传，而不是停留在解析 Action 文本。
3. **理解 ReAct 的边界。** 任务分解、反思记忆、搜索规划、长期状态和安全策略是不同的能力，不要期待一个循环自动解决所有问题。
4. **学习 Agent Runtime。** 看懂 Runner、State、Checkpoint、Session、Timeout、Retry、Interrupt 和 Trace。
5. **学习 Workflow 与 Agent 的组合。** 固定业务步骤用确定性代码，动态判断交给模型；不要为了 Agent 而把所有代码都改成 Agent。
6. **把授权和评估放在模型之外。** 工具执行前检查权限，执行后检查结果，完整记录可审计的行为轨迹。

ReAct 最值得记住的不是 Prompt 里那三个英文单词，而是一个更基础的工程事实：

> **模型的判断只是一个候选决策。动作必须由系统执行，结果必须由环境确认，下一步必须根据真实结果决定。**

这条原则在 2026 年仍然成立。到了 2027 年，它可能不再以 ReAct 的名字出现，但依然会存在于几乎所有需要模型与外部世界持续交互的 Agent Runtime 中。

## 参考资料

### 原始论文与研究演进

1. [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629) — Shunyu Yao et al., 2022；ICLR 2023。
2. [Toolformer: Language Models Can Teach Themselves to Use Tools](https://proceedings.neurips.cc/paper_files/paper/2023/hash/d842425e4bf79ba039352da0f658a906-Abstract-Conference.html) — NeurIPS 2023。
3. [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366) — Noah Shinn et al., 2023；NeurIPS 2023。
4. [Plan-and-Solve Prompting](https://arxiv.org/abs/2305.04091) — 2023。
5. [Language Agent Tree Search Unifies Reasoning Acting and Planning in Language Models](https://arxiv.org/abs/2310.04406) — 2023；ICML 2024。

### Agent Runtime 与工具调用

6. [OpenAI Function Calling](https://developers.openai.com/api/docs/guides/function-calling)。
7. [OpenAI Agents SDK](https://developers.openai.com/api/docs/guides/agents/sdk)。
8. [OpenAI Running Agents](https://developers.openai.com/api/docs/guides/agents/running-agents)。
9. [OpenAI Evaluate Agent Workflows](https://developers.openai.com/api/docs/guides/agent-evals)。
10. [OpenAI Reasoning Models](https://developers.openai.com/api/docs/guides/reasoning)。
11. [LangGraph Overview](https://docs.langchain.com/oss/python/langgraph/overview)。
12. [LangGraph Checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers)。
13. [Google ADK Runtime Event Loop](https://adk.dev/runtime/event-loop/)。
14. [Google ADK Workflow Patterns](https://adk.dev/workflows/patterns/)。
15. [Claude Managed Agents Overview](https://platform.claude.com/docs/en/managed-agents/overview)。
16. [Anthropic Thinking](https://platform.claude.com/docs/en/build-with-claude/thinking)。
17. [Model Context Protocol — Tools Specification](https://github.com/modelcontextprotocol/modelcontextprotocol/blob/main/docs/specification/2026-07-28/server/tools.mdx)。

*本文将原始研究、框架文档和产品运行时区分讨论。论文中的实验结果不代表生产系统的普遍表现；业界实践部分依据截至 2026 年 12 月 9 日可查阅的官方文档。关于 2027 年之后的判断属于基于当前技术路线的推断。*
