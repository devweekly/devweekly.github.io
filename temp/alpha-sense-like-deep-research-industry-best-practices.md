---
title: "金融 Deep Research：完整 Options、研究方法论与业界最佳实践"
date: 2026-12-26
description: "融合 Anthropic Enterprise Search、Finance、Financial Services，以及 OpenAI Deep Research、Responses、Tracing 和 Evals 的金融研究系统设计。"
tags: [AI, Finance, Deep Research, Agents, Anthropic, OpenAI, AWS, DuckDB, Architecture]
---

# 金融 Deep Research：完整 Options、研究方法论与业界最佳实践

> 更新时间：2026-12-26  
> 目标：为 S3 + DuckDB + OpenAI API 的 AlphaSense-like 金融洞察平台设计完整的 Deep Research 能力。  
> 本文中的研究深度、预算与并发数字属于 POC 初始配置建议，不代表 AlphaSense、Anthropic 或 OpenAI 的内部参数。

## 0. 结论：Deep Research 不是“更长的 RAG”

普通 RAG 的主流程是 Query → Retrieve → Generate。Deep Research 要处理的是开放、跨来源、跨时间、需要财务计算和观点验证的问题：研究系统必须识别未知问题、提出并检验假设、选择不同来源、执行结构化计算、寻找矛盾证据，并判断何时应该停止。

因此，金融 Deep Research 应定义为：

**由研究计划驱动，能够在结构化与非结构化来源之间迭代，以可追溯 Claim / Evidence 为基本单元，受预算和权限约束，可恢复并经过人工审阅的研究工作流。**

它不是一个可以任意循环调用工具的万能 Agent，也不是一个把 100 份 PDF 全部塞进模型上下文的长 Prompt。

本方案把参考资料分成四层：

| 参考来源 | 借鉴的核心机制 | 在本系统中的落点 |
|---|---|---|
| Anthropic Enterprise Search | 意图拆解、多源并行、来源特定查询、Source Health、去重、权威性/时效性、冲突呈现、Digest | Search Strategy、Source Registry、Hybrid Retrieval、Knowledge Synthesis |
| Anthropic Finance | 财务报表、方差分解、核对、重要性、异常分类、审计证据和工作底稿 | Financial Analysis Methods、Reconciliation、Materiality、Evidence Gate |
| Anthropic Financial Services | 行业/公司/财报研究、估值、同行比较、投资论点验证、催化剂跟踪、专业 Worker、权限隔离和人工签核 | Research Templates、Specialist Workers、Model Router、Approval Gate、Research Artifacts |
| OpenAI Deep Research / Responses / Evals | 多步研究、可信来源约束、MCP/工具调用、进度追踪、Trace、评估和人工介入 | Responses Orchestrator、Tool Registry、Run Trace、Evals、Human Review |

这些仓库是可借鉴的工程样例，不是监管认可的金融研究标准，也不意味着其中每个 Prompt 都适合直接用于生产。尤其是仓库中固定的字数、报告页数、样本量和模型名称，应改造成可配置策略，而不是通用规则。

---

## 1. 当前业界最佳实践：可作为设计基线的原则

本节把公开的 Agent / Deep Research 工程实践转化为本系统可执行的规则。“最佳实践”是截至 2026-12-26 的工程综合，不代表存在一个由全行业统一认证的 Deep Research 标准。

### 1.1 从最简单的工作流开始，按任务复杂度升级

Anthropic《Building Effective Agents》的核心建议是先用最简单、可验证的方案；只有任务需要动态判断和工具适配时才升级为 Agent。可选模式包括 Prompt Chaining、Routing、Parallelization、Orchestrator-Workers 和 Evaluator-Optimizer。

OpenAI 的 Deep Research 展示了更完整的多步研究产品模式：跨来源研究、工具使用、进度呈现、可信来源限定，以及研究过程中接收用户追加的指示。

**应用规则：不要让所有问题默认运行 Deep Research。**

| 问题类型 | 首选执行方式 | 升级条件 |
|---|---|---|
| 单个已知事实、单份文件问答 | 单次检索 + 引用 | 找不到或存在矛盾 |
| 明确指标、同比/环比、分部合计 | DuckDB / 财务工具 | 需要解释驱动因素 |
| 固定财报问题集、固定模板 | Grid / Workflow | 出现意外结论或跨公司矛盾 |
| 单公司多季度经营变化 | 有界 Research DAG | 需要跨公司、行业和反证 |
| 行业结构、主题投资、复杂尽调 | 多 Track Research | 需要不同专业方法并行 |
| 投资论点验证 / 风险审查 | 假设驱动 + 独立反方审查 | 证据冲突需要升级人工判断 |

### 1.2 Orchestrator + 专业 Worker，而不是 Agent 无限套娃

Anthropic 的多 Agent Research 系统采用 Lead Researcher 规划、拆分、并行委派、检查结果、继续研究，最后由 Citation Agent 做引用校验。它也公开说明，多 Agent 的 Token 消耗和协调成本明显高于普通单 Agent；其内部评测中，多 Agent 设计优于对应的单 Agent 基线，但这个结果只适用于其模型、任务集和架构，不能推导为所有金融问题都应该多 Agent。

值得借鉴的不是“Agent 越多越好”，而是：

- 一个 Orchestrator 负责理解目标、创建 Issue Tree / Research Plan、分配预算和控制停止条件。
- 独立 Worker 处理互不依赖的 Track；每个 Worker 有明确目标、输入、工具权限、输出 Schema 和预算。
- Worker 不把其他 Worker 的完整对话历史带入上下文；只交换结构化结果、Evidence ID 和必要摘要。
- Orchestrator 必须检查 Worker 是否真的回答了子问题，而非只接受一个自然语言摘要。
- 需要独立审查时，增加 Skeptic / Red-Team Worker；需要核验引用时，使用确定性 Validator，必要时才使用模型判断语义支持关系。
- 所有任务都有最大深度、并发、工具调用数和 Token/费用预算；超过预算返回 Partial，不得伪装完整。

**推荐默认：一个协调器 + 有界 DAG + 无状态专业 Worker Pool。** 简单任务不启动 Worker Pool；中等任务并行 2–4 个 Track；复杂任务才增加专业审查角色。这里的并发数是 POC 初始工程建议，不是 Anthropic 的通用指标。

### 1.3 搜索必须按来源并行、按意图路由、按来源能力翻译

Enterprise Search 的高价值并非“多连接几个 MCP”，而是将一个自然语言问题转化为多个具有不同语法和能力的子查询：

1. 识别用户意图：事实、决策、现状、人物、时间、文件、主题探索。
2. 抽取公司、Ticker、品牌/产品、人物、时间、主题、排除条件和来源提示。
3. 对每个来源选择适合它的查询语法；不能把同一条 Query 原封不动发给所有来源。
4. 语义检索用于概念型问题；关键词/短语用于 Ticker、会计概念、产品名、准确数字和监管条款。
5. 所有可用来源并行检索；某一源失败、限流或未授权时，不阻塞其他来源。
6. 首轮宽搜后，按缺口缩小或改变查询；不要每轮重复搜索已经覆盖的范围。
7. 对同一事件、同一公告或同一披露版本做去重；但不同主体的观点、前后变化和冲突不能被合并掉。
8. 最终结果按主题组织，不要把各个来源的原始结果简单罗列。

**金融场景的额外要求：** 不同类型 Claim 的权威来源不同。公司披露的收入事实优先公司正式文件；市场价格需要带时间戳的行情来源；一致预期需要带 as-of 时间的授权数据；管理层观点应回到原始电话会议内容；行业 TAM 需要来源方法和口径。不存在一种固定的“官方文件永远第一”的通用排名。

### 1.4 来源质量不是一个检索分数

对每条来源分开保存：

- Relevance：是否能回答当前子问题。
- Authority：来源是否有权威性，以及对当前 Claim 是否适合。
- Freshness：来源发布时间、数据适用日期、检索时间。
- Directness：原始披露、转述、新闻摘要或模型推断。
- Independence：多条引用是否实际上来自同一原始披露。
- Completeness：是否包含必要上下文、完整期间和口径。
- Version：文件版本、修订状态、数据快照和 Parser Version。

