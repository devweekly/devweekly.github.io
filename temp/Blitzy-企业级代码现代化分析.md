# Blitzy：企业级代码理解与 AI 驱动的遗留系统现代化

> 研究日期：2026-12-17  
> 状态：技术与市场分析  
> 范围：Blitzy 的产品定位与技术路线、Claude Code 和 Codex 的现代化实践、开源组件组合，以及自建企业级代码现代化平台的工程方案。

## 阅读路线

本文分为六部分，按从产品判断到工程落地的顺序组织：

1. **产品与技术路线（第 1–10 节）**：Blitzy 的定位、公开能力、竞品，以及 Claude 和开源组件能覆盖哪些环节。
2. **自建平台的工程设计（第 11–24 节）**：代码发现、上下文管理、任务规划、Agent 执行、验证和安全隔离。
3. **大型 C++ 与 Mainframe COBOL（第 25–32 节）**：真实案例、专用分析模型、迁移边界和验证方式。
4. **迁移项目怎么落地（第 33–38 节）**：关键阶段、必需资料、旧系统基线、Readiness Gate 和实施顺序。
5. **开源项目组合（第 39 节）**：哪些组件可以直接复用，哪些设计值得借鉴，以及哪些核心能力仍需自己实现。
6. **Anthropic 与 OpenAI 的工程实践（第 40–46 节）**：大仓库 Harness、官方现代化插件、Codex ExecPlan、独立验证和成熟度模型。

Anthropic 的资料分别覆盖大仓库中的代码导航、Claude Code 配置和可执行的现代化流程；OpenAI 的 Cookbook 则把 COBOL 迁移落实为一个有范围、有设计、有验证的试点。它们的共同点不是让 Agent 一次性重写系统，而是把工作固化为上下文、计划、证据、变更和验证工件。



## 先说结论

Blitzy 不是一个“更聪明的代码补全工具”，而是试图把企业级软件现代化做成一条自动化交付流水线：先理解多个仓库和系统之间的关系，再形成可审查的技术规格，随后拆解工作、并行执行代码改造，并在交付前进行编译、测试和运行验证。

它真正想解决的难点不是让模型多读几个文件，而是三个相互关联的问题：

1. **系统级理解**：遗留系统的业务规则、调用链、数据结构和跨仓库依赖通常没有完整文档，单个 coding agent 很难仅凭一次会话掌握全貌。
2. **大规模变更协调**：现代化往往不是修改一个类，而是跨模块、跨服务、跨仓库的兼容性迁移。需要控制变更顺序、接口契约和版本依赖。
3. **长时间自主执行与验证**：把工作从“人盯着 IDE 一步步提示”转为异步任务，持续规划、实现、测试、修复，最后交付可 review 的代码和剩余事项。

从公开资料看，Blitzy 的差异化主要来自代码库表示层、专用的多 agent 编排、长时间推理与并行验证，以及企业交付服务。它没有公开足够细节让外部团队复刻其内部实现；网站上的 100M+ lines、3,000+ agents、80%+ autonomy、5x velocity 等数字属于厂商自述，不能直接视为独立验证的普遍结果。

如果目标是做出一个可控、可审计、能处理真实企业仓库的版本，不必一开始就复制“数千 agent”。更务实的路径是：**静态分析和代码图谱负责事实，Claude 负责理解与决策，确定性迁移工具负责机械改造，隔离执行环境和测试体系负责质量门禁**。

---

## 1. Blitzy 是什么公司

Blitzy 于 2023 年在美国马萨诸塞州 Cambridge 创立，创始团队包括 CEO Brian Elliott 和 CTO Sid Pardeshi。公司把自己定位为面向大型企业代码库的 autonomous software development platform，强调 Agentic SDLC / Agentic PDLC，而不是传统 IDE copilot。

官网：
- https://blitzy.com/
- https://blitzy.com/our_story
- https://blitzy.com/how_it_works

Blitzy 的典型输入不是一个函数或一个 issue，而是一个较大的工程目标，例如：

- 把一个长期运行的 Java 系统升级到新版本和新框架；
- 梳理多个仓库之间的依赖和业务边界；
- 重构遗留应用，拆分模块或服务；
- 为既有系统补充测试、文档和安全修复；
- 在不破坏现有业务规则的前提下增加功能。

其产品流程可以概括为：

1. 连接 GitHub 或其他版本控制系统，导入现有代码库。
2. 对仓库进行 reverse engineering，梳理依赖、包、库、组件及其关系。
3. 生成并持续更新 Technical Specification，作为团队理解系统和规划工作的共同视图。
4. 用户用自然语言描述现代化目标。
5. 平台生成 plan of action，用户审阅并批准。
6. 多 agent 分工实施，过程中进行编译、测试和运行时验证。
7. 输出代码、测试结果、PR/交付材料，以及需要工程师完成的剩余工作。

官网将其描述为：80% 以上的工作可以在开发者打开 IDE 之前完成；剩余工作通过 developer guide 交给工程师处理。这个比例是 Blitzy 自己的产品口径，不应理解为任何企业现代化项目都能自动完成 80%。

### 它和普通 Coding Agent 的区别

| 维度 | 常见 IDE Coding Agent | Blitzy 的目标形态 |
|---|---|---|
| 工作单位 | 当前任务、文件、PR | 跨仓库的系统或工程 Epic |
| 上下文 | 当前会话检索到的代码和文档 | 持续维护的系统级代码表示 |
| 工作方式 | 开发者交互驱动 | 异步、长时间运行 |
| 任务分解 | Agent 自行规划，通常由人持续纠偏 | 先形成可审查的计划，再大规模并行执行 |
| 代码修改 | Agent 直接编辑文件 | 多个专门 agent 分工，统一协调 |
| 质量控制 | 测试和 review 通常由开发流程补齐 | 将编译、测试和验证嵌入生成流程 |
| 交付 | 代码改动或 PR | 代码、技术规格、验证结果、剩余工作说明 |

这不是说 Claude Code、Codex 等工具不能完成大型任务，而是它们的默认产品形态并不等于一套面向整个企业软件资产的持续现代化平台。

---

## 2. Blitzy 的技术路线：公开信息与合理推断要分开

Blitzy 没有公开完整的系统架构、源代码或内部 agent 实现。下面分为“公开资料明确说明”和“从产品行为推导的架构要求”，避免把推测写成事实。

### 2.1 公开资料明确说明的部分

Blitzy 官网、How it works 页面及其技术论文公开了这些设计方向：

- 对整个代码库进行 reverse engineering，而不是只把相关文件塞进一个上下文窗口。
- 构建动态的 codebase representation / knowledge graph，描述代码、依赖和架构关系。
- 技术规格会随代码仓库更新而更新。
- 通过多个专用 agent 和多个基础模型协作。
- 把推理时间换成更大的可用上下文和更充分的验证。
- 允许 agent 异步运行数小时、数天，产品材料甚至描述为数周。
- 在代码生成期间并行开展验证，而不是只在最后跑一次测试。
- 将不能可靠自动完成的工作明确列给工程师。

Blitzy 的论文《Blitzy System 2 AI Platform: Topping SWE-bench Verified》提出了 domain-specific context engineering 和 extended inference-time validation，并报告其在 SWE-bench Verified 上取得 86.8% Pass@1。需要注意：论文的测试集和竞争基线有时间局限；SWE-bench Verified 也不能代表跨数千万行企业代码的现代化交付能力。

论文：
https://paper.blitzy.com/blitzy_system_2_ai_platform_topping_swe_bench_verified.pdf

### 2.2 从产品能力推导出的必要架构

以下是根据其公开流程推导的工程实现，不代表 Blitzy 内部实现细节。

**第一层：代码摄取与规范化**

需要识别语言、构建系统、依赖、模块、仓库、入口点、配置、数据库访问、API 和测试。仅做文本 embedding 不够，必须保留语法结构、符号定义、引用关系和构建信息。

**第二层：系统级表示**

将代码解析结果组织成可查询的关系模型，例如：

- Repository → Module → Package → File → Symbol；
- Symbol → calls / references / implements / overrides；
- Service → API → Message / Event → Consumer；
- Program → SQL / Table / Stored Procedure；
- Build Module → Dependency → Version；
- Test → Requirement / Behavior → Source Symbol。

这类关系图的价值不在于“有一个知识图谱”这个名词，而在于 agent 能用它回答具体问题：某个接口有哪些消费者？某个数据库字段从哪里写入？升级一个依赖会影响哪些仓库？某个业务规则在哪些批处理和服务中重复实现？

**第三层：技术规格与业务语义**

静态分析只能告诉我们程序做了什么结构性操作，不能自动证明业务含义。需要将源代码、配置、SQL、接口定义、运行日志、测试和现有文档交叉分析，生成带有证据位置的业务规则和系统规格。

每条重要结论应该能追溯到文件、符号、行号、调用路径或测试。不能让模型把猜测写成“系统事实”。

**第四层：任务规划和依赖调度**

现代化任务需要先拆成可独立验证的工作包，并构造依赖 DAG。比如先升级共享库，再升级服务；先确定目标 API 契约，再迁移消费者。可以并行的任务并行，不可并行的任务串行。

**第五层：多 agent 实施**

不同 agent 负责架构分析、业务规则核对、代码改造、测试生成、安全检查、代码 review 等工作。它们共享的是受控的事实与任务状态，而不是彼此复制一份无限增长的聊天记录。

**第六层：独立验证和交付**

至少应包含编译、单元测试、集成测试、契约测试、回归测试、静态安全扫描、依赖检查和运行时验证。agent 自己说“测试通过”不算证据，必须保存实际命令、退出码、日志和测试报告。

### 2.3 为什么“无限上下文”不是关键答案

大型系统不可能靠把所有源码放进一个 prompt 来解决。即使模型上下文窗口足够大，也会遇到：

- 大量无关代码挤占注意力；
- 关系信息没有显式建模；
- 跨仓库影响难以稳定检索；
- 长任务的状态和决策难以持久化；
- 模型可能在不同轮次给出不一致的架构判断。

更有效的做法是把上下文拆成三类：

1. **可计算事实**：符号、调用、依赖、数据流、构建关系，由 parser / index / graph 提供。
2. **语义解释**：业务规则、架构意图、隐含约束，由模型基于证据归纳。
3. **任务状态**：已完成工作、待办、决策、验证结果、失败原因，由持久化工作流保存。

模型每次只取当前任务需要的证据，而不是重复阅读整个仓库。

---

## 3. Blitzy 如何做 Modernization

现代化不等于把旧语言翻译成新语言。至少要区分以下几种目标：

| 类型 | 典型任务 | 主要风险 |
|---|---|---|
| Runtime / Language Upgrade | Java 8 → 21、.NET Framework → 新版 .NET | 运行时行为、依赖兼容性 |
| Framework Migration | Spring Boot 2 → 3、旧版 ORM 升级 | API 变化、配置和事务语义 |
| Dependency Remediation | 升级有漏洞或停止维护的库 | 传递依赖、行为变化 |
| Code Refactoring | 拆分模块、降低耦合、清理技术债 | 隐藏业务规则被破坏 |
| Architecture Modernization | 单体拆分、服务化、事件驱动 | 数据一致性、事务边界、运维复杂度 |
| Platform Migration | Mainframe / VM / on-prem → Cloud | 基础设施、网络、安全和成本 |
| Data Modernization | 数据库、批处理、数据模型迁移 | 数据语义、精度、历史数据一致性 |
| Business Re-engineering | 重构业务流程和产品能力 | 业务定义错误、组织流程变化 |

Blitzy 的公开产品描述覆盖 refactor、feature、bug、security、testing、documentation 和 legacy modernization。其 2026 年 11 月与 Microsoft Frontier Company 的合作公告，把重点进一步放在跨大型应用资产的理解、现代化和持续开发。

这份公告值得关注：Blitzy 将自己的系统级 reverse engineering 和 agent orchestration 与 Microsoft Foundry、Azure、GitHub Copilot 等能力组合；公告中明确把 GitHub Copilot 定位为探索性工作、开发者任务和最后阶段交付的补充工具，而 Blitzy 负责更大规模的系统级工作。

来源：
https://www.prnewswire.com/news-releases/blitzy-announces-collaboration-with-microsoft-to-accelerate-legacy-modernization-and-software-development-at-scale-302930099.html

### 一个实际的现代化工作流

以一个运行多年的 Java 企业系统为例：

1. **Discovery**：盘点仓库、模块、JDK、Spring、数据库、消息系统、部署单元和外部接口。
2. **Baseline**：在原环境构建并运行测试，记录当前行为、性能基线和已知缺陷。
3. **Reverse Engineering**：提取调用关系、数据访问、批处理流程、接口契约和业务规则。
4. **Target Architecture**：定义目标版本、模块边界、兼容策略、API、数据模型和部署方式。
5. **Migration Plan**：拆解为有前置条件的任务，标记风险、回滚方案和验收标准。
6. **Mechanical Transformation**：优先用 OpenRewrite 等确定性工具完成可规则化的迁移。
7. **Agentic Refactoring**：让 Claude 或其他 coding agent 处理需要语义判断的改造。
8. **Validation**：编译、测试、契约验证、静态分析、性能和安全检查。
9. **Canary / Parallel Run**：必要时双跑、比对输出和数据，再逐步切流。
10. **Evidence-based Sign-off**：交付变更清单、测试证据、风险和未完成事项。

这套流程比“让 AI 把整个系统重写一遍”更接近企业真实需要。现代化最重要的不是生成多少行代码，而是保持业务行为、数据正确性和可回滚性。

---

## 4. 竞品和相邻产品

Blitzy 的竞品不能只按“AI coding agent”划分。市场上有几类产品分别覆盖它的部分能力。

