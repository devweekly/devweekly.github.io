---
title: "AlphaSense 与金融 Research Insight 平台：产品、生产架构与实施路线"
date: 2026-12-25
categories: [AI, Finance, Research]
tags: [AlphaSense, Financial Research, Market Intelligence, RAG, AI Agents, FinTech]
---

# AlphaSense 与金融 Research Insight 平台：产品、生产架构与实施路线

**资料核对日期：2026-12-25**

当前项目生产路线见：[金融 Research Workbench 生产架构](./alpha-sense-like-financial-insights-production-architecture.md)；Deep Research 与固定问题矩阵的区别见：[两类金融研究业务的生产架构](./alpha-sense-like-deep-research-and-generative-grid-production-design.md)。本篇用于市场产品和企业数据集成选型，不替代生产架构与上线 Checklist。

## 1. 产品定位

AlphaSense 属于金融研究与市场情报平台。它把公司披露、卖方研究、专家访谈、新闻、行业资料、内部文件和结构化金融数据放在同一套研究流程中。

典型任务不是一次问答，而是持续完成几件事：找到相关材料、定位证据、比较公司和时期、解释数据变化、记录判断，再把结果交付到研究报告、Excel 或 PowerPoint。新披露出现后，还要能更新已有判断。

这类产品的难点主要在数据授权、内容覆盖、金融指标语义、检索定位、权限继承和研究流程。LLM 负责理解问题、组织分析和撰写；原始数据、权限、数值计算和证据引用必须由可验证的软件组件负责。

## 2. AlphaSense 的产品范围

### 2.1 内容资产

AlphaSense 成立于 2011 年，早期以金融和商业文档搜索为核心，后来逐步扩展到金融数据、专家内容和研究工作流。

截至本文研究日期，AlphaSense 公开资料宣称其平台覆盖 5 亿以上商业与金融文档，客户超过 8,000 家企业。其内容大致包括：

- 公司披露：SEC 及其他监管申报、年报、季报、业绩电话会和投资者日材料。
- 卖方研究：Wall Street Insights 汇集券商及独立研究机构的研究内容。
- 专家内容：Tegus 专家访谈 transcript，以及专家电话和 AI-led expert calls。
- 新闻与行业资料：新闻、行业出版物、贸易期刊、监管资料和专利。
- 客户私有内容：内部研究、模型、会议纪要、文件和交易资料。
- 结构化金融数据：历史财务、市场一致预期、行业 KPI、估值和交易数据。

文档数、客户数和 transcript 数均为厂商披露口径，不代表独立验证的数据质量。采购时仍需检查来源覆盖、地区和行业分布、更新时间、历史回溯能力及授权限制。

### 2.2 主要功能

| 功能 | 用途 |
|---|---|
| Enterprise / Generative Search | 搜索公开、授权和内部内容 |
| Smart Synonyms / NLP | 处理行业术语、同义词和上下文表达 |
| Smart Summaries | 提炼电话会、报告和问答内容 |
| Deep Research | 围绕一个研究问题执行多轮检索和综合分析 |
| Generative Grid | 对多家公司或多份文档执行相同问题的结构化比较 |
| Expert Insights | 查找专家访谈和行业一手观点 |
| Financial Data | 将财务、估值、KPI、预期和交易数据纳入研究 |
| Monitoring / Alerts | 监控公司、主题和新事件 |
| Workspaces / Internal Content | 管理团队研究和机构内部资料 |
| Excel / PowerPoint | 将分析结果交付到现有工作流程 |
| Workflow Agents / SuperAnalyst | 执行可复用的多步骤研究任务 |

AlphaSense 在 2024 年与 Tegus 合并，此前也收购了 Sentieo、BamSEC 等产品或能力。其产品扩展方向是把内容、搜索、分析和研究交付放在一个工作环境中，而不只是增加一个聊天入口。

## 3. 竞品与相邻市场

这些产品并不完全处于同一市场。采购或自建时，应先判断需要的是内容库、数据终端、文档分析，还是金融工作流自动化。