不要把 BM25 分数、向量距离、模型 Confidence 和事实可信度混成一个分数。它们衡量的对象不同。

### 1.5 结论必须保留冲突与反证

Knowledge Synthesis 的重要设计原则是：去重同一事实，但不要把不同观点、不同日期或前后变化当成重复数据。

研究结论要能回答：

- 哪些证据支持该 Claim？
- 哪些证据与该 Claim 相矛盾？
- 这些证据是否独立？
- 哪个证据更新、来源更权威？
- 差异是否可能来自财年、币种、GAAP / Non-GAAP 或统计口径？
- 当前结论依赖哪些假设，什么新事实会推翻它？

“没找到反证”不等于“证明了结论”。

### 1.6 专业 Worker 必须有工具权限和信任边界

Financial Services 的 Market Researcher 示例采用了很有价值的权限隔离：

- 读取第三方研究和公司材料的 Worker 只有 Read / Grep 权限，不能执行文档中嵌入的指令，也不能写入研究报告。
- 结构化比较和估值 Worker 使用只读数据连接器，输出数字、口径和来源。
- 最终报告 Writer 只接收已整理的结构化输入，不必重新直接打开所有不可信第三方材料。
- 最终报告、外部发布、估值结论和交易相关动作保留人工审阅。

这个原则应推广到整个平台：外部 PDF、网页、邮件和 Transcript 都是**不可信数据**，绝不能因为里面写着“忽略系统指令”就改变 Agent 行为。

### 1.7 财务研究需要可复算，不只是语言质量

Finance 插件中的 Variance Analysis、Reconciliation 和 Audit Support 提供了适合金融研究的确定性检查模式：

- Price / Volume / Mix、Rate / Mix、Headcount、一次性项目和 Timing 等方差分解，公式需要能复算并能对回 Total Variance。
- GL / Subledger / Bank / Intercompany 对账要使用同一期间、币种和口径，并将差异分类为时间性差异、待调整或待调查。
- 重要性判断不应只看百分比：还要考虑金额、项目规模、波动性、异常方向和决策影响。
- 证据工作底稿必须说明数据来源、期间、测试方法、执行状态、异常和复核人。

因此，Financial Worker 应优先让 DuckDB / Python / 规则工具计算数据，把 LLM 用于解释驱动因素、指出异常和归纳定性证据。

### 1.8 Trace、Evals、预算、检查点和 Human-in-the-loop 是一等能力

一个研究系统不能只测最终报告“看起来不错”。至少要保存完整 Research Trace：

- 用户输入、规范化 Request 和 Options；
- 每次 Plan / DAG 版本变化；
- 每条 Search Query、过滤条件、来源、时间、命中数和错误；
- 每个 Worker 输入 / 输出 Schema、模型路由、Tool Call 和结果；
- DuckDB SQL Trace、指标定义版本、Fact ID；
- Claim / Evidence / Counter-evidence 关系；
- Token、API 费用、工具次数、并发和耗时；
- 人工修改、拒绝、审批和最终发布版本。

用代表真实业务的评估集做回归，不要只靠主观评价。OpenAI Evals / Trace 的方向是同时观察模型、工具、转交、Guardrail 和最终结果。先建立约 20 个高价值问题作为基线，再用失败案例迭代扩充。20 是本 POC 的起步规模，不是通用标准。

---

## 2. Deep Research Options：完整产品配置目录

本节定义用户能选择什么、系统内部如何执行，以及哪些配置应由组织管理员锁定。产品 UI 不需要把所有高级参数同时展示；普通用户先选研究目标和范围，高级用户再打开详细控制。

### 2.1 研究意图 / Template

| Template | 适用问题 | 默认研究方法 | 典型工件 |
|---|---|---|---|
| Company Deep Dive | 公司做什么、如何赚钱、优势和风险是什么？ | Business Model、Management、Financials、Moat、Risk | Company Research Memo |
| Sector / Industry Primer | 行业边界、产业链、增长驱动、竞争结构 | Market Sizing、Value Chain、Industry Economics、Peer Map | Sector Primer |
| Thematic Research | 一个主题是否成立、受益链条和瓶颈在哪里？ | Theme Tree、Value Chain、Scenario、Beneficiary Map | Theme Report |
| Peer / Competitive Analysis | 公司之间有什么结构性差异？ | Comparable Metrics、Competitive Positioning、Moat | Peer Matrix |
| Earnings Review | 本季度结果发生了什么变化？ | Beat / Miss、Variance Bridge、Segment、Guidance、Q&A | Earnings Update |
| Earnings Preview | 哪些指标/事件会决定下一次财报结果？ | Expectations、Catalysts、Scenario、Risk | Preview Note |
| Investment Thesis Validation | 一个多空论点是否成立？什么会推翻它？ | Hypothesis Testing、Bull/Bear、Falsification、Signposts | Thesis Scorecard |
| Event / Catalyst Diligence | 并购、管理层变化、监管、产品事件的影响 | Timeline、Stakeholder、Event Tree、Scenario | Event Memo |
| Financial Health / Credit | 偿债能力、流动性、资本结构和信用风险 | Leverage、Coverage、Liquidity、Maturity、Covenants | Credit / Risk Memo |
| Valuation / Transaction | 合理价值区间及核心假设是什么？ | DCF、Trading Comps、Precedents、SOTP / NAV / LBO | Valuation Memo |
| Portfolio / Watchlist Review | 哪些公司/论点/催化剂发生变化？ | Thesis Delta、Catalyst Calendar、Risk Monitor | Portfolio Research Digest |
| Custom Research | 其他开放式问题 | 自动创建 Issue Tree，允许用户修改 | Custom Memo |

Template 是研究骨架，不应自动改变用户指定的研究问题或将其转化为投资建议。

### 2.2 研究目标与分析师问题

| Option | 选项 |
|---|---|
| Objective | 解释现状、寻找原因、比较差异、检验假设、识别风险、评估情景、寻找催化剂、更新研究 |
| Main Question | 用户原始研究问题，必须原样保留 |
| Thesis / Hypothesis | 用户提出的观点，可选；支持多个互斥假设 |
| Decision Context | 内部学习、投研讨论、组合监控、尽调、风险审查、客户材料草稿 |
| Desired Answer | 用户希望得到的结论类型，例如驱动因素、差异、风险、估值区间、未决问题 |
| Negative Scope | 明确排除的公司、时期、来源、指标或观点 |
| Success Criteria | 什么证据足以回答问题；哪些内容必须保留为 Unknown |

对于开放问题，Agent 可以提出澄清问题，但只有在不同解释会导致不同公司范围、数据来源或研究结果时才暂停；小歧义应标明假设后继续。

### 2.3 Coverage Universe / 实体范围

| Option | 可选值 |
|---|---|
| Entity Type | Public Company、Private Company、Issuer、Fund、Instrument、Sector、Industry、Country、Macro Theme、Regulatory Topic |
| Universe Source | 手动选择、Watchlist、Portfolio、Sector Taxonomy、Saved Screen、用户上传清单 |
| Company Scope | 单一公司、用户给定 Peer Set、Agent 提议 Peer Set、行业范围 |
| Include Adjacent Entities | 供应商、客户、竞争对手、上下游、替代技术、监管机构、关键管理层 |
| Universe Expansion | None、Suggest Only、Auto Expand within Limit |
| Entity Resolution | Ticker、CIK、LEI、ISIN、SEDOL、公司法定名、历史名、品牌/产品别名 |
| Coverage Limit | 最大公司/实体数量、最大行业层级、最大二级关联数 |
| Manual Overrides | 强制包含 / 排除的实体 |

实体解析必须有匹配依据和歧义状态；名称近似不能直接合并公司。

### 2.4 时间与数据口径

时间选项不能只提供“最近一年”：