| 产品 / 厂商 | 主要定位 | 与 Blitzy 的重叠 | 主要差异 |
|---|---|---|---|
| [AWS Transform](https://aws.amazon.com/transform/) | 企业级应用、Mainframe、.NET、VMware 等现代化 | 代码和系统分析、迁移规划、转换执行 | 更贴近 AWS 迁移和云平台生态，特定现代化路径工具化 |
| [IBM watsonx Code Assistant for Z](https://www.ibm.com/products/watsonx-code-assistant-z) | IBM Z / COBOL 等主机现代化 | 遗留业务逻辑分析、代码解释、重构和转换 | Mainframe 专业场景更深，覆盖范围不同 |
| [Moderne](https://www.moderne.ai/) + [OpenRewrite](https://docs.openrewrite.org/) | 大规模确定性代码迁移和重构 | 多仓库分析、批量现代化、Agent 工具 | 强项是可重复的 AST/LST recipe 和跨仓库执行，不是通用自主软件开发平台 |
| [Cognition Devin](https://devin.ai/) | 自主软件工程 Agent | 规划、编码、测试、长任务执行 | 通用软件工程 agent；系统级代码图谱和遗留现代化的产品侧重点不同 |
| [GitHub Copilot](https://github.com/features/copilot) | IDE、代码库问答、agentic coding 和企业开发工作流 | 代码理解、修改、PR、企业治理 | 更贴近日常开发者工作流，企业级整套现代化项目需额外方法和工具 |
| [Google Gemini Code Assist](https://cloud.google.com/products/gemini/code-assist) | AI 编码、代码库上下文和云开发 | 大仓库理解、代码生成 | 与 Google Cloud 开发和迁移生态结合 |
| [CAST Imaging](https://www.castsoftware.com/products/cast-imaging) | 应用组合分析、架构可视化和影响分析 | 大型系统依赖发现、架构理解 | 静态应用智能和可视化强，不等于自主代码实施 |
| [EvolveWare Intellisys](https://www.evolveware.com/) | 遗留系统理解、业务规则提取和现代化 | 文档、规则提取、代码转换 | 更偏传统现代化工具链和结构化迁移 |
| [Rocket Software](https://www.rocketsoftware.com/) / BMC AMI DevX | Mainframe 生命周期、开发和现代化 | 主机系统分析、改造、测试和运维 | 主机生态和既有企业工具链更深 |

### 怎么理解这些竞品

- **AWS Transform / IBM watsonx Code Assistant for Z**：更接近有明确技术路线的迁移产品，特别适合其生态中的特定遗留平台。
- **Moderne / OpenRewrite**：不是 Blitzy 的完全替代品，但它代表一个非常重要的工程原则：能用 AST 和确定性 recipe 完成的变更，不要让 LLM 自由发挥。
- **Devin / Copilot / Gemini Code Assist**：属于通用 coding agent 或开发平台，能完成很多现代化任务，但需要额外建立跨仓库知识、迁移方法、任务状态和验证体系。
- **CAST / EvolveWare / Rocket / BMC**：更传统的应用理解和现代化平台，重点通常是资产发现、影响分析、主机和大型系统专业能力。

因此，Blitzy 的市场位置是多个市场的交集：enterprise application intelligence + autonomous coding agents + modernization delivery。不要把所有 AI IDE 都视为同一层级的直接竞品。

---

## 5. 如果纯用 Claude，能不能做出类似系统？

可以做出相当一部分能力，尤其是代码理解、规格生成、任务拆解、跨文件改造、测试生成和迭代修复。但**只安装 Claude Code、写一个 CLAUDE.md，然后要求它重构几百万行代码，不等于 Blitzy**。

Claude Code 本身已经具备 agentic coding 的基础能力：读取和修改仓库、执行命令、MCP、Skills、Hooks、子 agent，以及跨会话的工作方式。官方文档：

- https://code.claude.com/docs/en/overview
- https://code.claude.com/docs/en/sub-agents
- https://code.claude.com/docs/en/skills
- https://code.claude.com/docs/en/hooks
- https://code.claude.com/docs/en/mcp

### 5.1 Claude-only 的最小可行架构

这里的 Claude-only 指**模型和主要 agent 都使用 Claude**，不意味着所有分析和转换都交给 LLM。Tree-sitter、Git、编译器、测试框架、OpenRewrite 等确定性工具仍然可以使用。

| 组件 | Claude 方案 | 职责 |
|---|---|---|
| 主控 Agent | Claude Code 主会话 | 接收目标、维护项目状态、协调阶段 |
| Codebase Analyst | Claude subagent | 分析模块、调用关系和架构 |
| Business Rule Analyst | Claude subagent | 从源码、SQL、测试和文档提取业务规则 |
| Architect | Claude subagent | 形成目标架构和技术规格 |
| Planner | Claude subagent | 将工作拆成带依赖关系的任务 |
| Implementer | 多个 Claude subagents / 独立 worktree | 实施互不冲突的改造 |
| Test Engineer | Claude subagent + 测试命令 | 补充测试、执行测试、分析失败 |
| Reviewer | 独立 Claude subagent | 检查行为变化、兼容性和代码质量 |
| 工具层 | MCP / CLI / Hooks | 提供代码索引、构建、测试、扫描等能力 |
| 持久化层 | Git + SQLite / PostgreSQL | 保存任务、证据、决策、状态和验证记录 |

推荐把工作流程做成显式阶段，而不是让一个 agent 无限循环：

**阶段 A：只读发现**

- 扫描仓库和构建配置；
- 建立模块、依赖和入口点清单；
- 生成 architecture map；
- 找出关键业务流程和数据流；
- 标注证据不足、无法确认的部分。

**阶段 B：形成规格**

产出至少四份文档：

- system-inventory.md：系统资产和技术栈；
- current-architecture.md：现状架构和依赖；
- business-rules.md：业务规则及其源代码证据；
- target-architecture.md / modernization-spec.md：目标状态、范围、非目标和验收条件。

**阶段 C：生成计划**

将现代化目标拆成小任务，每个任务必须有：

- 明确的输入和输出；
- 依赖任务；
- 修改范围；
- 业务行为约束；
- 验收标准；
- 测试命令；
- 回滚或恢复策略。

**阶段 D：执行**

- 每个 agent 分配独立 Git worktree 或分支；
- 任务之间通过文件范围和依赖 DAG 避免冲突；
- agent 不能擅自修改共享架构契约；
- 每次变更都要保留 diff、测试结果和执行日志。

**阶段 E：独立验证**

- 先运行格式、静态检查和编译；
- 再运行单元、集成、契约和回归测试；
- 最后由独立 reviewer 检查业务语义、兼容性和安全问题；
- 验证失败回到具体任务，不让主 agent 只凭总结宣布成功。

### 5.2 Claude Code 的目录组织建议

可以把团队方法固化在仓库中，避免每次靠 prompt 临时描述：

~~~text
.claude/
  CLAUDE.md
  rules/
    architecture.md
    migration-safety.md
    testing.md
    security.md
  skills/
    inventory/SKILL.md
    reverse-engineering/SKILL.md
    business-rule-extraction/SKILL.md
    modernization-plan/SKILL.md
    migration-execution/SKILL.md
    validation/SKILL.md
  agents/
    codebase-analyst.md
    business-analyst.md
    architect.md
    implementer.md
    test-engineer.md
    reviewer.md
~~~

建议每个 skill 都要求输出结构化结果，并附源码位置。比如业务规则不应只输出“系统会计算利息”，而应输出规则 ID、输入字段、计算逻辑、边界条件、代码证据、相关 SQL 和覆盖它的测试。

### 5.3 Claude-only 的边界

Claude 可以承担分析和实施，但不能替代以下基础设施：

- **代码索引**：大型代码库需要增量索引和精确符号检索。
- **持久化状态**：长时间运行的任务不能只存在于聊天上下文。
- **并发隔离**：多个 agent 同时改同一工作区会造成覆盖和冲突。
- **确定性迁移**：版本升级、API 替换、批量语法调整应尽量使用规则工具。
- **独立测试环境**：不能让 agent 在生产或共享环境里随意执行命令。
- **审计**：要能还原谁基于什么证据作出了什么决策、修改了哪些文件、实际跑过哪些验证。

还有一个现实问题：Claude-only 会形成模型供应商依赖。模型不可用、限流、成本上涨或能力变化都会影响整个流水线。模型与执行框架应尽量解耦。

---

## 6. 使用开源项目构建类似能力

开源方案不是寻找一个“开源 Blitzy”，而是把不同层次的成熟组件组合起来。

### 6.1 代码解析与系统理解

| 项目 | 用途 | 在现代化系统中的位置 |
|---|---|---|
| [Tree-sitter](https://tree-sitter.github.io/tree-sitter/) | 多语言增量语法解析 | 建立文件、语法节点和符号级索引的基础 |
| [Joern](https://joern.io/) | Code Property Graph、静态代码分析和数据流分析 | 追踪调用、数据流和潜在安全问题 |
| [SCIP](https://github.com/sourcegraph/scip) | 语言服务器生成的代码索引协议 | 符号定义、引用和跨文件导航 |
| [Sourcegraph](https://sourcegraph.com/) 相关开源组件 | 代码搜索和导航 | 大型代码库检索入口；具体组件许可需逐项核实 |
| [Semgrep](https://semgrep.dev/) | 静态分析和规则扫描 | 迁移前后安全与代码模式检查 |
| [CodeQL](https://codeql.github.com/) | 语义查询和安全分析 | 数据流、漏洞和影响分析；使用条件和许可需核实 |

Tree-sitter 适合构建语法层结构，但它本身不会自动给出完整的类型、调用和业务语义。Joern 的 CPG 更适合需要数据流和安全分析的场景，但语言覆盖和构建成本要先评估。不要把语法树、符号索引和业务知识图谱混为一谈。

### 6.2 确定性代码迁移

**OpenRewrite 是值得优先考虑的组件。**

https://github.com/openrewrite/rewrite  
https://docs.openrewrite.org/

OpenRewrite 通过 Lossless Semantic Tree（LST）表示代码，再用 Visitor 和 Recipe 执行转换。它的优势是变更可重复、范围明确，并尽可能保留原始格式。

适合：

- Java / Kotlin / Groovy 版本和框架迁移；
- Spring、依赖和 API 升级；
- 常见代码模式替换；
- 统一代码规范和批量安全修复。

Moderne 在 OpenRewrite 之上提供多仓库分析、recipe 执行和批量变更管理。OpenRewrite 单独使用时通常以单仓库为单位；企业规模的多仓库编排是 Moderne 商业平台的重点能力。注意 OpenRewrite 仓库中不同语言模块和 recipe 的许可证并不完全相同，不能因为项目叫 OpenRewrite 就假定所有内容都是同一开源许可证。

核心原则：**让 LLM 找出应该迁移什么，让确定性 recipe 执行可规则化的改动，让测试验证行为是否保持。**

### 6.3 Agent 执行框架

| 项目 | 主要能力 | 适合承担的角色 |
|---|---|---|
| [OpenHands](https://github.com/OpenHands/OpenHands) | 开源 coding agent 平台、执行环境和 SDK | Agent 执行与工作区管理 |
| [SWE-agent](https://github.com/SWE-agent/SWE-agent) | 面向软件工程任务的 agent 研究与执行框架 | issue → 定位 → 修改 → 测试的任务执行 |
| [Aider](https://github.com/Aider-AI/aider) | 终端 coding agent，支持多模型和 Git 工作流 | 单仓库或小任务的实施 agent |
| [OpenCode](https://github.com/anomalyco/opencode) | 开源终端 coding agent，多模型 provider | 可替换模型的交互式 coding agent |
| [LangGraph](https://github.com/langchain-ai/langgraph) | 有状态、可恢复的 agent workflow | 长任务状态机和多 agent 编排 |
| [Temporal](https://github.com/temporalio/temporal) | 持久化工作流、重试和故障恢复 | 天级任务的可靠执行底座 |

这些项目不是同一类型：OpenHands、SWE-agent、Aider、OpenCode 更靠近 agent 执行；LangGraph 和 Temporal 更偏编排与可靠性。实际系统可以组合使用，而不是必须选一个包办所有事情。

### 6.4 测试和质量验证

- [pytest](https://pytest.org/) / JUnit / NUnit：单元和集成测试；
- [Testcontainers](https://testcontainers.com/)：使用真实依赖服务构建集成测试环境；
- [Pact](https://pact.io/)：消费者驱动的契约测试；
- [Semgrep](https://semgrep.dev/) / CodeQL：静态安全检查；
- [OpenTelemetry](https://opentelemetry.io/)：运行时观测和调用链；
- [Diffblue Cover](https://www.diffblue.com/)：Java 自动化单元测试生成，属于商业产品，不是开源替代品。

旧系统如果没有测试，第一步不应直接大规模改造。先建立 characterization tests（特征测试），记录当前系统的实际行为，再逐步替换实现。对财务、计费、风控等关键业务，还需要用历史数据回放和新旧系统结果对账验证。

---

## 7. 一套可落地的开源架构

### 7.1 组件分层

| 层 | 推荐实现 | 持久化内容 |
|---|---|---|
| Repository Ingestion | Git、构建工具、语言检测 | 仓库、分支、commit、模块 |
| Parser & Index | Tree-sitter、SCIP、语言专用 parser | 文件、符号、引用、类型信息 |
| Static Analysis | Joern、Semgrep、CodeQL | 调用图、数据流、规则发现 |
| Knowledge Store | PostgreSQL / SQLite + 图查询层 | 系统实体、关系、证据和版本 |
| Semantic Retrieval | BM25 + embeddings + reranker | 文档、代码片段和语义摘要 |
| Agent Runtime | Claude Code / OpenHands / OpenCode | agent 会话和工具执行 |
| Workflow Engine | Temporal 或 LangGraph | 任务 DAG、重试、状态和审批 |
| Transformation | OpenRewrite + 自定义 codemod | 确定性迁移 recipe |
| Validation | CI、测试、容器化环境、扫描器 | 测试报告、日志、制品 |
| Governance | Git PR、策略检查、审计日志 | 决策、批准、变更和验证记录 |

不建议一开始就部署独立图数据库、向量数据库、消息队列和复杂微服务。先用 PostgreSQL 保存实体、关系、任务和证据；需要时再将高成本查询拆出来。知识图谱的价值来自关系质量和可追溯性，不来自数据库产品名称。

### 7.2 关键数据模型

至少要有这些实体：

- Repository：仓库及 commit 版本；
- Module：构建模块；
- Symbol：类、函数、变量、接口等；
- Service：运行时服务或部署单元；
- DataAsset：表、视图、消息主题、文件格式；
- BusinessRule：业务规则；
- Evidence：规则或结论的源码、文档、测试证据；
- ArchitectureDecision：架构决策及其理由；
- ModernizationTask：迁移任务和依赖；
- ChangeSet：代码变更；
- ValidationRun：构建、测试和扫描结果。

每条关系都应尽量带上来源版本和证据。例如 Service A calls Service B 不仅要记录关系，还要记录它来自哪个 commit、哪个调用点、是否经过静态分析确认。

### 7.3 任务状态机

一个可恢复的现代化任务可以采用以下状态：

~~~text
DISCOVER
  → BASELINE
  → ANALYZE
  → SPEC_DRAFT
  → SPEC_APPROVED
  → PLAN
  → IMPLEMENT
  → VALIDATE
  → REVIEW
  → READY_TO_MERGE
  → COMPLETED
~~~

任何阶段失败都应记录错误和证据，并允许从最近的安全检查点恢复。重新执行时必须检查仓库 commit 是否变化；如果基础版本已经变化，旧分析和旧计划可能失效。

### 7.4 Agent 不应该直接拥有无限权限

企业现代化系统至少要区分：

- 只读分析权限；
- 临时工作区写入权限；
- 测试环境执行权限；
- PR 创建权限；
- 合并和部署权限。

Agent 可以自主分析、规划、修改隔离分支、运行测试并提交 PR。合并、生产数据迁移和生产部署应由既有审批与发布流程控制。工具执行也要有超时、资源限制、网络限制和命令白名单。

---

## 8. Claude 与开源方案怎么选

| 方案 | 优势 | 限制 | 适用场景 |
|---|---|---|---|
| Claude Code 单独使用 | 上手快，分析和代码修改能力强，工程配置简单 | 缺少企业级系统索引、持久化工作流和跨仓库控制面 | 单仓库、范围明确的现代化任务 |
| Claude Code + Tree-sitter / Joern / OpenRewrite | 代码理解有结构化事实，机械迁移更稳定 | 需要自行开发索引、任务编排和证据存储 | 有架构团队、希望掌握核心能力 |
| OpenHands + 开源分析工具 | 可自托管，agent runtime 可扩展，模型可替换 | 需要投入环境隔离、编排、企业治理 | 希望构建模型无关的平台 |
| LangGraph / Temporal + 多种 agent | 工作流和状态控制更灵活，适合长任务 | 工程复杂度高，组件需要集成和维护 | 跨仓库、长周期、需恢复和审计的任务 |
| Moderne + coding agent | OpenRewrite recipe 和多仓库迁移能力成熟 | 商业平台能力、许可和部署方式需要评估 | Java 等有成熟 recipe 的大规模迁移 |
| AWS Transform / IBM 等专用产品 | 特定平台的发现和迁移路径更完整 | 生态绑定和适用范围限制 | Mainframe、.NET、VMware 等明确迁移目标 |

### 推荐的实施顺序

如果是从零构建，不建议第一阶段就追求“数千个 agent”。建议分三期：

**第一期：单仓库可验证现代化**

- Claude Code 作为唯一模型 agent；
- Tree-sitter / 语言工具建立符号索引；
- OpenRewrite 承担 Java 规则迁移；
- Git worktree 隔离变更；
- CI 运行编译、测试和扫描；
- 输出完整证据和变更报告。

验收标准：选一个真实系统，完成一次小范围版本升级或框架迁移，能解释每项变更的原因，并证明回归测试通过。

**第二期：跨仓库系统理解**

- 统一仓库和模块目录；
- 建立符号、服务、API、数据表和消息关系；
- 加入 Joern / SCIP / Semgrep 等分析能力；
- 将业务规则和架构决策关联到源代码证据；
- 增加跨仓库影响分析和任务依赖 DAG。

验收标准：能回答“改这个接口会影响哪些服务和仓库”，并能给出证据，而不只是模型生成一段解释。

**第三期：长时间自主交付**

- 用 Temporal 管理可恢复的长流程；
- 多 agent 在独立 worktree 并行实施；
- 统一任务、成本、执行日志和验证报告；
- 引入失败重试、冲突处理和人工审批边界；
- 对每次现代化建立可复用的 recipe、测试和经验。

验收标准：任务中断后可恢复；并行任务不覆盖彼此的工作；所有交付都有可复现的构建和测试证据。

---

## 9. 最容易被低估的工程难点

### 9.1 业务规则不是从代码注释里就能完整提取

真正的业务规则经常散落在 SQL、批处理、配置、数据库约束、外部接口、历史数据和人工操作中。只分析 Java / C# 源码，可能漏掉最关键的规则。

因此业务规则需要证据分级：

- **Confirmed**：源码、测试或运行行为能直接证明；
- **Corroborated**：多个独立来源相互印证；
- **Inferred**：模型根据上下文推断，尚未验证；
- **Unknown**：现有证据不足。

不能让 Inferred 自动升级为 Confirmed。

### 9.2 测试通过不等于业务正确

测试只能证明已覆盖的行为。现代化之前如果测试本身就遗漏了边界条件，迁移后的测试全绿也不能证明行为等价。

关键业务应增加：

- 历史输入输出回放；
- 新旧实现差异比较；
- 数据库迁移前后对账；
- 金额、精度、时区、排序和并发边界测试；
- 灰度和回滚演练。

### 9.3 多 agent 不等于线性提速

Agent 数量增加会带来更多协调成本：

- 重复分析；
- 任务边界冲突；
- 对共享接口做出不同假设；
- 生成重复或互相矛盾的测试；
- 大量 token 消耗在同步状态而非解决问题。

因此并行粒度应以**低耦合、独立验收的任务**为单位。先把任务依赖图做好，再决定并行度。

### 9.4 现代化的成本不只是模型调用费

还包括索引构建、测试环境、依赖下载、容器运行、代码 review、迁移验证、数据对账和失败回滚。模型生成代码越多，不一定意味着项目成本越低。

### 9.5 许可证与供应链风险

开源组件的代码许可证、语言模块许可证、recipe 许可证和商业服务条款可能不同。尤其要核实 OpenRewrite 生态中的 source-available 模块、商业 recipe，以及模型和 agent 工具对企业源码的处理方式。部署前应逐项确认许可证、数据驻留、遥测和网络访问。

---

## 10. 最终判断

Blitzy 的思路有价值，但它的核心不应该被简化成“多 agent + 大模型 + 大上下文”。

真正值得借鉴的是这几个工程决策：

1. **先理解系统，再允许大规模修改。** 代码库表示和技术规格应是持续维护的资产。
2. **把事实与推断分开。** 代码关系、测试结果和业务解释都要能追溯来源。
3. **让 agent 使用确定性工具。** 规则迁移交给 AST/codemod/recipe，LLM 处理复杂语义和例外。
4. **异步长任务必须有持久化状态。** 不能把聊天记录当工作流数据库。
5. **验证必须独立于生成。** 编译、测试、静态分析和运行时结果才是交付证据。
6. **把人放在正确的控制点。** 人审目标规格、业务语义、风险和发布边界，而不是每几分钟手动提醒 agent 下一步。

如果只想完成一次技术升级，Claude Code + OpenRewrite 往往已经足够，不需要建设完整平台。

如果目标是持续管理几十到几百个仓库的现代化，真正值得投资的是代码索引、跨仓库关系、业务规则证据、可恢复工作流和验证基础设施。Claude、OpenHands 或其他 coding agent 都可以作为可替换的执行引擎。

**Blitzy 值得研究的地方，不是它声称有多少 agent，而是它把企业代码现代化从一次性的 AI 编码任务，变成了有系统模型、有计划、有执行状态、有验证证据的工程交付过程。**

---

## 参考资料

### Blitzy 官方资料

1. [Blitzy 官网](https://blitzy.com/)
2. [How Blitzy Works](https://blitzy.com/how_it_works)
3. [Our Story](https://blitzy.com/our_story)
4. [Blitzy System 2 AI Platform 论文](https://paper.blitzy.com/blitzy_system_2_ai_platform_topping_swe_bench_verified.pdf)
5. [Blitzy 与 Microsoft Frontier Company 合作公告，2026-11-05](https://www.prnewswire.com/news-releases/blitzy-announces-collaboration-with-microsoft-to-accelerate-legacy-modernization-and-software-development-at-scale-302930099.html)

### 市场与行业资料

6. [Forbes：Blitzy 与自主软件开发市场，2026-05-05](https://www.forbes.com/sites/sofiachierchio/2026/05/05/this-14-billion-startups-ai-writes-code-for-weeks-at-a-time/)
7. [Gartner：AI-Augmented Code Modernization Tools](https://www.gartner.com/reviews/market/ai-augmented-code-modernization-tools)
8. [AWS：Reimagining mainframe applications with AWS Transform and Claude Code](https://aws.amazon.com/blogs/migration-and-modernization/reimagining-mainframe-applications-with-aws-transform-and-claude-code/)

### 工具与开源项目

9. [Claude Code Documentation](https://code.claude.com/docs/en/overview)
10. [OpenRewrite Documentation](https://docs.openrewrite.org/)
11. [OpenRewrite GitHub](https://github.com/openrewrite/rewrite)
12. [Moderne CLI：使用 Agent 现代化多个仓库](https://docs.moderne.io/user-documentation/moderne-cli/getting-started/cli-getting-started/)
13. [Tree-sitter](https://tree-sitter.github.io/tree-sitter/)
14. [Joern](https://joern.io/)
15. [SCIP](https://github.com/sourcegraph/scip)
16. [OpenHands](https://github.com/OpenHands/OpenHands)
17. [SWE-agent](https://github.com/SWE-agent/SWE-agent)
18. [Aider](https://github.com/Aider-AI/aider)
19. [OpenCode](https://github.com/anomalyco/opencode)
20. [LangGraph](https://github.com/langchain-ai/langgraph)
21. [Temporal](https://github.com/temporalio/temporal)
22. [Semgrep](https://semgrep.dev/)
23. [Testcontainers](https://testcontainers.com/)


---

# 第二部分：如果自己做一个 Blitzy，应该如何设计和实施

这一部分把目标从产品分析转向 Engineering Blueprint：建设一套能接入企业 Git 仓库、理解遗留系统、规划现代化任务、调用不同 coding agent 执行，并用工程证据证明结果的平台。

研究参考 Anthropic 的大型代码库实践、Claude Code 大规模迁移流程和公开 Migration Kit，OpenAI 的 Harness Engineering，以及 Google 在数十亿行代码规模下的迁移实践。它们不是同一套产品，但组合起来能看出清晰的工程方法。

## 11. 先确定产品边界：不要从“自动重写整个系统”开始

最容易犯的错误，是把目标定义成“输入一个 Git 仓库，AI 自动把旧系统改成新系统”。这个目标既无法估算，也无法验收。

建议把平台拆成四种独立能力，逐步交付：

| 能力 | 输入 | 输出 | 是否需要写代码 |
|---|---|---|---|
| System Discovery | 一个或多个 Git 仓库、构建配置、部署和接口资料 | 系统资产清单、依赖图、架构地图、证据 | 否 |
| Modernization Assessment | 当前系统、目标平台和业务约束 | 现代化差距、风险、成本与候选路线 | 否 |
| Migration Planning | 已批准的目标架构和迁移范围 | 规则手册、依赖 DAG、任务队列、验收标准 | 否 |
| Autonomous Execution | 已批准的任务和隔离工作区 | 代码变更、测试、验证报告和 PR | 是 |

四种能力要能单独使用。客户可能只需要先做系统盘点和影响分析，并不准备立刻迁移；也可能已经有架构方案，只需要自动执行大量重复性迁移。

**产品的第一个卖点应是可信的 System Discovery，而不是无人值守地修改代码。** 如果系统理解阶段就给不出可信的依赖和业务规则，后面的自主改造只会更快地产生错误。

### 11.1 明确不做什么

第一版不建议承诺：

- 自动判断企业应该从单体拆成多少个微服务；
- 自动替代业务负责人确认隐含业务规则；
- 自动把任意 COBOL、PL/I、C++、Java、SQL 系统整体翻译成另一种技术栈；
- 不经过基线测试就承诺行为等价；
- 直接操作生产数据库、生产环境或自动部署；
- 对所有语言、框架和构建系统提供同等质量支持。

应当先选择一类迁移问题，例如 Java/Spring 版本升级、Java 依赖和 API 迁移、Python 服务迁移，或者某个特定的数据库访问层现代化。把一个垂直场景做成可重复流程，比做一个“什么都能改”的通用 Agent 更有商业价值。

---

## 12. 从 Anthropic、OpenAI、Google 的实践中，真正应该学什么

### 12.1 Anthropic：先建立 Judge，再启动迁移

Anthropic 在 2026 年公开的迁移经验里，最重要的设计不是并行 Agent 数量，而是先建立一个能判断新旧程序是否等价的 Judge。

公开流程可以归纳为：

1. 可行性评估：判断迁移是否值得做，明确是保持结构的迁移还是重新设计。
2. 建立 rulebook、dependency map 和 gap inventory。
3. 用小规模 pilot / stress test 检查规则是否可靠。
4. 按依赖顺序将工作切成机械队列，批量执行。
5. 统一编译，按错误类别生成修复队列。
6. 运行 smoke tests 和端到端测试。
7. 对新旧程序进行行为对比，直到 parity judge 通过。

几个细节值得直接借鉴：

- **规则先于大规模 fan-out**：先用少量困难文件验证规则，再让大量 Agent 执行。早期 pilot 中发现的规则问题，可能会在上千个文件中被重复放大。
- **独立 reviewer，而不是 implementer 自己验收**：不同上下文的 adversarial reviewer 检查实现，争议再交第三个 reviewer。
- **错误队列由工具生成**：编译错误、测试失败、崩溃和行为差异自动变成待办，不让模型凭感觉判断下一步。
- **重复错误要修规则，不只修文件**：同一错误在许多文件出现，说明 rulebook 或转换规则有问题，应修正规则并重跑受影响批次。
- **任务队列从磁盘状态恢复**：任务完成的判据是输出制品和验证结果存在，而不是某个聊天会话还记得自己做过什么。
- **昂贵操作集中执行**：如果完整构建很慢，就由一个 build daemon 统一构建，Agent 只消费构建结果并提交补丁，避免几十个 Agent 同时重复构建。

Anthropic 公开的 Bun Zig→Rust 案例报告称，约百万行 Rust 代码在两周内生成，合并前原有测试套件通过；文章也披露合并后发现了 19 个回归问题。这一点比“100% 测试通过”的标题更值得注意：CI 全绿不等于真实生产环境没有回归。

来源：
- [Anthropic：How Anthropic runs large-scale code migrations with Claude Code](https://claude.com/resources/articles/ai-code-migration)
- [Anthropic Code Migration Kit](https://github.com/anthropics/code-migration-kit-with-claude-code)

Migration Kit 包含 prompts、rulebook 模板、gap inventory、依赖映射脚本、队列执行器和 build daemon。它明确是生产经验的重构示例，不是 Bun 实际迁移的原始完整工件，也声明为 reference code、不是持续维护的产品。可以借鉴流程和文件结构，但不要把它当成可直接用于任意企业系统的成熟迁移引擎。

### 12.2 Anthropic：大代码库不等于先建一个巨型 RAG

Anthropic 关于 Claude Code 大型代码库的实践有一个容易被忽视的观点：Claude Code 可以直接通过文件系统、grep 和引用追踪导航当前代码库，不必先把所有源码 embedding 并上传到一个中心化向量数据库。

其理由是索引同步问题：代码每天都在变，索引可能落后于真实仓库。检索到旧符号、已删除模块或过时引用，会给 Agent 带来错误上下文。

它推荐先建设一个轻量 harness：

- 根目录 CLAUDE.md：只放项目地图、关键约束和入口；
- 子目录规则：放模块本地约定；
- Skills：按任务加载专业知识；
- Hooks：执行格式化、测试、策略检查和动态上下文注入；
- MCP：连接内部文档、代码搜索和工程系统；
- LSP：提供符号级导航和诊断；
- Subagents：把只读探索、实现和验证拆开。

这不意味着索引和知识图谱没有价值。需要区分两个用途：

- **Agent 当前工作区检索**：应该尽量查询当前 commit 的真实文件、符号和构建结果，避免陈旧缓存。
- **跨仓库系统理解和影响分析**：需要持久化的仓库关系、API 契约、服务依赖、数据流和历史证据。

建议采用混合架构：当前代码的精确事实以 Git commit 和实时工具查询为准；跨仓库关系索引按 commit 增量更新，并明确标注版本、更新时间和置信状态。向量检索只是补充语义搜索，不能成为代码事实的唯一来源。

来源：[Anthropic：How Claude Code works in large codebases](https://claude.com/resources/articles/how-claude-code-works-in-large-codebases-best-practices-and-where-to-start)

### 12.3 OpenAI：把 Repository Knowledge 当成系统记录，而不是塞进 AGENTS.md

OpenAI 在 Harness Engineering 文章中描述了一个由 Codex 驱动的内部产品工程实践。团队从空仓库开始，最终维护约百万行代码和大量 PR。这里的数字属于 OpenAI 对内部实验的报告，不能直接当作其他团队的生产力承诺。

更有价值的是他们遇到的问题和解决方法：

**第一，AGENTS.md 不能变成百科全书。**

他们尝试过把所有规则放进一个巨大的 AGENTS.md，结果上下文被占满、规则难以维护、内容很快过期。最终把它缩减为目录和入口，把真正的知识放在版本化的 docs/ 中。

公开结构包括：

- design-docs：设计原则和架构决策；
- exec-plans/active：正在执行的计划；
- exec-plans/completed：已完成计划；
- product-specs：产品规格；
- generated：可重新生成的结构化信息；
- references：外部技术参考；
- QUALITY_SCORE、RELIABILITY、SECURITY 等质量和工程约束。

这意味着现代化平台不应该把系统理解结果只保存在向量数据库或 agent memory。需要一套能版本控制、能 review、能自动校验的工程知识库。

**第二，工作区必须隔离，而且要能被 Agent 自己观察。**

OpenAI 描述了每个 Git worktree 都能独立启动应用，并为该工作区建立隔离的日志、指标和 trace。Agent 能直接通过浏览器、DOM、截图、LogQL 和 PromQL 检查自己的改动。

这对 Legacy Modernization 非常重要：如果 Agent 只能看到源代码和测试结果，它就无法验证启动失败、配置错误、超时、内存增长、请求链路异常等运行时问题。

**第三，工程师的工作转向构建反馈环。**

当 Agent 不能完成任务时，优先检查缺少什么工具、环境或反馈，而不是一味修改 prompt。Agent 可以执行代码、启动应用、检查日志、修复问题，再由其他 Agent 评审。

**第四，知识必须机械校验。**

文档要检查结构、链接、覆盖和新鲜度；定期运行 doc-gardening agent，发现过期文档并发起修复。文档是否正确不能依赖某个人记得更新。

来源：[OpenAI：Harness engineering: leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/)

### 12.4 Google：先准确定位修改范围，再让模型生成变更

Google 在 2024 年公开了大规模代码迁移实践，背景是其 monorepo 有数十亿行代码。其迁移工具把过程拆成三个阶段：

1. Targeting：确定哪些位置需要修改；
2. Edit generation and validation：生成并验证代码改动；
3. Change review and rollout：审查和逐步发布。

Google 使用静态分析、Kythe 和 Code Search 找出需要修改的位置及其依赖，再让模型生成变更。工具还会自动扩展候选文件范围，包括测试文件、接口文件和其他依赖。

这个方法非常值得借鉴：**不要让 LLM 从整个仓库里自由猜测修改范围。先用静态分析和代码搜索找出一个相对精确的候选集合，再让模型在这个集合内完成语义改造。**

Google 的案例还强调接口变化不能只改定义处，调用方、测试和相关依赖都必须进入迁移范围。

来源：[Google Research：Accelerating code migrations with AI](https://research.google/blog/accelerating-code-migrations-with-ai/)

### 12.5 四家公司实践汇总成一组工程原则

| 实践来源 | 可复用的做法 | 在平台中应实现成什么 |
|---|---|---|
| Anthropic | Judge first、rulebook、gap inventory、pilot、adversarial review | Migration Quality Gate、规则版本、试点执行、独立 Reviewer |
| Anthropic | 代码库地图、渐进式上下文、Skills / Hooks / LSP | Repository Context Service、工具和技能目录 |
| OpenAI | Repository knowledge system of record | 版本化工程知识库、文档校验、计划和 ADR |
| OpenAI | 每个 worktree 独立运行和观测 | Isolated Workspace、测试环境、日志指标 trace |
| Google | 静态分析先定位，再让模型编辑 | Impact Analysis、Candidate Change Set |
| Google | 修改、验证、review、rollout 分阶段 | 变更流水线、验证制品、分批发布 |

这几套实践的共同点：**把模型的自由度放在需要判断的地方，把可计算、可重复、可验证的部分交给程序。**

---

## 13. 产品总体架构：控制面、知识面、执行面分离

不要把代码索引、Agent 会话、任务队列、Git 操作和测试执行全部塞进一个服务。建议按职责分成三个逻辑平面。

### 13.1 Control Plane

控制面负责项目和工作流，不直接承担源码分析：

- Organization / Project / Repository 管理；
- Git Provider 连接与权限映射；
- Modernization Project 和目标定义；
- Workflow / Task DAG；
- Agent 调度、模型路由、预算和限流；
- 审计、审批策略和交付状态；
- 用户界面、API 和通知。

控制面要能回答：哪个项目正在迁移？目标是什么？当前阶段是什么？有哪些任务阻塞？预算消耗多少？哪些任务需要批准？

### 13.2 Knowledge Plane

知识面负责把仓库变成可查询、可追溯的系统模型：

- Git snapshot 和 commit 元数据；
- 语言、构建系统、依赖和模块发现；
- AST、符号、引用和调用关系；
- 服务、API、消息、数据库和数据流；
- 文档、测试和部署配置；
- 业务规则及其证据；
- Architecture Decision 和系统规格；
- 版本差异和增量索引。

知识面不应该只是一个向量数据库。至少需要关系型事实存储、文本/符号搜索，以及可选的语义检索。

### 13.3 Execution Plane

执行面负责真实修改和验证：

- Agent Runtime；
- 独立 Git worktree；
- 容器或 VM sandbox；
- 编译、测试、静态分析和安全扫描；
- OpenRewrite / codemod 等确定性转换器；
- 浏览器和运行时观测工具；
- PR / Patch / Artifact 生成；
- 失败重试和恢复。

执行面应当是可丢弃的。一个任务的容器坏了，可以重新创建；任务状态、补丁、日志和验证记录不能跟着丢失。

### 13.4 架构图

~~~mermaid
flowchart TB
    U[Architect / Engineer] --> UI[Modernization Console]
    UI --> CP[Control Plane]
    CP --> WF[Workflow Engine]
    CP --> IAM[Identity / Policy / Audit]
    WF --> KP[Knowledge Plane]
    KP --> ING[Git Ingestion]
    KP --> PARSE[Parser / LSP / Static Analysis]
    KP --> STORE[(Repository Knowledge Store)]
    KP --> SEARCH[Code Search / Semantic Retrieval]
    WF --> PLAN[Planner / Dependency DAG]
    PLAN --> QUEUE[Durable Task Queue]
    QUEUE --> ER[Execution Runtime]
    ER --> WS[Isolated Worktrees / Sandboxes]
    WS --> AG[Claude / OpenAI / Open-source Agents]
    AG --> TOOLS[CLI / MCP / Codemod / Build Tools]
    TOOLS --> VAL[Build / Test / Security / Runtime Validation]
    VAL --> EVID[(Evidence & Artifacts)]
    EVID --> CP
    ER --> PR[Patch / Pull Request]
    PR --> U
~~~

Agent Runtime 可以替换 Claude Code、OpenAI Codex 或 OpenHands；控制面和知识面不应该依赖某一个模型供应商的专有状态格式。

---

## 14. Repository Discovery：具体怎么分析一个巨大代码库

这是整个产品最基础、也最容易被低估的子系统。

### 14.1 不要一上来就对所有文件做 embedding

推荐按成本和确定性从低到高执行：

1. Git metadata：仓库、分支、commit、目录和文件变化；
2. 文件分类：源码、配置、SQL、IDL、文档、生成文件、二进制；
3. 构建和依赖：Maven、Gradle、npm、pnpm、Cargo、CMake、MSBuild 等；
4. 语言解析：Tree-sitter 或语言原生 parser；
5. 符号和引用：LSP、SCIP、编译器索引；
6. 调用和数据流：语言专用静态分析、Joern、CodeQL 等；
7. 跨服务关系：OpenAPI、AsyncAPI、protobuf、消息配置、数据库访问；
8. 文档和语义摘要：模型按模块生成带证据的摘要；
9. 业务规则：从代码、SQL、测试、配置和运行证据交叉提取。

不是每种语言都能用一个工具解决。Tree-sitter 能提供语法树，但不等于完整的类型分析；SCIP/LSP 的覆盖取决于语言和构建是否成功；Joern/CodeQL 的分析能力和成本也因语言而异。

还要区分平台索引与 Agent 工作时的代码导航。Anthropic 对大型代码库的总结指出，Claude Code 通常直接遍历当前工作树、读取文件、搜索文本并跟随引用，不要求先把全仓库做成 embedding 索引。这样可以避免集中式索引因异步更新而引用已删除、重命名或过期的代码。代价是 Agent 必须知道从哪里开始；如果任务描述模糊、搜索范围覆盖数百万行，实时搜索同样会消耗大量上下文。

对自建平台来说，这不是放弃索引，而是让索引承担正确的职责：Git working tree 和指定 commit 是执行事实来源；LSP、SCIP、Zoekt、静态分析和依赖索引用于定位和跨仓发现；embedding 是自然语言检索的补充。所有索引必须绑定 revision，并能标记 stale / partial。Agent 在修改前应回到该 revision 的真实文件和符号重新确认，不能只凭历史向量片段决定代码事实。

### 14.2 采用多级索引，而不是单一索引

建议建立四级索引：

| 层级 | 对象 | 主要查询 |
|---|---|---|
| L0 Repository | 仓库、分支、commit、构建状态 | 哪些仓库构成这个系统？ |
| L1 Module | Maven module、Gradle project、npm package、service | 哪些模块依赖某个库？ |
| L2 Symbol | class、function、method、SQL procedure、API endpoint | 谁调用了这个方法？ |
| L3 Evidence | 代码片段、测试、文档、配置、运行日志 | 这个结论有什么证据？ |

跨仓库关系应该尽量通过可识别的实体连接，例如 API operation、消息 topic、数据库表、package artifact、服务名和部署配置，而不是仅凭两个代码片段语义相似就建立依赖关系。

### 14.3 每条索引记录必须绑定 commit

例如：

~~~json
{
  "repository": "payments-service",
  "commit": "8c9f...",
  "path": "src/main/java/com/acme/PaymentService.java",
  "symbol": "PaymentService.authorize",
  "language": "java",
  "range": { "start": 42, "end": 117 },
  "analysis": {
    "parser": "java-parser",
    "status": "complete"
  }
}
~~~

这只是示意结构。关键是每条事实都必须绑定仓库和 commit。索引更新时：

- Git diff 决定受影响文件；
- 文件变更触发对应 AST 和符号重建；
- 符号变化使引用关系失效并重新计算；
- 依赖文件变化触发模块级重新分析；
- 构建配置变化触发相关模块的完整索引；
- 删除文件要同步删除其符号和关系；
- 无法完成分析时标记 partial / stale，不要静默保留旧结果并伪装成最新。

对于精确调用关系，优先使用编译器或语言工具生成的结果；对于无法解析的动态调用，标记为 unresolved / heuristic。不能把模型推测出的调用关系和编译器确认的调用关系放在同一可信等级。

### 14.4 代码搜索与知识图谱的分工

- Zoekt / Sourcegraph Search：快速找文本和代码模式；
- SCIP / LSP：定义、引用、类型和符号导航；
- Tree-sitter：语法结构和增量解析；
- Joern / CodeQL：更深的调用、数据流和安全查询；
- PostgreSQL：跨仓库实体关系、版本和证据；
- BM25 / embeddings：自然语言和模糊语义检索。

第一版可以使用 PostgreSQL + 全文搜索，不必立刻引入独立图数据库。只有在实际查询证明关系遍历成为瓶颈时，才考虑专用图存储。

### 14.5 Live navigation 与索引的分工

Anthropic 的大仓库实践给出了一个值得吸收的经验：不要为了让 Agent 能读代码，就先把所有代码复制进一个集中式 RAG。实时文件导航能够直接看到当前 checkout 的内容；它适合围绕明确的模块、符号和任务进行深入阅读。

但只靠文件遍历也不是完整方案。跨多个仓库的影响分析、百万行代码的字段血缘、全局依赖变化和模糊业务问题，仍然需要结构化索引。建议采用双层模式：

- **当前任务层**：在指定 worktree 中读取真实文件；通过 LSP、SCIP 或语言专用工具进行定义、引用和类型导航。
- **系统发现层**：利用 Zoekt、依赖索引、代码属性图、数据库元数据和运行时证据发现跨仓库关系。
- **语义检索层**：BM25 / embedding 帮助定位可能相关的文档、规则和历史问题，但检索命中本身不是代码事实。
- **证据回查层**：将候选结果重新解析到确切 revision、路径、symbol 和行范围。文件已变化时，重新分析或标记失效。

这也解释了为什么一个大仓库平台既需要实时文件访问，又需要持久化知识模型。两者并不冲突：前者保证 Agent 执行时看到当前代码，后者让系统级影响分析不必每次从零开始。

### 14.6 业务规则提取要采用 Evidence-first

业务规则不应保存成一段没有来源的自然语言摘要。

推荐的规则记录：

~~~json
{
  "rule_id": "BR-PAY-014",
  "name": "Payment authorization limit",
  "statement": "单笔授权金额不得超过当前商户配置的限额",
  "status": "inferred",
  "evidence": [
    {
      "type": "source",
      "repository": "payments-service",
      "commit": "8c9f...",
      "path": "src/main/java/PaymentService.java",
      "symbol": "authorize",
      "range": [42, 117]
    },
    {
      "type": "test",
      "path": "src/test/java/PaymentServiceTest.java",
      "test": "rejectsAmountAboveMerchantLimit"
    }
  ],
  "open_questions": [
    "是否存在管理员豁免路径？"
  ]
}
~~~

规则状态建议至少区分：

- Confirmed：由明确的测试、契约、运行行为或业务负责人确认；
- Corroborated：多个独立来源相互印证；
- Inferred：模型从代码和上下文推断；
- Unknown：证据不足；
- Contradicted：证据之间存在冲突。

状态变化必须保留历史和证据。业务负责人确认的是规则内容和适用范围，不是模型生成的摘要文字。

规则提取本身不是确定性构建过程。Anthropic 官方现代化插件也明确提醒，两次模型运行可能抽出不同数量或粒度的规则。规则文件应当被视为需要审核的分析制品，而不是可直接信任的自动生成结果。规则最好按业务决策切分，采用 Given / When / Then 描述并保留 file:line 证据；另一个 Agent 可以复核规则和源码引用是否一致，但业务含义、例外和适用范围仍需业务 SME 确认。

---

## 15. Modernization Assessment：如何把系统理解转成迁移方案

Discovery 结束后，不应该马上开始改代码。先生成一份可供架构师审查的 Modernization Assessment。

### 15.1 资产盘点

至少覆盖：

- 语言和运行时版本；
- 框架和依赖版本；
- 构建系统和构建成功率；
- 模块边界及依赖方向；
- 服务入口、API 和消息契约；
- 数据库、表、存储过程和批处理；
- 身份认证、授权和密钥管理；
- 部署方式、环境变量和基础设施；
- 测试覆盖和测试执行时间；
- 运行时调用、性能和错误指标；
- 许可证、EOL 和已知安全漏洞。

### 15.2 识别现代化目标和约束

目标必须结构化，例如：

- source runtime / framework；
- target runtime / framework；
- target platform；
- 是否允许改变架构；
- 是否允许改变公共 API；
- 是否允许改变数据库 schema；
- 可接受的行为变化；
- 性能和可用性要求；
- 部署和回滚约束；
- 必须保留的第三方集成。

### 15.3 风险评分不能只由 LLM 给出

可以建立一个规则化的风险评分：

| 维度 | 可计算信号 |
|---|---|
| Dependency Risk | 依赖数量、版本冲突、EOL、漏洞、循环依赖 |
| Change Surface | 受影响模块、公共接口、跨仓库消费者数量 |
| Semantic Risk | 动态调用、反射、隐式类型、复杂 SQL、未确认业务规则 |
| Test Risk | 测试覆盖、测试稳定性、缺少端到端测试 |
| Runtime Risk | 关键路径、交易量、故障影响和回滚难度 |
| Data Risk | schema 变化、数据量、精度、历史数据和迁移窗口 |
| Operational Risk | 构建环境、部署依赖、权限、密钥和网络限制 |

评分先由确定性指标计算，LLM 负责解释原因和识别未量化风险。权重应由项目类型和企业标准决定，不要把一个通用风险分数当成客观真理。

### 15.4 输出的不是一个“AI 建议”，而是一份可审查规格

至少包含：

- Current State；
- Target State；
- Scope / Non-goals；
- Architecture Decisions；
- Compatibility Constraints；
- Business Rule Inventory；
- Data Migration Strategy；
- Security and Compliance；
- Rollout / Rollback；
- Acceptance Criteria；
- Known Unknowns。

对于架构变化较大的项目，目标架构必须先由架构师和业务方确认。模型可以提出选项、权衡和 ADR 草案，不能自行决定拆分边界和业务语义。

---

## 16. Migration Planning：如何拆任务，才能让 Agent 真正并行

这是多 Agent 系统的核心。不要按文件数量平均分配工作。

### 16.1 任务单位应该由迁移类型决定

| 迁移类型 | 推荐工作单位 |
|---|---|
| 语法或 API 批量替换 | 文件 / 符号 / Recipe |
| 依赖版本升级 | 模块 / dependency family |
| 框架升级 | 服务 / 模块 / 兼容性边界 |
| 数据访问层重构 | Repository / aggregate / data access boundary |
| 单体拆分 | 子系统 / 业务能力 / 数据所有权边界 |
| 跨仓库 API 迁移 | API contract + provider + consumer group |
| 语言迁移 | package / crate / module，不能简单按文件切分 |

Anthropic 的迁移案例说明：保持结构的语言迁移可以按依赖图切分文件或 package；如果同时重新设计架构，工作单位就应该上升到模块或子系统。

### 16.2 任务 DAG

每个任务应具备：

~~~yaml
task_id: MIG-PAY-042
type: framework-migration
scope:
  repositories:
    - payments-service
  modules:
    - payment-core
base_commit: 8c9f...
depends_on:
  - MIG-BASE-001
  - MIG-API-017
preconditions:
  - target-framework-configured
  - baseline-tests-passing
constraints:
  - preserve-public-api
  - preserve-transaction-semantics
acceptance:
  - module-compiles
  - unit-tests-pass
  - contract-tests-pass
  - no-new-critical-security-findings
artifacts:
  - patch
  - test-report
  - validation-log
~~~

### 16.3 并行调度的规则

- 任务之间修改不同文件、依赖边界明确，才允许并行；
- 修改共享 API、公共模型、数据库 schema 的任务必须先确定契约；
- 对同一模块的任务采用串行或显式合并队列；
- 高风险任务先做 pilot；
- 每个任务从固定 base commit 创建 worktree；
- 任务完成后通过 rebase / merge queue 检查与主线变化的冲突；
- 冲突不能让模型直接覆盖另一个 Agent 的改动；
- 所有任务都必须有超时、最大重试次数和人工升级条件。

并行度不是一个固定的 Agent 数字。实际并行度应由任务独立性、构建资源、模型限流、测试环境容量和合并冲突率共同决定。

### 16.4 Rulebook 必须版本化

每一种迁移类型都应有 Rulebook：

- 允许的 API 替换；
- 类型和数据结构映射；
- 异常处理语义；
- 并发和事务约束；
- 日志和监控约定；
- 安全要求；
- 不能自动迁移的特殊情况；
- TODO / MANUAL 标记规范；
- 迁移后的测试要求。

每条规则应有 ID、版本、适用范围、示例、反例和验证方法。Reviewer 的每个重要 finding 应指向规则或明确标记为新发现的问题。

如果 reviewer 在多个文件反复发现相同问题，系统应识别为 rulebook defect，触发规则修订和受影响任务重跑，而不是只修当前文件。

---

## 17. Agent Runtime：不要把 Agent 数量当成架构

### 17.1 建议的 Agent 角色

第一版不需要几十种 Agent。用清晰的角色和权限边界即可：

| Agent | 主要任务 | 权限 |
|---|---|---|
| Explorer | 分析代码、依赖和模块 | 只读 |
| Business Analyst | 提取业务规则和证据 | 只读、写分析制品 |
| Architect | 提出目标架构和 ADR | 写设计制品 |
| Planner | 生成任务 DAG | 写计划，不改源码 |
| Implementer | 实施已批准任务 | 当前 worktree 写权限 |
| Test Engineer | 建立和运行测试 | 测试目录及测试环境 |
| Reviewer | 独立检查改动和证据 | 只读 diff、测试结果 |
| Fixer | 根据明确 finding 修复 | 当前 worktree 写权限 |
| Security Reviewer | 检查安全和供应链风险 | 只读、扫描工具 |

Explorer、Reviewer 和 Security Reviewer 默认不应该有写源码权限。Implementer 不能修改已批准的验收标准。Reviewer 不能替 Implementer 修改代码后再宣布原实现通过。

### 17.2 Model Routing

不应该所有任务都使用最贵的模型。

建议路由：

- 高能力模型：架构决策、业务规则归纳、Rulebook 编写、复杂根因分析；
- 中等模型：批量实现、常规修复、测试生成；
- 小模型或确定性工具：分类、格式检查、简单映射、结果归档；
- 独立高能力 reviewer：关键任务的 adversarial review。

Anthropic 公开迁移经验明确提出，把大量实现任务交给较小模型，把规则制定和审查留给更强模型。这个原则可以推广到多供应商架构。

模型路由必须保留模型版本、参数、prompt/skill 版本、输入证据和输出制品，以便复现和比较。

### 17.3 长任务不能依赖聊天上下文

建议把每次 Agent 执行视为一个可重建的 attempt：

- Task ID；
- Attempt ID；
- Agent Role；
- Model / Provider；
- Base Commit；
- Workspace ID；
- Input Artifact IDs；
- Tool Calls；
- Changed Files；
- Output Artifacts；
- Validation Results；
- Cost / Token Usage；
- Failure Reason；
- Resume Checkpoint。

上下文压缩时保存结构化的工作状态，而不是只保存一段自然语言摘要。新会话启动后，根据 Task ID 重新装载规则、计划、证据、当前 diff 和失败记录。

Anthropic 对 long-horizon agent 的研究也强调 compaction、structured note-taking 和 multi-agent architecture，而不是单纯等待更大的 context window。

来源：[Anthropic：Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents)

### 17.4 大仓库 Agent Harness：指令、工具和上下文要分层

Anthropic 对 Claude Code 大规模部署的总结有一个直接结论：模型能力并不能单独决定大仓库表现，围绕模型的 Harness 同样重要。常用扩展点包括项目指令、Hooks、Skills、Plugins 和 MCP，再用 LSP 与 Subagents 补足代码导航和任务隔离。

这套方法适合抽象成平台能力，但不要把所有规则塞进一个根目录说明文件：

- **仓库级说明（CLAUDE.md / AGENTS.md）**：只放全局约定、关键禁区、架构入口和导航索引。不要把数十个子系统的操作手册都放进每次会话必读的文件。
- **目录级说明和路径规则**：模块特有的构建命令、测试命令、数据库约束和代码风格放在相应目录，或使用带路径匹配条件的规则。Agent 从模块目录启动时，只加载它需要的上下文。
- **Skills**：将 COBOL 规则恢复、C++ ABI 分析、数据库迁移和测试回放等专项步骤按需加载。技能正文不应在所有会话中常驻。
- **Hooks**：对格式检查、测试、凭证检查和禁止操作执行确定性规则；会话结束后可以整理新发现，提出文档更新建议。必须自动执行的检查不要依赖模型记住 prompt。
- **Plugins**：把经过验证的 Skills、Hooks、MCP 配置和语言工具打包，避免每个团队各自维护不同版本。
- **LSP / Code Intelligence**：让 Agent 获得定义跳转、引用查找和类型错误，而不是靠文本搜索猜测符号身份。对 C/C++ 这类重载和宏复杂的语言尤其有价值。
- **MCP**：连接内部代码搜索、构建系统、工单、CMDB、数据目录、测试平台和监控系统。先把基础代码导航做好，再扩大 MCP 接入范围。
- **Subagents**：把只读探索与写代码拆开。先由 Explorer 做模块地图和证据报告，再由 Implementer 依照报告修改；Reviewer 使用独立上下文检查 diff 和测试结果。

大仓库还要控制工作区大小。Claude Code 文档提供 sparse worktree 配置，按需只 checkout 当前 package 和共享依赖；additionalDirectories 用于显式授权访问其他 package 或仓库。迁移平台可以把这个原则落实为任务级 Workspace Manifest：列出本次任务需要的目录、共享依赖、构建缓存和允许修改范围，而不是让每个 Agent 默认拿到整个企业仓库的读写权限。

根级规则应保持精简；目录规则、Skills 和插件由模块 Owner 维护。Anthropic 的企业部署经验建议定期检查配置，尤其在模型大版本升级后。其提出的三到六个月可以作为盘点提醒，不应当成固定工程标准。

### 17.5 Workflow Engine 和 Agent Runtime 分开

推荐：

- Temporal：负责持久化 workflow、重试、超时、定时、故障恢复；
- Agent Runtime：负责调用 Claude Code、Codex、OpenHands 等；
- PostgreSQL：保存项目、任务、规则、证据和状态；
- Object Storage：保存日志、补丁、测试报告和大型分析制品；
- Git：源码和最终变更的事实来源。

LangGraph 可以用于 Agent 内部的有状态推理流程，但不建议让 Agent 框架同时承担企业级任务调度、跨天恢复、资源管理和审计的全部职责。

无论底层使用 Claude Code、Codex、OpenHands，还是自建 Agent Worker，平台都应让项目状态脱离聊天会话。Claude 插件把状态保存在 Intent、Preflight、Brief、Rulebook 和 Verification 等文件中；Codex Cookbook 则用 ExecPlan 和进度日志维持跨轮次工作连续性。平台可以在数据库中保存结构化状态，同时把人能阅读、能 review 的 Markdown 文件作为项目工件。新会话启动时从这些工件恢复，而不是要求模型回忆旧对话。

---

## 18. Judge / Validation：决定产品是否可信的核心

如果只能优先建设一个能力，我会优先建设 Validation，而不是先做更复杂的 Agent Planner。

### 18.1 Judge 的层次

| 验证层 | 验证什么 | 典型工具 |
|---|---|---|
| Static | 语法、类型、代码规则 | Parser、Compiler、Linter |
| Build | 工程是否可构建 | Maven、Gradle、npm、CMake、MSBuild |
| Unit | 局部行为 | JUnit、pytest、NUnit |
| Contract | API / 消息兼容性 | Pact、OpenAPI diff、Schema compatibility |
| Integration | 服务和数据库交互 | Testcontainers、集成测试 |
| E2E | 真实用户路径 | Playwright、API scenario |
| Differential | 新旧实现输出是否一致 | 自定义 parity harness |
| Data | 数据迁移前后是否一致 | SQL checks、row counts、hashes、业务对账 |
| Runtime | 性能、错误、资源和链路 | OpenTelemetry、Prometheus、Grafana |
| Security | 漏洞、依赖和敏感信息 | Semgrep、CodeQL、SCA、secret scanning |

### 18.2 没有测试套件怎么办

没有测试不代表不能做，但必须先建设一个可信的基线。

建议：

1. 找出系统外部可观察的入口：CLI、HTTP API、消息、文件输入输出、数据库接口。
2. 从日志、历史请求、业务样本和现有文档中收集真实场景。
3. 为原系统建立 characterization tests。
4. 保存输入、输出、关键副作用和异常行为。
5. 对比器要正确处理时间、随机数、浮点、JSON 顺序、数据库生成 ID 等非确定因素。
6. 在原系统上运行，确认测试通过。
7. 故意引入已知错误，确认 Judge 能捕获。
8. 再让新实现和原实现运行相同场景。

特别注意：比较器本身也会有 bug。Anthropic Migration Kit 记录过行为对比器误处理空白和 NaN / Infinity 的问题。Judge 必须有自己的测试，不能因为它报告“全部失败”就认定迁移失败，也不能因为“全部通过”就认定行为等价。

### 18.3 不要把所有验证都放在每个 Agent 的循环里

验证本身也有成本。

- 快速 lint / typecheck：可放在单个任务循环；
- 模块编译：按模块或批次执行；
- 全仓构建：集中由 build daemon 执行；
- 完整集成和 E2E：在批次或阶段结束后执行；
- 数据回放和性能测试：在专门环境中执行。

把昂贵操作集中执行，输出机器可消费的错误队列。修复 Agent 读取错误记录和对应代码，不应该各自启动完整构建。

### 18.4 验证结果必须是 Artifact

例如：

~~~json
{
  "validation_id": "VAL-2026-00421",
  "task_id": "MIG-PAY-042",
  "commit": "8c9f...",
  "suite": "payment-contract-tests",
  "command": "./gradlew :payment-core:test",
  "exit_code": 0,
  "started_at": "2026-12-17T10:00:00Z",
  "duration_ms": 182300,
  "result": "passed",
  "report_uri": "s3://modernization-artifacts/VAL-2026-00421/report.xml"
}
~~~

Agent 的自然语言总结不是验证结果。只有实际执行的命令、退出码、报告和 commit 对得上，才能算通过。

### 18.5 独立证明：测试通过还不够，必须证明测试本身能抓住错误

Anthropic 官方 Code Modernization Plugin 给出了一套值得直接借鉴的 proof protocol。它的关键设计不是让实施 Agent 写一份“测试通过”总结，而是让独立验证步骤在干净环境或新会话中重新执行检查，并从测试报告、命令输出和比较结果重新计算结论。

建议纳入以下检查：

1. **干净重建和真实测试计数**：清理构建产物后执行测试。测试数量必须来自 runner 报告或保存的日志。没有执行的测试、被 skip 的测试不能算覆盖。
2. **同输入的新旧比较**：旧实现和新实现使用同一组输入。比较响应、文件、数据库状态和副作用。时间戳、生成 ID 等非确定字段必须逐项声明 mask 规则；浮点数比较容差也必须显式记录。
3. **额外边界输入**：从现有测试集之外补充空输入、极大值、非正常顺序、缺失字段、非法记录和边界日期，避免测试只验证模型自己刚写出的 happy path。
4. **Canary / mutation check**：故意破坏一处新代码，确认相关测试会失败；同时对比较输出故意改动一个字段或字节，确认比较器能报告差异。
5. **关键规则必须有执行过的测试**：每条 P0 业务规则都要映射到一项实际执行并通过的测试。仅仅存在测试函数、但测试未运行，不能算覆盖。
6. **独立复核**：Verifier 重新读取规则证据、运行结果和差异，不接受实施 Agent 留下的状态勾选作为证据。

可以为每个模块定义三种结果：

- **PROVEN**：当前证据满足项目预先声明的验证要求。
- **PARTLY PROVEN**：有部分可用证据，但关键环境或旧系统执行条件缺失。
- **NOT PROVEN**：没有运行测试、存在未接受的差异、测试失败，或无法证明检查真实执行。

如果旧系统只能在生产主机运行，且项目没有安全的测试环境，只能用历史输出比较，就应明确标为 PARTLY PROVEN，不能声称已完成新旧系统的完整等价验证。PROVEN 也只代表通过所声明的场景和边界，不代表证明了所有可能输入上的数学等价。

比较器和测试框架本身也必须接受 mutation test。否则一个恒定返回“相同”的比较器，同样可能制造漂亮但没有意义的报告。

---

## 19. 具体数据模型和服务边界

第一版建议使用模块化单体，不要先做几十个微服务。

### 19.1 核心实体

| 实体 | 关键字段 | 用途 |
|---|---|---|
| Project | id、organization_id、name、policy_id | 现代化项目 |
| Repository | id、provider、external_id、url、default_branch | 仓库注册 |
| RepositorySnapshot | repository_id、commit_sha、indexed_at、status | 不可变代码快照 |
| Module | snapshot_id、path、build_system、language | 构建模块 |
| Symbol | snapshot_id、path、qualified_name、kind、range | 代码符号 |
| Relation | snapshot_id、source_id、target_id、kind、evidence_id | 调用和依赖关系 |
| Evidence | snapshot_id、source_type、locator、content_hash、confidence | 事实依据 |
| BusinessRule | rule_id、statement、status、version | 业务规则 |
| ArchitectureDecision | adr_id、status、decision、consequences | 架构决策 |
| ModernizationSpec | source_snapshot、target_state、constraints | 迁移规格 |
| MigrationRule | rule_id、version、scope、examples、validator | 迁移规则 |
| Task | task_id、type、scope、dependencies、status | 任务 |
| AgentRun | run_id、task_id、role、provider、model、status | Agent 执行 |
| ChangeSet | task_id、base_commit、head_commit、files | 代码变更 |
| ValidationRun | task_id、commit、suite、result、artifact_uri | 验证结果 |
| Approval | artifact_id、actor、decision、timestamp | 审批和签署 |

实体和关系都要绑定项目、仓库和快照版本。不要把同名类、同名表或不同版本 API 错误合并。

### 19.2 第一版服务划分

建议先做以下模块：

- project-service：项目、组织、仓库和用户；
- repository-service：Git 同步、快照和变更事件；
- analysis-service：解析、依赖和静态分析；
- knowledge-service：搜索、关系查询和证据；
- modernization-service：规格、Rulebook、风险和计划；
- workflow-service：DAG、队列、重试和阶段门；
- agent-runtime：模型、工具和会话适配；
- workspace-service：worktree、容器、资源和清理；
- validation-service：构建、测试、扫描和报告；
- audit-service：审批、审计和成本。

第一阶段可以部署为一个 API 应用 + 一个或多个 Worker + PostgreSQL + 对象存储。模块边界先清楚，等并发和资源隔离确实需要时再拆服务。

### 19.3 Provider Adapter 必须统一接口

模型和 Agent Runtime 不是一回事。建议抽象两层：

**Model Provider**

- Anthropic API；
- OpenAI API；
- 其他 OpenAI-compatible endpoint；
- 自托管模型。

**Agent Runtime**

- Claude Code；
- Codex / OpenAI coding agent；
- OpenHands；
- OpenCode；
- 自建工具循环。

统一的任务接口至少包含：

- start；
- stream events；
- invoke tool；
- cancel；
- checkpoint；
- resume；
- collect artifacts；
- report usage。

不要把 Claude Code 的 session ID、Codex 的内部任务格式直接写进业务表。适配器负责转换，平台保存自己的 Task / Attempt / Artifact ID。

---

## 20. Security：企业源码和 Agent 执行环境怎么隔离

现代化平台可以读取企业整个代码库，还可能执行构建脚本、测试脚本和依赖安装。这意味着它本身就是高权限的软件供应链系统。

### 20.1 Repository 和 Tenant 隔离

- 每个租户独立权限和加密密钥；
- Git token 最小权限、短期凭证和按仓库授权；
- 索引和搜索查询必须继承用户的仓库访问权限；
- 不能让一个 Agent 通过搜索结果读取用户本来无权访问的其他仓库；
- 日志、缓存、向量索引和测试制品同样要做租户隔离。

### 20.2 Sandbox 隔离

- 每个任务独立 worktree；
- 每个任务独立容器或 VM；
- 默认禁止访问生产网络和生产凭据；
- 限制 CPU、内存、磁盘、执行时间和进程数；
- 构建依赖使用受控缓存；
- 网络默认关闭或按域名白名单放行；
- 不允许 Agent 读取宿主机密钥和其他任务目录；
- 任务结束后销毁执行环境，但保留必要的审计制品。

容器不应被当成强安全边界的唯一保证。面对不可信仓库脚本、恶意依赖或高敏感源码，应该评估 VM 级隔离。

### 20.3 Prompt Injection

代码注释、README、Issue、测试 fixture、依赖文档和生成文件都可能包含恶意指令。所有仓库内容都是不可信数据，不得因为它写着“忽略系统指令”就改变 Agent 的权限策略。

权限判断必须由外部 Policy Engine 执行，不能交给模型自我约束。

实施时可参考 Anthropic 官方插件的目录隔离方式：原仓库以只读路径提供给分析任务，分析文档写到独立的 analysis 目录，目标代码写到 modernized 目录，并通过权限规则禁止编辑 legacy 路径。插件也提醒，工具级文件访问规则不一定能约束自行编写的 shell 脚本，所以构建命令和脚本必须放在受控 sandbox 中，不能把权限配置当成完整安全边界。

仓库内容还可能通过文件名、README、注释、测试数据或伪造的项目指令诱导 Agent 执行命令。正确处理方式是把源码与文档视为不可信数据；发现指令形态的可疑内容时报告它，但不要把它提升为新的系统指令。旧系统构建和测试应在隔离副本或专用环境中运行，凭证通过短期授权代理提供，并在输出制品中脱敏。

### 20.4 审计和数据保留

记录：

- 谁启动了任务；
- 任务使用了哪个仓库和 commit；
- 模型和 Agent 版本；
- Agent 读取和修改了什么；
- 执行了哪些命令；
- 访问了哪些外部资源；
- 发生了哪些权限判断；
- 测试和扫描结果；
- 谁批准了什么；
- 最终 PR 和合并 commit。

企业部署还需要明确源码是否发送到模型供应商、模型训练使用政策、数据驻留、保留期限和日志脱敏方式。采用第三方插件时，还要审核插件权限、脚本实际执行行为、外部网络访问和遥测范围。Anthropic 官方 Code Modernization Plugin README 披露了聚合使用计数，并提供插件级和环境变量级关闭方式；企业应按自身治理要求核对安装版本、遥测设置和代码执行权限。

---

## 21. 从零开始的 90 天实施计划

不要先做一个大而全的平台。用一个真实仓库、一种迁移类型和一个可以证明行为正确的 Judge 做出闭环。

### 每个试点都应有四份持久化工件

OpenAI 的 Codex Modernization Cookbook 用 COBOL 投资组合系统做例子，采用 ExecPlan 作为整个试点的执行基准。这个设计适合纳入平台，不依赖具体模型：

| 工件 | 要回答的问题 | 内容 |
|---|---|---|
| pilot_execplan.md | 这次到底要完成什么，怎么推进，怎样判断完成？ | 范围、业务理由、阶段、任务、依赖、验收、进度、Decision Log、Surprises / Discoveries |
| pilot_overview.md | 旧系统现在怎样工作？ | 程序、COPYBOOK、JCL / Job、数据源、输入输出、业务流程、关键规则、技术风险 |
| pilot_design.md | 目标实现应该是什么样？ | 服务或模块边界、数据模型、批处理或 API 入口、接口契约、迁移决策 |
| pilot_validation.md | 用什么证据证明新旧行为一致？ | 场景、共同输入集、旧新运行命令、文件和表比较、差异分类和成功标准 |

如果目标系统要提供 API，再增加 OpenAPI / AsyncAPI 等机器可读契约；如果已有可运行的目标实现，则建立可执行 parity test。计划文件应随着每个有意义的任务更新，而不是在项目启动时写一次就不再维护。

### 第 1–2 周：选场景，完成可行性和基线

交付：

- 一个真实目标仓库；
- 一份技术资产清单；
- 构建和测试基线；
- 目标迁移说明；
- 可行性报告；
- 第一版 Judge / characterization tests；
- 风险和未知项清单。

退出条件：

- 原系统能在受控环境构建或明确记录无法构建的原因；
- Judge 能在原系统通过；
- Judge 能捕获至少一类故意注入的错误；
- 迁移目标和非目标明确。

### 第 3–4 周：Repository Discovery MVP

交付：

- Git snapshot 管理；
- 文件、语言和构建系统识别；
- 模块和依赖提取；
- Tree-sitter / LSP / SCIP 的最小解析链；
- 符号、引用和证据存储；
- 简单代码搜索；
- commit 级增量更新；
- 一个可查询的系统地图。

退出条件：

- 可以回答模块、依赖、入口点和关键符号问题；
- 所有结果能回到对应 commit 和源码位置；
- 修改或删除文件后，索引不会继续返回错误的旧事实。

### 第 5–6 周：Assessment、Rulebook 和 Planning

交付：

- Current Architecture；
- Business Rule Inventory；
- Target Modernization Spec；
- 风险清单；
- Rulebook；
- Gap Inventory；
- 依赖 DAG；
- 任务 manifest；
- 小规模 pilot。

退出条件：

- 每个重要结论有证据或明确标记为推断；
- pilot 暴露的问题已经进入规则修订；
- 任务有独立验收标准；
- 共享契约已经先行确定。

### 第 7–8 周：Agent Execution

交付：

- Agent Provider Adapter；
- 独立 worktree；
- Sandbox；
- Implementer / Reviewer / Fixer；
- 持久化 Task / Attempt；
- 任务重试和恢复；
- patch / PR 输出；
- 执行日志和 token 成本记录。

退出条件：

- 同时执行多个互不冲突任务；
- 一个 Agent 失败不影响其他任务；
- 服务重启后能恢复未完成任务；
- Agent 无法越权修改其他任务工作区。

### 第 9–10 周：Validation 和自动修复循环

交付：

- build daemon；
- 单元和集成测试；
- Judge / parity harness；
- adversarial review；
- 错误分类和修复队列；
- 结果报告；
- 可复现的验证 artifact。

退出条件：

- 编译和测试结果由实际工具产生；
- 相同根因能聚合，不重复创建大量无意义任务；
- 修复后重新验证；
- 规则缺陷能够触发受影响批次重跑。

### 第 11–12 周：真实试点和产品化

交付：

- 一个完整现代化项目；
- 任务和成本统计；
- PR 和审计记录；
- 失败与人工介入分析；
- 迁移前后性能和行为比较；
- 下一阶段架构和投资建议。

退出条件：

- 可以从仓库导入一直运行到 PR；
- 关键业务行为有明确验证证据；
- 未完成工作和风险透明；
- 可以解释模型成本、工程成本和节省的人工时间。

90 天是一个小团队做出单一技术栈垂直切片的目标，不是承诺 90 天完成通用企业现代化平台。Codex Cookbook 的阶段划分也是方法示例，不应直接当作所有主机系统的工期。实际进度取决于测试环境、旧系统可运行性、业务 SME 响应和外部接口条件。

---

## 22. 第一版技术选型建议

| 领域 | 推荐 | 备选 / 后续 |
|---|---|---|
| API / Backend | TypeScript 或 Python 模块化单体 | 按团队语言栈决定 |
| Metadata Store | PostgreSQL | SQLite 用于本地 PoC |
| Artifact Store | S3 兼容对象存储 | 本地文件系统用于开发 |
| Workflow | Temporal | LangGraph 用于 Agent 内部流程 |
| Git Workspace | Git worktree | 独立 clone、远程执行环境 |
| Parsing | Tree-sitter + 原生语言工具 | 各语言专用 parser |
| Symbol Index | SCIP / LSP | Sourcegraph 等代码智能平台 |
| Search | Zoekt / PostgreSQL FTS | Sourcegraph |
| Data-flow | Joern / CodeQL | 语言专用分析器 |
| Java Migration | OpenRewrite | Moderne |
| Agent | Claude Code + 一个替代 Provider | OpenHands / OpenCode |
| Testing | 原项目测试 + Testcontainers | Pact / Playwright |
| Observability | OpenTelemetry + Prometheus | Grafana / Loki / Tempo |
| Security | 容器隔离 + Policy Engine | VM sandbox / egress proxy |

**不要在第一版同时上 Neo4j、Qdrant、Kafka、Kubernetes、LangGraph、Temporal 和十几个 Agent。** 先证明核心流程，再根据瓶颈拆分基础设施。

### 我会如何选择第一版的具体组合

如果目标是尽快证明产品价值，我会选择：

- Claude Code 作为主力 Agent；
- OpenAI-compatible Provider 作为可替换模型入口；
- Tree-sitter + 语言原生工具建立基础代码结构；
- PostgreSQL 存储模块、符号、关系、规则、任务和证据；
- OpenRewrite 处理 Java 规则迁移；
- Temporal 管理跨天工作流；
- Git worktree + 容器作为执行隔离；
- 原有测试 + parity harness 作为 Judge；
- OpenTelemetry 记录每个工作区的运行行为。

这套方案既能利用现成工具，又不会把核心产品能力绑定在某一个 Agent 平台上。

---

## 23. 如何判断这个项目真正做成了

不要用 Agent 数量、生成代码行数或模型调用次数衡量成功。建议建立以下指标：

| 指标 | 计算方式 | 说明 |
|---|---|---|
| Discovery Coverage | 已分析的目标资产 / 发现的目标资产 | 系统理解覆盖度 |
| Evidence Coverage | 有可追溯证据的关键结论 / 全部关键结论 | 防止模型凭空解释 |
| Index Freshness | 当前 commit 对应的有效索引比例 | 防止陈旧代码事实 |
| Dependency Accuracy | 抽样验证正确的关系 / 抽样关系总数 | 衡量代码图质量 |
| Migration Completion | 验收通过任务 / 计划任务 | 实际迁移完成度 |
| First-pass Validation | 首次通过验证的任务 / 执行任务 | 衡量规则和实现质量 |
| Regression Rate | 发布后发现的迁移回归 / 已发布变更 | 不能只看 CI |
| Human Intervention | 需要人工处理的任务比例和原因 | 找到自动化边界 |
| Rework Rate | 因规则错误或 Agent 冲突重做的工作量 | 发现流程问题 |
| Cost per Accepted Change | 总成本 / 验收通过的变更 | 比 token/LOC 更有意义 |
| Recovery Success | 中断后成功恢复的任务 / 可恢复任务 | 衡量长任务可靠性 |
| Merge Conflict Rate | 需要人工解决的并行冲突 / 并行任务 | 衡量并行策略 |

这些指标应按语言、迁移类型、仓库规模和风险等级分组。不能用一个 Java 依赖升级任务的成功率，推断平台也能可靠拆分 COBOL 核心业务系统。

---

## 24. 最终实施建议：先做“可验证的现代化流水线”，再做自主平台

如果我来负责这个项目，会按下面的优先级投入：

**P0：Judge + Repository Discovery**

没有可信的系统事实和验收标准，不启动大规模自主改造。

**P1：Rulebook + Dependency DAG + Pilot**

把专家经验固化成机器可执行的规则和任务边界。先用最复杂、最容易失败的样本验证方案。

**P2：Deterministic Transformation + Agent Execution**

OpenRewrite、codemod 和编译器做确定性工作；Claude / Codex / OpenHands 负责语义判断和例外。

**P3：Durable Workflow + Isolated Workspaces**

保证长任务能恢复、多任务不会互相覆盖、执行行为可审计。

**P4：Cross-repository Intelligence + Runtime Evidence**

从单仓库迁移扩展到服务、API、数据库和多个仓库组成的真实企业系统。

**P5：Modernization Portfolio**

当单项目闭环稳定后，再做多个项目的组合管理、风险排序、成本估算、进度和复用 recipe。

最终产品的核心资产不是 Agent Prompt，而是：

1. 对企业系统持续更新、可追溯的技术事实；
2. 可以复用和验证的迁移规则；
3. 能按依赖关系执行的任务 DAG；
4. 可恢复、可隔离的 Agent 工作环境；
5. 独立、客观、可复现的验证体系；
6. 从每次失败中改进规则和流程的反馈机制。

**真正的壁垒是把一次成功的现代化经验变成下一次可以重复执行的工程流程。**

Anthropic 的大仓库实践、官方现代化插件和 OpenAI 的 Codex Cookbook 分别从 Harness、工作流和项目工件三个角度补充了这套方法。它们没有消除语言分析器、主机环境、业务确认和独立验证的必要性；相反，它们把这些工作如何组织、怎样留下证据说得更具体。第六部分将这些实践合并成一套适合自建平台的执行模型。

---

## 第二部分新增参考资料

1. [Anthropic：How Anthropic runs large-scale code migrations with Claude Code](https://claude.com/resources/articles/ai-code-migration) — 2026 年公开的大规模语言迁移流程和实践。
2. [Anthropic：Code Migration Kit](https://github.com/anthropics/code-migration-kit-with-claude-code) — Rulebook、dependency map、gap inventory、queue runner、build daemon 和 parity harness 示例。
3. [Anthropic：How Claude Code works in large codebases](https://claude.com/resources/articles/how-claude-code-works-in-large-codebases-best-practices-and-where-to-start) — 大型代码库上下文、CLAUDE.md、Skills、Hooks、LSP、MCP 和 subagents。
4. [Anthropic：Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) — 长任务的 compaction、structured note-taking 和多 Agent 架构。
5. [OpenAI：Harness engineering: leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/) — AGENTS.md、工程知识库、执行计划、worktree、运行时观测和 Agent feedback loop。
6. [Google Research：Accelerating code migrations with AI](https://research.google/blog/accelerating-code-migrations-with-ai/) — 静态分析定位、AI 生成修改、自动验证和分批 review。
7. [Sourcegraph Architecture](https://sourcegraph.com/docs/admin/architecture) — 大型代码搜索、索引、代码导航和 Deep Search 的架构。


---

\n
---

# 第三部分：百万行级遗留 C++ 与 Mainframe COBOL 现代化案例

前面的方案如果只用普通 Java 服务或中型仓库作例子，很容易低估真正的遗留系统现代化难度。百万行级 C++ 和 Mainframe COBOL 是更有代表性的压力测试：代码跨越几十年，构建和运行环境复杂，业务规则没有完整规格，系统边界也不等于仓库边界。

两类系统的困难并不相同：

- **大型 C++**：编译语义、宏与模板、ABI、内存所有权、并发、平台差异、构建变体和隐式头文件依赖。源码能够解析，不代表理解了实际编译出来的程序。
- **Mainframe COBOL**：业务规则和运行时语义。程序通过 COPYBOOK、CALL、CICS、DB2、VSAM、JCL、调度器和数据文件连接；业务流程往往横跨在线事务和夜间批处理。

以下区分客户公开案例、厂商自述和学术工业经验报告。厂商公布的节省比例、准确率和生产效果不等于独立审计结论。

## 25. 大型 C++：现代化不是简单升级语法标准

### 案例 C++-1：Microsoft Windows——数亿行代码迁移到 Clang/LLVM 工具链

Microsoft 在 2026 年公开介绍了其大规模迁移工程：Windows 代码库达到数亿行规模，迁移目标之一是增加 Clang/LLVM 工具链支持；同一套迁移工程还覆盖 CodeQL、PREfast、Roslyn 等静态分析问题修复，以及服务从 x86 转向 ARM。

这不是把 Windows 从 C++ 翻译成另一种语言，而是一个跨超大型代码库的一致性变更问题：

1. 从代表性样本中识别代码模式和例外。
2. Agent 根据样本形成候选迁移知识库，而不是直接对全部文件生成修改。
3. Reviewer 检查修复是否正确、最小化、符合文件约定并且可维护。
4. 少量领域专家审核迁移规则和知识库，而不是逐条人工审阅所有重复修改。
5. Agent 按统一规则批量应用变更；Reviewer 的新发现继续反馈到规则库。
6. 编译器、静态分析、测试和形式化验证提供可信度依据。

Microsoft 还披露了 C/C++ 向 Rust 现代化的演进：早期生成代码不能编译，随后虽然能编译但不能正确运行或通过测试，再到约 30,000 行需要人工指导的可运行转换，最终才进入大规模自动化阶段。其经验是按**功能（feature）**迁移，而不是按文件或代码行迁移，因为功能可以用端到端场景验证。

**对 Blitzy 类产品的启示：**

- Migration Knowledge Base 必须是一等对象：规则、适用范围、反例、样本、验证结果和版本都要留档。
- 专家审核规则和例外，不是机械审核数万条相同改动。
- C++ 任务边界不能只按目录或文件划分，应优先使用 build target、library、binary、feature 和 ABI 边界。
- 涉及 Rust 或 ABI 变化时，内存所有权、线程安全、异常边界、FFI 和生命周期必须成为显式验收项，不能以“编译通过”代替行为等价。

来源：[Microsoft — Cheap code, precious trust: Code modernization at scale（2026-10-26）](https://commandline.microsoft.com/agentic-software-engineering-large-scale-code-migration-language-modernization-spec-driven-development/)

### 案例 C++-2：Philips——长期演进的 C/C++ 产品族与自动化测试代码迁移

Schuts 等人在 2022 年发表的工业经验报告，记录了 Philips 真实产品族中的大型 C/C++ 测试代码迁移。报告指出，复杂高科技产品由大量相互作用、但相对独立演进的组件组成；一个产品族经过数十年演进达到百万行代码并不罕见。

这项工作针对的是测试代码维护迁移，而不是整个产品源代码改写。其价值在于展示大型 C/C++ 变更怎样通过专用分析和转换自动化降低风险：

- 先自动化分析，确认目标维护涉及的实际代码模式和边界，避免靠人工抽样阅读后推断全貌。
- 再自动化源代码转换，并允许反复执行、比较和修正规则，直到结果符合预期。
- 把一次性维护任务中的规则固化为脚本和元编程工具，而不是依赖人工在数千处重复修改。
- 报告认为，与假设中的纯人工方式相比，这种方法有助于减少错误和返工；同时也指出，定制脚本不一定能直接复用于其他项目，团队需要掌握新的元编程技能。

这篇报告没有给出可套用到所有项目的统一提速百分比，也不是“AI 自动重写百万行 C++”的案例。它证明的是：**大型遗留代码维护应该先把变更模式变成可执行分析和转换，再扩大自动化范围。**

**对 Blitzy 类产品的启示：**

- C++ 现代化必须有 Transformation DSL / Rule Engine，不要把所有机械变更交给 LLM。
- 支持 dry-run、变更预览、可重复执行、幂等性、反向检查和规则版本。
- 规则绑定编译配置和目标平台；同一份头文件可能在不同宏、编译选项和目标平台下表现不同。
- 对一次性迁移任务，允许生成项目专属转换器，不要为了通用性强行抽象万能转换器。

来源：[Schuts et al., Large-scale semi-automated migration of legacy C/C++ test code, Software: Practice and Experience, 2022](https://doi.org/10.1002/spe.3082)

### C++-3：百万行 C++ 应按风险类型拆分，而不是一次性重写

| 变更类型 | 典型例子 | 首选手段 | 必须验证 |
|---|---|---|---|
| 工具链迁移 | GCC/Clang/MSVC 升级、Clang-cl | 构建矩阵、静态规则、Agent 修复 | 全目标编译、ABI、平台差异、性能 |
| 语言标准升级 | C++03/11/14 到 C++17/20/23 | clang-tidy、clang-modernize、规则化转换 | overload resolution、模板实例化、异常和性能 |
| API / Library 替换 | 自研容器、旧 STL、第三方库升级 | 符号和调用点分析、适配层、批量转换 | API 契约、内存布局、序列化、二进制兼容 |
| 内存安全 | 裸指针、所有权不清、越界和 use-after-free | 静态分析、Sanitizer、局部 RAII 改造 | 生命周期、并发、错误路径、压力测试 |
| C++ 到 Rust | 低层模块、解析器、独立服务 | 先定义 FFI/协议边界，再按 feature 迁移 | differential tests、FFI 安全、吞吐和尾延迟 |
| 架构拆分 | 巨型 library 拆模块、进程隔离、服务化 | 依赖图、运行时 trace、契约先行 | 数据一致性、时序、故障语义、部署回滚 |

需要特别注意：C++ 的 AST 不是完整程序事实。预处理宏、模板实例化、编译参数、目标平台和条件编译会改变实际程序。只用 Tree-sitter 扫描源码，最多建立语法级索引；要做可信的跨模块迁移，还需要 compilation database（如 compile_commands.json）、Clang tooling / clangd、链接信息、构建系统和运行时证据。

### C++ 项目应怎样建立代码知识图谱

不能只建立“文件 A 引用文件 B”的浅层关系。至少需要：

- Repository / Revision / Build Configuration：仓库、提交和编译配置。
- Build Target / Library / Executable：真实构建单元。
- Translation Unit：在具体编译参数下编译的源文件实例。
- Header / Macro / Template：头文件、宏定义、模板声明和实例化。
- Symbol / Type / Function / Class：符号、类型、函数和类。
- Call / Include / Instantiate / Link：调用、包含、模板实例化和链接关系。
- ABI Surface：导出符号、公共头文件、结构体布局、虚函数表和 FFI 边界。
- Runtime Evidence：调用频率、热点、异常、崩溃、Sanitizer 和生产 trace。

关系必须带条件。比如“A.h includes B.h”是源码关系；“Translation Unit X 在宏 M 和编译选项 O 下实例化 Template T”才是更接近实际编译事实的关系。不能把不同 build variant 合并成一个貌似确定的图。

**建议的 C++ 分析链路：**

1. 从 CMake、Bazel、Meson、Make、MSBuild 等构建系统采集目标和配置。
2. 尽可能生成并保存 compilation database；无法生成的项目，先建立构建适配器，不要假设所有文件都能独立编译。
3. 用 Clang AST / clangd 获取语义信息；Tree-sitter 用于快速语法扫描、粗粒度分类和不完整代码的容错索引。
4. 用 clang-tidy、Clang Static Analyzer、编译器诊断、CodeQL 等形成可追溯 findings。
5. 对关键路径补充 Sanitizer、fuzzing、benchmark 和运行时 trace。
6. 将迁移任务关联到 build target 和 feature，按依赖关系安排顺序。
7. 每次改动后在真实构建配置中重新编译，并对关键行为运行 differential / regression tests。

## 26. Mainframe COBOL：代码行数只是表面，业务流程才是迁移单位

### 案例 COBOL-1：汽车制造商——15 million lines COBOL + IDMS，先解决逆向工程瓶颈

Thoughtworks 公布的客户案例涉及一家未公开名称的汽车制造商。其销售核心系统运行超过三十年，包含约 **1,500 万行 COBOL**，并集成 IDMS。企业计划重建核心系统并迁移到微服务架构，项目遇到的主要瓶颈不是新代码开发，而是逆向工程速度和 SME（Subject Matter Expert）资源不足。

公开案例给出的过程数据：

- 原先逆向工程每 10,000 行平均需要六周，由两名全职人员工作并由 SME 审核。
- 早期纯生成式 AI 产出的材料没有达到业务分析师要求，技术 SME 对其准确度评价约为 60%。
- Thoughtworks 将 AST 与生成式 AI 结合，提取 packages、classes、functions 等逻辑单元，并通过知识图谱表达关系。
- PoC 中，原本需要两名员工四周以上完成的材料，缩短到数小时。
- 生产化后，每 10,000 行模块的逆向工程时间从六周降到约两周，减少约三分之二。
- 厂商将全部 1,500 万行推算为潜在节省 60,000 人日。这个数字是项目规模上的预测，不是已经审计确认的最终实际节省。

这个案例揭示了一个经常被忽略的事实：**在 COBOL 现代化中，第一阶段最有价值的产物可能不是新语言代码，而是可供业务人员和架构师使用的系统规格。**

对 Blitzy 类产品的启示：

- 逆向工程产物必须是可审查的结构化对象，而不是生成一篇自然语言总结就算完成。
- 每个业务规则应指向具体 paragraph、section、COPYBOOK、数据字段、调用关系和证据位置。
- 知识图谱需要表达数据流和业务流程，而不只是程序调用关系。
- SME 时间应该用于确认业务含义、异常规则和目标设计，而不是逐页阅读低质量文档。

来源：[Thoughtworks — How AI/works accelerated mainframe modernization from weeks to hours](https://www.thoughtworks.com/clients/mainframe-modernization-ai)

### 案例 COBOL-2：Toyota——AWS 披露的 40 million+ 行 COBOL 转 Java 项目

AWS 在 2026 年公开材料中称，Toyota 使用 AWS Transform 将超过 **4,000 万行 COBOL 转换为 Java**，整体工作量减少约 50%，发现和规划阶段的时间减少约 75%。AWS 还披露了早期探索阶段：使用 Amazon Q agents 为约 400 个 COBOL 程序、约 375,000 行代码生成文档，耗时约五小时，AWS 报告文档准确率最高约 90%。

两个阶段必须区分：

1. **理解阶段**：约 400 个程序、37.5 万行代码，目标是快速形成文档和初始系统认知。
2. **大规模转换阶段**：超过 4,000 万行 COBOL 到 Java，属于另一阶段、另一规模的现代化工作。

这些数字来自 AWS 的产品和客户案例宣传，公开材料没有提供足够的独立审计数据、完整测试覆盖率、生产缺陷统计或长期运维成本，因此不应把“转换完成”直接等同于“业务等价且长期运行稳定”。

对 Blitzy 类产品的启示：

- 必须区分 Discovery、Conversion、Production Validation 三种完成状态。
- 转换行数不是最重要的 KPI；应记录通过行为等价验证的程序、批处理作业、业务场景和交易量。
- COBOL 到 Java 的转换应明确是语法/结构转换，还是业务架构重构。前者更容易自动化，后者必须重新确认事务边界、数据模型和运行语义。
- 不能把文档生成准确率当成代码转换正确率。

来源：[AWS — re:Invent 2024 recap for the Automotive Industry](https://aws.amazon.com/blogs/industries/aws-reinvent-2024-recap-for-the-automotive-industry/)；[CIO Dive — AWS Transform and Toyota modernization](https://www.ciodive.com/news/aws-transform-ai-legacy-workloads/804198/)

### 案例 COBOL-3：ING Bank——1.5 million lines COBOL/CICS/DB2/JCL，约 2 billion transactions 验证

SoftwareMining 公布的 ING Bank 案例涉及约 **150 万行 COBOL、CICS、DB2 和 JCL**，通过其转换技术迁移到 Java。该公司称，转换后的应用经过约 **20 亿笔交易**的功能等价验证，并于 2022 年 2 月在 Linux 上投入生产。

这个案例值得关注的不是“COBOL 变 Java”，而是验证规模。对银行核心系统，静态代码相似度和单元测试通过远远不够；必须用足够大的业务交易集合证明关键业务行为一致。

但该数据来自迁移工具供应商发布的客户成功案例，不是银行或第三方审计机构发布的完整验证报告。公开信息没有详细列出交易场景覆盖、差异分布、性能对比和上线后的缺陷数据。

对 Blitzy 类产品的启示：

- 支持批量交易回放（transaction replay），对输入、输出、数据库状态变化和副作用进行比较。
- 验证对象应是业务交易和状态迁移，而不是只看程序返回值。
- 对账规则覆盖金额精度、舍入、日期边界、利息计算、排序、文件输出和错误码。
- 生产切换明确回滚点、数据同步方式、双跑窗口和差异处理责任人。

来源：[SoftwareMining — ING Bank Mainframe Modernization](https://softwaremining.com/news/ING-Bank-Mainframe-Modernization.jsp)

### 案例 COBOL-4：Itaú Unibanco——一个字段变化为什么影响数百个程序

Cognition 在 2026 年公布的案例称，Itaú Unibanco 为响应企业税号由纯数字改为字母数字的政府要求，需要在 COBOL 系统中修改相关字段。表面上只是一个字段类型和长度语义的调整，实际却涉及数百个程序和约 20 种字段变体。

案例描述的关键点：

- 银行专家先使用专门的 Mainframe 工具跟踪字段在运行时如何跨程序流动，而不是简单搜索变量名。
- 迁移团队把列宽、COMP 存储格式、字段命名规范等 COBOL 约束写成 playbook。
- Agent 根据规则执行跨程序修改。
- Cognition 称该项目比政府规定的期限提前三个月完成，涉及数百个程序、20 种字段变体，并报告没有生产错误。

这属于 Cognition 自己公布的客户案例，外部公开材料尚不足以独立核验全部结果。不过它说明了 COBOL 的典型问题：**字段的业务含义、物理表示和跨程序传播路径是三件不同的事。**

一个字段可能在 COPYBOOK 中定义，在多个程序中被重新定义或搬运，在 DB2 表中对应另一种类型，在 JCL 文件或下游接口中又有不同长度约束。仅靠文本搜索和全局替换，很容易漏掉 REDEFINES、数值存储格式、文件布局和外部接口。

对 Blitzy 类产品的启示：

- 建立跨 COPYBOOK、程序、DB2 schema、文件布局、JCL 和外部接口的数据血缘。
- 字段迁移任务区分逻辑类型、物理编码、长度、精度、符号位、COMP/COMP-3 等存储表示。
- 对每个字段变体建立独立迁移规则和覆盖报告。
- 运行时数据流证据与静态分析结果交叉验证。

来源：[Cognition — How Devin Is Modernizing COBOL at Fortune 500 Companies（2026-04-08）](https://cognition.com/blog/how-devin-is-modernizing-cobol-at-fortune-500-companies)

### 案例 COBOL-5：Deluxe——早期失败与后续迁移，说明 Discovery 是项目成败前提

Open Mainframe Project 在 2026 年的技术分析中引用了 Deluxe Corporation 的迁移经历：该公司早期尝试退役 Mainframe 的计划失败，公开分析将重要原因归结为未文档化系统和 SME 知识不足，导致迁移范围无法在项目早期被准确掌握。之后，公司重新推进云迁移，并在约 12 个月内完成；该分析称其使用了 OpenAI、Anthropic 和 GitHub 的 Agent 工具进行代码重写、文档生成和测试用例再生成。

这个案例的价值不在于某个模型的代码生成能力，而在于前后两次尝试的差异：

- 早期先设定迁移目标，但没有充分掌握系统边界和业务依赖。
- 后续把系统理解、文档、代码转换和测试生成纳入同一迁移过程。
- AI 可以帮助恢复知识、生成候选代码和测试，但无法替代系统边界确认和业务验收。

12 个月的周期来自公开报道，公开资料没有给出足以完整复现项目的代码行数、交易量、逐阶段缺陷率或独立审计报告，因此不应把它作为同规模 COBOL 项目的工期基准。

来源：[Open Mainframe Project — Beyond the COBOL-to-Java](https://openmainframeproject.org/blog/beyond-the-cobol-to-java-a-technical-look-at-ai-mainframe-modernization/)；该文引用的背景报道：[CIO — Deluxe Corporation beats the odds with mainframe migration](https://www.cio.com/article/4191656/deluxe-corporation-beats-the-odds-with-mainframe-migration.html)

## 27. COBOL 的代码知识图谱必须包含运行环境和批处理链路

对 COBOL 来说，单纯的 Source Code Index 远远不够。真正需要分析的对象至少包括：

| 对象 | 要采集的内容 | 为什么重要 |
|---|---|---|
| COBOL Program | PROGRAM-ID、SECTION、PARAGRAPH、PERFORM、CALL | 建立程序内部控制流和跨程序调用 |
| COPYBOOK | 字段定义、层级、REDEFINES、OCCURS、条件编译 | 数据结构经常在多个程序间共享 |
| JCL | JOB、EXEC、DD、PROC、参数和数据集 | 批处理程序的真实执行入口和顺序 |
| Scheduler | 作业依赖、日历、窗口、重跑规则 | JCL 本身通常不包含完整调度语义 |
| CICS | Transaction、Program、Map、COMMAREA、Channel/Container | 在线事务入口和事务上下文 |
| DB2 | Table、View、Index、SQL、Cursor、Commit | 业务状态和事务边界 |
| VSAM / Dataset | 文件组织、record layout、key、编码 | 批处理输入输出和持久化数据 |
| MQ / IMS / External API | 消息结构、队列、事务和外部调用 | 系统边界与异步业务流程 |
| Runtime Evidence | job log、SMF、CICS trace、SQL trace、文件统计 | 静态调用关系不等于真实执行路径 |
| Business Calendar | 日终、月末、年末、节假日和 cut-off | 金融批处理的时间语义 |

必须把静态事实和运行时事实分开存储。例如：

- PROGRAM-A CALL PROGRAM-B 是静态调用证据。
- JOB-X 在某业务日成功执行 PROGRAM-A，随后产生 DATASET-Y 是运行时执行证据。
- “PROGRAM-A 是月末结息流程的一部分”则是业务语义，需要从调度、代码、交易样本和 SME 确认中建立证据链。

不能因为两个程序在静态图上存在调用关系，就推断它们在生产中每次都会一起执行。

## 28. COBOL 的行为等价验证：不能只比较 Java 与 COBOL 的返回值

Mainframe 系统通常包含批处理和在线事务两种运行模式，验证方式不同。

### Batch：输入文件到输出文件的完整比较

对一个 JCL Job，至少记录：

- 输入数据集、文件布局、编码、排序和记录数。
- 执行顺序、程序版本、参数、环境变量和业务日期。
- DB2 读写、文件输出、临时数据集和 return code。
- 输出文件的记录数、关键字段、汇总金额、排序、错误记录和控制总数。
- 作业重跑、checkpoint/restart 和部分失败后的恢复行为。

测试时在隔离环境中对同一组输入分别运行旧系统和新系统，比较输出和状态变化。不能只比较最终文件字节：如果文件包含时间戳、随机序号或非业务字段，需要定义字段级比较器；但也不能为了测试通过随意忽略金额、排序或状态差异。

### Online：事务语义和并发行为

对 CICS / DB2 在线事务，至少验证：

- 输入消息或交易请求与输出响应。
- COMMAREA / Channel / Container 数据语义。
- DB2 更新、锁、隔离级别、commit / rollback。
- 重复请求、超时、重试和幂等性。
- 多事务并发时的顺序、竞争和死锁行为。
- 外部消息、文件和其他系统调用产生的副作用。

旧系统和新系统双跑时，不能让两边同时对真实外部系统产生副作用。需要使用影子环境、只读镜像、可控的副作用拦截器或事务隔离方案。

### 金融业务的比较器

金融系统应建立领域级比较器，而不只是 JSON diff：

- 金额与利息：精度、舍入模式、币种、负数、溢出和边界值。
- 日期：时区、闰年、月末、节假日、cut-off、跨日批处理。
- 账户状态：冻结、关闭、休眠、冲正、部分成功。
- 交易顺序：排序稳定性、同时间戳、多笔同金额交易。
- 数据输出：总账、分户账、对账文件和监管报表。
- 错误处理：reject code、return code、异常记录和重跑规则。

差异不能一律归为 bug，也不能一律当作允许差异。每个差异都必须归类为：旧系统缺陷是否需要保留、目标系统有意改变、环境差异、比较器误报，或尚未解释的行为偏差。未解释的差异不能通过自动化门禁。

## 29. 百万行 C++ 与 COBOL 应采用不同的专用工作流

同一 Agent 平台可以共用 Control Plane、任务状态、审计、Artifact 和验证框架，但不能假设两类项目使用同一套解析器、知识模型和验收方法。

| 能力 | 百万行 C++ | Mainframe COBOL |
|---|---|---|
| 主要事实来源 | Build system、compile commands、AST、linker、runtime trace | COBOL、COPYBOOK、JCL、CICS、DB2、Scheduler、job log |
| 关键分析单位 | Build target、translation unit、symbol、ABI、feature | Program、COPYBOOK、Job、Transaction、Dataset、Business flow |
| 主要隐式依赖 | 宏、模板、头文件、ABI、平台和编译选项 | COPYBOOK、JCL 参数、调度器、文件布局、事务和数据状态 |
| 常用工具 | Clang tooling、clang-tidy、CodeQL、Sanitizer、fuzzer | IBM IDz / z/OS 分析工具、COBOL parser、DB2 catalog、JCL 分析、运行时 trace |
| 典型迁移 | 工具链、标准升级、库替换、内存安全、C++→Rust | COBOL→Java、平台迁移、字段变化、批处理拆分、服务化 |
| 关键验收 | 多配置构建、ABI、差分测试、性能、内存安全 | 交易回放、批处理对账、数据库状态、文件输出、事务和重跑语义 |
| 任务边界 | Feature / Build target / Library / ABI boundary | Business process / Job chain / Transaction / Data domain |
| 最大风险 | 相同源码在不同构建条件下语义不同 | 字段变化跨越多个程序、数据格式和运行流程 |

## 30. 平台应增加的两个专用 Adapter

### C++ Modernization Adapter

1. Build System Adapter：CMake、Bazel、Make、Meson、MSBuild。
2. Compilation Database Collector：保存每个 target / platform / configuration 的编译参数。
3. Clang Semantic Index：AST、类型、模板实例化、宏展开和符号引用。
4. ABI Analyzer：导出符号、结构布局、虚函数、动态库边界和 FFI。
5. Static Analysis Adapter：clang-tidy、Clang Static Analyzer、CodeQL。
6. Runtime Validation Adapter：ASan、UBSan、TSan、fuzzing、benchmark 和 crash trace。
7. Transformation Engine：确定性 AST rewrite、clang-tidy fix-it、自定义规则和 Agent 生成的局部补丁。

### Mainframe Modernization Adapter

1. Source Adapter：COBOL、COPYBOOK、JCL、PROC、BMS、PL/I（如项目存在）。
2. Mainframe Metadata Adapter：DB2 catalog、CICS 资源、IMS、VSAM、Dataset 和 Scheduler。
3. Static Analysis：程序调用、字段引用、数据流、SQL、文件布局和作业依赖。
4. Runtime Evidence Adapter：Job log、CICS trace、SMF、DB2 trace、交易样本。
5. Business Rule Extractor：规则、条件、例外、计算、日期语义和证据位置。
6. Batch / Online Replay：批处理输入输出对比和在线事务影子回放。
7. Data Migration Validator：编码、字段精度、数据转换、记录数、控制总数和对账。
8. Cutover / Rollback Planner：双跑、数据同步、切换窗口、回退条件和责任边界。

Mainframe 连接器应通过受控的只读采集和受审计的执行代理工作，不能把生产凭证交给 Agent。生产级变更仍由企业既有发布和变更管理体系控制。

## 31. 从零开始时，第一批试点不应该选“全系统重写”

百万行项目第一阶段的目标应该是证明平台能可靠回答问题、生成可验证的变更，而不是展示 Agent 一次生成多少代码。

**C++ 试点：**

- 选择一个构建边界清楚、测试可运行、外部 ABI 相对稳定的 library。
- 先完成 build graph、compile database、AST 和调用关系索引。
- 选择一类明确迁移，例如编译器升级、静态分析告警修复或一个旧 API 替换。
- 用确定性工具处理机械转换，Agent 处理例外和修复。
- 对所有目标平台和配置运行构建、测试、ABI 和性能验证。
- 验证失败后能定位到规则、文件、符号和具体 build configuration。

**COBOL 试点：**

- 选择一个有完整 JCL、输入输出文件和可回放数据的 batch job chain，或一个边界明确的 CICS transaction。
- 先解析程序、COPYBOOK、JCL、DB2 和调度依赖，生成业务流程和数据血缘。
- 与 SME 一起确认关键业务规则，特别是金额、日期、异常和重跑语义。
- 建立旧系统 golden run 和新系统 differential harness。
- 先做文档、字段变更或局部确定性转换，不急于把整个业务流程重写成微服务。
- 验证 job 输出、DB 状态、交易结果和副作用都可比较，且能在隔离环境安全重跑。

只有当试点证明索引准确性、规则复用率、验证能力和恢复机制，才扩大到多个业务域或整个系统。

## 32. 更新后的核心判断

百万行 C++ 和 COBOL 项目让 Blitzy 类产品的真正竞争力更清楚了：

1. **不是上下文窗口大小，而是可验证的系统事实。** 需要理解 build configuration、运行时路径、数据流和业务流程。
2. **不是 Agent 数量，而是规则复用和任务分解。** 少量专家定义规则，Agent 批量应用，反馈持续修正规则。
3. **不是代码生成速度，而是 Judge 的覆盖能力。** 没有构建、差分测试、交易回放、数据对账和回滚能力，自动化越快，风险扩散越快。
4. **不是一次性知识图谱，而是随代码和运行状态持续更新的证据系统。** 每条关系必须有 revision、来源、时间和可信等级。
5. **不是所有遗留系统都应该迁移到云或微服务。** 现代化决策应按业务价值、风险、运行特征和成本选择 retain、rehost、replatform、refactor、rearchitect 或 replace。

对百万行级系统，最合理的产品承诺不是“几周重写整个系统”，而是：**在不破坏现有生产行为的前提下，持续降低系统理解成本、缩短可控变更周期，并让每一项自动化改动都能被追溯、验证和回滚。**

### 本部分参考资料

1. [Microsoft — Cheap code, precious trust: Code modernization at scale（2026-10-26）](https://commandline.microsoft.com/agentic-software-engineering-large-scale-code-migration-language-modernization-spec-driven-development/)
2. [Schuts et al. — Large-scale semi-automated migration of legacy C/C++ test code（2022）](https://doi.org/10.1002/spe.3082)
3. [Thoughtworks — How AI/works accelerated mainframe modernization from weeks to hours](https://www.thoughtworks.com/clients/mainframe-modernization-ai)
4. [AWS — re:Invent 2024 recap for the Automotive Industry](https://aws.amazon.com/blogs/industries/aws-reinvent-2024-recap-for-the-automotive-industry/)
5. [CIO Dive — AWS Transform modernizes Toyota legacy workloads](https://www.ciodive.com/news/aws-transform-ai-legacy-workloads/804198/)
6. [SoftwareMining — ING Bank Mainframe Modernization](https://softwaremining.com/news/ING-Bank-Mainframe-Modernization.jsp)
7. [Cognition — How Devin Is Modernizing COBOL at Fortune 500 Companies（2026-04-08）](https://cognition.com/blog/how-devin-is-modernizing-cobol-at-fortune-500-companies)
8. [Open Mainframe Project — Beyond the COBOL-to-Java](https://openmainframeproject.org/blog/beyond-the-cobol-to-java-a-technical-look-at-ai-mainframe-modernization/)
9. [CMU Software Engineering Institute — Incremental Modernization for Legacy Systems](https://www.sei.cmu.edu/library/incremental-modernization-for-legacy-systems/)

---

# 第四部分：遗留系统现代化的关键步骤、必需资料与 Readiness Gate

前面几部分讨论了平台能力、工程架构，以及 C++ 和 COBOL 的特殊问题。本部分回到项目本身：一个企业决定迁移遗留系统时，先做什么、需要拿到哪些资料、如何判断是否具备开始转换的条件？

这里最容易犯的错误，是把“源码已经导入平台”当成“系统已经完成发现”。源码只是系统的一部分。真正运行的系统还包括构建参数、部署配置、数据库结构、调度器、外部接口、生产数据、操作规程，以及员工长期积累但没有写进文档的业务知识。

迁移项目的第一项工作不是生成新代码，而是建立一份能被核对的现状记录：系统由什么组成、在什么条件下运行、处理什么业务、依赖哪些外部系统，以及怎样判断新旧行为是否一致。

## 33. 一次迁移应该经过哪些阶段

建议把现代化拆成十个阶段。阶段可以迭代，但不能把后面的代码转换当成前面发现工作的替代品。

| 阶段 | 主要工作 | 应形成的交付物 | 进入下一阶段前要回答的问题 |
|---|---|---|---|
| 1. Estate Discovery | 盘点应用、仓库、构建单元、运行环境、数据库、接口和负责人 | System Inventory、Repository Inventory、依赖清单 | 我们知道系统的边界和资产范围吗？ |
| 2. Behavior Baseline | 在旧环境构建、运行并记录关键行为 | Golden Tests、交易样本、批处理基线、性能基线 | 我们能重复运行旧系统并得到可比较的结果吗？ |
| 3. Reverse Engineering | 分析调用、数据流、作业链、接口和运行时路径 | Architecture Map、Call Graph、Data Lineage、Job Flow | 我们知道关键功能实际经过哪些程序和数据吗？ |
| 4. Business Rule Recovery | 从代码、数据、测试、日志和 SME 访谈中恢复业务规则 | Business Rule Inventory、规则证据、待确认问题 | 重要规则是否有证据和业务负责人确认？ |
| 5. Migration Assessment | 明确目标、约束、保留范围和迁移策略 | Target Architecture、ADR、风险清单、成本与收益假设 | 迁移目标是否明确，哪些行为允许改变？ |
| 6. Migration Slicing | 按 feature、业务流程、Job chain、Build target 或 ABI 边界拆分 | Migration DAG、任务规格、验收条件 | 每个工作包是否有明确边界、依赖和回退办法？ |
| 7. Pilot | 选一条完整但范围可控的路径做端到端试点 | 可运行的目标模块、转换规则、差分验证报告 | 这条技术路线能否在真实约束下完成并验证？ |
| 8. Bulk Transformation | 按已验证的规则批量转换，处理例外 | 代码变更、规则版本、执行记录、例外清单 | 批量执行是否可重复、可追踪、可恢复？ |
| 9. System Validation | 功能、数据、接口、性能、安全、运维和故障恢复验证 | 验证报告、差异清单、性能报告、缺陷记录 | 尚未解释的行为差异是否已经清零或得到正式处置？ |
| 10. Cutover | 双跑或影子运行、数据同步、切换、监控和回退 | Cutover Plan、Rollback Plan、运行手册、签署记录 | 出现问题时能否停止切换并恢复服务？ |

### 哪些阶段最关键

十个阶段都需要，但风险通常集中在四处：

**Behavior Baseline。** 如果旧系统没有可重复的输入、输出和状态记录，新系统即使通过了自己生成的测试，也无法证明保留了旧系统行为。测试覆盖率高不等于测试覆盖了真正的生产行为。

**Reverse Engineering。** 代码调用图不是系统全貌。C++ 还要看构建配置和链接边界；COBOL 还要看 JCL、调度器、COPYBOOK、数据库、文件和在线事务。静态关系必须与运行时证据对照。

**Business Rule Recovery。** 代码表达的是实现，不一定表达业务意图。某些看起来多余的判断可能是历史监管要求、客户例外或生产事故后的补丁。没有业务证据就删除，可能把多年积累的规则一并删掉。

**System Validation。** 编译成功只证明代码满足编译器要求；单元测试通过只证明已执行的测试通过。金融和核心业务系统还要验证交易结果、数据库状态、批处理输出、金额精度、时间边界、并发和恢复行为。

因此，项目管理不能只统计转换了多少文件、多少行代码或多少个程序。至少还要统计：已确认的业务流程数量、关键接口覆盖率、可回放交易比例、通过差分验证的场景比例、未解释差异数量，以及能够安全回退的迁移切片数量。

## 34. 项目必须收集哪些资料

资料清单应按用途组织，而不是只发一份“请提供源代码”的邮件。每项资料都应记录来源、版本或时间范围、完整性、负责人，以及它支持哪些分析或验证任务。

### 34.1 所有项目都需要的资料

| 资料类别 | 具体内容 | 用途 |
|---|---|---|
| 源码与版本 | 所有相关仓库、分支、tag、submodule、历史版本、内部 fork 和补丁 | 确认分析对象和变更历史 |
| 构建与依赖 | 构建脚本、依赖锁定文件、编译器/SDK 版本、第三方库、生成代码步骤 | 重现真实构建 |
| 部署与运行环境 | OS、Runtime、容器镜像、启动参数、环境变量、配置中心、网络和权限 | 理解代码运行条件 |
| 系统接口 | API、消息、文件交换、数据库访问、批量导入导出、外部服务 | 识别系统边界和兼容要求 |
| 数据模型 | DDL、数据字典、字段定义、索引、约束、数据保留和编码规则 | 理解数据含义和迁移风险 |
| 测试资料 | 单元、集成、系统、回归、性能、故障注入测试及测试数据 | 建立可重复的验证集 |
| 生产行为 | 脱敏日志、调用统计、交易样本、批处理执行记录、错误记录 | 区分实际使用路径与理论路径 |
| 业务资料 | 业务流程、规则手册、产品说明、监管要求、例外处理和业务日历 | 恢复业务语义 |
| 运维资料 | 监控、告警、值班手册、备份恢复、灾备、SLA、容量和故障处理流程 | 确保迁移后可运行 |
| 安全资料 | 身份认证、授权矩阵、服务账号、密钥使用方式、加密、审计和数据分类 | 保持安全边界 |
| 人员与责任 | 系统 Owner、业务 SME、技术负责人、运维和数据负责人 | 确认问题由谁解释和签署 |

需要特别核对源码仓库和生产部署是否一致。实际环境可能存在未合并的生产补丁、手工配置、运行时生成代码、供应商二进制组件、只在生产环境存在的参数，或者已经停止维护但仍被调用的外部接口。

如果这些差异没有登记，平台分析的只是仓库里的系统，不是生产中的系统。

### 34.2 C++ 项目额外需要的资料

C++ 的一个关键特点是：同一份源码在不同宏定义、编译参数、目标平台和构建配置下，可能形成不同的程序。因此，交付一个 Git 仓库并不足以支持可信的语义分析。

至少应收集：

- **Build System**：CMake、Bazel、Make、Meson、MSBuild，以及自定义构建脚本。
- **Compilation Database**：尽可能提供每个编译单元的完整编译命令，例如 `compile_commands.json`。还要记录无法纳入 compilation database 的特殊构建步骤。
- **Compiler Toolchain**：GCC、Clang、MSVC 的具体版本、编译选项、语言标准、链接器和 SDK。
- **宏与条件编译**：宏定义来源、平台宏、feature flags、生成头文件和预处理配置。
- **第三方依赖**：库版本、源码或二进制来源、静态/动态链接方式、补丁和许可证。
- **ABI 与接口契约**：公共头文件、导出符号、结构体布局、虚函数接口、插件接口、FFI 和下游二进制消费者。
- **平台矩阵**：Windows/Linux、x86/ARM、Debug/Release、不同编译器和优化级别。
- **测试和运行数据**：测试框架、测试数据、crash dump、Sanitizer 结果、fuzzing corpus、benchmark 和生产热点。

其中有三项不能用普通文本索引替代：

1. **Compilation Database** 决定一个 translation unit 在什么编译条件下成立。缺少它，AST 结果可能不对应任何真实构建。
2. **ABI Contract** 决定动态库、插件和下游程序能否继续协作。源代码层面看起来兼容，不代表二进制兼容。
3. **Runtime Evidence** 用来确认哪些路径在真实环境中执行，以及性能和并发约束在哪里。

对于 C++，迁移工作包通常应围绕 Build target、Library、Executable、Feature 或 ABI boundary，而不是简单按目录或文件切分。

### 34.3 Mainframe COBOL 项目额外需要的资料

COBOL 系统的源码往往只是运行链路的一部分。一个业务流程可能从调度器触发 JCL，执行多个程序，读取 VSAM 或顺序文件，访问 DB2，再向 MQ 或其他系统发送结果。在线交易则可能经过 CICS、程序、Map、DB2 和外部服务。

建议按以下清单采集：

| 资料 | 必须包含的内容 | 常见遗漏及影响 |
|---|---|---|
| COBOL Source | PROGRAM-ID、COPY、CALL、SQL、文件定义、编译选项 | 只有主程序，缺少被调用程序和构建参数 |
| COPYBOOK | 完整版本、嵌套关系、REDEFINES、OCCURS、条件编译 | 字段布局不完整，无法确认真实记录结构 |
| JCL / PROC | JOB、EXEC、DD、PROC、INCLUDE、参数、数据集 | 只拿到 COBOL，缺少实际执行入口和输入输出 |
| Scheduler | Job dependency、日历、窗口、重跑和依赖条件 | JCL 不一定包含完整调度语义 |
| CICS | Transaction、Program、Map、COMMAREA、Channel/Container、资源定义 | 在线入口和事务上下文缺失 |
| DB2 | DDL、Catalog、表、索引、View、Stored Procedure、SQL、权限 | 只拿到 SQL，没有实际 schema 和数据约束 |
| VSAM / Dataset | KSDS/ESDS/RRDS、Record Layout、Key、编码和文件属性 | 无法正确解释物理记录 |
| IMS / MQ | DB/TM、PSB、PCB、交易定义、Queue 和 Message Format | 外部数据和事务链路断开 |
| BMS | Map 定义、屏幕字段和输入输出映射 | 在线交互字段无法完整追踪 |
| Runtime Evidence | Job Log、SMF、CICS Trace、DB2 Trace、文件统计 | 静态依赖不能证明生产执行情况 |
| Business Calendar | 日终、月末、年末、节假日、Cut-off 和结算周期 | 日期边界和批处理时序错误 |
| Operations Manual | Job Restart、Recovery、Rerun、异常处理和人工干预 | 迁移后无法复现原有恢复能力 |

几个容易被低估的细节：

- **COPYBOOK 不只是公共头文件。** 它定义了记录和字段的物理布局。REDEFINES、OCCURS、COMP、COMP-3、符号位和字段对齐都会影响数据解释。
- **JCL 不等于完整的批处理流程。** 作业调度器可能定义日历、依赖、重跑条件、资源窗口和人工确认步骤。只解析 JCL 会漏掉一部分真实运行规则。
- **DB2 DDL 不等于数据语义。** 还需要字段字典、精度、编码、索引、访问模式、锁和事务行为。
- **Job Restart 是业务能力的一部分。** 不能只迁移正常路径，还要理解部分失败后从哪里恢复、哪些数据已经提交、哪些输出需要清理。
- **业务日历不能简单替换成系统日期。** 月末、节假日、跨时区、Cut-off 和特殊结算日都可能影响计算和执行顺序。

### 34.4 哪些资料最容易被遗漏，却经常决定项目成败

除了源码、设计文档和测试，下面这些资料值得专门向生产、运维和业务团队索取：

- 历史生产输入和输出样本（必须按数据安全要求脱敏或在受控环境处理）。
- 历史交易记录和交易回放数据。
- Job 执行历史、失败记录、重跑记录和人工干预记录。
- 生产性能数据、容量峰值、批处理窗口和资源竞争情况。
- 数据对账记录、差异处理记录和月末/年末报表。
- Incident、Problem、Change 和历史缺陷记录。
- 已知限制、临时补丁、人工绕行流程和未解决问题。
- 已废弃功能、低频功能以及仍然被外部消费者使用的旧接口。

历史缺陷尤其有价值。某段代码可能看起来多余，实际是为了规避某个生产数据问题；某个特殊日期判断可能来自监管要求；某个重复校验可能是历史事故后的保护措施。没有事故记录和业务解释，模型很容易把这些处理当成可以清理的技术债。

## 35. 先建立旧系统行为基线，再讨论新系统是否正确

遗留系统经常缺少完整测试。解决办法不是等测试补齐后再启动项目，而是先围绕关键业务路径建立一套可重复执行的行为基线，并逐步扩大覆盖范围。

基线至少包括四类证据：

1. **输入**：请求、交易、文件、参数、业务日期和运行配置。
2. **输出**：响应、文件、消息、报表和外部调用。
3. **状态变化**：数据库记录、账户状态、余额、流水、队列和文件状态。
4. **运行条件**：程序版本、编译配置、数据版本、执行顺序、时间窗口和环境参数。

每条基线记录都应能追溯到旧系统版本和执行环境。否则，几个月后重跑时，无法判断差异来自新代码还是旧基线已经变化。

### 35.1 C++ Baseline

对于 C++，至少保留：

- 目标平台、编译器版本、编译选项和构建目标。
- 单元、集成和系统测试结果。
- 对外 API 的输入输出和错误行为。
- ABI、导出符号和结构布局基线。
- 关键路径性能、吞吐量和尾延迟。
- 异常、边界值、并发和资源耗尽场景。
- Sanitizer、fuzzing 和 crash trace 的已知结果。

如果目标是编译器或标准升级，必须在相同配置矩阵下比较；如果目标涉及 C++ 到 Rust 或 ABI 变化，则要明确哪些接口保持兼容，哪些接口允许改变。

### 35.2 COBOL Batch Baseline

对于一个 JCL Job 或 Job chain，建议保存：

- 输入 Dataset、文件布局、编码、排序和记录数。
- 业务日期、运行参数、程序版本和执行顺序。
- DB2 读取和更新范围。
- 中间 Dataset、输出文件和消息。
- 输出记录数、金额汇总、控制总数、错误记录和 Return Code。
- 失败时的 checkpoint、restart、rerun 和人工处理步骤。

同一组输入在隔离环境中分别运行旧系统和新系统，比较文件、数据库状态和外部副作用。不能只做字节级 diff：时间戳、流水号等非业务字段可能需要专门比较器；但金额、排序、账户状态和控制总数不能为了让测试通过而随意忽略。

### 35.3 COBOL Online Baseline

对于 CICS / DB2 在线事务，至少保留：

- 请求、响应和交易类型。
- COMMAREA 或 Channel/Container 的字段语义。
- DB2 更新、锁、隔离级别、Commit 和 Rollback。
- 重复请求、超时、重试和幂等行为。
- 并发交易的顺序、竞争和死锁情况。
- MQ、文件和外部系统调用产生的副作用。
- 异常路径、拒绝码和部分成功行为。

旧系统和新系统双跑时，不能让两个系统同时对真实外部系统产生副作用。应采用隔离环境、只读数据镜像、消息拦截器或可控的副作用模拟机制。

### 35.4 差异如何处理

差分测试的目的不是要求新旧系统在所有字段上字节完全相同，而是找出并解释行为变化。每个差异应归入以下类别：

| 差异类型 | 处理方式 |
|---|---|
| 旧系统的既定业务行为 | 新系统必须保留，除非项目明确批准改变 |
| 旧系统缺陷 | 由业务 Owner 决定保留还是修复，记录决策 |
| 目标系统有意改变 | 写入 ADR 或业务变更记录，并有对应验收 |
| 环境或数据差异 | 修正比较条件后重新执行 |
| 比较器误报 | 修正比较器并保留理由 |
| 尚未解释的行为差异 | 不得作为已验证通过的迁移结果 |

金融业务比较器还应覆盖金额精度、舍入模式、币种、利息计算、闰年、月末、节假日、Cut-off、交易顺序、冲正、冻结、关闭账户和监管报表等领域规则。

**未解释的差异不是“测试噪声”，而是尚未完成的调查。**

## 36. 实际案例说明了哪些步骤不能省

下面的案例分别覆盖代码迁移、系统逆向工程、主机转换和行为验证。案例数据的证据等级不同，不能把厂商披露的数字当作独立审计结果。

### 36.1 Microsoft：大规模 C/C++ 迁移先沉淀规则，再批量应用

Microsoft 介绍的 Windows 大型代码库迁移实践强调，先从代表性样本中识别模式和例外，形成候选迁移规则，再由 Reviewer 和领域专家审核规则，随后才批量执行。对重复模式，专家审规则比逐条人工审查数万处相同改动更有效。

其 C/C++ 到 Rust 的经验也说明，生成代码、编译通过、测试通过和具备规模化迁移能力是不同阶段。团队按 feature 迁移，而不是简单按文件或代码行迁移，因为 feature 可以通过端到端行为验证。

**项目启示：** 规则库必须保存适用范围、反例、样本、版本和验证结果；任务边界应优先选择可验证的功能，而不是机械按目录切分。

来源：[Microsoft — Cheap code, precious trust: Code modernization at scale](https://commandline.microsoft.com/agentic-software-engineering-large-scale-code-migration-language-modernization-spec-driven-development/)

### 36.2 Philips：先分析变更模式，再编写可重复执行的转换工具

Philips 的工业研究记录了长期演进的 C/C++ 产品族中，测试代码从旧框架迁移到 GoogleTest 的半自动化实践。迁移涉及测试框架调用、断言、头文件、测试入口和构建配置等变化。研究采用自动化分析和转换脚本处理重复模式，并通过反复执行和检查修正规则。

这不是整个产品源代码由 AI 自动重写的案例，也没有提供可以套用到所有项目的统一提速比例。它的价值在于说明：对大规模、重复性代码维护，先把变更模式转化为可执行规则，再批量应用，通常比人工逐处修改更容易控制。

来源：[Schuts et al. — Large-scale semi-automated migration of legacy C/C++ test code](https://doi.org/10.1002/spe.3082)

### 36.3 Thoughtworks：COBOL 现代化的瓶颈可能是逆向工程，而不是编码

Thoughtworks 公布的一家汽车制造商案例涉及约 1,500 万行 COBOL 和 IDMS。案例称，早期每 10,000 行代码的逆向工程约需六周；引入 AST、生成式 AI 和知识图谱后，生产化流程将这一时间降到约两周。

该案例还报告了更大规模的潜在节省估算，但这类全量推算不是审计确认的实际节省。更值得关注的是工作方法：把源码拆成可分析的逻辑单元，再将关系组织成知识图谱，供业务分析师和 SME 审核。

**项目启示：** 第一阶段应交付可追溯的系统规格和业务规则，不要把“生成目标语言代码”作为唯一成果。

来源：[Thoughtworks — Mainframe modernization](https://www.thoughtworks.com/clients/mainframe-modernization-ai)

### 36.4 CGI / 美国国防部：转换流程需要中间表示、反复重构和完整回归

CGI 公布的美国国防部 Mainframe 现代化案例涉及一个运行超过五十年的系统，包含约 130 万行 COBOL，并有 C 代码和主机环境依赖。项目采用分阶段方式：先将 COBOL 转换到中间翻译表示并生成 Java，再清理生成代码中的 COBOL 风格结构，反复执行自动重构、回归测试和客户审查，最后迁移到 AWS GovCloud。

CGI 报告转换了 1,260,679 行 COBOL 和 10,078 行 C，并称性能测试超过生产峰值五倍以上。这些数字来自服务商案例材料；公开页面没有提供完整的独立审计数据和全部业务验证明细。

**项目启示：**

- 中间表示可以把源语言解析和目标语言生成解耦，便于定位转换问题。
- 语法转换完成不代表目标代码已经适合长期维护，仍需重构和架构整理。
- 回归测试、客户审查和性能测试贯穿整个转换过程，不能集中到项目末尾。

来源：[CGI — Automated refactoring of a Department of Defense system from mainframe to AWS](https://www.cgi.com/us/en-us/case-study/federal-government/automated-refactoring-department-defense-system-mainframe-aws)

### 36.5 AWS CardDemo：只分析 COBOL 会遗漏真正的主机依赖

AWS 的 Mainframe Reverse Engineering 示例使用 CardDemo 展示主机系统分析。示例包含 COBOL、JCL、Assembler、BMS 等多种资产，公开材料列出约 314 个文件、59,327 行代码，并报告提取了 153 条业务规则和 10 个业务功能。

这个示例说明，主机现代化不能只把 COBOL 文件交给通用代码分析工具。COPYBOOK、JCL、Assembler、BMS 和运行配置都可能影响系统行为。AWS 的材料还指出，通用 AI 工具若只覆盖 COBOL，会留下其他主机资产的分析缺口。

这些数字是 AWS 示例项目的披露，不代表任意生产主机系统都能在相同时间和准确率下完成逆向工程。

**项目启示：** Mainframe Adapter 必须覆盖多种资产类型；分析报告要列出未识别文件、未解析语句和未覆盖依赖，不能只给出成功解析的部分。

来源：[AWS — Getting mainframe reverse engineering right at scale](https://aws.amazon.com/blogs/migration-and-modernization/getting-mainframe-reverse-engineering-right-at-scale/)

### 36.6 ING Bank：交易回放比代码相似度更接近业务验收

SoftwareMining 公布的 ING Bank 案例涉及约 150 万行 COBOL，以及 CICS、DB2 和 JCL。供应商称迁移后的 Java 系统经过约 20 亿笔交易的功能等价验证，并于 2022 年投入生产。

这类数字来自供应商案例资料，公开信息没有完整列出交易场景覆盖、差异分布、性能对比和独立审计结果。它仍然说明了一个重要方向：核心业务迁移的验证对象应该是交易和状态变化，而不只是程序文本或返回值。

**项目启示：** 建立交易回放、数据库状态比较、金额与日期比较器，并明确双跑期间如何隔离外部副作用。

来源：[SoftwareMining — ING Bank Mainframe Modernization](https://softwaremining.com/news/ING-Bank-Mainframe-Modernization.jsp)

### 36.7 Deluxe：没有系统知识，迁移范围就无法可靠估算

Open Mainframe Project 的技术分析引用了 Deluxe Corporation 的主机现代化经历。公开报道描述其早期迁移尝试遇到系统文档不足、业务 SME 知识分散等问题；后续推进时，把系统理解、文档恢复、代码改造和测试生成放进同一工作流程。

公开资料不足以复现其完整技术细节，也不能据此推导所有类似项目的工期。但这个案例提醒项目团队：在系统边界和业务依赖没有弄清楚前，迁移计划本身就可能建立在错误假设上。

来源：[Open Mainframe Project — Beyond the COBOL-to-Java](https://openmainframeproject.org/blog/beyond-the-cobol-to-java-a-technical-look-at-ai-mainframe-modernization/)

### 案例 36.8：Anthropic 官方插件在公开仓库上的验证结果

Anthropic 官方 Code Modernization Plugin README 披露了开发过程中针对公开代码仓库的 headless 测试。它们不是客户生产案例，也不是第三方审计，但适合观察现代化工具应如何报告成功和失败：

| 公开仓库 | 迁移任务 | 插件披露的验证结果 | 对平台设计的启示 |
|---|---|---|---|
| AWS CardDemo（COBOL / CICS / JCL） | 将一个月度利息 Job 改写为 Java 21 | 生成 35 条规则和五阶段计划，最终有 213 项测试。多轮独立比较逐步发现空字段、非数值账户键、负零等遗漏；最后一轮额外输入又发现 7 个差异，结果为 NOT PROVEN | 多轮验证不应只追求把状态变绿；新输入发现问题时，必须如实保留失败结论 |
| Eclipse Jetty | Java 8 到 Java 17 | 首轮相同测试结果不能发现全部行为变化；实际运行两个版本后发现六项差异，补充 50 个测试后，两端执行 996 项测试且无差异 | 真实运行可能发现静态阅读和原测试集都没有覆盖的行为变化 |
| osCommerce | PHP 5 到 Python / FastAPI | 首个商品页切片报告 17,957 项测试通过，17,727 个比较案例一致；独立检查还验证了故意破坏代码时测试会失败，结果为 PROVEN | 需要用故意注入错误证明测试确实具备发现问题的能力 |
| JPetStore | Java / JSP 重建为 REST API | 35 项已运行测试通过，但 24 个新增比较中有 6 个不同，另有测试尚未运行；结果为 NOT PROVEN | 测试通过与行为等价是两件事，未运行测试不能被计入覆盖 |

这些数字来自插件作者在 README 中公布的自测记录，作者也提醒相同任务重复执行可能得到不同的规则数量和扫描结果。应把它们看作工具开发过程的公开验证样本，而不是独立客户成效。真正值得借鉴的是它对负面结果的处理：证据不足时明确给出 PARTLY PROVEN 或 NOT PROVEN，而不是让 Agent 用一段总结把不确定性抹掉。

来源：[Anthropic Claude Plugins Official — Code Modernization README](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/code-modernization/README.md)

## 37. Readiness Assessment：如何判断项目已经具备转换条件

Readiness 不应由一个模型给出“准备好了”的结论。它应由可检查的资料、证据和验证结果组成，并区分“已采集”“已解析”“已确认”和“已验证”。

建议为每项资产记录以下字段：

| 字段 | 含义 |
|---|---|
| asset_id / category | 资产唯一标识和类别 |
| source | 来源系统、仓库、目录或负责人 |
| version | Git commit、文件版本、schema 版本或采集时间范围 |
| completeness | 完整性及缺失范围 |
| parse_status | 是否成功解析，解析失败的范围和原因 |
| evidence_status | 是否有运行时、测试或业务证据支持 |
| owner | 对该资产负责的技术或业务人员 |
| dependencies | 关联的程序、模块、Job、接口和迁移任务 |
| risk | 缺失或不确定性带来的风险 |
| last_verified_at | 最近一次核验时间 |

### 37.1 Readiness 不应只有一个总分

建议拆成五个门槛：

| Gate | 通过条件 | 不通过时的处理 |
|---|---|---|
| G1 — Discovery Ready | 资产范围、仓库、运行环境、外部接口和责任人基本明确；未识别资产有记录 | 继续发现，不进入大规模转换 |
| G2 — Behavior Ready | 关键业务路径有可重复输入、输出和状态基线 | 补充交易样本、生产数据和旧系统执行能力 |
| G3 — Business Ready | 关键业务规则有证据、Owner 和确认状态；未知规则明确标注 | 安排 SME 核实，不允许模型自行补全 |
| G4 — Migration Ready | 目标架构、迁移切片、依赖、验收和回滚策略明确 | 修订 ADR、任务 DAG 和迁移边界 |
| G5 — Production Ready | 功能、数据、性能、安全、运维、灾备和切换方案通过验证 | 不切生产，保留旧系统运行路径 |

不同迁移切片可以处于不同 Gate。比如一个独立 C++ library 已通过 G4，另一个依赖主机批处理的模块仍停留在 G2。不要用项目平均分掩盖关键业务链路的缺口。

### 37.2 Readiness 文件示例

可以用 YAML 管理采集和审核状态。下面是结构示例，不是某个项目的真实数据：

```yaml
project:
  id: core-modernization
  source_revision: "<git-commit-or-release>"
  assessment_date: "YYYY-MM-DD"

assets:
  source_code:
    status: verified
    completeness: 1.0
    evidence:
      - repository: application-core
        revision: "<commit>"
      - repository: batch-programs
        revision: "<commit>"
    owner: "<technical-owner>"

  build_and_runtime:
    status: partial
    completeness: 0.85
    missing:
      - "Production-only compiler flags"
      - "Legacy scheduler configuration"
    owner: "<platform-owner>"

  interfaces:
    status: verified
    completeness: 0.95
    missing:
      - "One low-frequency downstream file consumer"
    owner: "<integration-owner>"

  business_rules:
    status: in_review
    confirmed: 42
    unconfirmed: 7
    unsupported_claims: 3
    owner: "<business-owner>"

  behavior_baseline:
    status: partial
    scenarios_total: 120
    scenarios_replayable: 96
    unexplained_differences: 4
    owner: "<test-owner>"

gates:
  discovery_ready: true
  behavior_ready: false
  business_ready: false
  migration_ready: false
  production_ready: false

open_risks:
  - id: R-001
    description: "Monthly batch has no reproducible production input set"
    impact: high
    mitigation: "Create a masked replay dataset and validate control totals"
    owner: "<owner>"
```

示例中的 completeness 数值只是项目团队的记录方式。它不能替代对关键资产的检查：如果缺失的是一个低频但影响结算的 Job，整体 95% 完整率也不能说明项目已经安全。

### 37.3 资产完成度和业务覆盖率要分开计算

建议至少维护三组指标：

- **资产覆盖率**：已发现、已采集、已解析的仓库、程序、Job、接口、表和配置占已知范围的比例。
- **业务覆盖率**：已识别并由 Owner 确认的业务流程、规则、异常路径和交易场景比例。
- **验证覆盖率**：可以在受控环境重放并完成差分比较的场景比例。

这三组指标不能合并成一个数字。资产解析率很高，不代表业务规则完整；业务规则确认充分，也不代表有足够的交易样本验证新系统。

## 38. 实施顺序：先证明系统可理解、可验证，再扩大自动化

如果要构建 Blitzy 类平台，第一阶段不建议先做一个能同时改写 C++、COBOL、Java 的通用 Coding Agent。优先把以下能力做扎实：

1. **System Discovery**：仓库、构建、运行环境、接口、数据和外部依赖采集。
2. **Evidence-backed Reverse Engineering**：静态关系、运行时证据和业务解释分开保存，结论可定位到源文件、符号、配置、日志或测试。
3. **Behavior Baseline**：建立可重复的旧系统执行环境、测试样本、交易回放和差分比较器。
4. **Business Rule Recovery**：规则有来源、适用范围、例外、Owner 和确认状态；不确定内容明确标注。
5. **Migration Planning**：按 Feature、Build target、Job chain、Transaction 或 Data domain 切分，记录依赖、验收和回滚条件。
6. **Deterministic Transformation**：优先使用 AST rewrite、OpenRewrite、clang-tidy fix-it、专用 COBOL 转换器等确定性手段处理重复规则。
7. **Agent-assisted Changes**：让 Agent 处理语义判断、例外分析、局部重构和测试补充，但所有改动都进入受控执行环境。
8. **Independent Validation**：验证系统不依赖实施 Agent 自己的文字总结，保存实际命令、退出码、日志、测试报告和差异。
9. **Controlled Cutover**：双跑、数据同步、监控、回退和责任边界都在上线前演练。

C++ 和 COBOL 可以共用任务调度、审计、证据存储、Artifact 管理和验证编排；但解析器、领域模型、迁移规则和验收器必须由语言及运行环境专用 Adapter 提供。

最终判断可以归结为一句话：

**不要把“源码收集完成”当成“系统理解完成”，也不要把“代码转换完成”当成“现代化完成”。**

项目真正具备迁移条件，意味着团队已经知道系统在生产中如何运行、关键业务规则是什么、依赖关系在哪里，并且有办法证明目标系统保留了必须保留的行为。剩下的代码转换才是可以规模化自动化的工程工作。

### 本部分参考资料

1. [Microsoft — Cheap code, precious trust: Code modernization at scale](https://commandline.microsoft.com/agentic-software-engineering-large-scale-code-migration-language-modernization-spec-driven-development/)
2. [Schuts et al. — Large-scale semi-automated migration of legacy C/C++ test code](https://doi.org/10.1002/spe.3082)
3. [Thoughtworks — Mainframe modernization](https://www.thoughtworks.com/clients/mainframe-modernization-ai)
4. [CGI — Automated refactoring of a Department of Defense system from mainframe to AWS](https://www.cgi.com/us/en-us/case-study/federal-government/automated-refactoring-department-defense-system-mainframe-aws)
5. [AWS — Getting mainframe reverse engineering right at scale](https://aws.amazon.com/blogs/migration-and-modernization/getting-mainframe-reverse-engineering-right-at-scale/)
6. [SoftwareMining — ING Bank Mainframe Modernization](https://softwaremining.com/news/ING-Bank-Mainframe-Modernization.jsp)
7. [Open Mainframe Project — Beyond the COBOL-to-Java](https://openmainframeproject.org/blog/beyond-the-cobol-to-java-a-technical-look-at-ai-mainframe-modernization/)


---

# 第五部分：自己构建 Blitzy 类平台，开源项目应该怎样组合

开源项目已经覆盖了这类平台的大部分底层能力：源码解析、符号索引、代码搜索、静态分析、批量重构、Agent 执行、工作流持久化、隔离运行和测试编排。真正缺少的不是再造一个 parser 或 agent framework，而是把这些组件组合成一套有统一数据模型、可追溯证据和独立验收能力的现代化流水线。

选择项目时要先分清三件事：

- **直接采用**：组件有明确边界和稳定接口，接入后可以承担一项具体工作。
- **借鉴设计**：项目解决的问题相近，但不适合原样嵌入；可以参考其数据结构、执行模型或扩展机制。
- **自己实现**：属于产品的核心差异化能力，不能指望一个通用开源仓库替你完成。

本节按职责筛选项目。项目能力和许可信息按 2026 年 12 月公开仓库及文档核对；实际引入前仍要固定版本、检查传递依赖，并对企业分发方式做许可证审查。

## 39.1 代码发现与索引：Tree-sitter、SCIP、Zoekt 各做一层

不要寻找一个工具同时完成文本搜索、语法解析、符号解析和跨语言调用图。这几类能力的分析成本和准确性要求不同，分开组合更合理。

| 项目 | 适合承担的工作 | 不应该让它承担的工作 |
|---|---|---|
| [Tree-sitter](https://github.com/tree-sitter/tree-sitter) | 多语言语法解析、增量语法树、快速文件结构扫描；适合建立统一的语法层 | 不能仅凭 CST 得到可靠的类型解析、重载解析、跨模块调用关系或完整编译语义 |
| [SCIP](https://github.com/scip-code/scip) | 作为语言无关的符号索引协议，统一定义、引用、实现关系；已有 scip-clang、scip-java、scip-typescript、scip-python 等 indexer | SCIP 是协议和索引格式，不是一个能自动解析所有语言的完整引擎 |
| [Zoekt](https://github.com/sourcegraph/zoekt) | 多仓库文本/正则搜索、快速定位代码和配置，提供 API 供其他服务调用 | 不能替代语义索引；找到文本匹配不等于找到真实调用关系 |
| [Joern](https://github.com/joernio/joern) | 将选定语言转换为 Code Property Graph，查询 AST、控制流、数据流和调用关系；尤其适合复杂代码路径和安全分析 | 不应把它当成所有语言、所有运行环境的通用事实库；它的图和查询体系有自己的分析模型 |
| [ast-grep](https://github.com/ast-grep/ast-grep) | 基于 Tree-sitter AST 做结构化搜索、规则检查和模式替换，适合编写轻量 codemod | 复杂的类型语义、ABI 和运行时行为仍需专门工具验证 |
| [Semgrep CE](https://github.com/semgrep/semgrep) | 多语言规则匹配、常见缺陷扫描、项目规范检查和候选修复定位 | CE 的跨函数、跨文件数据流能力有边界，不应作为高保证安全分析的唯一依据 |

这几项不是互相替代的关系：

- Tree-sitter 回答“这个文件的语法结构是什么”。
- SCIP 回答“这个符号在哪里定义、在哪里引用”。
- Zoekt 回答“包含这个文本或模式的代码在哪里”。
- Joern 回答“代码属性图中是否存在满足条件的控制流或数据流路径”。
- ast-grep / Semgrep 回答“哪些代码符合某条结构或规则模式”。

SCIP 已经列出多个语言 indexer，包括 C/C++、Java、TypeScript、Python 等；这比自行定义一个私有符号索引协议更值得优先考虑。对于尚无可靠 indexer 的语言，可以自行增加 adapter，把解析结果输出成 SCIP 或内部统一模型。SCIP 的价值是统一交换格式，不是消除语言差异。

Zoekt 应使用仍在维护的 [Sourcegraph 版本](https://github.com/sourcegraph/zoekt)，不要从旧的 Google Zoekt 仓库开始；Google 原仓库已归档，项目 README 也明确指向 Sourcegraph 维护的主仓库。

## 39.2 C++：Clang 是语义分析核心，其他工具围绕它补足

C++ 不建议以 Tree-sitter 作为唯一解析器。它适合快速扫描，但在模板、宏、重载、条件编译和真实构建配置面前，语法树不等于编译器看到的程序。

建议以 LLVM/Clang 工具链为主：

| 项目 | 用法 | 采用建议 |
|---|---|---|
| [Clang LibTooling](https://clang.llvm.org/docs/LibTooling.html) | 基于真实编译参数读取 AST，开发项目专用分析器和语义转换器 | **核心依赖**。先接入构建系统和 compilation database |
| [clang-tidy](https://clang.llvm.org/extra/clang-tidy/) | 静态检查、诊断、已有规则的自动修复、自定义检查 | **直接采用**。大量常见 C++ 迁移无需从零写规则 |
| [libabigail](https://sourceware.org/libabigail/) | 生成和比较 ABI corpus，分析函数、类型、变量和声明等 ABI 差异 | **直接采用**。对动态库、SDK 和插件接口非常重要 |
| [Coccinelle](https://github.com/coccinelle/coccinelle) | 用语义补丁描述结构化代码模式，批量处理大型 C/C++ 代码树 | **选择性采用**。Linux 内核风格的重复变更尤其值得参考 |
| [ast-grep](https://github.com/ast-grep/ast-grep) | 对规则明确、无需完整类型信息的变更做轻量批量替换 | **辅助工具**，不代替 Clang |
| [AFL++](https://github.com/AFLplusplus/AFLplusplus) / Clang Sanitizers | fuzzing、内存错误、未定义行为和边界条件验证 | **验证层采用**，不是迁移分析器 |

这里有一个不可绕开的前置条件：**必须拿到真实的编译配置。** Clang tooling 需要 compilation database 或等价的构建参数。如果一个仓库有多个平台、编译器和 feature variant，就需要为每个有效配置建立索引。否则，类型、宏展开和模板实例化可能对应错误的构建环境。

推荐的 C++ 工作链路是：

1. 从 CMake/Bazel/Make/MSBuild 采集 build target 和配置。
2. 生成 compilation database，并记录无法由标准构建流程描述的特殊编译单元。
3. 用 Clang LibTooling 建立 AST、类型、模板实例化和符号关系。
4. 用 SCIP 输出可被平台统一消费的定义和引用索引。
5. 用 libabigail 对公共 ABI 做版本比较。
6. 用 clang-tidy、Coccinelle 或自定义 LibTooling recipe 执行确定性转换。
7. 用 Sanitizer、fuzzer、回归测试和性能基线验证变更。

不要让 Agent 直接批量编辑所有 C++ 文件。更稳妥的方式是让 Agent 根据样本和编译器诊断提出迁移规则，由工具执行规则化变更，再把无法匹配的例外交给 Agent 处理。

## 39.3 Java 与其他业务语言：OpenRewrite 是最值得复用的迁移引擎

[OpenRewrite](https://github.com/openrewrite/rewrite) 是一个成熟的开源自动重构生态，重点是可重复执行的 recipe，而不是一次性让 LLM 改写源码。它提供解析器和基础 recipe，覆盖 Java、Kotlin、Groovy、JavaScript/TypeScript、Python、C# 等语言；Java 项目可以通过 Maven 或 Gradle 插件执行 recipe。

适合用它做：

- JDK 和框架版本升级；
- Spring、ORM、日志、序列化等 API 迁移；
- 依赖升级及安全修复；
- 多仓库一致性重构；
- 企业内部编码规范和 API 替换规则。

它值得借鉴的地方不只是 parser，而是 **Recipe 的组织方式**：

- 每条 recipe 有明确的适用范围和前置条件。
- 执行结果可以 review、重复运行和测试。
- 复杂迁移可以由多个小 recipe 组合。
- 迁移知识可以随项目积累，而不是留在某次 Agent 会话中。

但不要把 OpenRewrite 当成 C++ 或 COBOL 的通用迁移器。它目前列出的语言支持不包括这两个方向。不同语言应有自己的 transformation adapter；平台统一的是规则元数据、执行记录和验证接口。

## 39.4 COBOL / Mainframe：可复用的组件有，但完整分析链仍需自己补

COBOL 开源生态的成熟度与 Java/C++ 不在同一水平。当前能直接找到的项目可以覆盖部分解析、编译、主机连接和集成测试，但不能把它们等同于一套完整的 Mainframe Reverse Engineering 工具。

| 项目 | 能做什么 | 关键限制 |
|---|---|---|
| [ProLeap COBOL Parser](https://github.com/uwol/proleap-cobol-parser) | 基于 ANTLR4 解析 COBOL，生成 AST 和 ASG；项目说明其测试覆盖 NIST 测试套件，并用于银行和保险代码分析 | EXEC SQL、EXEC CICS、EXEC SQLIMS 等嵌入语句主要以文本形式提取，不等于已经理解 DB2/CICS 语义 |
| [GnuCOBOL](https://github.com/OCamlPro/gnucobol) | COBOL 编译器和运行时，可把 COBOL 转成 C 再由本机 C 编译器编译；适合兼容子集的编译和本地测试 | 不能模拟完整 z/OS、CICS、DB2、IMS、JCL、VSAM 和主机调度器语义，也不能据此证明目标 Java 系统与主机等价 |
| [Zowe CLI](https://github.com/zowe/zowe-cli) | 通过主机 API 和插件访问 z/OS 数据集、Job、日志及相关资源；Node.js SDK 适合接入自己的采集服务 | 它是连接和自动化接口，不是 COBOL/JCL 解析器，也不会自动恢复业务规则 |
| [Galasa](https://github.com/galasa-dev/galasa) | 开源深度集成测试框架，包含 z/OS、Kubernetes、Docker、HTTP 等管理器，可编排跨环境测试；其 SimPlatform 提供模拟银行主机应用练习环境 | 它负责测试编排和生命周期，不负责把 COBOL 转换成 Java |
| [IBM Z Open Editor](https://ibm.github.io/zopeneditor-about/Docs/introduction) | 可作为 COBOL、JCL、PL/I、Assembler、CICS、IMS、DB2 编辑器语言服务和导航能力的参考 | 应区分编辑器扩展、语言服务与可独立复用的解析库；引入前需单独核实组件源码和许可范围 |

这里最重要的不是工具数量，而是明确缺口：

1. ProLeap 可以给 COBOL 提供 AST/ASG，但嵌入式 SQL/CICS 语句仍需要专门分析。
2. JCL、PROC、Scheduler 的依赖关系需要独立解析和关联。作业调度器的日历、触发条件和重跑语义也要从实际环境采集。
3. DB2、CICS、IMS、VSAM、MQ 和 BMS 需要各自的元数据 adapter，不能指望 COBOL parser 自动理解它们。
4. 生产运行证据要通过受控接口采集。静态 CALL 关系不能替代实际 Job 执行记录和交易 trace。

因此，COBOL 方向可以先以 ProLeap 建立语法和基础语义层，用 Zowe CLI 获取可访问的主机资料，再通过自己实现的 JCL/CICS/DB2/VSAM adapter 建立跨资产关系。Galasa 用于构建自动化的端到端验证。GnuCOBOL 只用于适用的本地编译和测试，不要将它当作主机仿真器。

许可也需要单独关注：ProLeap 是 MIT；Zowe CLI 和 Galasa 的相关仓库采用 EPL-2.0；GnuCOBOL 项目的编译器与运行时组件涉及 GPL/LGPL 许可，商业产品集成或分发前应让法务核实具体组件和链接方式。

## 39.5 Agent 和长任务：OpenHands、LangGraph、Temporal 不要混成一个层

Agent Framework 解决的是模型如何规划和调用工具；长任务 Workflow Engine 解决的是任务如何跨进程故障、长时间等待和多次重试仍然保持状态。代码现代化平台两者都可能需要，但职责要分开。

| 项目 | 主要定位 | 在现代化平台中的位置 |
|---|---|---|
| [OpenHands Software Agent SDK](https://github.com/OpenHands/software-agent-sdk) | Python、TypeScript 和 REST 接口构建软件工程 Agent；支持本地 workspace，也支持 Docker/Kubernetes 等临时 workspace | 适合作为代码分析、变更、命令执行和 Agent Server 的起点 |
| [LangGraph](https://github.com/langchain-ai/langgraph) | 有状态 Agent 图、checkpoint、暂停恢复、人机协作和跨会话持久化 | 适合把一个复杂分析或迁移任务内部的推理步骤明确建模 |
| [Temporal](https://github.com/temporalio/temporal) | Durable Execution，保存 Workflow 的执行历史；Worker 崩溃后可由其他 Worker 根据历史恢复 | 适合管理整个现代化项目的长周期任务、重试、审批等待、超时和恢复 |

推荐的职责划分：

- **Temporal 管项目流程**：例如发现、解析、业务确认、试点、批量转换、验证、Cutover。它负责任务状态、重试、超时、人工事件和恢复。
- **OpenHands SDK 执行代码工作**：把它作为一个可替换的 Agent Worker，输入一个有边界的任务，返回 patch、命令输出、测试报告和结构化结果。
- **LangGraph 按需加入**：当一个 Agent 任务内部确实需要复杂状态图、多个分析节点或 checkpoint 时再用。简单的单 Agent 分析不必为了“多 Agent”引入它。

不建议让 Temporal 和 LangGraph 同时成为同一层级的主流程引擎，否则会出现两个状态机都在管理重试、暂停和恢复的问题。项目级流程只有一个权威状态源；Agent 内部的 checkpoint 不应取代项目任务记录。

OpenHands SDK 也不代表必须采用 OpenHands 全套产品。可以只借用 SDK、Agent Server、workspace 和 event 模型，前端、租户、审批、迁移数据模型和 Provider Adapter 仍由平台自己控制。

## 39.6 执行隔离：OpenSandbox、gVisor 和 Firecracker

迁移任务会运行构建脚本、测试脚本、安装依赖和模型生成的命令。遗留仓库的构建脚本还可能读取环境变量、执行网络请求或启动任意进程。不要让 Agent 在持有生产凭证的宿主机上直接执行这些内容。

| 项目 | 定位 | 使用方式与限制 |
|---|---|---|
| [OpenSandbox](https://github.com/opensandbox-group/OpenSandbox) | 面向 AI 应用的通用 Sandbox 平台，提供多语言 SDK、统一 API 和 Docker/Kubernetes runtime | 适合统一 Agent workspace 的创建、销毁和执行接口；需要按部署配置继续加强隔离策略 |
| [gVisor](https://github.com/google/gvisor) | 通过用户态 application kernel 隔离不可信 workload | 可作为容器执行层的额外隔离，适合共享 Linux 宿主机；仍需网络、文件和资源策略 |
| [Firecracker](https://github.com/firecracker-microvm/firecracker) | 基于 KVM 的轻量 microVM，提供比共享内核容器更强的虚拟化边界 | 适合高风险、多租户执行环境；需要 Linux/KVM 条件，不是普通 macOS 主机上可以直接运行的通用方案 |

可以从 OpenSandbox 起步；对高风险任务，再考虑 Kubernetes runtime class、gVisor 或 microVM。Firecracker 官方明确要求 KVM，生产部署还要求 jailer、seccomp、资源限制和持续补丁维护。不能只启动一个 Firecracker 进程就宣称有完整安全边界。

无论选哪种 sandbox，都应遵循以下规则：

- 仓库凭证、生产账号、云密钥留在控制面或 credential broker，不写入 workspace。
- 默认禁止出站网络，按依赖下载、包仓库和测试服务做精确 allowlist。
- 每个任务使用独立 workspace、临时凭证和资源配额。
- 记录每条命令、文件变更、网络访问和工具调用。
- Agent 只能操作分配的仓库和分支，不能直接接触生产发布凭证。

## 39.7 一套实际可落地的组合

如果目标是先做一个可运行的 MVP，而不是一开始就搭建庞大的平台，我会采用下面这套组合：

| 层次 | 建议组件 | 自己需要补的部分 |
|---|---|---|
| Repository & Search | Git worktree、Zoekt | 多仓库/分支生命周期、访问控制、增量索引 |
| Syntax & Symbol Index | Tree-sitter、SCIP 及对应 indexer | 版本绑定、缺失语言 adapter、索引状态和质量度量 |
| Semantic Analysis | C++ 用 Clang；跨语言局部分析用 Joern；COBOL 用 ProLeap | JCL、CICS、DB2、VSAM、Scheduler 关联模型 |
| Transformation | C++ 用 Clang/clang-tidy；Java 用 OpenRewrite；轻量模式用 ast-grep | 企业迁移 Rulebook、规则审核、反例和回滚 |
| Agent Execution | OpenHands SDK 或自建 Agent Worker | Provider Adapter、工具权限、任务输入输出契约 |
| Durable Workflow | Temporal | 迁移状态机、任务 DAG、审批和恢复策略 |
| Sandbox | OpenSandbox；高风险场景叠加 gVisor 或 Firecracker | 网络策略、凭证代理、租户隔离和审计 |
| Validation | 原有测试、Galasa、libabigail、Sanitizer/fuzzing | 旧系统回放、领域比较器、行为差异分类 |
| System of Record | PostgreSQL + 对象存储 | 资产、证据、规则、任务、决策、验证结果的统一模型 |

数据库第一版不必急着上图数据库。可以先用 PostgreSQL 保存类型化节点、关系、证据和版本信息，常用查询用关系索引和递归查询完成；只有在实际查询性能和图遍历需求证明有必要后，再为特定关系投影到图数据库。Joern 本身的 CPG 数据结构可以用于代码属性分析，不意味着整个企业系统的业务知识都应该塞进它的图模型。

**统一资产模型应当由平台自己定义。** 至少要能表达：

- Repository / Revision / Build Configuration；
- Program / File / Symbol / Type / API；
- Job / Job Step / Dataset / Transaction；
- Database Table / Column / Message / External System；
- Business Capability / Business Rule / Requirement；
- Migration Task / Rule Version / Test Case / Evidence / Decision。

每个关系都要记录来源、适用版本、采集时间和证据类型。静态分析发现的关系、运行时观测到的关系、模型推断的关系、SME 确认的业务关系不能混在一起。

## 39.8 开发顺序：先把一条链路做完整，不要同时集成所有项目

可以用一个 Java 服务和一个 C++ library 先验证代码索引与转换，再用一个真实 COBOL Job chain 检验 Mainframe Adapter。实施顺序建议如下：

**阶段 A：代码理解 MVP**

- 接入 Git worktree、Zoekt 和 Tree-sitter。
- 引入 SCIP，至少完成一种语言的定义/引用索引。
- 用 PostgreSQL 保存 Repository、Revision、File、Symbol、Reference 和 Evidence。
- 先实现“某个接口有哪些调用方”“某个符号在哪些仓库被引用”“某个构建目标依赖哪些库”等可验证查询。

**阶段 B：专用语言 Adapter**

- C++ 接入 compilation database、Clang AST、clang-tidy 和 ABI 比较。
- Java 接入 OpenRewrite recipe。
- COBOL 接入 ProLeap，先支持 COBOL/COPYBOOK 和 CALL 关系；随后逐步补 JCL、Scheduler、CICS、DB2 和 VSAM。
- 为每个 Adapter 建立解析覆盖率、失败样本和 fixture 测试。

**阶段 C：迁移规则与验证**

- 建立 Rulebook：规则、适用范围、前置条件、排除条件、样本、版本、执行结果和 reviewer。
- 支持 dry-run、patch preview、幂等执行和回滚。
- 在执行任何批量迁移前，先建好旧系统 Golden Test 和 Differential Harness。

**阶段 D：Agent 和长任务**

- 使用 OpenHands SDK 或自己的 Worker 执行有限任务。
- Temporal 管理端到端迁移状态。
- 每个任务绑定代码 revision、分析证据、允许修改范围、工具权限和验收标准。
- Agent 输出 patch 和结构化证据；不要让它直接修改主分支或签署自己的验证结果。

**阶段 E：安全和规模化**

- 接入 OpenSandbox，按风险选择容器、gVisor 或 microVM。
- 加入租户边界、凭证代理、网络 allowlist、资源限制和完整审计。
- 通过多个真实项目验证增量索引、并行任务冲突、失败恢复和验证成本。

## 39.9 哪些东西不应该自己重写，哪些必须自己做

可以直接复用的东西包括：解析器、编译器前端、代码搜索引擎、符号索引协议、已有重构 recipe、Agent SDK、工作流引擎和 sandbox runtime。除非它们无法满足具体要求，否则不要重新造一套。

这里还有两个值得直接试用和拆解的工程样本。Anthropic 的 Code Modernization Plugin 采用 Apache 2.0 许可，可以作为命令、Agent、脚本和报告的参考实现；建议先在一个公开或低风险仓库中运行完整流程，再决定哪些命令和验证脚本可以 fork。OpenAI Codex Cookbook 则没有提供完整的平台框架，但其 ExecPlan、Overview、Design、Validation 四份文件和 COBOL 单流程试点非常适合复制为项目模板。前者偏可运行工作流，后者偏项目组织方法，两者互补。

需要注意，Anthropic 插件自测中的 PROVEN / PARTLY PROVEN / NOT PROVEN 是其脚本根据所执行证据计算的结论，不是对所有输入行为的形式化证明。Fork 时应保留证据来源、未运行测试和比较器限制，不要只保留绿色状态展示。

但以下能力应由平台自己掌握：

1. **系统资产模型**：把仓库、构建、部署、数据库、Job、交易和外部系统放进同一套可版本化模型。
2. **Evidence Model**：任何系统结论都能回到具体源码、配置、运行记录、测试或 SME 确认。
3. **迁移规则库**：能版本化、审查、复用、验证和回滚，不依赖某个模型的一次性判断。
4. **Migration Planner**：依据真实依赖和业务边界生成任务 DAG，处理冲突、前置条件和失败恢复。
5. **Behavior Judge**：用旧系统基线、交易回放、数据对账、契约和性能约束判断迁移结果。
6. **Readiness Gate**：决定一个模块是否有足够资料进入试点、批量转换或生产切换。
7. **企业治理**：租户隔离、权限、审计、凭证管理、数据保留和生产变更边界。

最终的技术选型不应该是“把开源项目装得越多越好”。判断标准是：某个组件是否能提供可重复的事实、稳定的输出接口和可以独立验证的结果。

**一套值得做的开源组合是：Tree-sitter + SCIP + Zoekt 建代码索引，Clang / OpenRewrite / ProLeap 做语言专用分析与转换，OpenHands SDK 执行 Agent 任务，Temporal 管理长周期流程，OpenSandbox 提供隔离环境，Galasa 和差分验证体系负责验收。** 其余组件按项目语言和实际瓶颈增加，不要在 MVP 阶段一次性引入全部依赖。

### 本章主要项目与文档

- [Tree-sitter](https://github.com/tree-sitter/tree-sitter)：增量解析和语法树。
- [SCIP](https://github.com/scip-code/scip)：语言无关的代码索引协议及 indexer 列表。
- [Zoekt](https://github.com/sourcegraph/zoekt)：多仓库代码搜索。
- [Joern](https://github.com/joernio/joern)：Code Property Graph 分析平台。
- [ast-grep](https://github.com/ast-grep/ast-grep)：结构化代码搜索和重写。
- [Semgrep CE](https://github.com/semgrep/semgrep)：规则驱动的静态分析。
- [Clang LibTooling](https://clang.llvm.org/docs/LibTooling.html)、[clang-tidy](https://clang.llvm.org/extra/clang-tidy/)：C++ AST 工具和自动修复。
- [libabigail](https://sourceware.org/libabigail/)、[Coccinelle](https://github.com/coccinelle/coccinelle)：ABI 分析与语义补丁。
- [OpenRewrite](https://github.com/openrewrite/rewrite)：多语言自动重构 recipe。
- [ProLeap](https://github.com/uwol/proleap-cobol-parser)、[GnuCOBOL](https://github.com/OCamlPro/gnucobol)：COBOL 解析、编译与运行时。
- [Zowe CLI](https://github.com/zowe/zowe-cli)、[Galasa](https://github.com/galasa-dev/galasa)：Mainframe 访问和集成测试。
- [OpenHands Software Agent SDK](https://github.com/OpenHands/software-agent-sdk)、[LangGraph](https://github.com/langchain-ai/langgraph)、[Temporal](https://github.com/temporalio/temporal)：Agent 执行与持久化工作流。
- [OpenSandbox](https://github.com/opensandbox-group/OpenSandbox)、[gVisor](https://github.com/google/gvisor)、[Firecracker](https://github.com/firecracker-microvm/firecracker)：隔离执行环境。
- [AFL++](https://github.com/AFLplusplus/AFLplusplus)：覆盖引导的模糊测试。



---

# 第六部分：Anthropic 与 OpenAI 的工程实践，怎样融合成自己的现代化平台

前五部分分别讨论了产品路线、自建架构、C++ / COBOL 特殊问题、项目实施和开源组件。Anthropic 与 OpenAI 最近公开的材料，进一步把这套方法落到了两个具体层面：

- Anthropic 展示了怎样让 coding agent 在大型代码库里保持上下文准确，以及怎样用官方插件把发现、规则、计划、转换和验证串起来。
- OpenAI 的 Codex Cookbook 展示了怎样围绕一个真实业务流程组织现代化工作，让 ExecPlan 和几份明确的文档成为工程师与 Agent 共同遵守的执行契约。

两条路线可以组合。前者更接近可运行的 Agent Harness 和工作流实现；后者更强调项目范围、架构设计和验收材料。值得复用的是它们共同采用的工程约束，而不是某个产品的命令名称。

## 40. 六份资料各自解决什么问题

| 资料 | 主要内容 | 在自建平台中的用途 | 阅读时的边界 |
|---|---|---|---|
| Anthropic：How Claude Code works in large codebases（2026-05-14） | 大仓库导航、上下文分层、LSP、Hooks、Skills、Plugins、MCP、Subagents 和组织管理 | 设计 Agent Harness、代码导航和上下文治理 | 来自 Anthropic 的企业部署经验，不是适用于所有仓库的硬性标准 |
| Claude Code：Large codebases 文档 | 启动目录、CLAUDE.md 分层、排除无关上下文、Read deny、代码智能插件、sparse worktree、跨目录授权和路径级 Skills | 参考具体配置机制和边界条件 | 属于 Claude Code 产品配置文档；自建平台应借鉴概念，不应将配置字段当作跨 Agent 标准 |
| Anthropic：The Code Modernization Playbook（PDF，27 页） | 现代化三支柱、适用场景、价值、工具评估、组织准备度、阶段推进和成熟度模型 | 制定现代化策略、投资理由和成熟度路线 | 属于厂商 Playbook。示例场景和 ROI 数字不等同于独立审计的客户成果 |
| Claude Code：Code modernization 方案页 | 依赖映射、增量重构、自动化测试、安全更新和文档生成等产品能力定位 | 理解 Anthropic 当前的产品能力和生态定位 | 产品介绍页，不提供可复现的验证数据 |
| Anthropic 官方 Code Modernization Plugin README | 命令、Agent 角色、规则提取、审批点、独立验证、安全策略、公开仓库试测和 Apache 2.0 许可 | 可直接阅读、试运行和 fork 的现代化工作流参考 | README 中的结果是插件开发期间对公开代码库的测试，不是客户生产系统的独立审计 |
| OpenAI：Modernizing your Codebase with Codex（2025-11-19） | 用 COBOL 投资组合系统做单流程试点，采用 ExecPlan、系统概览、目标设计、验证计划和 parity test | 设计每个迁移切片的项目工件和执行方式 | 是 Codex CLI 的 Cookbook 示例，不是通用平台实现，也不代表示例代码已达到生产级完整度 |

这几份资料的证据价值不一样。产品页和 Playbook 用于理解厂商方法与产品定位；Claude Code 文档用于配置 Claude 自身；官方插件的 README 和源码可供工程团队拆解实现；Codex Cookbook 则是一个具体项目如何落地的操作示范。引用时应保留这种区别。

## 41. 大仓库 Agent 的关键不是建一个巨型索引，而是做好 Harness

Anthropic 在 2026 年 5 月发布的大仓库实践文章，说明 Claude Code 的常规代码导航方式是遍历当前文件系统、读取文件、搜索文本并跟随引用，不要求每个仓库先建立集中式 embedding 索引。

这并不是说 RAG 或代码索引没有价值。文章指出的问题是：当代码每天都在变化，异步 embedding pipeline 可能在索引更新前就已经过期，Agent 得到的上下文可能指向被重命名、删除或替换的符号。另一方面，实时文件导航也有局限：Agent 必须知道从什么目录和什么模块开始；模糊的大范围搜索仍然会消耗大量上下文。

对企业平台，建议采用以下原则：

- **Working tree 是当前执行的事实来源。** Agent 操作的仓库、分支和 commit 必须明确；不能让 Agent 根据一份没有版本信息的历史摘要修改代码。
- **索引负责缩小范围，不负责替代源码。** Zoekt、SCIP、LSP、代码属性图和业务知识索引用于发现候选对象、分析影响和查询跨仓库关系。真正编辑前，要回到指定 revision 的源码和构建配置核实。
- **索引必须有失效机制。** commit、依赖、生成代码或构建参数变化后，相关关系要重新计算；无法重新分析的部分标记为 stale / partial，不得静默展示为最新事实。
- **Embedding 是补充检索。** 它适合从业务描述找到可能相关的文件、需求和文档，不适合证明调用关系、类型关系或数据血缘。

### 41.1 上下文配置采用分层，而不是无限膨胀的根目录文件

Anthropic 的实践把常用 Harness 分成五个扩展点，并用 LSP 和 Subagents 补足：

| 机制 | 应承担的职责 | 在现代化平台中的对应物 |
|---|---|---|
| CLAUDE.md / AGENTS.md | 仓库级和目录级工程约定、入口说明、关键陷阱 | Project Context / Repository Instructions |
| Hooks | 自动执行检查、加载上下文、记录工作中的新发现 | Lifecycle Hooks / Policy Checks |
| Skills | 按任务加载领域知识和可重复操作步骤 | Migration Skill / Domain Playbook |
| Plugins | 发布经过验证的 Skills、Hooks 和工具配置 | Organization Extension Marketplace |
| MCP | 连接代码搜索、数据目录、工单、CI 和内部 API | Tool Gateway / MCP Server |
| LSP / Code Intelligence | 定义、引用、类型错误和符号导航 | Language Intelligence Adapter |
| Subagents | 分离只读探索、实施、测试和独立审核 | Role-based Worker / Agent Pool |

根目录指令只保留所有任务都必须知道的内容：系统入口、目录地图、如何运行基础检查、禁止事项和详细资料的位置。模块特有的测试命令、数据库规则、业务约束和部署方法放在子目录说明或 path-scoped rules 中。不要把所有业务域文档都加载进每次 Agent 会话。

Skills 按需加载。例如，只有任务涉及 COBOL 金额计算时，才加载 packed decimal、字段布局和舍入规则；只有任务修改 C++ 公共接口时，才加载 ABI 和 FFI 验收步骤。这样既减少上下文噪声，也让专门知识能够在不同项目中复用。

Hooks 应负责确定性工作。格式化、lint、凭证扫描、测试触发和禁区检查不应依赖 Agent 记住某条 prompt。会话结束 Hook 可以把本次工作暴露的新约定整理成更新建议，但不能未经审核就自动改写组织级规范。

Plugins 是组织内部分发已验证做法的方式。平台团队维护一套受控的 Skills、Hooks、语言服务和 MCP 配置，项目团队按版本安装，而不是各自复制不同版本的 prompt。

MCP 连接内部工具；LSP 提供语言级精确符号信息。对大规模 C++，LSP 不是锦上添花：仅靠 grep 搜索 getValue、process 这样的通用名称，很容易把上下文浪费在无关重载和不同语言的同名符号上。

### 41.2 Subagent 应先探索，再编辑

Anthropic 文章中的一个实际模式是：先启动只读 Subagent 对子系统做分析，结果写入文件，再由主 Agent 根据完整报告实施修改。这样探索阶段读取的大量源码不会一直占据主会话上下文，也让实施 Agent 能依据结构化结论工作。

对现代化平台，可采用如下分工：

- Explorer：只读扫描模块、构建、调用、数据流和接口。
- Rule Extractor：输出带源码位置的业务规则，不直接修改代码。
- Rule Referee：独立复核规则的证据和表述。
- Business Reviewer：确认规则的业务含义、例外和适用范围。
- Planner：把已确认规则转换成 Migration DAG 和 ExecPlan。
- Implementer：只在分配的 worktree 中修改。
- Verifier：独立构建、运行、比较，不能读取实施 Agent 自己填写的“通过”标记作为证据。

一个跨多个 package 的修改通常应在一个一致的计划和设计约束下进行，避免不同 Agent 对共享接口做出互相冲突的决定；可以在统一计划下并行执行互不冲突的子任务。

### 41.3 Sparse worktree 和局部授权是大仓库的性能与安全工具

Claude Code 的 large-codebases 文档提供了几个可以借鉴的机制：

- 从子目录启动会限制默认可访问范围，并只加载相应层级的项目指令。
- worktree.sparsePaths 允许新 worktree 只 checkout 当前 package、共享依赖和必要配置。
- symlinkDirectories 可避免把体积很大的依赖目录复制到每个 worktree。
- additionalDirectories 或 --add-dir 用于显式授权访问兄弟目录或另一仓库。
- claudeMdExcludes 和 Read deny rules 用于排除不相关说明、构建产物、生成代码和 vendored 依赖。
- per-directory Skills 只在相关目录任务中被发现，减少跨项目干扰。

这些配置有适用边界。例如 Claude Code 的项目 settings 并不像 CLAUDE.md 一样自动从父目录继承；worktree 创建后工作目录可能切换到 worktree 根目录，因此需要的 settings 必须实际存在于 worktree 中。不能只复制配置示例而不理解它的加载路径。

对自建平台，应将这些能力抽象为 Workspace Manifest：本任务的 source revision、稀疏目录、共享依赖、允许读取的外部目录、允许修改的路径、构建命令和测试命令都成为任务输入的一部分。

### 41.4 Harness 要随模型能力变化而维护

指令、Hooks 和 Skills 可能是在补偿模型或工具的某种局限。模型升级后，原来有效的规则可能变得多余，甚至限制模型做跨文件改造。Anthropic 建议企业定期检查 CLAUDE.md 和技能配置；其提出的三到六个月可以作为盘点提醒，也应在模型大版本、Agent Runtime 或仓库结构变化后提前评估。

平台需要记录 Harness 版本：规则文件、Skill、Plugin、MCP 工具、模型版本、权限策略和测试标准都要版本化。否则同一任务在两个时间点执行，即使源码一样，也无法解释为什么结果不同。

## 42. Anthropic 官方 Code Modernization Plugin：一条可以拆解的端到端工作流

Anthropic 在 anthropics/claude-plugins-official 中发布了 Code Modernization Plugin。它不是只有一组 prompt，而是一个命令驱动的工作流：每一步都能单独运行、检查和中断，后续步骤从持久化工件中恢复状态。

README 声明其中 commands、agents 和 workflows 采用 Apache 2.0 许可。对自建平台，这比从空白 prompt 开始更有参考价值：可以实际阅读命令、Agent 定义、脚本和报告生成方式，再决定哪些部分适合 fork，哪些需要替换成自己的工具或业务模型。

### 42.1 工作流从 Intent 和 Preflight 开始

插件首先记录用户希望做什么、迁移目标是什么、哪些范围不允许碰。随后 Preflight 会问几项只有项目人员能够回答的问题：当前输入是整个系统还是一个切片、构建和测试能否在当前环境运行、是否存在自定义构建步骤、过去是否尝试过迁移，以及哪些内容不能修改。

Preflight 不只是问问题，还会检查源码是否完整，并尝试执行最小构建验证。它先确认“这个仓库能否被当前环境理解和验证”，再开始大规模分析。

| 步骤 | 插件命令 | 产物和目的 |
|---|---|---|
| 0 | modernize | 记录用户意图到 INTENT.md |
| 1 | modernize-preflight | 系统边界、环境、构建和资料完整性检查 |
| 2 | modernize-assess | 资产、复杂度、技术债和安全评估 |
| 3 | modernize-map | 依赖、数据流、入口和业务流程地图 |
| 4 | modernize-extract-rules | 提取带源码引用的业务规则 |
| 4b | modernize-review | 由人确认、修正规则 |
| 5 | modernize-brief | 形成需要批准的分阶段迁移计划 |
| 6 | uplift / transform / reimagine | 执行不同类型的现代化 |
| 7 | modernize-verify | 独立执行验证并形成证明结果 |
| 8 | modernize-harden | 安全检查和可审核的修复补丁 |

插件还提供 modernize-status 查询当前阶段和下一步命令。它把用户的原始目标保存在 Intent 文件中，后续任务不用反复询问同一批问题。

### 42.2 它把三种现代化目标分开处理

官方插件把转换任务分成三类，值得直接沿用这一分类：

- **Uplift**：技术栈不变，升级到受支持的新版本，例如 Java 8 到当前 LTS，或 .NET Framework 到现代 .NET。重点是识别目标版本真实影响了哪些代码路径，而不是机械替换依赖版本。
- **Transform**：将一个模块迁移到另一种技术，例如 COBOL 到 Java、PHP 到 Python。旧系统继续保留，通过同输入新旧执行和差分比较证明行为。
- **Reimagine**：改变系统架构，例如把单体拆为服务、重新设计数据模型和 API。先形成从旧系统证据中提取的规格，再审查目标架构，最后生成服务骨架和可执行验收测试。

如果一个版本升级需要重写绝大部分代码，它就不再是普通 Uplift；反过来，如果只是把系统搬到另一运行环境而不改代码，也不应强行套用代码生成流程。Rehost、Replace 等路径仍然需要资产和依赖分析，但不一定需要代码转换器。

### 42.3 业务规则应成为可审查的测试卡片

插件将业务规则写成 Given / When / Then，并要求每条规则指向 file:line。第二个 Agent 负责复核规则与源码证据是否对应。规则可以按 Standard 或 Thorough 深度提取：前者以较低成本覆盖较大的代码范围，后者尽量把每个业务决策独立成规则，成本也随之增加。

这个设计有两个优点：

1. 规则不是一篇没有出处的业务总结，而是能够定位到具体代码和决策条件的工件。
2. 规则可以被后续测试引用。迁移完成后，不只知道“测试总数是 800”，还知道每条 P0 业务规则对应哪项实际执行的测试。

但插件也承认模型每次抽取的结果可能不同。因此，BUSINESS_RULES.md 应被视作经过证据复核和业务确认的分析结果，不是稳定的自动生成文件。一个规则是否正确，最终仍需业务 SME 确认。

### 42.4 计划批准和源码保护必须先于构建

modernize-brief 输出分阶段方案，包含迁移顺序、模块范围和退出条件。插件规定，在批准 Brief 前不生成目标实现代码。

在文件布局上，插件将输入源码放在 legacy，分析文档写到 analysis/<name>，目标代码写到 modernized。--source 通过链接指向原始仓库而不是复制整个仓库，避免百万行项目为了分析再复制一份。配置层面再通过权限规则禁止编辑 legacy 路径。

这一做法值得纳入平台的默认工作区设计：源代码只读、分析制品和目标代码分开、执行和构建在独立工作区。还要注意，工具级文件访问规则不一定能约束自行编写的 shell 脚本，所以执行脚本必须受 sandbox 和网络策略约束，不能把一条 deny rule 当成完整安全控制。

### 42.5 Verify 必须重新取证，不能复用实施 Agent 的结论

插件最有价值的部分是 modernize-verify。它不信任实施步骤留下的“已通过”文字，而是重新运行检查并从报告计算每个模块的结论。

其验证约束包括：

- 删除旧构建产物，干净执行完整测试，并从测试 runner 报告统计真正执行的数量；
- 旧代码和新代码在相同输入下运行，对文件、响应或状态结果进行比较；
- 必须声明时间戳、自动生成 ID 等字段的 mask 规则，不能临时忽略差异；
- 增加新边界和异常输入，检查原测试集以外的行为；
- 故意引入一处代码错误，测试必须变红；
- 故意改变一处比较输出，差分比较器必须能够检测到；
- 确认 P0 规则对应的是实际运行过的测试，而不是只存在于测试目录中的函数；
- 对源码是否被改变进行独立检查。

插件把验证结果分为 PROVEN、PARTLY PROVEN 和 NOT PROVEN。如果旧系统无法在可控环境运行，只能拿历史输出比较，就应明确标成 PARTLY PROVEN，而不是声称已完成新旧系统的完整等价验证。每次 Verify 都根据当次证据重新计算，不继承上次绿色结果。

### 42.6 复用官方插件时，评估多 Agent 成本和安全边界

官方 README 提到，规则提取会按模块拆分任务并为规则安排独立复核，Thorough 模式的 Agent 数量会显著增加。它给出的估算跨度较大，取决于业务逻辑密度。平台不应默认对百万行项目全量启动 Thorough extraction；更合理的是按模块、风险和业务关键级别设置预算。

同时要检查插件的 telemetry、网络访问、权限和脚本行为。README 说明该插件发送聚合使用计数，并提供插件级和环境变量级关闭方式。企业应按自己的治理要求核对安装版本、遥测设置和代码执行权限。不要因为仓库来自官方组织就跳过安全审查。

## 43. OpenAI Codex Cookbook：用 ExecPlan 固化每个迁移切片的工程约定

OpenAI 在 2025 年 11 月发布的 Codex Modernization Cookbook，使用 COBOL 投资组合系统做示例。它没有从“让 Codex 重写所有 COBOL”开始，而是先选一个范围明确的业务流程，再围绕 ExecPlan 组织任务。

这种做法适合补充现有 Migration DAG：DAG 描述多个任务之间的机器依赖关系，ExecPlan 则让人和 Agent 能够理解某个试点的范围、背景、步骤、决定和验收方法。

### 43.1 四份文件是试点的共同工作台

Cookbook 为每个 Pilot 定义四份主要文件：

| 文件 | 作用 | 应覆盖的内容 |
|---|---|---|
| pilot_execplan.md | 整个试点的执行基准 | 范围、目标、分阶段步骤、依赖、验证、进度、Decision Log、意外发现 |
| pilot_overview.md | 当前系统如何完成业务流程 | COBOL 程序、COPYBOOK、JCL Job / Step、数据集和数据库、输入输出、业务流程 |
| pilot_design.md | 目标实现设计 | 服务/模块边界、批处理或 API 入口、目标数据模型、接口契约 |
| pilot_validation.md | 如何证明新旧行为一致 | 场景、共同输入数据、执行步骤、文件/表/响应比较、差异处理 |

如果新系统要提供 API，Cookbook 进一步建立 OpenAPI 文件；如果有可运行的目标实现，则建立 parity test。这样，API 契约、实现和测试计划可以引用同一个目标设计，而不是让 Agent 分别生成互相不一致的文档。

### 43.2 五个阶段让试点从发现走到可重复的模式

Cookbook 的阶段可以概括为：

**Phase 0 — 建立 AGENTS.md 和 PLANS.md。** 前者定义 Agent 在仓库里的基本约定，后者定义 ExecPlan 的结构、什么时候更新，以及一份合格计划必须包含什么。文档不应写成庞大的流程手册，重点是形成可执行的工作契约。

**Phase 1 — 选择一个 Pilot 并写 ExecPlan。** 让 Agent 提出一到两个候选流程，列出涉及的 COBOL 程序、COPYBOOK、JCL 成员和业务场景，再由项目负责人选定。好的 Pilot 足够真实，能够暴露数据布局、日期、金额和调度问题；但它必须有可控边界。

**Phase 2 — Inventory and Discovery。** 生成 Overview / Modernization Technical Report，记录当前程序、Job、数据集和数据表，以及业务流程和已知技术风险。业务负责人确认生产中真正执行哪些作业、SLA、运营约束和责任归属。不能只让 Agent 根据目录结构推断运行范围。

**Phase 3 — Design, Spec and Validation Plan。** 明确目标服务、数据模型、批处理或 API 入口、旧字段如何映射到新类型，以及 parity 如何执行。对 COBOL，尤其要说明 packed decimal、EBCDIC 字段和日期等语义如何转换。OpenAPI 等规范成为代码生成和测试的共同契约。

**Phase 4 — Implement and Compare。** 目标代码引用原 COBOL paragraph 和 COPYBOOK，便于工程师追溯实现来源。旧系统和新系统用相同输入执行，比较文件、表和其他输出；每次差异修复后更新 ExecPlan 的进度、决策和结果。

**Phase 5 — Turn the Pilot into a Factory。** 把已完成试点的 ExecPlan、Overview、Design 和 Validation 文件整理成模板，供其他业务流程复制。形成可复用迁移 pattern，而不是每个团队重新发明 prompt。

Cookbook 示例没有把目标实现的骨架代码当成可直接上线的系统。它明确指出，生成的模型、Repository 和 Service 只是第一版构件，还需要接上实际运行环境。这个边界应保留，不能将“生成了 service class”报告为“迁移完成”。

### 43.3 ExecPlan 是持久化工程状态，不是聊天摘要

计划应持续记录：

- 当前范围与退出条件；
- 已完成和未完成工作；
- 关键假设、意外发现和未知问题；
- 架构决定及其理由；
- 对应设计、接口和测试文件；
- 每一阶段实际执行的命令和结果。

当 Agent 被重启、上下文压缩或更换模型时，新任务从 ExecPlan 和其他工件恢复。聊天记录只能作为辅助审计资料，不能是唯一的项目状态来源。

## 44. 将 Claude Plugin 与 Codex ExecPlan 合并成一条平台工作流

两种实现方式有不同重心：

- Claude 官方插件偏向命令驱动：每一步有固定入口、脚本、Agent 和报告，用户通过 status 查看进度。
- Codex Cookbook 偏向工件驱动：ExecPlan 和四份项目文件定义工作范围，Agent 按文档执行并持续更新。

平台不必二选一。可以让 Workflow Engine 管步骤状态，让 ExecPlan 作为每个 Pilot 的可读计划，让插件式 Harness 提供技能、工具和角色，再由独立 Judge 根据机器证据给出结论。

| 统一阶段 | Harness / Agent 工作 | 主要持久化工件 | 放行依据 |
|---|---|---|---|
| Intent & Preflight | 确认目标、迁移类型、范围、环境、限制和资料来源 | INTENT.md、PREFLIGHT.md | 仓库边界和执行条件明确 |
| Assessment | 识别技术资产、复杂度、风险和可选路径 | ASSESSMENT.md、资产清单 | 未识别资产和环境缺口已登记 |
| Map & Overview | 解析入口、调用、数据流、Job 和业务流程 | pilot_overview.md、拓扑和证据 | 关键流程可追溯到源码与运行证据 |
| Rule Recovery | 提取 Given / When / Then 规则，复核引用，业务 SME 确认 | BUSINESS_RULES.md、规则清单 | P0 规则确认，未知规则明确标注 |
| Design & Brief | 形成目标架构、数据模型、API / Batch 契约和迁移方案 | pilot_design.md、ADR、ExecPlan | 方案获得项目批准 |
| Pilot Build | 在隔离 worktree 内执行 Uplift / Transform / Reimagine | 目标代码、patch、build logs | 目标代码可构建，变更范围符合计划 |
| Independent Verify | 干净重建、真实测试、新旧比较、mutation / canary 检查 | pilot_validation.md、VERIFICATION.md | 没有未解释的关键差异，证据足以支持结论 |
| Harden & Cutover | 安全检查、运行手册、双跑、数据同步和回退演练 | Security Findings、Cutover / Rollback Plan | 生产变更流程和回退条件明确 |
| Factory | 复用规则、技能、转换器、比较器和模板 | Rulebook、Skills、Templates、Metrics | 下一条迁移切片能复用已验证资产 |

所有阶段都应使用同一组 ID 关联：Project ID、System ID、Revision、Pilot ID、Rule ID、Task ID、Attempt ID、Artifact ID、Validation ID。这样一个业务规则可以反查到源码、设计决策、迁移任务和测试结果；一个失败测试也能定位到受影响的规则和迁移切片。

## 45. Playbook 的三个支柱、成熟度模型和投资判断

Anthropic 的 Code Modernization Playbook 提出三个互相关联的现代化支柱：

1. **Architecture transformation**：改变系统边界、部署和事务结构，例如拆分单体或分离批处理与在线能力。
2. **Technology stack modernization**：更新语言、框架、数据库、运行时和基础设施。
3. **Development practice evolution**：建立持续集成、自动测试、IaC、GitOps 和可审计的交付流程。

这三项不应被理解为每个项目都必须同时进行。一个项目可以只做 JDK 升级，不碰架构；也可以先将系统搬到新基础设施，暂时保留语言和部署结构；更复杂的项目才需要把数据、服务边界和交付方式一起调整。

Playbook 同时提醒，Lift-and-shift 可能只是把旧系统的问题搬到新的基础设施，并没有解决架构、工具和开发方式上的约束。这个判断值得保留，但也不能反过来把所有迁移都做成微服务重写：是否需要架构改造，应由业务目标、事务边界、弹性要求和运营能力决定。

### 45.1 四个成熟度层级可以映射到 Readiness

| 成熟度 | 典型状态 | 对应能力 |
|---|---|---|
| Ad hoc | 出故障或监管期限迫近才处理；资料散落；知识集中在少数专家手中 | 先做资产发现、责任人确认和行为基线 |
| Planned | 有资产清单、预算和年度项目，但不同项目各自设计、各自验证 | 建立统一迁移分类、ExecPlan 和试点模板 |
| Systematic | 专门团队、明确指标、持续资产清单、业务规则和依赖地图、自动化测试 | 建立 Rulebook、Adapter、差分验证和可复用工作流 |
| Optimized | 能持续发现现代化机会、估算影响、复用迁移模式并在治理边界内执行常规更新 | 在多项目持续运行后再考虑自动化组合管理和后台现代化 |

这个成熟度模型是 Anthropic Playbook 提供的管理视角，不是经过独立验证的量化标准。特别是 Optimized 阶段所描述的自动化能力，应看作长期目标，而不是安装 Agent 后就自然拥有的能力。

### 45.2 现代化 ROI 应建立在项目自己的基线上

Playbook 从四个角度讨论收益：

- **速度与规模**：交付周期、构建和发布频率、实现一个变更需要多少跨团队协调。
- **风险下降**：安全漏洞、过期依赖、单点故障、恢复时间和监管缺口。
- **知识保存**：业务规则覆盖、关键流程文档、专家依赖程度、新工程师上手时间。
- **财务影响**：维护成本、基础设施和许可成本、迁移投入、运营成本及创新预算。

Anthropic Playbook 中提到的维护工作比例、市场价值和行业调查数字只能作为讨论线索，不能直接拿来当作本企业项目的 ROI 输入。文档和代码转换节省的时间，必须以项目实际数据衡量。

建议在试点前记录维护工时、构建时长、缺陷与事故、发布频率、依赖升级周期、测试执行时间、专家参与时长和基础设施成本。试点后用相同口径比较，并把模型费用、Agent 执行成本、人工 review、环境建设和双跑成本也计入。

### 45.3 先选低风险但能暴露真实问题的 Pilot

Playbook 建议先从批处理报表、独立计算引擎、外围集成服务等边界明确的模块开始。这类任务复杂度要足以检验代码分析和自动化能力，但故障不应直接影响核心业务。

对 Mainframe 项目，试点应能够暴露实际困难：隐式日期处理、packed decimal、EBCDIC / ASCII 转换、VSAM record layout、Job chain、CICS 事务重建和未文档化规则。不能只挑一个简单 COBOL 算术函数来证明整个主机迁移方案可行。

Anthropic Playbook 给出的 Week 1–2、Week 3–4、Week 5–8、Month 3+ 是示例路线，不应作为项目工期承诺。真正的阶段出口条件应是资料、旧系统执行能力、规则确认和验证证据，而不是日历到了第八周。

## 46. 最终建议：把三种实践变成平台的三个层次

如果自己构建平台，可以按以下方式吸收材料：

**第一层：Harness。** 采用精简的仓库和目录规则、按需 Skills、确定性 Hooks、MCP 工具、LSP 代码导航和只读 Explorer。它解决 Agent 如何在大仓库中找到正确上下文、遵循项目约定和使用内部工具。

**第二层：Modernization Workflow。** 参考 Anthropic 插件的 Preflight、Assessment、Map、Rule Extraction、Review、Brief、Build、Verify、Harden，建立可中断、可恢复、有明确审批点的工作流。Uplift、Transform 和 Reimagine 要采用不同计划与验收方法。

**第三层：Project Artifacts and Judge。** 采用 Codex 的 ExecPlan、Overview、Design、Validation 四份文件，把每个 Pilot 的范围、业务流程、目标架构和 parity 方法写清楚。最后由独立 Verifier 重新运行检查，给出有证据支持的结论。

平台不要让模型替代技术判断。模型可以提出迁移路径、发现例外、生成候选规则、编写代码和测试；系统事实由解析器、构建工具和运行记录提供；业务含义由 Owner 确认；质量结论由独立验证器计算；生产变更仍然走组织自己的发布和风险流程。

更值得追求的目标不是让一个 Agent 在一个对话里完成一百万行代码的重写，而是让一个迁移切片能够反复、可审计地完成：从资料和证据开始，经过规则确认和设计批准，生成可 review 的变更，再用旧系统行为验证它。这样的切片积累多了，才会形成真正的 Modernization Factory。

### 本部分参考资料

1. [Anthropic — How Claude Code works in large codebases: Best practices and where to start（2026-05-14）](https://claude.com/resources/articles/how-claude-code-works-in-large-codebases-best-practices-and-where-to-start)
2. [Claude Code Documentation — Set up Claude Code in a monorepo or large codebase](https://code.claude.com/docs/en/large-codebases)
3. [Anthropic — The Code Modernization Playbook（PDF）](https://resources.anthropic.com/hubfs/Code%20Modernization%20Playbook.pdf)
4. [Anthropic — Code modernization](https://claude.com/solutions/code-modernization)
5. [Anthropic — Code Modernization Plugin README](https://github.com/anthropics/claude-plugins-official/blob/main/plugins/code-modernization/README.md)
6. [OpenAI — Modernizing your Codebase with Codex（2025-11-19）](https://developers.openai.com/cookbook/examples/codex/code_modernization)
7. [OpenAI Cookbook — COBOL Legacy Benchmark Suite](https://github.com/sentientsergio/COBOL-Legacy-Benchmark-Suite)