| 产品 | 主要定位 | 与 AlphaSense 的差异 |
|---|---|---|
| [Hebbia](https://www.hebbia.com/) | 大规模文档分析和机构知识工作台 | Matrix 偏向跨文档结构化分析，适合尽调和 VDR；内容可来自客户自己的资料 |
| [Rogo](https://rogo.ai/) | 金融专业工作流自动化 | 更强调投行、私募和资管任务，以及 Excel、PowerPoint 和备忘录交付 |
| [Bloomberg Terminal / ASKB](https://professional.bloomberg.com/products/bloomberg-terminal/ai/askb/) | 市场数据、新闻、研究和交易工作台 | 优势在市场数据、新闻、Bloomberg Intelligence 和既有终端工作流 |
| [FactSet](https://www.factset.com/) | 金融数据、分析和投资工作流 | 结构化金融数据、组合分析和数据/API 集成 |
| [S&P Capital IQ Pro](https://www.spglobal.com/market-intelligence/en/solutions/products/capital-iq-pro) | 公司、市场、交易和金融数据 | 公司财务、估值、信用、交易和私募市场数据 |
| [LSEG Workspace](https://www.lseg.com/en/data-analytics/products/workspace) | 市场数据、新闻、研究和分析终端 | Reuters 新闻、分析师研究和多资产数据 |
| [Quartr](https://quartr.com/) | 上市公司一手 IR 数据与研究 | 业绩电话会、演示材料、监管文件及 API/MCP |
| [Bigdata.com](https://bigdata.com/) | 金融内容搜索和数据 API | 面向客户自己的研究系统和 Agent 提供内容、实体及检索能力 |

专家网络是另一类产品。 [GLG](https://glginsights.com/)、[Third Bridge](https://thirdbridge.com/) 和 [AlphaSights](https://www.alphasights.com/) 提供专家匹配、访谈和研究服务。它们能补充公开披露中没有的信息，但不能简单等同于可自由检索的文档库。专家身份、访谈筛选、MNPI、transcript 权限和用途限制都需要单独管理。

### 3.1 能力侧重点

| 能力 | AlphaSense | Hebbia | Rogo | Bloomberg | Quartr |
|---|---|---|---|---|---|
| 专有研究内容 | 卖方研究、专家访谈等 | 主要使用客户或合作数据 | 连接客户已有数据 | 市场数据、新闻和研究 | 上市公司 IR 内容 |
| 内部文件分析 | 支持 | 核心能力 | 核心工作流之一 | 支持 | 非核心 |
| 多公司/多文档比较 | Generative Grid | Matrix | Agent workflow | 数据与研究分析 | 以 IR 内容为主 |
| 金融工作流 | 研究和情报 | 尽调、文档分析 | 投行和资管任务 | 市场数据和终端工作流 | 公司研究 |
| 交付方式 | Web、Excel、PowerPoint | 报告和模型 | Excel、PowerPoint、memo | Terminal 集成 | API / MCP |

这是产品定位比较，不是同一测试集上的准确率排名。供应商公开的客户数、文档数和效率提升数据也不能直接横向比较。

## 4. 技术架构的关键组成

一个自建系统至少要处理以下几个问题。

![AlphaSense-style Financial Research Insight 整体架构](../public/diagrams/alphasense-financial-research-architecture.svg)

*图：Research Insight 的通用逻辑架构，不代表 AlphaSense 未公开的内部实现。*

[打开整体架构 HTML 版本](../public/diagrams/alphasense-financial-research-architecture.html)

### 4.1 数据接入和授权

数据来源包括监管披露、公司 IR、新闻、卖方研究、专家访谈、授权市场数据和机构内部资料。每个数据源都要登记供应商、产品、来源 ID、发布时间、采集时间、使用许可、用户范围、地域、保留期限和模型处理限制。

Entitlement 应由服务端统一判断，不能只在搜索结果展示时隐藏无权内容。

### 4.2 文档解析和金融语义

文档解析需要保留章节、页码、表格、脚注、图表和问答发言人。金融语义还要处理公司与证券实体、财年和报告期、币种和单位、指标口径，以及管理层观点、分析师问题、专家观点和客观数据之间的区别。

例如，分析客户流失不能只搜索 churn。NRR、GRR、续约率、客户流失率和客户数变化可能相关，但不能当作同一个指标。

### 4.3 检索和证据

检索通常需要结合 BM25、向量召回、元数据过滤和 reranking。公司、证券、文档类型、发布时间和用户权限都应成为检索条件。

结果要返回具体证据位置：文档版本、页码、段落或表格单元格。只有文档标题或 LLM 生成的摘要，不足以支持可审计的研究结论。

### 4.4 分析和计算

财务比率、增长率、估值、收益、风险和同业比较应由 SQL 或 Python 确定性计算。LLM 负责解释结果、归纳观点、提出假设和组织报告，不应成为财务数字的计算器。

计算结果要保留输入记录、公式版本、币种、单位、期间和数据来源。预测与情景分析还要区分历史事实、管理层指引、分析师一致预期和模型假设。

### 4.5 Agent 工作流

研究过程可以拆为问题规划、数据检索、文档检索、指标计算、观点综合、反证检查和报告生成。每一步都应有结构化输入输出、失败状态和可追溯记录。证据不足或来源冲突时，系统应明确指出缺口，不应补出一个确定答案。

## 5. 已有 Bloomberg、LSEG、MSCI 数据在 Snowflake 中时，如何构建

如果主要数据已经通过 Snowflake Share、Private Listing 或数据导入进入 Snowflake，就不应再从头建设一套数据采集平台。重点是将现有数据转成统一、受治理的研究接口，再由独立 Agent 应用调用。

### 5.1 系统边界

建议分成三个平面：

| 平面 | 职责 | 主要内容 |
|---|---|---|
| Snowflake Data Plane | 保存并查询金融数据，提供标准模型和语义接口 | Provider shares、实体映射、财务事实、Semantic Views、文档目录 |
| Agent / Research Plane | 规划和执行研究任务 | Agent runtime、Typed Tools、计算服务、任务状态、Evidence |
| Product / Control Plane | 用户体验和访问治理 | SSO、Entitlement、Workspace、Insight、通知和审计 |

Snowflake 是结构化金融数据的事实来源。Agent 部署在 Snowflake 外部，由应用服务调用受限的 Snowflake Role 和业务工具。Cortex Agents、Cortex Search 可以作为可选组件，不应成为 首期版本 的前置条件；如果账户或区域不能使用 Cortex AI，外部 Agent 路线仍然成立。

![Snowflake-first Financial Research Insight 参考架构](../public/diagrams/snowflake-financial-research-target-architecture.svg)

*图：供应商数据进入 Snowflake，经过实体和指标建模后，由外部 Agent 应用执行研究任务。*

[打开 Snowflake 目标架构 HTML 版本](../public/diagrams/snowflake-financial-research-target-architecture.html)

### 5.2 供应商接入方式

MSCI、Bloomberg 和 LSEG 的数据产品、更新机制和合同不同，不要统一成一种 ETL。

| 供应商 | 已公开的 Snowflake / AI 接入方式 | 建议 |
|---|---|---|
| LSEG | DataScope Warehouse 等产品可通过 Snowflake Private Listing 共享；产品范围还包括 Quantitative Analytics、Historical Fixed Income Analytics、ESG 和 Lipper 等，具体因地区和合同而异 | 已共享的数据直接在 Snowflake 查询；自有层只做实体映射、标准化和跨源比较。 |
| Bloomberg | Marketplace 有 Company Fundamentals、MiFIR Transparency 等产品示例；Data License Plus 提供 Cloud Data Sharing 和 Enterprise MCP；B-PIPE Cloud 面向实时数据接入 | 结构化历史数据优先走 Share；按需检索或专有数据操作可评估 Enterprise MCP；实时行情流单独设计。 |
| MSCI | Insights Results Warehouse 提供预建 Snowflake 模型，覆盖风险、因子、表现归因、ESG、气候和流动性等结果；MSCI Connector 提供受 entitlement 控制的 MCP 访问 | 已在 Results Warehouse 的数据直接分析；其他能力按需调用 Connector，并确认身份和许可能否传递到自建应用。 |

Snowflake Secure Data Sharing 是只读共享机制，消费者可以访问供应商更新后的数据，但不会因此获得额外的数据使用或再分发权。字段展示、衍生数据、AI 推理、存储期限和导出范围仍由供应商合同决定。

实际接入保留三种路径：

1. **Private Share / Marketplace Listing**：供应商原生结构化数据。导入数据库保持只读，在自有数据库中建 view 或标准模型。
2. **Licensed API / file / feed**：没有 Snowflake Share，或合同要求客户接收文件和数据流时使用。保存批次、版本、校验结果和失败记录。
3. **Provider MCP / API on demand**：字段发现、低频检索、供应商专有计算或 entitlement 查询。MCP 只是连接协议，不代表数据授权。

### 5.3 Snowflake 数据模型

不要把 Bloomberg、LSEG 和 MSCI 的同名字段直接 UNION 成一张宽表。Price、Total Return、Adjusted Close、Consensus EPS 和 ESG Score 等字段可能采用不同定义和调整方式。保留原始来源，再建立内部统一模型。

建议自有数据库按以下职责划分：

| Schema | 对象 | 作用 |
|---|---|---|
| SRC_* | 供应商导入的数据库和 Share | 只读保留供应商结构和原始字段 |
| LANDING | 文件、批次、接口回执和文档元数据 | 记录原始位置、哈希、供应商版本和处理状态 |
| REFERENCE | Issuer、Instrument、Listing、Currency、Entity Crosswalk | 将 Bloomberg、RIC/PermID、MSCI 等标识映射到内部 ID |
| CORE | Price、Fundamental、Estimate、Corporate Action、Risk、ESG、Portfolio Exposure | 统一类型和时间字段，保留 provider、source record 和原始口径 |
| SEMANTIC | Company、Market、Estimates、Portfolio Risk、ESG 等语义视图 | 给研究工具提供稳定业务定义 |
| RESEARCH_OPS | Research Run、Evidence、Insight、Thesis、Alert | 保存任务、证据和研究结果 |
| DOC_CATALOG | Document、Document Version、Chunk Reference | 保存文档定位和权限元数据；正文是否复制取决于合同 |

实体映射要区分公司、发行人、证券、上市地和证券类别。Ticker 不能作为唯一主键。对 ticker 更换、ADR、双重上市、公司行动、退市和证券合并，都要保留映射有效期。

金融数据至少需要区分以下时间：

- **period_end**：财务数据所属报告期结束日。
- **published_at**：市场参与者实际能够看到数据的时间。
- **as_of_time**：供应商数据对应的观察时点。
- **event_time**：事件发生的时间。
- **ingested_at**：企业接收数据的时间。
- **valid_from / valid_to**：实体映射或指标定义的有效期。

历史研究不能查询观察时点之后才发布的修订值。数值还要保留币种、单位、调整方式、交易所和财务口径。同一指标出现供应商冲突时并列保留，并记录 reconciliation 状态，不应静默覆盖。

建议用 dbt Core 管理 CORE 模型和数据测试，至少检查主键、必填字段、实体映射、币种、单位、期间完整性和源记录追溯。

### 5.4 Semantic Views 和 Agent 访问接口

Agent 不应猜物理表名和列名。为研究任务建立稳定的业务语义视图，建议先拆成：

- **Company & Instrument**：Issuer、Instrument、Listing、Industry、Corporate Action。
- **Fundamentals & Estimates**：Reported Financials、Consensus、Estimate Revision、Guidance、Valuation。
- **Market & Events**：Price、Volume、Return、Volatility、Liquidity、Filing 和 Earnings Events。
- **Portfolio & Risk**：Position、Exposure、Factor Risk、VaR、Performance Attribution。
- **ESG & Climate**：ESG Score、Controversy、Climate Metrics 和 Ratings History。

每个指标需要定义表达式、聚合粒度、币种、调整规则和不可加总的维度。Semantic View Autopilot 可以生成初稿，但生成的关系和指标仍要通过真实查询和业务校验。

首期实现中，Agent 后端建议通过 Snowflake Python Connector 调用参数化 SQL 或 Semantic Views。不要直接给 LLM 一个高权限 SQL 工具。Snowflake MCP 可用于开发接入和工具层评估；正式使用时应把审核过的业务工具包装为 MCP 或 LangChain Tool，并确保它不绕过工具白名单、权限检查和查询限制。

首批 Typed Tools 可以控制在以下范围：

| Tool | 输入 | 返回内容 |
|---|---|---|
| resolve_entity | 公司名、Ticker、ISIN、RIC、FIGI | 候选实体、映射依据、有效期和歧义状态 |
| get_company_fundamentals | issuer、指标、报告期、as-of | 数值、单位、币种、期间、来源和 Query ID |
| get_market_series | instrument、字段、时间范围 | 行情序列、币种、复权口径、来源和 Query ID |
| get_peer_comparison | 同业集合、指标、期间 | 同口径数据、缺失值和定义差异 |
| search_research_documents | 实体、主题、来源类型、日期 | 文档版本、页码、段落/表格位置和权限引用 |
| compute_financial_metrics | 结构化输入和公式定义 | 计算结果、公式版本和输入记录 |
| persist_insight | 已验证的 Finding 和 Evidence IDs | Insight ID 和审计记录 |

服务端必须限制数据对象、字段、时间跨度、返回行数、查询成本和供应商 entitlement。只读查询工具与 Insight 写入工具分开授权。每条 Snowflake 查询设置 Query Tag，保存 Query ID，并关联 research_run_id。

### 5.5 文档检索、Insight 和长任务

文档可以存放在 Snowflake Stage 或合同允许的外部存储中。Docling 负责解析，OpenSearch 可负责 BM25、向量和 Hybrid Search。每个检索片段保留 document_id、版本、来源、发布时间、页码、表格/段落位置和 entitlement 元数据。

检索前由服务端按当前用户注入权限过滤；不能先召回所有片段，再让 LLM 决定哪些内容不能使用。若合同不允许复制正文或生成 embedding，就不建立对应的外部索引。

Cortex Search Service 使用 owner’s rights。拥有 Service USAGE 权限的用户可能访问到索引所有者能够读取、但用户本身没有底层表权限的数据。因此要按 entitlement 拆分索引/服务，或实施可验证的用户级过滤，并执行越权负向测试。

Insight 不只保存生成的报告文字。至少保留：

- subject：公司、证券、组合、行业或主题。
- observation：观察到的变化和发生时间。
- baseline：比较的历史窗口、基准或既有 Thesis。
- finding：解释及其适用范围。
- supporting / counter evidence：支持证据和反向证据。
- evidence_status：证据是否充分、是否存在来源冲突。
- valid_at / generated_at：事件有效时间和生成时间。
- source_snapshot：供应商版本、Query ID、文档版本。
- entitlement_context：本次运行使用的权限范围。
- model / prompt / tool version：复现所需的执行版本。

研究任务应异步运行。应用层保存 run_id、用户、权限快照、计划、工具调用、Query ID、checkpoint、重试状态和输出引用；支持恢复、取消和幂等写入。LangGraph checkpoint 只保存工作流状态，Insight / Evidence 等业务记录仍由自己的数据表负责。

### 5.6 数据许可和访问控制

数据库权限、供应商 entitlement 和 AI 处理许可是三项不同的检查。每个供应商产品都要有 AI_USAGE_POLICY，至少覆盖：

| 维度 | 需确认的事项 |
|---|---|
| Storage / Retention | 是否允许存储、缓存和保存多久 |
| Query / Display | 哪些用户、地区和应用可查询或展示 |
| Text Extraction | 是否允许解析 PDF、transcript、表格和脚注 |
| Search / Embedding | 是否允许全文索引、向量索引和片段检索 |
| Model Inference | 是否允许把字段或文本发送给指定模型服务 |
| Derived Data | 是否允许摘要、评级、信号和衍生指标 |
| Export / Distribution | 是否允许导出 Excel / PPT 或跨团队、跨客户分发 |
| Training / Fine-tuning | 是否允许训练、微调或评估；不能从允许 inference 推断 training 权利 |
| Deletion / Expiry | 权限撤销或合同结束后，原文、索引、embedding 和产物如何处置 |

执行时同时检查 Snowflake RBAC / row access / masking policy 与供应商 entitlement。Agent 调用外部 LLM 也属于数据处理和传输，必须确认数据分类、区域、模型保留政策和合同条款。终端席位、Marketplace Share 或 API 可调用都不自动赋予 AI 使用权。

## 6. 开源项目能覆盖什么

开源项目能提供通用软件能力，不能替代数据授权、金融指标定义和机构自己的审计记录。首版不需要把所有项目都部署起来。

| 项目 | 能力 | 建议在本项目中的位置 |
|---|---|---|
| [dbt Core](https://github.com/dbt-labs/dbt-core) + dbt-snowflake | SQL 建模、增量转换、数据测试、文档和依赖管理 | 推荐用于 Snowflake CORE 层 |
| [Snowflake-Labs/mcp](https://github.com/Snowflake-Labs/mcp) | Snowflake MCP server、SQL 和 Semantic View 工具接入 | 可作为连接器和工具层实现参考；正式访问仍须使用业务工具白名单 |
| [Docling](https://github.com/docling-project/docling) | PDF、Office、HTML 和表格解析，保留文档结构 | 文档解析服务；需要保留页码、表格位置和版本 |
| [OpenSearch](https://github.com/opensearch-project/OpenSearch) | BM25、向量检索、Hybrid Search 和过滤 | 授权文档索引；小规模阶段可先使用现有检索服务 |
| [LangGraph](https://github.com/langchain-ai/langgraph) | 有状态工作流、checkpoint、恢复和流式执行 | 推荐作为 Agent 编排层；第一版用一个 Graph |
| [Langfuse](https://github.com/langfuse/langfuse) | Agent trace、Prompt 版本、token/成本和评估 | 记录每个 run 的模型、工具、检索和计算过程 |
| [OpenBB](https://github.com/openbq-org/OpenBB) | 金融数据 provider、Python API、REST 和 MCP 接口 | 需要补充公开数据源时评估；已有 Bloomberg/LSEG/MSCI 数据不必重复接入 |
| [FinRobot](https://github.com/AI4Finance-Foundation/FinRobot) | 金融研究、估值、同业比较和确定性计算范例 | 参考研究工具和计算逻辑，不直接复用整套多 Agent 应用 |
| [Wren AI](https://github.com/Canner/WrenAI) | 自定义语义模型和 Text-to-SQL | 需要跨数据平台统一语义时再评估；Snowflake 为主时先用 Semantic Views |
| [Dagster](https://github.com/dagster-io/dagster) | 数据资产和管道编排 | 当导入、dbt、文档解析形成多条依赖管道时再增加 |

建议的首版组合：

- Snowflake + dbt Core + Semantic Views：数据模型和金融语义。
- Python + FastAPI + LangGraph：Agent 服务和任务编排。
- Snowflake Python Connector：Agent 后端访问数据的主要方式。
- Postgres：任务状态和 LangGraph checkpoint。
- Docling + OpenSearch：许可允许的文档解析和检索。
- Langfuse：运行追踪和评估。

OpenBB 和 FinRobot 更适合作为参考或补充数据来源，不是必须的运行时依赖。Wren AI 和 Dagster 也不应在首版为了“架构完整”而引入。

## 7. 生产实施顺序

首期应限定为**一个明确的行业范围、一组经批准的公司数据、一个 Company Deep Research / Earnings Review 工作流**。交付公司 Brief、近几个季度的指标变化和小范围同业比较。先让分析师实际使用，并确认数字、来源、权限和报告流程达到要求，再扩大覆盖面。

### 阶段 A：数据和许可盘点

建立来源与许可登记表，列明每个供应商产品对应的 Snowflake database/share、字段、更新时间、历史覆盖、用户 entitlement，以及存储、检索、embedding、LLM inference、衍生数据和导出许可。

选定公司范围，建立内部 issuer_id / instrument_id 与 LEI、CIK、ISIN、PermID 等标识的 Crosswalk。Ticker 不能作为唯一 join key。

选取真实业务任务作为上线验收样例，覆盖供应商口径冲突、公司改名、证券变更、财报重述、币种和 fiscal period。

**阶段门槛：** 每个字段的来源、用户权限、模型处理许可及结果保存和展示范围均已确认。

### 阶段 B：建立 Snowflake 数据层

在自有数据库（例如 FIN_RESEARCH_WORKBENCH）中建立 CORE、SEMANTIC、RESEARCH_OPS 和 DOC_CATALOG。供应商 Share 保持只读。

首版 CORE 只建完成公司研究所需的 DIM_ISSUER、DIM_INSTRUMENT、ID_CROSSWALK、FACT_FUNDAMENTALS、FACT_PRICE 和 FACT_ESTIMATES。MSCI 风险和 ESG 字段只有在首个业务场景需要时才纳入。

用 dbt 建模和测试；建立 3–5 个 Semantic Views。配置独立 WH_RESEARCH_WORKBENCH、ROLE_RESEARCH_READER、ROLE_RESEARCH_WRITER 和 ROLE_DATA_BUILD。读写角色分离，研究查询使用专用 Warehouse、statement timeout、resource monitor 和 Query Tag。

完成标准：固定测试公司的关键财务指标、估计和市场数据能通过受限视图查询，口径和时间字段可解释，Query ID 可追溯。

### 阶段 C：建立 Agent 服务

采用 LangChain Deep Agents 作为 Agent Harness，负责 Supervisor、Skills、Subagents 和工具调用；需要严格顺序、审批或恢复控制的步骤再使用其底层 LangGraph 能力。可由 FastAPI 提供业务 API，Postgres 或已批准的 Checkpointer 保存运行状态。LLM 只调用已注册业务工具，不访问任意数据库表。

首期业务流程可按以下步骤配置；不要为每个步骤单独开发 Agent：

1. validate_request：检查用户、任务类型、公司范围和权限。
2. resolve_entity：解析 issuer / instrument。
3. plan_research：从已批准的指标和工具中选择研究步骤。
4. retrieve_structured：并行执行受控 Snowflake 查询。
5. compute_metrics：由 SQL / Python 计算财务变化和同业差异。
6. draft_findings：LLM 根据 Evidence Pack 组织解释和反证。
7. verify_output：核对数字、单位、期间、引用和权限。
8. persist_and_render：写入 Insight / Evidence 并返回报告。

工具至少包括 resolve_entity、get_company_fundamentals、get_market_series、get_peer_comparison、compute_financial_metrics 和 persist_insight。输出用 Pydantic / JSON Schema 固定结构，携带单位、币种、期间、来源 ID 和 Query ID。

长任务用 run_id 异步执行；API 提供状态查询或 SSE。支持取消、重试、进程重启恢复和幂等写入。Deep Agents 可采用 LangSmith Managed Agents 托管运行，也可使用 Deep Agents SDK / Agent Server 自行托管；具体选项由企业数据处理、网络、工具连接和运维要求决定。

### 阶段 D：接入文档检索

先接入公司 IR、监管披露和已有授权 transcript。Docling 解析后保存文档版本、页码、表格位置和解析器版本；仅把合同允许的内容写入 OpenSearch。每个 chunk 继承文档授权元数据，检索过滤由服务端执行。

完成标准：研究报告中的重要文本结论能回到具体文档版本和页码；越权用户无法通过搜索、摘要或邻近片段获取受限内容。

### 阶段 E：产品化和第二个场景

第一版 UI 只需公司工作区、研究任务、指标比较和 Evidence 查看。等报告结构稳定后，再增加 Excel / PowerPoint 导出。

Watchlist、Thesis Monitoring、定时研究、Portfolio Risk Insight 和多 Agent 协作放在下一阶段。不要在基础数据与证据链还未通过验收时先做自动监控。

### 生产部署与运行时序

![Financial Research Insight 生产部署：Snowflake 数据层与 Agent 应用架构](../public/diagrams/alphasense-mvp-target-architecture.svg)

*图：Snowflake 保存结构化数据和研究记录；Agent 服务通过受控工具访问数据，文档索引只处理获得授权的内容。*

[打开 生产部署架构 HTML 版本](../public/diagrams/alphasense-mvp-target-architecture.html)

![Company Deep Research 端到端时序图](../public/diagrams/alphasense-mvp-research-sequence.svg)

*图：任务经过认证、实体解析、Snowflake 查询、文档检索、确定性计算、LLM 综合和 Insight 持久化。*

[打开研究时序图 HTML 版本](../public/diagrams/alphasense-mvp-research-sequence.html)

## 8. 生产验收与运营指标

上线验收必须使用真实业务任务和固定数据版本，不以简单问答演示代替业务验收。

| 验收维度 | 检查内容 |
|---|---|
| 数据 | 覆盖率、更新延迟、历史完整度、实体映射和来源冲突 |
| 数字 | 关键数值可回到 Query ID 或确定性计算记录；币种、单位和期间正确 |
| 证据 | 事实性结论有引用，文档引用定位到版本、页码或表格 |
| 时间 | 使用正确的 period_end、published_at 和 as_of；不发生前视数据污染 |
| 权限 | 无权用户无法查询、检索、摘要或导出受限数据 |
| 可恢复性 | 任务能通过 run_id 追踪、恢复、取消和幂等重试 |
| 成本 | 记录 Snowflake credits、模型 token、检索耗时、任务总时长和人工修改比例 |

正式使用前抽查的关键数字和引用必须全部通过核对。开放问题若证据不足，应返回数据缺口或来源冲突，而不是给出推测性结论。

供应商产品评估还要把数据订阅、席位、专家访谈、API、实施服务、存储和模型调用纳入 TCO。连接器能否接入，不等于内容已经包含在软件价格或许可范围内。


## 9. 参考资料

### AlphaSense
- [AlphaSense 官方产品与平台](https://www.alpha-sense.com/)
- [What is AlphaSense?](https://www.alpha-sense.com/resources/product-articles/what-is-alphasense/)
- [Equity Research Platform](https://www.alpha-sense.com/solutions/equity-research-platform/)
- [AlphaSense 与 Tegus](https://www.alpha-sense.com/compare/alphasense-and-tegus/)
- [AlphaSense 与 Rogo 对比](https://www.alpha-sense.com/compare/alphasense-vs-rogo/)
- [AlphaSense：2026 Workflow Agents 与 AI-led Expert Calls](https://www.alpha-sense.com/press/alphasense-scales-workflow-automation-in-financial-firms-and-enterprises/)

### Snowflake 与供应商数据集成
- [Snowflake Secure Data Sharing](https://docs.snowflake.com/en/user-guide/data-sharing-intro)
- [Snowflake Semantic Views 概览](https://docs.snowflake.com/en/user-guide/views-semantic/overview)
- [Snowflake Semantic View Autopilot](https://docs.snowflake.com/en/user-guide/views-semantic/autopilot)
- [Snowflake Cortex Agents](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents)
- [Snowflake Cortex Agents Run API](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-run)
- [Snowflake：从 Cortex Analyst 迁移到 Cortex Agents，2026-08-28](https://docs.snowflake.com/en/release-notes/2026/other/2026-08-28-cortex-analyst-transition-cortex-agents)
- [Snowflake Cortex Agents Access Control](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-setup)
- [Snowflake Cortex Search：Owner's Rights 权限说明](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-search/query-cortex-search-service)
- [Snowflake Marketplace](https://docs.snowflake.com/en/collaboration/collaboration-marketplace-about)
- [LSEG：通过 Snowflake private listing 访问数据](https://developers.lseg.com/en/api-catalog/daas/DaaS/QuickStart/AccessingDaaSProducts/Snowflake)
- [LSEG and Snowflake：金融数据与 AI 工作流合作公告，2026-09-30](https://www.lseg.com/en/media-centre/press-releases/2026/lseg-snowflake-collaboration-financial-data-ai-workflows)
- [LSEG and Snowflake 产品页面](https://www.lseg.com/en/solutions/ai-finance-solutions/snowflake)
- [Bloomberg Company Fundamentals on Snowflake Marketplace](https://app.snowflake.com/marketplace/listing/GZU6Z21SA1LOC/bloomberg-company-fundamentals)
- [Bloomberg Data License](https://professional.bloomberg.com/products/data/data-license)
- [Bloomberg Data License Plus 与 Enterprise MCP](https://professional.bloomberg.com/products/data/data-license/dl-plus/)
- [Bloomberg B-PIPE Cloud Access](https://professional.bloomberg.com/products/data/data-connectivity/cloud-access/)
- [MSCI Insights Results Warehouse 产品说明](https://www.msci.com/downloads/web/msci-com/data-and-analytics/risk-management-solutions/ai-portfolio-insights/MSCI%20Insights%20Results%20Warehouse%20factsheet.pdf)
- [MSCI Connector：MCP 与 entitlement-controlled data access](https://www.msci.com/discover-msci/artificial-intelligence/msci-connector)


### 开源项目与实现文档
- [OpenBB Platform / Open Data Platform](https://github.com/openbq-org/OpenBB)
- [FinRobot：金融 Agent 与确定性计算工作流](https://github.com/AI4Finance-Foundation/FinRobot)
- [Snowflake-Labs/mcp](https://github.com/Snowflake-Labs/mcp)
- [Snowflake Python Connector](https://docs.snowflake.com/en/developer-guide/python-connector/python-connector)
- [dbt Core](https://github.com/dbt-labs/dbt-core)
- [dbt + Snowflake Quickstart](https://docs.getdbt.com/guides/snowflake)
- [Docling](https://github.com/docling-project/docling)
- [OpenSearch Hybrid Search](https://docs.opensearch.org/latest/vector-search/ai-search/hybrid-search/)
- [LangGraph 文档：概览](https://docs.langchain.com/oss/python/langgraph/overview)
- [LangGraph 文档：Checkpoint 与 Persistence](https://docs.langchain.com/oss/python/langgraph/persistence)
- [Langfuse：self-hosted tracing 与 evaluation](https://github.com/langfuse/langfuse)
- [Wren AI OSS Architecture](https://docs.getwren.ai/oss/concepts/architecture/)
- [Dagster + Snowflake Integration](https://dagster.io/integrations/dagster-snowflake)


### 竞品
- [Hebbia 产品](https://www.hebbia.com/product)
- [Hebbia：2026 AI Financial Research Platforms](https://www.hebbia.com/resources/financial-research-platforms)
- [Rogo](https://rogo.ai/)
- [Bloomberg Terminal](https://professional.bloomberg.com/products/bloomberg-terminal/)
- [Bloomberg ASKB](https://professional.bloomberg.com/products/bloomberg-terminal/ai/askb/)
- [FactSet](https://www.factset.com/)
- [S&P Capital IQ Pro](https://www.spglobal.com/market-intelligence/en/solutions/products/capital-iq-pro)
- [LSEG Workspace](https://www.lseg.com/en/data-analytics/products/workspace)
- [Quartr](https://quartr.com/)
- [Quartr API](https://quartr.com/products/quartr-api)
- [Bigdata.com：AlphaSense 与 Hebbia 替代方案比较，2026-10-16](https://bigdata.com/resources/alphasense-and-hebbia-alternatives-for-institutional-investment-research)
- [GLG](https://glginsights.com/)
- [Third Bridge](https://thirdbridge.com/)
- [AlphaSights](https://www.alphasights.com/)

**资料使用说明：** 产品功能和规模数字优先引用厂商公开资料；竞品定位参考各厂商产品页面及第三方市场分析。厂商自述不视为独立性能验证。本文没有对供应商进行统一数据集基准测试，也不对未公开的企业合同价格作推断。