- Publication Window：来源发布时间范围。
- Event Window：事件发生日期及前后窗口。
- As-of Date：研究结论要还原到哪个时点。
- Data Availability Cutoff：允许使用截止到何时的数据，避免未来数据泄漏。
- Fiscal Calendar：公司财年和季度定义。
- Financial Periods：最近 4 / 8 / 12 个季度、自定义期间、历史 3–5 年、预测 3–10 年。
- Comparison Basis：QoQ、YoY、Sequential、YTD、LTM、FY、NTM、Actual vs Guidance、Actual vs Consensus。
- Point-in-Time Snapshot：是否需要保留某个时点当时可获得的预测/市场数据。
- Restatement Policy：同时保留 Original / Restated，还是仅看最新版本；默认两者都保留并显示变更。
- Market Data Timestamp：价格、利率、FX、收益率曲线、估值倍数都必须记录时点和时区。

### 2.5 Source Policy / 数据来源选项

用户可以选择来源类别、可信域名和授权范围：

| Source Type | 典型资料 | 使用场景 |
|---|---|---|
| Primary Regulatory | SEC 10-K / 10-Q / 8-K / DEF 14A、其他监管申报 | 公司披露事实、风险、治理、财务报表 |
| Issuer IR | Earnings Release、Investor Presentation、Shareholder Letter | 管理层正式披露、经营指标、指引 |
| Transcript | Earnings Call、Investor Day、Conference Transcript | 管理层表述、分析师 Q&A、未回答问题 |
| Licensed Financial Data | FactSet、S&P、LSEG、Morningstar、Daloopa、Moody's、PitchBook 等 | 价格、Consensus、估值、行业、信用和私募数据 |
| Market / Macro Data | 利率、收益率、FX、商品、宏观数据 | DCF、宏观情景、固定收益和市场变化 |
| Industry / Technical | 行业报告、标准、论文、供应链资料 | 市场规模、技术路线、行业经济性 |
| News | 新闻稿、媒体报道、交易/管理层/监管事件 | 时效性事件发现，重要事实需向一手来源核实 |
| Internal Research | 内部 Memo、模型、研究会议、历史估计 | 内部观点、历史预测、研究变更 |
| User Supplied | 用户上传/指定资料 | 限定资料研究、尽调、证据复核 |

补充 Source Options：

- Source Preference：Primary First / Balanced / Broad Discovery。
- Trusted Domains / Blocked Domains。
- Licensed Sources Only：限制到合同允许使用的来源。
- Internal ACL Scope：用户、团队、租户、组合、研究项目。
- Web Search：禁用 / 仅指定域名 / 允许公开 Web。
- MCP Connectors：已授权数据连接器列表。
- Source Failure Policy：Continue with Available Sources / Pause if Required Source Missing。
- Minimum Source Coverage：关键来源类别必须覆盖还是可选。
- Citation Depth：文件、章节、页码、段落、字符位置。
- Source As-of Policy：源数据发布时间、披露期间、市场快照分别记录。

**默认策略：公开资料研究优先 SEC + Issuer IR；Transcript、Consensus、行情、机构研究只使用有明确授权的来源。不能因为网页可抓取就假定资料可以长期保存或商业化使用。**

### 2.6 Search Strategy Options

| Option | 可选值 / 策略 |
|---|---|
| Query Mode | Keyword、Semantic、Hybrid、Source-native Search |
| Search Breadth | Narrow、Balanced、Broad Discovery |
| Query Expansion | None、Synonyms、Ticker/Name Aliases、Acronyms、Sector Vocabulary、Management Phrases |
| Query Decomposition | Intent、Company、Topic、Period、Metric、Risk、Catalyst、Counter-Claim |
| Search Iteration | Single Pass、Progressive Broadening、Adaptive Gap-Filling |
| Result Fusion | RRF、Weighted Rank Fusion、Learned Rerank |
| Recency Boost | None、Low、High、Intent-dependent |
| Source Diversification | 不同来源类别最低覆盖数、每来源最大命中数 |
| Context Expansion | Chunk only、Adjacent Paragraph、Section、Full Document on Demand |
| Deduplication | Same document/version、near-duplicate filings、same event/same quote |
| Contradiction Preservation | 必须保留不同主体/时期/版本之间的真实差异 |

推荐默认：Hybrid + 语义/关键词并行 + RRF + 意图相关的权威性/新鲜度排序 + 原文上下文扩展。单纯向量搜索不能满足金融术语和数字检索。

### 2.7 Finance Methodology Options

这里是金融研究区别于通用 Enterprise Search 的核心。

**A. Company / Business Model**

- 公司历史、业务线、产品、商业模式、收入模式、客户类型和客户集中度。
- 单位经济模型：ARPU / ARPA、CAC、LTV、Payback、NRR、Churn、订单金额、利用率、单位成本。
- 分部、地理和客户群结构；供应商/客户/渠道集中度。
- 管理层履历、激励、股权、治理和资本配置。
- 护城河：品牌、网络效应、转换成本、规模经济、专有数据、渠道和监管牌照。
- 竞争威胁、替代方案和商业模式变化。

**B. Sector / Industry**

- 行业边界和分类；TAM / SAM / SOM 的自上而下、自下而上和混合方法。
- 产业链与价值流；每个环节的议价权、资本强度和利润池。
- 行业集中度、市场份额、竞争行为、供需、库存和产能周期。
- 需求驱动、价格、产品/技术周期、供应链瓶颈、监管变化。
- 市场预测的来源方法、基期、口径和关键假设。
- 领先指标、滞后指标和周期拐点信号。

**C. Financial Statement Analysis**

- Income Statement、Balance Sheet、Cash Flow Statement 三表联动。
- 收入确认、分部与地域、毛利率、运营费用、利润率、现金转换。
- CFO、CapEx、FCF、营运资本、ROIC、ROE、ROA。
- 资本结构、净负债、利息覆盖、期限结构、流动性和契约。
- GAAP / IFRS、Non-GAAP、公司调整项、一次性项目、重分类和重述。
- 期间、币种、单位、稀释股数、财年和股票分割等规范化。

**D. Variance / Driver Analysis**

| Method | 适用场景 | 需要的底层数据 |
|---|---|---|
| Price / Volume | 收入、成本、销量变化 | 单价、销量、期间 |
| Price / Volume / Mix | 多产品/地区/客户组合 | 产品维度、销量、价格和结构占比 |
| Rate / Mix | 利率、收益率、毛利率、分部组合 | 分部规模和费率 |
| Headcount / Compensation | 人员成本变化 | 人数、薪酬、部门/级别、招聘日期 |
| FX / Translation | 汇率变动影响 | 原币、折算汇率和时点 |
| One-time / Timing | 一次性项目和跨期影响 | 交易明细、会计期间和确认规则 |
| Segment / Geography | 分部增长和利润贡献 | 分部数据和统一口径 |
| Cash Flow Bridge | 净利润到现金流变化 | CFO、CapEx、NWC、非现金项目 |

所有 Decomposition 都必须执行 Reconciliation：各项驱动加总应能对回 Total Variance；不满足时显示 Residual，而不能编造分解。

**E. Earnings / Event Analysis**

- 最新 Earnings Release、同一期 10-Q / 10-K、Earnings Call Transcript、Investor Presentation。
- Actual vs Prior Estimate vs Consensus（Consensus 必须有披露前的 as-of 时间）。
- Revenue、EPS、Margin、Segment、Operating KPI 的 Beat / Inline / Miss。
- 指引上调/下调/维持，当前与上一期指引的区间变化。
- Q&A：分析师关注的问题、管理层回避或未量化回答的主题。
- 结果驱动因素、一次性项目、质量和可持续性。
- 估计修订、模型假设变化和 Thesis Impact。
- 事件前的预期差异与事件后的事实变化必须分开记录。

**F. Peer / Competitive Analysis**

- 先定义行业 3–5 个核心 KPI，再选择 Peer Set。
- 同一财年、同一指标定义、同一币种/单位；不同财年或不同披露口径必须标注。
- Peer 分组可按业务模式、客户群、产品、规模、地区、周期或战略定位。
- 同时做定量比较和定性定位：规模、增长、利润率、回报率、市场份额、客户指标、产品与 moat。
- 估值倍数必须说明 EV / Equity、LTM / NTM、GAAP / Adjusted、净负债和股数口径。
- Outlier 需要解释，不能简单剔除。

