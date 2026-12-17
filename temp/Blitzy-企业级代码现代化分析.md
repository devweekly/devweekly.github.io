# Blitzy：企业级代码理解与 AI 驱动的遗留系统现代化

> 研究日期：2026-12-17  
> 状态：技术与市场分析  
> 范围：Blitzy 的产品定位、公开技术路线、竞品，以及用 Claude 或开源组件构建类似能力的工程方案。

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

### 14.5 业务规则提取要采用 Evidence-first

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

### 17.4 Workflow Engine 和 Agent Runtime 分开

推荐：

- Temporal：负责持久化 workflow、重试、超时、定时、故障恢复；
- Agent Runtime：负责调用 Claude Code、Codex、OpenHands 等；
- PostgreSQL：保存项目、任务、规则、证据和状态；
- Object Storage：保存日志、补丁、测试报告和大型分析制品；
- Git：源码和最终变更的事实来源。

LangGraph 可以用于 Agent 内部的有状态推理流程，但不建议让 Agent 框架同时承担企业级任务调度、跨天恢复、资源管理和审计的全部职责。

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

企业部署还需要明确源码是否发送到模型供应商、模型训练使用政策、数据驻留、保留期限和日志脱敏方式。

---

## 21. 从零开始的 90 天实施计划

不要先做一个大而全的平台。用一个真实仓库、一种迁移类型和一个可以证明行为正确的 Judge 做出闭环。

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

90 天是一个小团队做出单一技术栈垂直切片的目标，不是承诺 90 天完成通用企业现代化平台。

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

---

## 第二部分新增参考资料

1. [Anthropic：How Anthropic runs large-scale code migrations with Claude Code](https://claude.com/resources/articles/ai-code-migration) — 2026 年公开的大规模语言迁移流程和实践。
2. [Anthropic：Code Migration Kit](https://github.com/anthropics/code-migration-kit-with-claude-code) — Rulebook、dependency map、gap inventory、queue runner、build daemon 和 parity harness 示例。
3. [Anthropic：How Claude Code works in large codebases](https://claude.com/resources/articles/how-claude-code-works-in-large-codebases-best-practices-and-where-to-start) — 大型代码库上下文、CLAUDE.md、Skills、Hooks、LSP、MCP 和 subagents。
4. [Anthropic：Effective context engineering for AI agents](https://www.anthropic.com/research/effective-context-engineering-for-ai-agents) — 长任务的 compaction、structured note-taking 和多 Agent 架构。
5. [OpenAI：Harness engineering: leveraging Codex in an agent-first world](https://openai.com/index/harness-engineering/) — AGENTS.md、工程知识库、执行计划、worktree、运行时观测和 Agent feedback loop。
6. [Google Research：Accelerating code migrations with AI](https://research.google/blog/accelerating-code-migrations-with-ai/) — 静态分析定位、AI 生成修改、自动验证和分批 review。
7. [Sourcegraph Architecture](https://sourcegraph.com/docs/admin/architecture) — 大型代码搜索、索引、代码导航和 Deep Search 的架构。
