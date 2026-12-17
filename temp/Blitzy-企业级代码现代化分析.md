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