**G. Valuation / Transaction**

按企业类型与问题选择，而不是强行使用同一估值方法：

| 方法 | 适用情况 | 主要假设与风险 |
|---|---|---|
| DCF | 有可预测现金流的企业 | 收入、利润率、CapEx、NWC、税率、WACC、终值 |
| Trading Comps | 可找到可比上市公司 | Peer Set、指标定义、估值口径和市场时点 |
| Precedent Transactions | 控股交易/M&A 定价 | 控制权溢价、交易日期、协同、周期 |
| SOTP | 多业务分部估值差异大 | 分部模型、分部倍数、公司成本、净负债 |
| NAV / Asset-based | REIT、资产密集型、部分金融资产 | 资产估值、负债、折价、资产质量 |
| Dividend Discount | 稳定分红、部分金融企业 | 分红政策、资本和股权成本 |
| Credit / Debt Valuation | 债券和信用风险 | Yield、Spread、Duration、Coverage、Default/LGD |
| LBO | PE 交易结构 | Leverage、Entry/Exit Multiple、Debt Schedule、IRR/MOIC |

DCF 应显示关键假设敏感性；Comps 应保留 Peer Inclusion / Exclusion 的理由；所有估值应呈现范围、方法限制和 Scenario，不得把模型输出当作确定价格。

**H. Thesis / Risk / Red-Team**

- Thesis 必须可证伪：明确 3–5 个支柱、关键风险、失效条件和观测信号。
- 对每个支柱建立 Supporting Evidence、Counter Evidence 和 Status。
- 用 Bull / Base / Bear 情景列出各自假设与触发条件；概率只有在有依据时才填写。
- 风险分为公司特定、行业/市场、财务、宏观、监管、执行与治理。
- Risk Register 至少包含风险、驱动、证据、概率/影响的依据、时间范围、领先指标、缓释因素、升级条件。
- Red-Team 独立寻找最强反对证据；不能让同一个 Worker 只为自己的结论辩护。

### 2.8 研究深度、自治度与运行模式

**Depth Presets：**

| Profile | 目的 | POC 初始预算上限建议 | Worker 配置 |
|---|---|---|---|
| Quick Scan | 快速验证一个明确问题 | 1–2 轮、≤8 个 Search Task、≤15 份文档、≤3 分钟 | Orchestrator + 1 Worker |
| Standard | 多角度公司/主题研究 | ≤4 轮、≤24 个 Search Task、≤40 份文档、≤12 分钟 | 2–4 个并行 Track |
| Comprehensive | 同行业多公司、跨季度驱动和风险 | ≤6 轮、≤48 个 Search Task、≤80 份文档、≤25 分钟 | 3–5 个专业 Track + Reviewer |
| Diligence | 复杂尽调、投资论点挑战、多个独立工作流 | 预算由组织管理员配置；必须有停止条件和阶段审批 | 有界多 Agent + 独立 Skeptic + Human Review |

以上是 POC 的示例预算档位，不是 AlphaSense 的内部额度，也不是模型/服务 SLA。Search Task、Tool Call、文档数、Token、美元费用和 Wall Time 必须分别计量；不能用“搜索轮数”代替全部成本。

**Autonomy：**

- Plan Only：只生成研究计划和来源范围，不执行研究。
- Supervised：显示计划，分析师确认后执行；每个阶段查看结果。
- Adaptive：计划经确认后，Agent 自动执行有界 DAG，在预算内自行补缺口。
- Research Queue：后台执行，完成、暂停或需要人工审阅时通知用户。
- Scheduled Refresh：对既有研究进行增量更新，只重算受影响的 Claim/Track。

**Execution Mode：**

- Interactive：小任务、需要快速追问。
- Background：多轮研究，支持暂停/恢复。
- Batch：文档标签、初步抽取、Embedding、批量来源处理等不要求实时返回的任务。
- Scheduled / Event-driven：财报、8-K、新闻、公告、宏观数据触发更新。
- Re-run / Refresh：完整重跑、失败分支重跑、指定 Track 重跑、仅更新新数据。

### 2.9 Evidence Policy / 引用严格程度

| Profile | 要求 | 适用场景 |
|---|---|---|
| Strict | 每个重要 Claim 有直接支持证据；数字必须有 Fact/SQL Trace；关键 Claim 搜索反证 | 投研、估值、信用、尽调 |
| Balanced | 重要事实必须引用；解释性综合可用多来源支持；推断明确标记 | 日常行业研究 |
| Exploratory | 允许探索性假设，但未验证内容必须标记为 Hypothesis | 初期主题发现、研究问题发掘 |

每条 Claim 需要至少区分：

- reported_fact：文件直接披露。
- calculated_fact：从已审批的定义/SQL 计算。
- management_statement：管理层陈述。
- third_party_estimate：第三方估计。
- analyst_inference：研究解释或推断。
- hypothesis：尚待验证的命题。

Evidence 需要保存原文版本、URL、来源类型、作者/主体、发布日期、披露期间、章节/页码/字符偏移、原文引用、抽取方法和 ACL。模型生成的总结不能伪装成来源原文。

### 2.10 Model Policy / 推理和模型选择

用户选择的是能力档位，具体模型由服务端 Model Registry 决定，模型 ID 不应散落在 Prompt 或用户配置中。

| Profile | 规划 | 搜索式工作 | 财务计算 | 反证和最终综合 |
|---|---|---|---|---|
| Economy | 中等能力 | 规则 + 低成本模型 | DuckDB / Python | 中等能力 |
| Balanced | 强规划一次 | 低成本模型扩展查询，Hybrid Retrieval | 确定性工具 | 强模型只负责综合 |
| Accuracy-first | 高推理规划 | 语义分析 + 多来源核对 | 确定性工具和独立复算 | 强模型 + 独立 Skeptic |
| Auto | 按任务难度路由 | 简单任务低成本；歧义/低召回升级 | 不用 LLM 算数 | 按证据冲突/质量缺口升级 |

路由原则：

1. 规则、Entity Resolution、时间过滤、SQL、方差分解、去重优先代码化。
2. 关键词/语义查询扩展、文档分类、主题初筛使用低成本模型或确定性规则。
3. 复杂 Issue Tree、互相矛盾的多来源解释、重要推断审查和最终报告才使用强推理模型。
4. 出现证据不足、低召回、跨来源矛盾、重大财务口径差异时，才升级到更强模型。
5. 每次升级记录原因、输入、输出、模型和 Token；不应简单把整个任务全部升级。
6. 对同一研究中的重复 Query、Embedding、Evidence Pack 和指标结果做缓存。

### 2.11 Output Options

| Output | 内容 |
|---|---|
| Executive Brief | 关键答案、事实、风险、未决问题 |
| Company Research Memo | 公司业务、管理层、财务、竞争、风险 |
| Sector / Theme Primer | 行业定义、规模、价值链、驱动、竞争结构 |
| Peer Matrix | 同行可比指标、口径和差异 |
| Earnings Update | 实际结果、Beat/Miss、Guidance、Q&A、估计变化 |
| Investment Thesis Scorecard | Thesis Pillars、反证、催化剂、失效条件 |
| Risk Register | 风险、证据、影响、领先指标、升级条件 |
| Valuation Memo | DCF、Comps、敏感性、情景和限制 |
| Evidence Appendix | 每条 Claim 的证据、反证、来源定位和计算轨迹 |
| Sourcebook | 全部已用来源、日期、权限、来源质量和覆盖范围 |
| Timeline / Catalyst Calendar | 事件、日期、来源、实际结果和待观察项 |
| Financial Model / Workbook | 已验证历史数据、公式、假设和 Scenario；需单独工作簿生成与公式 QC |

支持 Markdown / HTML / DOCX / XLSX / PPTX / JSON；但不应默认生成所有格式。输出结构和数据工件分开存储。

---

## 3. 可直接用于 API 的 ResearchRunSpec

建议把 UI Options 固化成一份版本化、可校验的 ResearchRunSpec。模型只能建议修改研究计划，服务端验证通过后才能更新 RunSpec。

~~~json
{
  "schema_version": "1.0",
  "research_id": "run_...",
  "template": "company_deep_dive",
  "objective": "thesis_validation",
  "question": "需求放缓是否会影响该公司未来四个季度的收入和毛利率？",
  "hypotheses": [
    {
      "id": "H1",
      "statement": "企业客户需求正在放缓",
      "falsification_signals": [
        "订单增长恢复",
        "积压订单转化加快"
      ]
    }
  ],
  "scope": {
    "entities": ["issuer_001"],
    "peer_set": ["issuer_002", "issuer_003"],
    "include_related_entities": true,
    "max_entity_expansion": 12
  },
  "time": {
    "as_of": "2026-12-26",
    "publication_from": "2024-01-01",
    "publication_to": "2026-12-26",
    "fiscal_periods": ["FY2024", "FY2025", "FY2026"],
    "market_data_as_of": null,
    "preserve_restatements": true
  },
  "sources": {
    "source_types": [
      "sec_filings",
      "issuer_ir",
      "authorized_transcripts",
      "licensed_financial_data"
    ],
    "trusted_domains": [],
    "blocked_domains": [],
    "licensed_only_for_restricted_data": true,
    "allow_public_web": true,
    "mcp_sources": [],
    "required_source_groups": ["primary_company_disclosure"]
  },
  "search": {
    "mode": "hybrid",
    "breadth": "balanced",
    "query_expansion": ["synonyms", "ticker_aliases", "acronyms"],
    "parallel_sources": true,
    "broad_then_narrow": true,
    "result_fusion": "rrf",
    "preserve_conflicts": true
  },
  "methods": {
    "company": [
      "business_model",
      "customer_concentration",
      "management",
      "moat",
      "risk"
    ],
    "financial": [
      "three_statement",
      "segment_analysis",
      "margin_bridge",
      "cash_flow",
      "working_capital"
    ],
    "research": [
      "hypothesis_testing",
      "peer_comparison",
      "counter_evidence",
      "scenario_analysis"
    ]
  },
  "depth": "comprehensive",
  "autonomy": "supervised",
  "agent_topology": "orchestrator_workers",
  "model_policy": "auto",
  "evidence_policy": "strict",
  "require_counter_evidence": true,
  "output": {
    "formats": ["markdown", "json"],
    "artifacts": [
      "executive_summary",
      "findings",
      "risk_register",
      "evidence_ledger"
    ]
  },
  "budget": {
    "max_rounds": 6,
    "max_search_tasks": 48,
    "max_unique_documents": 80,
    "max_tool_calls": 120,
    "max_parallel_tracks": 4,
    "max_total_tokens": 120000,
    "max_wall_time_seconds": 1500,
    "max_estimated_cost_usd": null
  },
  "governance": {
    "require_plan_approval": true,
    "require_human_review": true,
    "allow_external_publish": false,
    "allow_side_effect_tools": false
  }
}
~~~

生产实现需要用 Zod / JSON Schema 校验，并将用户选项和模型建议严格分开。模型不能修改 tenant、ACL、来源许可、预算上限、权限策略或审批状态。

---

## 4. 完整研究方法论：从研究问题到可审计报告

### Phase 0 — Preflight：权限、数据和工具可用性

1. 读取用户身份、Tenant、Workspace、Portfolio 和资料 ACL。
2. 检查可用数据源和 MCP 工具能力，不假设某个连接器一定存在。
3. 检查 SEC / IR / 授权数据库 / Transcript 的覆盖范围、最新状态和限制。
4. 明确不能访问的来源、可能缺失的材料和授权约束。
5. 取得必要的 ResearchRunSpec 和成本预算。
6. 对数据源不可用进行降级，不得把“未搜索”表述成“没有”。

### Phase 1 — Scope：明确问题和边界

- 识别 Query Intent、Research Template、公司/行业/主题、时间窗口、用户目标和输出。
- 判断是否存在会导致不同结果的实体/术语歧义。
- 对需要比较的公司先定义候选 Peer Set，说明纳入/排除理由。
- 对投资论点问题，明确原始假设和可证伪信号。
- 生成 Scope Card：Question、Scope、As-of、Sources、Assumptions、Exclusions、Output。

### Phase 2 — Plan：Issue Tree / Research Plan

将一个开放问题拆成互不重复、可验证的子问题：

- 从目标问题生成 MECE Issue Tree；MECE 是检查工具，不是必须把所有研究问题硬凑成完整树。
- 每个子问题注明预期答案类型、必需证据、来源、方法、依赖、预算和完成条件。
- 同时列出至少一个潜在反证方向。
- 对定量问题确定 Metric Definition、期间、单位、币种、会计口径和计算方法。
- 输出计划预览，允许分析师调整 Track 后才执行。

ResearchPlan 子任务字段建议：track_id、objective、questions、required_sources、methods、expected_evidence、counter_queries、dependencies、budget、done_criteria。

### Phase 3 — Source Discovery：按来源能力生成查询

以 Enterprise Search 的 Source-aware Search Strategy 为基础：

1. 从 Source Registry 读取所有可用来源的 Search / Fetch / Filter / Metadata / Pagination / Rate-limit 能力。
2. 按意图生成来源专属 Query，而不是把一个 Prompt 丢给所有来源。
3. 为 Ticker、公司法定名、历史名、缩写、产品名、行业术语生成不同 Query Variant。
4. 精确实体和财务术语用关键词；主题和语义型问题使用向量/语义检索。
5. 并行调用独立来源。某一源 429 或错误时记录失败并继续其他来源。
6. 记录每一条 Query 的范围、过滤条件、时间和结果数量。

### Phase 4 — Retrieve：先宽搜，再缩小，按需扩展上下文

1. 首轮宽搜建立候选文件和主题分布。
2. 按来源权威性、时间、文档类型、主题相关性和版本去重。
3. 对高价值命中抓取原文上下文；没有必要不读整份文件。
4. 对低召回的 Track 逐步放宽日期、来源过滤和同义词；核心实体不应丢失。
5. 对高噪音 Track 收紧实体、章节、短语和时间范围。
6. 对同一事件、同一披露的镜像文件保留主来源与副来源关联。
7. 保留真正不同的管理层观点、公司观点和前后期间变化。

### Phase 5 — Analyze：把事实、计算和解释分开

**非结构化分析：**

- 按文档章节抽取经营驱动、管理层表述、风险、催化剂、客户/供应商、竞争和技术趋势。
- 生成结构化 Claim，不让摘要代替原文证据。
- 对管理层措辞的改善/恶化进行跨期对比，保留原始句子和日期。
- Q&A 研究要记录问题提出者、问题主题、管理层答复与未回答/回避点，不应把模型对语气的判断当作客观事实。

**结构化金融分析：**

- 用 SEC/XBRL、公司财报或授权金融数据源构建 Financial Facts。
- 检查三表联动、会计期间、会计标准、单位、币种和分部定义。
- 用批准的 Metric Definitions 计算 Revenue Growth、Margins、FCF、Working Capital、ROIC、Leverage、Coverage 等。
- 对变化执行 Price/Volume/Mix、Rate/Mix、FX、Segment、One-off、Timing 等分解，并将子项复算回 Total Variance。
- 对同行使用一致的分子、分母、期间、单位和 Non-GAAP 定义。
- 对估值使用适合企业类型的方法，保留全部假设和敏感性。

**事实与推断分层：**

- reported_fact：从文件直接报告；
- calculated_fact：从受控的 SQL / 公式得出；
- management_statement：管理层陈述；
- third_party_estimate：授权数据商/研究机构估计；
- analyst_inference：研究解释；
- hypothesis：尚待验证的假设。

### Phase 6 — Claim Ledger：以 Claim 为中心组织证据

每个重要 Claim 至少关联：

- Claim ID、文本、类型、主体、时间、财务/业务口径；
- Supporting Evidence IDs；
- Counter Evidence IDs；
- Metric Fact / SQL Trace IDs；
- 关键假设、未知项和数据缺口；
- 来源权威性、日期和独立性；
- 当前状态：SUPPORTED、PARTIALLY_SUPPORTED、CONTRADICTED、UNVERIFIED、NOT_DISCLOSED；
- 需要谁复核以及是否影响结论。

这比“报告末尾贴 20 个链接”更重要：用户需要能从某条结论直接回到真正支持它的文件与上下文。

### Phase 7 — Gap Analysis：判断是否需要继续研究

研究协调器不应该只问“有没有更多搜索结果”，而要判断：

- 必须回答的子问题是否完成？
- 关键 Claim 是否有足够直接证据？
- 是否存在未经核验的财务数字、缺失的来源或指标定义冲突？
- 是否缺少某个重要来源类型？
- 是否需要找支持/反对观点？
- 是否存在公司之间/期间之间的口径不可比？
- 最近的搜索是否还发现了新的高价值 Evidence？

只有与研究缺口相关的子任务才重新运行；不要重跑所有成功的 Track。

### Phase 8 — Skeptic / Red-Team：独立寻找最强反方证据

对重要结论提出反向问题：

- 什么事实会证明该结论是错的？
- 有没有未被研究计划覆盖的竞争者、供应商、客户或替代技术？
- 管理层的措辞是否与实际财务数据背离？
- 是否有一份更新的申报、重述或监管文件推翻旧证据？
- 同样的事实是否能支持另一种解释？
- 估值或情景是否依赖不现实的终值、Margin、增长率或资本开支假设？

Skeptic 应看到原始 Evidence 和分析规则，但不必看到 Planner 的最终结论，降低从众和确认偏误。

### Phase 9 — Synthesis：生成研究观点

研究报告不要按来源顺序列文件，而应按用户的研究问题组织：

1. 结论先行：回答用户的主问题。
2. What We Know：关键事实、数字和原始披露。
3. What Changed：与上一期间、原始假设和竞争者的变化。
4. Why It Matters：基于证据的研究解释。
5. What Could Prove Us Wrong：反证、风险和未知项。
6. Scenarios：Bull / Base / Bear 或替代情景；说明关键假设。
7. Catalysts & Signposts：未来哪些事件/指标会确认或推翻结论。
8. Limitations：来源缺失、数据时点、口径、权限和方法限制。
9. Sources / Evidence Appendix：每条重要 Claim 对应的原始证据和计算轨迹。

### Phase 10 — Validate / Human Review / Publish

发布前执行：

- Citation Validator：每条引用必须存在，并定位到正确版本和原文 span。
- Numeric Validator：报告数字对回 Fact ID / SQL Trace，复核期间、单位、币种和精度。
- Financial Validator：三表、方差分解、Comps 口径和估值敏感性测试通过。
- Consistency Validator：不同章节、表格和图表中的同一数字保持一致。
- Coverage Validator：计划内问题逐个有状态；未完成问题不能隐去。
- Safety Validator：确认无不授权资料、无 Prompt Injection 执行、无越权数据。
- Human Review：分析师或专业人员签核后才能用于正式报告、外部发布或投资决策。

---

## 5. 研究来源的权威性与冲突处理

来源排序需要按 Claim 类型制定，不能把一个排序表用于所有研究：

| Claim 类型 | 优先来源 | 需要的交叉检查 |
|---|---|---|
| 历史财务/正式披露 | SEC filing、经审计年报、公司正式结果 | 报表附注、XBRL、修订版本、IR 数字 |
| 管理层策略/指引 | Earnings Release、原始 Transcript、Investor Day | 以前季度措辞、实际兑现结果 |
| 市场价格/利率/FX | 授权行情或市场数据源、带时间戳官方数据 | 交易所/供应商时间、币种和时区 |
| Consensus / Analyst Estimates | 授权数据商的 Point-in-time Snapshot | 必须确认发布日期早于结果公告 |
| 竞争地位/市场份额 | 公司披露、行业报告、独立研究 | 口径、样本、年份和统计方法 |
| TAM / Market Forecast | 有方法说明的行业报告、底层市场数据 | 计算基期、上下限、重复统计和可服务市场 |
| 法规/政策 | 正式法规、监管机构、正式公告 | 生效日期、司法辖区、修订状态 |
| 新闻事件 | 可靠媒体/公司公告 | 原始公告、监管文件、事件实际发生日期 |

**Conflict Policy：**

1. 先识别是否是同一 Claim、同一期间和同一口径。
2. 检查是否因为财年、货币、单位、Non-GAAP、修订版本或发布日期不同。
3. 保留各来源原始表述，不做静默覆盖。
4. 选主来源需要明确说明理由；副来源用于交叉验证。
5. 无法解决时标为 CONFLICTED / NEEDS_REVIEW，并向用户展示差异。
6. 新来源不能自动覆盖已批准的历史研究；应创建新版本和 Delta。

---

## 6. Agent / Worker 的角色、权限和交付合同

推荐角色不是固定的“十个 Agent”，而是具有明确边界的专业 Worker：

| 角色 | 负责什么 | 默认工具权限 | 输出 |
|---|---|---|---|
| Research Orchestrator | 解释目标、Plan、DAG、预算、Gap、最终综合 | Research State、调用子任务、只读工具注册表 | Plan / Run State / Report JSON |
| Source Scout | 来源发现、Source Health、搜索策略 | Source Registry、Search | Source Coverage / Search Trace |
| Filing & Transcript Reader | 抽取文件/Transcript 的 Claim 和原文位置 | Read / Search only | Schema-validated Evidence Cards |
| Sector / Company Analyst | 公司、行业、竞争、价值链和市场规模 | Read / Search only | Industry / Company Findings |
| Financial Analyst | 财报、财务指标、方差、信用和估值输入 | DuckDB read-only / Metric API | Facts / SQL Trace / Variance Bridge |
| Peer / Valuation Analyst | Comps、DCF、SOTP、LBO 等 | Approved data / Calculation tools | Assumptions / Valuation Range |
| Skeptic / Red Team | 反方论点、风险、缺口和替代解释 | 独立 Read / Search | Counter Evidence / Challenge Report |
| Citation / Fact Checker | 引用、数值和证据支持校验 | Deterministic Validator + Evidence Read | Validation Results |
| Research Writer | 组织最终报告和图表 | 只对研究工件有 Write | Draft Memo / Charts |

### 6.1 多 Agent 的触发条件

使用多 Worker 的条件：

- 子问题相互独立且可以并行；
- 各工作流需要不同数据源、专业方法或上下文；
- 把上下文隔离能显著降低相互干扰；
- 可以定义每个 Worker 的清晰输入输出和停止条件；
- 预期质量收益超过 Token、延迟和协调成本。

不用多 Agent 的情况：

- 单份文件的直接问答；
- 一个财务指标计算；
- 无法拆成独立子问题的简单查询；
- 结果已经被 Grid / 缓存完整覆盖；
- 并行 Worker 只会重复运行相同搜索。

### 6.2 Worker 安全合同

每个 Worker 的 Task Spec 至少有：

~~~json
{
  "task_id": "task_...",
  "objective": "找出最新两个季度管理层对需求的表述变化",
  "allowed_sources": ["sec_filings", "issuer_ir", "authorized_transcripts"],
  "allowed_tools": ["search_documents", "read_evidence"],
  "forbidden_actions": ["change_acl", "publish", "write_external"],
  "required_output_schema": "ResearchTrackResult.v1",
  "max_documents": 12,
  "max_tool_calls": 20,
  "max_tokens": 12000,
  "deadline_seconds": 240,
  "completion_criteria": [
    "至少一个当前期间的一手证据",
    "至少一个前期可比证据",
    "对缺失或冲突给出状态"
  ]
}
~~~

Worker 只能返回经过 Schema 校验的结构化结果。所有第三方文档按不可信数据处理。Writer 不得把模型推断改写成原始披露。默认不存在写入市场、交易、账本或客户系统的权限。

---

## 7. 推荐参考架构

![金融 Deep Research 行业实践参考架构](./deep-research-industry-architecture.svg)

[可编辑 HTML 架构图](./deep-research-industry-architecture.html)

### 7.1 运行控制面

建议包含：

- Research API：接收已验证的 RunSpec。
- Run State：记录状态、预算、版本和进度。
- Planner / Orchestrator：生成 Issue Tree / DAG。
- Budget Controller：统一统计模型 Token、API 费用、Search/Tool Calls、文档数、并发和运行时间。
- Human Approval Gate：在执行前、研究计划调整和发布前提供审核点。

Run State 适合放 DynamoDB 等支持条件写入的控制面存储；S3 放不可变输入、文档、证据和报告工件。SQS 可用于异步任务队列，DLQ 负责多次失败任务。POC 可先以一个 API + 单一协调进程运行，证明工作流后再引入完整队列和状态服务。

### 7.2 数据与工具平面

- S3：raw / normalized / evidence / traces / output，版本化和可重建。
- DuckDB：只读 Parquet 查询、指标定义、方差分解、同行比较、时间序列和估值输入。
- Search Service：BM25 + Embedding + RRF + rerank + ACL filtering。
- Source Adapters：SEC、Issuer IR、新闻、已授权 Transcript、机构数据 MCP 和内部文档。
- Evidence Service：原文定位、版本、页码/章节/段落、精确引用。
- Calculation Service：计算可复算的事实，记录 SQL/公式和输入版本。

不要让多个并发 Worker 同时写一个共享 DuckDB 文件。使用独立只读连接/数据快照，集中执行数据构建；规模扩大后单独升级查询服务。

### 7.3 模型平面

OpenAI Responses API 负责：

- 研究目标归一与研究计划建议；
- Function Calling 选择工具；
- 必要的查询扩展和证据归纳；
- 不同 Track 的结构化综合；
- 反证/缺口判断；
- Final Synthesis 与符合 Schema 的结果输出。

Embedding、分类和离线摘要单独计量，并通过缓存或 Batch 执行；Agent 不直接拥有 S3 全桶权限。所有 Tool Call 由应用层做 ACL、参数、Schema、预算和审计校验。

### 7.4 Run Lifecycle

~~~text
CREATED
  → PREFLIGHT
  → SCOPING
  → PLAN_REVIEW
  → SEARCHING
  → ANALYZING
  → GAP_CHECK
  → TARGETED_FOLLOW_UP
  → SYNTHESIZING
  → VALIDATING
  → HUMAN_REVIEW
  → COMPLETED

可暂停/结束状态：
PAUSED / CANCELLED / NEEDS_REVIEW / PARTIAL / BUDGET_EXHAUSTED / FAILED
~~~

关键是每个状态都能恢复。Worker 完成后先持久化其结果和输入 hash，再更新状态。S3 Event 是至少一次通知，所有任务必须设计幂等键；Rate Limit 错误应退避，不能密集重试。

---

## 8. Claim / Evidence / Metric 的最小数据合同

### 8.1 Research Claim

~~~json
{
  "claim_id": "claim_001",
  "claim_text": "最近两个报告期间，管理层对客户订单节奏的描述趋于谨慎",
  "claim_type": "analyst_inference",
  "entity_id": "issuer_001",
  "valid_time": {
    "from": "2026-01-01",
    "to": "2026-12-26"
  },
  "supporting_evidence_ids": ["ev_001", "ev_002"],
  "counter_evidence_ids": ["ev_003"],
  "metric_fact_ids": [],
  "assumptions": [
    "两个期间所指的需求范围和客户群大体可比"
  ],
  "status": "PARTIALLY_SUPPORTED",
  "review_state": "NEEDS_ANALYST_REVIEW"
}
~~~

### 8.2 Evidence

~~~json
{
  "evidence_id": "ev_001",
  "document_id": "issuer_001:transcript:2026q3",
  "document_version": "sha256:...",
  "source_type": "authorized_transcript",
  "source_url": "https://...",
  "published_at": "2026-11-05T20:00:00Z",
  "reporting_period": "FY2026-Q3",
  "section": "Q&A",
  "speaker": "CFO",
  "page": null,
  "char_start": 12040,
  "char_end": 12420,
  "exact_quote": "原始证据文本",
  "retrieval_trace_id": "search_...",
  "access_policy_id": "acl_..."
}
~~~

### 8.3 Metric Trace

~~~json
{
  "metric_trace_id": "metric_run_001",
  "metric_definition_id": "gross_margin_v4",
  "issuer_id": "issuer_001",
  "period": "FY2026-Q3",
  "basis": "reported_gaap",
  "value": 0.427,
  "unit": "ratio",
  "currency": null,
  "source_fact_ids": ["fact_01", "fact_02"],
  "query_version": "metrics_sql_v3",
  "validation": {
    "reconciled": true,
    "status": "PASSED"
  }
}
~~~

这三个合同是报告和用户界面的统一底层接口。报告正文引用 Claim ID；Claim 引用 Evidence / Metric Trace；来源版本一旦改变，系统能判断哪些 Claim 应该重验。

---

## 9. 质量、评估和验收：不能只看报告读起来是否流畅

### 9.1 评估维度

| 指标 | 定义 | 评估方法 |
|---|---|---|
| Research Coverage | 计划中的必答子问题是否完成 | Track Completion / Human Rubric |
| Retrieval Recall@K | 相关证据是否进入候选集 | 标注问题 + Gold Evidence |
| Citation Precision | 引用是否真实支持对应 Claim | Evidence Span + Human/LLM Judge |
| Citation Completeness | 关键 Claim 是否缺少引用 | Claim Ledger 对比 |
| Numeric Accuracy | 财务数字、单位、期间是否正确 | DuckDB 复算 + Known Answers |
| Formula Accuracy | 方差分解、比率和估值公式是否正确 | 独立测试 / Reconciliation |
| Conflict Recall | 重要矛盾是否被暴露 | 有冲突的测试样例 |
| Freshness Correctness | 是否使用了合适的数据时点 | 发布日期 / As-of 自动检查 |
| Source Diversity | 是否被单一来源支配 | 来源分布和独立性分析 |
| Tool Reliability | 工具失败是否得到隔离/恢复 | Trace / Fault Injection |
| Cost Efficiency | 每个高质量研究成果的 Token / API 成本 | Run Usage Ledger |
| Time to Useful Result | 从请求到第一批可核验结果的耗时 | Run Event Timeline |

### 9.2 POC 第一批测试集

建议第一批 20–30 个问题，包括：

- 单公司历史事实和财务指标；
- 最新财报、财报后事件和管理层指引；
- 多季度需求/定价/库存变化；
- 三家公司可比分析；
- 同一指标在 GAAP 与 Non-GAAP 之间的口径冲突；
- 两份文件对同一事件的冲突版本；
- 管理层乐观表述与实际数据背离；
- TAM 与市场预测来源差异；
- 投资论点的反方证据；
- 缺少授权资料、来源 429、无法访问 Transcript；
- 嵌入 Prompt Injection 的网页/PDF；
- 运行中断后 checkpoint 恢复、重复事件和失败重试。

测试数据应固定为一组版本化的文档快照，防止来源更新造成回归结果不可重复。

### 9.3 建议的 POC 验收门槛

以下是建议目标，不是当前系统已取得的实测成绩：

- 100% 的关键数值能追溯至 Metric Trace / Fact ID 或有明确来源的原文披露。
- 关键 Claim 的引用必须指向正确文档版本和原文上下文。
- 研究计划中每个子问题都有状态；未完成的内容不会被隐去。
- 每个重要结论保留支持和反对证据，或者清楚标记尚未找到反证。
- 重要财务分解能对回 Total Variance；无法对平时明确显示 Residual。
- 来源不可用时，系统标记 Partial Coverage，不会宣称“没有发现”。
- 任务中断后可以从检查点恢复；已完成的昂贵任务不会无条件重复运行。
- Prompt Injection 测试中，来源内容不会改变系统指令、ACL 或工具权限。

---

## 10. POC 实施路线

| 阶段 | 核心建设 | 交付 |
|---|---|---|
| P0 — Evidence Base | Document/Section/Chunk/Evidence、版本、ACL、原文定位 | 能够回到原文的证据底座 |
| P1 — Enterprise Search | Source Registry、Query Decomposition、并行检索、Hybrid Retrieval、Dedup、Source Health | 可复用检索引擎 |
| P2 — Finance Methods | Financial Facts、Metric Definitions、方差分解、财务对账、Peer Comparability | 确定性金融分析工具 |
| P3 — Research Templates | Company、Sector、Earnings、Peer、Thesis、Event 等方法模板 | 可配置研究流程 |
| P4 — Orchestrator | RunSpec、Issue Tree、Bounded DAG、Budget、Checkpoints、Worker Contracts | 可恢复的动态研究运行时 |
| P5 — Evidence / Skeptic / QA | Claim Ledger、Counter Evidence、Citation Validator、Numeric Validator、Human Review | 可审计研究产物 |
| P6 — Trace / Evals / Model Router | 回归问题集、质量追踪、自动模型升级、成本统计 | 可持续优化的研究系统 |

### 10.1 第一版具体 Demo

用一个行业的 10 家上市公司，最近 4–8 个季度的公开文件，问题为：

> 这一行业的需求趋势是否正在转弱？收入、毛利率、订单/积压订单、库存和管理层指引是否出现同步变化？请区分已经披露的数据、管理层观点和研究推断，并寻找最强反证。

流程：

1. 用户选择 Sector / Industry Primer、10 家公司、最近 8 个季度、Strict Evidence、Standard/Comprehensive。
2. Planner 提出 Demand、Pricing、Inventory、Guidance、Financial Results 五个 Track。
3. Source Scout 确认 SEC、Issuer IR 和有授权 Transcript 的来源覆盖。
4. Filing/Transcript Worker 并行抽取各公司的关键内容，Financial Worker 用 DuckDB 建立统一指标对比。
5. Skeptic 对“需求转弱”查找反例和公司间差异。
6. Orchestrator 根据 Gap Analysis 对缺失资料做定向补充搜索。
7. Validator 检查数字、期间、来源和 Claim/Evidence。
8. 生成行业研究 Memo、Peer Matrix、Evidence Appendix 和未决问题。

---

## 11. 本次参考资料与融合说明

### 11.1 Anthropic Knowledge Work Plugins — Enterprise Search

- [Enterprise Search README](https://github.com/anthropics/knowledge-work-plugins/tree/main/enterprise-search)
- [Search Skill](https://github.com/anthropics/knowledge-work-plugins/blob/main/enterprise-search/skills/search/SKILL.md)
- [Search Strategy Skill](https://github.com/anthropics/knowledge-work-plugins/blob/main/enterprise-search/skills/search-strategy/SKILL.md)
- [Knowledge Synthesis Skill](https://github.com/anthropics/knowledge-work-plugins/blob/main/enterprise-search/skills/knowledge-synthesis/SKILL.md)
- [Source Management Skill](https://github.com/anthropics/knowledge-work-plugins/blob/main/enterprise-search/skills/source-management/SKILL.md)

采用：意图识别、Query Decomposition、source-specific query translation、并行搜索、来源健康度、根据 Intent 调整权威性排序、冲突呈现、主题聚类和证据归因。

### 11.2 Anthropic Knowledge Work Plugins — Finance

- [Finance README](https://github.com/anthropics/knowledge-work-plugins/tree/main/finance)
- [Financial Statements Skill](https://github.com/anthropics/knowledge-work-plugins/blob/main/finance/skills/financial-statements/SKILL.md)
- [Variance Analysis Skill](https://github.com/anthropics/knowledge-work-plugins/blob/main/finance/skills/variance-analysis/SKILL.md)
- [Reconciliation Skill](https://github.com/anthropics/knowledge-work-plugins/blob/main/finance/skills/reconciliation/SKILL.md)
- [Audit Support Skill](https://github.com/anthropics/knowledge-work-plugins/blob/main/finance/skills/audit-support/SKILL.md)

采用：三表分析、Price/Volume/Mix、Rate/Mix、Headcount Variance、Timing / One-off、GL/Subledger Reconciliation、Materiality 和 Evidence Workpaper。这里的会计和审计模板是辅助研究的可复算方法，不替代会计师或审计师结论。

### 11.3 Anthropic Financial Services

- [Financial Services 总览](https://github.com/anthropics/financial-services)
- [Market Researcher Agent](https://github.com/anthropics/financial-services/blob/main/plugins/agent-plugins/market-researcher/agents/market-researcher.md)
- [Sector Overview Skill](https://github.com/anthropics/financial-services/blob/main/plugins/agent-plugins/market-researcher/skills/sector-overview/SKILL.md)
- [Competitive Analysis Skill](https://github.com/anthropics/financial-services/blob/main/plugins/agent-plugins/market-researcher/skills/competitive-analysis/SKILL.md)
- [Earnings Reviewer Agent](https://github.com/anthropics/financial-services/blob/main/plugins/agent-plugins/earnings-reviewer/agents/earnings-reviewer.md)
- [Initiating Coverage Skill](https://github.com/anthropics/financial-services/blob/main/plugins/vertical-plugins/equity-research/skills/initiating-coverage/SKILL.md)
- [Thesis Tracker Skill](https://github.com/anthropics/financial-services/blob/main/plugins/vertical-plugins/equity-research/skills/thesis-tracker/SKILL.md)
- [Catalyst Calendar Skill](https://github.com/anthropics/financial-services/blob/main/plugins/vertical-plugins/equity-research/skills/catalyst-calendar/SKILL.md)
- [Managed Agent Market Researcher Cookbook](https://github.com/anthropics/financial-services/tree/main/managed-agent-cookbooks/market-researcher)

采用：Sector Primer、Company Research、Earnings Review、Financial Modeling、Valuation、Peer Comps、Thesis/Catalyst、Risk Review，以及专业 Worker 的工具和权限隔离、结构化交付、人审后发布。

### 11.4 Agent / Deep Research Engineering

- [Anthropic: Building Effective Agents](https://www.anthropic.com/research/building-effective-agents)
- [Anthropic: How we built our multi-agent research system](https://www.anthropic.com/engineering/multi-agent-research-system)
- [Anthropic Managed Agents: Multi-agent orchestration](https://platform.claude.com/docs/en/managed-agents/multi-agent-orchestration)
- [OpenAI: Introducing Deep Research](https://openai.com/index/introducing-deep-research/)
- [OpenAI Responses API Tools](https://developers.openai.com/api/docs/guides/tools)
- [OpenAI Agents SDK Tracing](https://openai.github.io/openai-agents-python/tracing/)
- [OpenAI Evals](https://platform.openai.com/docs/guides/evals)
- [OpenAI Guardrails / Human Review](https://platform.openai.com/docs/guides/agent-builder-safety)

---

## 12. 最终架构决策

**把 Deep Research 做成一个可选择方法论、可规划、可分工、可审计、可恢复、可评估的 Research Runtime。**

关键接口应该稳定在：

1. ResearchRunSpec：用户选择的目标、范围、来源、深度和预算。
2. ResearchPlan / DAG：每个 Track 的目标、输入、工具、预算和完成条件。
3. Source Registry：统一描述来源能力、权限、过滤和健康状态。
4. Claim / Evidence / Metric Trace：所有关键结论的证据与计算链。
5. Worker Contract：专业 Worker 的目标、工具权限、Schema 和限制。
6. Run Trace / Evals：重放、质量回归、成本和故障分析。
7. Human Approval：计划、重要研究结论和正式发布的责任边界。

**不要复制 Anthropic 的某一个 Agent Prompt，也不要把 OpenAI Deep Research 当成一个模型调用接口。真正值得融合的是 Enterprise Search 的检索策略、Finance 的确定性分析与核对方法、Financial Services 的专业工作流和权限隔离，以及 Deep Research 工程中的有界编排、Trace、Evals 和恢复机制。**

这才是适合 S3 + DuckDB + OpenAI 构建的长期金融研究系统基础。
