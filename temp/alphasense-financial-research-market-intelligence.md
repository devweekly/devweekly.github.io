---
title: "AlphaSense 与金融 Research & Insight 平台：产品、竞品与技术架构分析"
date: 2026-12-25
categories: [AI, Finance, Research]
tags: [AlphaSense, Financial Research, Market Intelligence, RAG, AI Agents, FinTech]
---

# AlphaSense 与金融 Research & Insight 平台：产品、竞品与技术架构分析

**研究日期：2026-12-25**

## 1. 先明确这类产品卖的是什么

AlphaSense 不应被简单归类为“金融版 ChatGPT”或“带 RAG 的搜索引擎”。它所处的市场更接近 **Financial Research、Market Intelligence 与 Knowledge Workflow** 的交叉区域：把分散在公开披露、卖方研究、专家访谈、新闻、行业资料、内部研究和结构化金融数据中的信息，变成可检索、可比较、可追溯、可持续监控的研究资产。

核心用户包括买方机构（对冲基金、资管、私募股权、风险投资）、卖方机构（投行、券商研究）、企业战略与竞争情报团队，以及咨询和交易顾问。

这类产品的价值不在于“回答一个问题”，而在于缩短完整研究链路：发现研究对象、定位原始证据、提取观点和数字、跨公司/跨时期比较、识别共识与分歧、生成 memo/model/deck，并持续监控新信息。

因此，评估产品不能只看 LLM 问答效果。数据版权与覆盖、检索质量、金融语义、证据链、工作流、权限、交付物质量和持续更新，往往比底层模型本身更能决定产品竞争力。

## 2. AlphaSense：从搜索产品走向研究工作平台

### 2.1 产品定位与内容资产

AlphaSense 成立于 2011 年。它最初解决金融和商业研究中的信息检索问题：研究人员需要在大量文件里找到少量真正有用的段落。到 2026 年，产品已经扩展到内容、金融数据、AI 分析和工作流自动化。

根据 AlphaSense 当前公开产品资料，其平台宣称覆盖 **5 亿+商业与金融文档**，客户超过 **8,000 家企业**。内容包括：

- 公司披露：SEC 及其他监管申报、年报、季报、业绩电话会、投资者日材料、新闻稿。
- 卖方研究：Wall Street Insights 汇集 1,500+ 券商及独立研究机构的研究内容。
- 专家访谈：Tegus 带来的专家访谈内容，官方页面披露 30 万+ transcript；另外还有专家电话服务和 AI-led expert calls。
- 新闻与行业内容：新闻、行业出版物、贸易期刊、监管资料、专利等。
- 私有内容：客户自己的研究报告、模型、会议纪要、内部文件和交易资料。
- 结构化金融数据：历史财务、市场一致预期、行业 KPI、估值与交易数据等。

以上规模数字来自供应商公开资料，属于厂商披露口径，不等于独立审计后的数据质量指标。实际采购时仍需验证来源覆盖、地区/行业分布、更新延迟、历史回溯能力、授权范围和可导出限制。

### 2.2 关键产品能力

| 能力 | 解决的问题 | 产品意义 |
|---|---|---|
| Enterprise Search / Generative Search | 用自然语言搜索公开、授权和内部内容 | 从关键词检索升级到问题驱动的证据发现 |
| Smart Synonyms / NLP | 理解行业术语、同义表达和上下文 | 提升金融语义检索召回率 |
| Smart Summaries | 提炼业绩电话会重点、问答和关键话题 | 把长文档阅读变成可浏览摘要 |
| Deep Research | 对公司、行业或主题执行多轮检索和综合分析 | 将搜索、阅读、归纳和写作串成研究任务 |
| Generative Grid | 对多份文档或多家公司按统一问题进行结构化比较 | 适合批量抽取、横向对比和尽调 |
| Expert Insights / Channel Checks | 获取管理层之外的客户、供应商、竞争者和专家观点 | 补充公开披露无法覆盖的一手信息 |
| Financial Data | 提供财务、估值、KPI、预期和交易数据 | 将定性研究与定量分析放在同一工作流 |
| Monitoring / Alerts | 跟踪公司、主题、关键词和事件 | 从被动搜索转向持续情报监控 |
| Workspaces / Internal Content | 组织团队研究、内部知识和项目材料 | 让研究结果留在组织内部并可复用 |
| Excel / PowerPoint | 把研究结果带入模型和演示文稿 | 从“回答问题”进入真实工作交付 |
| Workflow Agents / SuperAnalyst | 执行周期性或多步骤研究任务 | 将个人研究流程转成可重复自动化 |

AlphaSense 在 2024 年与 Tegus 合并，强化专家访谈和私有市场研究内容；此前收购 Sentieo、BamSEC 等产品/能力，也体现其路线并非只依赖模型，而是通过内容、检索和分析工具逐步扩大平台边界。

### 2.3 2026 年的变化：AI 从 Copilot 走向 Workflow Agent

AlphaSense 的产品叙事已经从“搜索并总结文档”向“完成研究任务”移动。公开资料中可以看到：

- Deep Research：围绕研究问题进行多轮搜索、筛选、阅读和综合。
- Generative Grid：将相同研究问题应用到多份文档或多个公司，输出可比较结果。
- 自定义与预置 Workflow Agents：公司概览、业绩准备、竞争对手分析、行业更新等任务可以复用或定时执行。
- SuperAnalyst：在平台内操作数据、研究工具和工作区，并生成 Excel、PowerPoint 等交付物。
- AI-led Expert Calls：把专家访谈的部分流程自动化，扩大一手信息采集能力。
- Excel / PowerPoint 工作流：减少研究结果从 AI 界面复制到模型和演示文稿的摩擦。

这说明产品竞争已经不再是“谁的 Chatbot 更聪明”，而是“谁能把研究任务可靠地执行完，并让结果进入用户现有的工作系统”。

## 3. 竞品不是一个类别：按竞争位置划分

把所有竞品放在一张“AI Research 工具排行榜”里会产生误导。市场上至少存在五种不同的产品形态。

### 3.1 直接竞争：金融研究与企业情报平台

| 产品 | 核心定位 | 相对优势 | 主要评估点 |
|---|---|---|---|
| [AlphaSense](https://www.alpha-sense.com/) | 内容库 + 金融数据 + AI Research + 工作流 | 卖方研究、专家访谈、公开与私有内容结合 | 数据许可范围、检索质量、交付物可用性 |
| [Hebbia](https://www.hebbia.com/) | 大规模文档分析与机构知识工作台 | Matrix 面向多文档/多公司结构化分析；Max 生成报告、模型和演示材料 | VDR/内部文档处理、跨文档推理、流程复用和定制成本 |
| [Bloomberg Terminal / ASKB](https://professional.bloomberg.com/products/bloomberg-terminal/ai/askb/) | 金融市场数据、新闻、研究、分析与交易工作台 | 市场数据、跨资产分析、Bloomberg Intelligence、行业网络和既有终端工作流 | AI 与 Terminal 数据/权限的结合程度，外部工作流开放性 |
| [FactSet](https://www.factset.com/) | 金融数据、分析、研究与投资工作流 | 结构化金融数据、组合/公司分析、数据/API 集成 | AI 助手能否深入用户已有数据、模型和研究流程 |
| [S&P Capital IQ Pro](https://www.spglobal.com/market-intelligence/en/solutions/products/capital-iq-pro) | 公司、市场、交易和金融数据平台 | 公司财务、估值、信用、交易和私募市场数据 | 数据覆盖、字段定义、历史一致性、Excel/API 使用体验 |
| [LSEG Workspace](https://www.lseg.com/en/data-analytics/products/workspace) | 市场数据、新闻、研究和分析终端 | Reuters 新闻、市场数据、分析师研究和多资产覆盖 | 数据授权、实时性、与客户系统集成 |
| [Quartr](https://quartr.com/) | 上市公司一手 IR 数据与 AI Research | 业绩电话会、演示材料、监管文件、会议内容；Pro 与 API/MCP 两种产品路径 | 一手数据完整性、全球覆盖、API 时效和授权边界 |

**关键区别：** AlphaSense 强调跨来源的研究内容聚合和研究工作流；Bloomberg、FactSet、S&P、LSEG 更接近长期积累的金融数据与终端体系；Hebbia 更偏向把机构自己的大量文件转化为可分析的工作空间；Quartr 则把上市公司一手 IR 内容做成面向研究人员和 AI 系统的数据层。

### 3.2 AI 金融工作流：Rogo

[Rogo](https://rogo.ai/) 的定位不是另一个 Bloomberg，也不完全是 AlphaSense 的内容库替代品。它重点面向金融机构工作流程自动化，尤其是投行、私募和资管任务。

公开产品资料强调数百种金融工作流 Agent、连接机构已有系统/数据/知识、生成 Excel/PowerPoint/备忘录、将机构内部偏好和知识转成可治理上下文，以及通过 Forward Deployed Bankers 等方式帮助客户落地。

Rogo 与 AlphaSense 的核心差异：

- AlphaSense 更强调自己提供的研究内容、数据和检索基础设施。
- Rogo 更强调利用机构已经购买或拥有的数据，自动执行金融专业工作流。
- AlphaSense 的竞争壁垒更多来自内容授权、索引和金融研究工作台。
- Rogo 的竞争壁垒更多来自金融工作流、机构集成、交付物和实施能力。

采购时要确认：第三方数据是否包含在软件价格中，还是必须由客户另外持有 FactSet、Capital IQ、PitchBook、Preqin 或专家网络授权。连接器存在，不代表数据许可也随之转移。

### 3.3 专家网络：GLG、Third Bridge、AlphaSights

专家网络与 AI Research 平台存在交集，但不是同一种产品。

| 产品 | 核心价值 | 与 AI Research 的关系 |
|---|---|---|
| [GLG](https://glginsights.com/) | 专家匹配、专家咨询和研究服务 | 提供非公开市场的一手观点和专家访问 |
| [Third Bridge](https://thirdbridge.com/) | 专家访谈、行业研究和访谈内容库 | 将访谈沉淀为可搜索、可复用的研究材料 |
| [AlphaSights](https://www.alphasights.com/) | 专家网络与定制化专家研究 | 通过专家访问补充市场信息和验证假设 |

AlphaSense 通过 Tegus 和专家访谈服务把部分专家网络能力纳入自己的平台。这个方向有价值，但也意味着更高的合规要求：专家身份、访谈筛选、MNPI 风险、录音与 transcript 权限、用途限制和审计记录都必须成为产品能力，而不是事后补充的免责声明。

### 3.4 数据/API 层：Bigdata.com、Quartr API、金融数据提供商

另一类竞品不要求用户把所有工作迁入一个新的研究界面，而是把金融内容、实体关系和检索能力作为 API 或 MCP 提供给客户自己的 Agent。

- [Bigdata.com](https://bigdata.com/)：强调金融内容搜索、实体关联、时间点检索和可追溯结果，适合构建自己的研究助手。
- [Quartr API](https://quartr.com/products/quartr-api)：面向投资专业人士、研究平台和金融 AI，提供结构化 IR 数据。
- [OpenBB](https://openbb.co/)：开发者和机构可用的金融数据与分析平台，适合组合多种数据源和自建研究应用。

这类产品的优势是降低对单一 UI 和单一 Agent 的依赖；代价是客户必须自己负责用户体验、工作流、权限、评估、监控和交付物生成。

## 4. 竞品能力矩阵：不要把“有 AI”当成同一种能力

| 能力维度 | AlphaSense | Hebbia | Rogo | Bloomberg | Quartr |
|---|---|---|---|---|---|
| 专有研究内容库 | 强：卖方研究、专家访谈等 | 依赖自有/客户/合作数据 | 主要连接客户已有授权数据 | 强：市场数据、新闻、研究 | 强：上市公司一手 IR 内容 |
| 内部文档分析 | 支持 | 核心能力 | 核心工作流之一 | 支持客户文件与工作表 | 非核心 |
| 跨文档结构化比较 | Generative Grid | Matrix | Agent/工作流 | 数据与研究分析 | 围绕 IR 数据的检索和分析 |
| 金融专业工作流 | 强 | 强，尤其尽调和文档任务 | 强，尤其投行交付物 | 强，尤其市场数据与终端 | 聚焦公司研究 |
| 研究 Agent | Deep Research / Workflow Agents / SuperAnalyst | Skills & Agents | 金融 Agents | ASKB | AI Research / MCP |
| Excel / PPT 交付 | 原生集成 | 可生成交付物 | 核心能力 | Terminal 工作流集成 | API/MCP 供其他工具使用 |
| 主要壁垒 | 内容授权 + 金融检索 + 工作流 | 文档推理 + 机构知识流程 | 金融工作流 + 企业部署 | 数据、终端、网络和市场基础设施 | 一手 IR 数据覆盖与结构化 |

矩阵是产品定位层面的定性比较，不代表同一测试集上的准确率排名。厂商公开页面中的客户数、文档数、准确率和效率提升数字也不能直接横向比较。

## 5. 技术架构：真正困难的部分在哪里

一个可用的 Financial Research Insight 产品，至少需要六层能力。

![AlphaSense-style Financial Research Insight 整体架构](../public/diagrams/alphasense-financial-research-architecture.svg)

*图：自建 Research Insight 的逻辑边界，覆盖内容源、数据基础、研究运行时、交付与横向治理。该图是参考设计，不代表 AlphaSense 未公开的内部实现。*

[打开 diagram-design HTML 版本](../public/diagrams/alphasense-financial-research-architecture.html)

### 5.1 数据接入与授权层

来源包括公开数据（SEC EDGAR、公司 IR 网站、监管公告、新闻稿、交易所公告）、授权内容（卖方研究、新闻订阅、行业研究、专家访谈、市场数据）、机构内部资料（研究报告、模型、会议纪要、CRM、邮件、数据室）和结构化数据（财报、估值、价格、预期、交易、行业 KPI、宏观数据）。

**数据接入不是简单的爬虫问题。** 每条数据至少需要记录来源、发布时间、采集时间、许可类型、允许用途、地域限制、用户/租户权限、保留期限和可否用于模型训练。对授权内容，必须确保产品只向具有相应许可的用户开放。

建议把 entitlement 作为独立服务设计，而不是把权限逻辑散落在搜索和 Agent 代码里。

### 5.2 文档解析与金融语义层

普通文档解析只解决文本提取，金融研究还需要：

- PDF、HTML、DOCX、XLSX、PPTX、表格、图表和脚注解析。
- 文档结构识别：章节、表格、脚注、图表、问答发言人、页码。
- 实体解析：公司、证券、子公司、产品、人物、供应商、客户、行业。
- 指标语义：Revenue、ARR、Bookings、Backlog、Net Retention、同店销售等。
- 时间语义：财年、季度、自然年、报告期、事件时间和数据可得时间。
- 数值规范化：币种、单位、比例、会计口径、调整项和同比/环比。
- 观点识别：管理层表述、分析师问题、专家观点、第三方估计和事实数据。

例如，检索“某公司的客户流失是否在恶化”，不能只搜索 churn。系统需要知道 NRR、GRR、客户续约率、客户流失率、客户数变化和管理层对需求的描述之间的关联，同时保留不同指标口径的区别。

### 5.3 混合检索与证据层

建议采用组合检索，而不是只依赖向量数据库：

1. 关键词/BM25：精确匹配公司名、指标名、产品名、数字和术语。
2. 向量检索：语义相近但措辞不同的内容。
3. 元数据过滤：公司、行业、来源类型、日期、地区、文档权限。
4. 实体关系扩展：公司—产品—客户—供应商—竞争者。
5. 时间过滤与 point-in-time 查询：避免用后来披露的信息回答过去时点的问题。
6. Reranking：按问题、来源质量、时间和相关性重新排序。
7. Evidence Pack：把命中的段落、表格单元格、文档位置、来源信息和权限状态打包给下游模型。

金融产品最重要的不是“生成一个看起来合理的答案”，而是能把答案中的每个事实定位回原始证据。引用必须指向可打开的具体文档和位置，不能只给一个文档标题。

### 5.4 分析与 Agent 层

推荐把研究任务拆成可审计的步骤，而不是让一个 Agent 自由发挥：

- Planner：把研究问题拆成可执行子问题。
- Retriever：从授权来源检索证据。
- Extractor：按结构化 schema 提取数字、观点和引用。
- Comparator：比较公司、时期、来源或观点差异。
- Analyst：形成假设、解释和风险判断。
- Verifier：检查证据是否支持结论、数字口径是否一致、引用是否有效。
- Writer：生成 memo、报告、Excel 或 PPT。
- Monitor：订阅事件，检测新证据并触发增量研究。

每一步都应保留输入、输出、模型/提示版本、数据快照、证据引用和执行状态。对于无法确认的内容，输出应允许明确标记为“未找到证据”“来源冲突”或“需要人工判断”，而不是强制生成结论。

### 5.5 金融分析与计算层

LLM 不应该成为财务计算的唯一执行引擎。

- 财务比率、估值、增长率、同比/环比、汇率换算由确定性代码计算。
- Excel 模型需要保留公式、单元格依赖和输入来源。
- 对财务指标建立统一口径和映射，但保留原始字段与调整记录。
- 预测和情景分析要区分历史事实、管理层指引、分析师一致预期和模型假设。
- 重要计算应有可复算的输入、公式和输出。

LLM 更适合解释、归纳、识别异常、提出假设和组织研究过程；它不应该在没有结构化数据和计算校验的情况下直接“心算”财务模型。

### 5.6 企业治理与安全层

企业级产品至少要有租户隔离、RBAC/ABAC、来源系统权限继承、文档级与段落级权限过滤、数据授权审计、Prompt injection 防护、引用追溯、模型版本记录、数据保留/删除、区域部署、加密、BYOK、Agent 工具调用白名单、预算/时限、幂等和失败恢复。专家访谈还需覆盖合规筛查、MNPI 识别和访问记录。

## 6. 自建类似产品：应该从哪里开始

不建议一开始就试图复制 AlphaSense 的 5 亿文档库。真正昂贵的部分不只是计算资源，而是数据授权、内容覆盖、持续更新和长期积累的金融语义。

更现实的路线是选定一个研究场景和一组合法可用的数据源。

### 6.1 MVP 的边界

可以先做一个面向上市公司的 Research Insight：

- 覆盖 100–500 家目标公司。
- 接入 SEC/监管披露、公司 IR 材料、业绩电话会 transcript、公开新闻。
- 支持公司/行业/主题检索。
- 自动生成带引用的 Company Brief、Earnings Review、Peer Comparison。
- 支持对比同一指标在多个季度的变化。
- 对指定公司和主题设置事件监控。
- 提供 API/MCP，让用户自己的 Agent 能调用检索和研究结果。

第一阶段不要采购昂贵的卖方研究和专家网络内容，也不要把“数据源数量”作为 MVP 成功指标。

### 6.2 推荐的技术选型

| 层次 | 可选实现 | 说明 |
|---|---|---|
| 数据采集 | SEC API/EDGAR、IR 网站、授权数据 API、新闻供应商 | 先从来源稳定、许可清晰的数据开始 |
| 原始存储 | S3 / MinIO / 对象存储 | 保存原文和版本，不要只保留切片 |
| 结构化数据 | PostgreSQL / DuckDB | 财务数据、实体映射、任务元数据和分析结果 |
| 搜索 | OpenSearch / Elasticsearch | BM25、过滤、聚合和关键词分析 |
| 向量检索 | pgvector / OpenSearch vector / Qdrant | 语义召回；不应取代关键词检索 |
| 文档解析 | Unstructured、Docling、Apache Tika、专用 PDF/表格解析 | 保留页码、表格、段落和结构 |
| 实体/关系 | PostgreSQL 关系表起步，必要时再引入图数据库 | 先验证关系查询是否成为瓶颈 |
| 模型 | 商业 LLM API + 可替换开源模型 | 模型路由、结构化输出和评估集比单一模型品牌重要 |
| Agent | 自建可观测工作流或 LangGraph 等框架 | 长任务要有 checkpoint、重试和审计 |
| 交付 | Web UI、Excel/PPT 导出、API/MCP | 从第一个场景开始就保留机器可读输出 |

### 6.3 一条可落地的研究流水线

![Financial Research Insight 从问题规划、授权检索到证据验证和交付的主线流程](../public/diagrams/alphasense-financial-research-flow.svg)

*图：证据充分时进入交付；证据不足时定向补证并重新检索；监控到新披露时作为异步事件触发同一研究链路。*

[打开 diagram-design HTML 版本](../public/diagrams/alphasense-financial-research-flow.html)

这个架构里有两个关键边界：

- **数据与证据层独立于 Agent。** 更换模型或 Agent 框架，不应导致内容、权限和引用机制重写。
- **计算与语言生成分离。** 数字计算由确定性服务负责，LLM 负责分析与表达。

### 6.4 真正值得投入的差异化能力

如果没有 AlphaSense 级别的数据授权预算，不要把竞争策略定成“做一个更便宜的 AlphaSense”。可以选择一个窄但有深度的切入点：

1. **Point-in-time Research**：严格还原某个历史时点投资者能够看到的信息，避免前视偏差。
2. **Evidence-first Research**：每个结论都绑定原始证据、页码/单元格、来源时间和口径。
3. **Thesis Monitoring**：把投资假设转成可监控的指标、事件和反证条件，而不只是关键词提醒。
4. **Cross-company KPI Intelligence**：对特定行业的非标准化 KPI 建立定义、映射和历史序列。
5. **Research Memory**：积累机构过去的判断、证据、反例和最终结果，让下一次研究可以复用。
6. **Portable Research API**：让用户在自己的 Agent、数据平台和工作台中使用研究能力，而不是强迫所有人迁移到新 UI。


### 6.5 如果数据已经在 Snowflake：产品应该怎样拆分

假设 MSCI、Bloomberg、LSEG 等金融数据和研究文档已经采购，且主要数据已经进入 Snowflake，产品路线就不应该从重新建设数据采集平台开始。最值得投入的部分是把这些资产变成一个有统一语义、可追溯、能执行多步骤研究任务的 Insight 产品。

建议把系统拆成三个相互独立的平面：

| 平面 | 主要职责 | 核心资产 |
|---|---|---|
| Snowflake Data Plane | 保存供应商数据、内部数据、文档及标准化分析结果；提供受治理的 SQL 与检索入口 | Provider shares、文档库、实体主数据、历史快照、Semantic Views、数据血缘 |
| Research / Agent Plane | 规划研究任务，调用受约束的数据工具，完成检索、计算、比较、反证和验证 | Agent runtime、tool registry、任务状态、证据包、评估集 |
| Product / Control Plane | 用户身份、数据和内容权限、研究工作区、订阅监控、报告与审计 | SSO、Entitlement service、Workspace、Insight ledger、Alerts、审计日志 |

Snowflake 是金融数据和计算的主要事实来源；Agent 不应该拥有一个可以随意读取所有表、随意生成 SQL 的超级身份。Agent runtime 可以部署在 Snowflake 外部，由企业自己的应用服务承载，再通过用户身份、受限 Snowflake Role 和经过审核的工具访问数据。这样既能使用已有的 LLM 服务，也不会把整个产品锁定在某个 Snowflake AI 功能或某个模型厂商上。 在 Cortex AI 未获批、区域不可用或账户策略不允许启用的环境中，外置 Agent 路线仍然完整可用；Cortex Agents / Cortex Search 应作为可替换的 Snowflake-native adapter，而不是产品启动的前置条件。若未来启用 Cortex，Snowflake 在 2026 年 8 月建议把独立 Cortex Analyst 的编排入口迁移到 Cortex Agents，已有 Semantic Views 和 verified queries 可以沿用。

![Snowflake-first Financial Research Insight 参考架构](../public/diagrams/snowflake-financial-research-target-architecture.svg)

*图：以 Snowflake 为金融数据平面，以独立 Agent 应用承载研究编排、权限检查和交付；供应商 MCP 仅作为合同允许时的补充接入路径。该图是本文建议的目标架构，不是任一供应商未公开的内部实现。*

[打开 diagram-design HTML 版本](../public/diagrams/snowflake-financial-research-target-architecture.html)

### 6.6 先复用供应商的数据交付方式，不要统一成一种 ETL

MSCI、Bloomberg 和 LSEG 的数据产品不是同一种东西。数据集的类型、更新频率、字段定义、历史覆盖和授权方式都不同。应先盘点每个采购合同对应的数据产品，再选择接入路径。

| 供应商 | 已公开的 Snowflake / AI 接入方式 | 在产品中的建议用法 |
|---|---|---|
| LSEG | LSEG DataScope Warehouse 等产品可通过 Snowflake private listing 直接共享；LSEG 的 Snowflake 产品页列出 Quantitative Analytics、Historical Fixed Income Analytics、ESG、Lipper 等数据产品，具体可用性因区域而异。2026 年 9 月 30 日，双方又宣布扩大五年合作 | 对已经通过 private listing 提供的数据，优先在 Snowflake 中直接查询供应商共享数据库；在本地 Conformed 层做实体映射、跨源对比和自有指标，不要把原始供应商表改造成自有标准表 |
| Bloomberg | Snowflake Marketplace 已有 Company Fundamentals、MiFIR Transparency 等产品示例，部分交付方式为 Bloomberg Snowflake Private Share；Data License Plus 还提供 Cloud Data Sharing 和 Bloomberg Enterprise MCP | 结构化财务、参考数据和许可范围内的历史数据优先通过 Snowflake share 使用；需要字段发现、证券宇宙定位或实时/托管检索时，评估 Enterprise MCP；实时行情流与研究分析数据仓库应分开设计 |
| MSCI | MSCI Insights Results Warehouse 提供预建 Snowflake 数据模型，覆盖风险、因子、表现归因、ESG、气候、流动性等分析结果，并由 MSCI 管理计算结果的 ETL；MSCI Connector 则通过 MCP 提供受 entitlement 控制的数据访问和来源追溯 | 已进入 Results Warehouse 的数据直接在 Snowflake 中分析；没有必要为了 Agent 再复制一份。对只适合按需调用、或没有 Snowflake 表交付的 MSCI 能力，评估 MSCI Connector，但要确认本产品的用户身份、合同和输出用途能否沿用对应 entitlement |

这里有一个重要的实现边界：Snowflake Secure Data Sharing 是只读的数据共享机制，数据不会复制到消费者账户；供应商更新共享对象后，消费者可以看到新数据。它解决的是技术交付和数据访问，不会自动扩大 Bloomberg、LSEG 或 MSCI 合同授予的使用权。供应商的字段、衍生数据、可存储时间、展示对象、AI 推理用途和再分发权限仍然由对应订单和许可条款决定。

因此，供应商接入层应保留三种模式，而不是强行统一：

1. **Private Share / Marketplace Listing**：优先用于供应商原生结构化数据。导入数据库按只读源处理，不在里面直接改表；在自有 Database / Schema 中建立 view、动态表或受合同允许的衍生数据。
2. **Licensed file / API / feed ingestion**：用于供应商没有 Snowflake share，或合同要求由客户接收文件和数据流的场景。保留原始文件、字段和供应商版本，记录每次刷新和失败重试。
3. **Provider MCP / API on demand**：用于字段发现、低频检索、专有计算结果或供应商管理的 entitlement 查询。MCP 是工具连接协议，不是授权本身；应使用供应商支持的认证上下文，不能把一个共享服务账号当成所有用户的授权替代品。

Bloomberg 的 B-PIPE Cloud 属于实时市场数据交付能力，适合为需要实时行情的应用提供数据流；这不等于所有实时行情都应该先进入批量研究 Agent。面向研究和 Insight 的历史分析可以在 Snowflake 中运行，低延迟行情分发、交易执行和实时风控则应有独立的数据通道与 SLA。

### 6.7 在 Snowflake 中建立统一金融模型，但保留供应商原始语义

不要把 Bloomberg、LSEG 和 MSCI 的字段简单 UNION 成一张“大金融宽表”。同名字段的定义、调整方式、时间口径和覆盖范围未必相同。例如 Price、Total Return、Adjusted Close、Consensus EPS、Issuer ESG Score 或 Factor Exposure，都可能在不同供应商和产品间存在口径差异。

建议将数据库按职责拆分，供应商源表保持独立：

| 数据域 | 典型对象 | 设计要求 |
|---|---|---|
| `SRC_BLOOMBERG` / `SRC_LSEG` / `SRC_MSCI` | 原始共享数据库、供应商数据集、源字段字典 | 只读保留；不覆盖源值，不丢失源记录 ID 和数据版本 |
| `LANDING` | 文件、文档元数据、导入批次、接口回执 | 记录原始文件位置、哈希、供应商、采集时间和处理状态 |
| `REFERENCE` | Issuer、Security、Instrument、Exchange、Currency、Entity Crosswalk | 把 Bloomberg、RIC / PermID、MSCI 等供应商标识映射到内部统一 ID，并保留映射有效期和置信状态 |
| `CONFORMED` | Price、Fundamental、Estimate、Corporate Action、Risk、ESG、Portfolio Exposure、Document | 统一类型、单位和时间字段；保留 provider、dataset、source record、原始字段和来源口径 |
| `SEMANTIC` | Company Research、Market & Estimates、Portfolio Risk、ESG / Climate 等语义视图 | 定义业务指标、维度、关系、聚合规则和可验证查询 |
| `INSIGHT` | Research Run、Finding、Evidence、Thesis、Alert、Feedback | 保存研究结果和依据，不只保存一段自然语言回答 |
| `GOVERNANCE` | Source License、AI Usage Policy、Entitlement、Retention、Access Audit | 把数据使用许可和用户访问范围作为可检查的元数据 |

跨供应商对齐最重要的是实体和时间。公司、证券、发行人、上市地和证券类别必须有不同的实体类型；Ticker 不能作为唯一主键。应维护供应商标识到内部 `issuer_id`、`instrument_id` 的有效期映射，处理 ticker 更换、证券合并、ADR、双重上市、退市和公司行动。不要因为两个供应商对某个证券给出相似代码，就默认它们是同一个 Instrument。

所有关键数据都应保留多重时间含义。建议至少有 `event_time`（事件何时发生）、`published_at`（市场何时能够看到）、`as_of_time`（供应商数据对应的时点）、`ingested_at`（企业何时接收），必要时再加 `valid_from / valid_to`。研究“截至 2025 年 3 月 31 日，市场当时知道什么”时，不能查询到 2025 年 4 月才发布的修订值。历史研究、回测、事件分析和合规审计都需要 point-in-time 语义。

数值字段也不能只保留一个 `value`。对于市场数据，至少明确价格类型、交易时段、币种、单位、调整方式、交易所和时间戳；对财报和估计数据，应明确报告期、财年口径、GAAP / adjusted、原始披露值或标准化值、币种和供应商定义。相同指标出现供应商冲突时，应保留并列值和 reconciliation status，不能静默用一个供应商覆盖另一个。

### 6.8 Semantic Views 是 Agent 的金融语义接口，不是整套数据模型

Agent 需要回答的是“这家公司的净债务和企业价值如何变化”“过去四季市场一致预期下修了多少”“组合的主动因子风险发生了什么变化”，而不是猜测 `BBG_DATA.FUNDAMENTALS.FA_XXX` 这类物理表和列名。

因此，应该在 Snowflake 的 Semantic Views 或自有的语义 API 上，为研究任务定义稳定的业务概念。Snowflake Semantic Views 可以在数据库 Schema 中定义 logical tables、facts、dimensions、metrics 及它们之间的关系，并能用于 Cortex Agents 或直接 SQL 查询。建议按研究域划分多个语义视图，而不是把所有产品数据塞进一个超级语义模型：

- **Company & Instrument**：Issuer、Instrument、Listing、Industry、Corporate Action、Security Identifier。
- **Fundamentals & Estimates**：Reported Financials、Consensus、Estimate Revision、Guidance、Valuation。
- **Market & Events**：Price、Volume、Return、Volatility、Liquidity、News / Filing / Earnings Events。
- **Portfolio & Risk**：Position、Exposure、Factor Risk、VaR、Stress Scenario、Performance Attribution。
- **ESG & Climate**：ESG Scores、Controversies、Climate Metrics、Ratings History。

每个重要指标都要写清楚定义、SQL 表达式、聚合粒度、非可加总维度、币种和调整规则。比如 `total_return` 不能在不说明股息和公司行动处理的情况下与 `price_return` 混用；`net_debt`、`enterprise_value`、`consensus_estimate` 也不能只凭字段名判断定义。Semantic View Autopilot 可以帮助生成初稿，但自动生成关系和指标之后仍要用真实查询、边界案例和业务专家确认；把人工确认过的 SQL 作为 verified query 或测试样例维护。

### 6.9 Agent 应调用受约束的研究工具，不直接获得整个 Snowflake

推荐在产品服务端提供类型明确、权限受控的工具。模型负责规划和综合，工具负责从 Snowflake 读取有定义的数据、执行确定性计算或定位证据。

| Tool | 输入范围 | 典型动作 |
|---|---|---|
| `resolve_entity` | 公司名、Ticker、ISIN、RIC、FIGI 等 | 返回候选实体、映射依据和有效期，不确定时要求消歧 |
| `get_company_profile` | `issuer_id`、时点 | 查询公司、上市、行业、证券和公司行动 |
| `get_fundamentals` | `issuer_id`、报表期、财务口径 | 查询财报、标准化指标和历史变化 |
| `get_market_series` | `instrument_id`、字段、时间段、供应商 | 获取历史行情、成交量、收益、波动和市场基准 |
| `get_estimate_history` | `issuer_id`、指标、期间 | 分析 consensus、revision、分歧和发布时间 |
| `get_risk_esg` | 组合 / 发行人 / 时点 | 查询 MSCI 因子风险、归因、ESG、气候和流动性结果 |
| `search_research_documents` | 实体、主题、来源类型、日期、权限 | 查找研报、transcript、filing、专家访谈和内部文件 |
| `compute_peer_comparison` | 同业集合、指标、期间、口径 | 用确定性 SQL 计算横向比较并返回缺失值和口径说明 |
| `compute_risk_or_return` | 组合、基准、时间窗、模型版本 | 执行可复算的收益、风险、归因或情景计算 |
| `persist_insight` / `subscribe_thesis` | 经过验证的 Finding / Thesis | 保存研究结果、证据和后续监控条件 |

每个工具都应限制数据库对象、字段、时间跨度、行数和查询成本；SQL 由模板、Semantic View 或受控 Query API 生成，禁止把模型产生的任意 SQL 直接拼接后用宽权限执行。只读研究工具和写入 Insight / Alert 的工具要分开授权。对查询设置独立 Warehouse、Query Tag、超时和 Resource Monitor，避免一个 Agent 的长查询挤占 BI 和生产 ELT 资源。

文档检索也要有独立工具。原始 PDF、HTML、DOCX、XLSX、transcript 和研究报告可以存放在 Snowflake Stage / 表中，解析后保存 document、page、table、chunk、speaker、published_at、source URL 和许可元数据。检索结果必须能回到原始文档、页码或表格单元格。若账户允许 Cortex Search，可使用其混合检索能力；若 Cortex AI 不可用，则由独立 Retrieval Service 调用 Snowflake 查询接口，再按许可选择应用内检索或受控的外部索引。原文仍以 Snowflake 为 source of truth；是否可以把文本、片段或 embedding 复制到外部搜索系统，必须由对应数据许可决定。

有一项容易忽略的 Snowflake 权限问题：Cortex Search Service 使用 owner’s rights。拥有该 Service `USAGE` 权限的用户，可能查询到 Service 所有者索引的内容，即使该用户对底层表没有相同的读取权限。因此不能只给文档索引建一个高权限 Service，再把 `USAGE` 授予所有员工；必须按数据许可与用户范围拆分索引/服务，或者在检索入口做严格的用户权限过滤，并针对越权用户做负面测试。

### 6.10 Agent 工作流：把 Insight 当成可持续维护的数据产品

建议先用一个主 Agent 负责规划和协调，再通过工具执行各项研究动作。只有在不同来源的分析确实可以独立并行、且结果需要相互挑战时，才拆成专门的 document analyst、fundamental analyst、market / quant analyst 或 risk / ESG analyst。过早设计大量 Agent 会增加成本、状态同步和结果协调难度。

以“某公司增长减速是否正在恶化”为例，Agent 收到问题后先确定公司、期间、同行、使用哪些财务口径和允许访问的数据产品。随后从财报、estimate revision、市场价格、业绩电话会和卖方研究中取证。SQL / Python 工具计算增长、利润率、估计变化、异常收益和同行分布；文档工具定位管理层解释、分析师分歧和相反证据。验证阶段检查时间是否一致、财务口径是否相同、每个数字是否能复算、每项陈述是否有可追溯引用。只有证据足够时才生成 Finding；否则输出数据缺口、冲突来源或需要继续调查的问题。

一个 Insight 不应只是 LLM 的回答文本。建议至少保存以下字段：

| 字段 | 内容 |
|---|---|
| `subject_id` / `scope` | 公司、证券、投资组合、行业或主题 |
| `observation` | 观察到了什么变化，何时发生 |
| `change_vs_baseline` | 相对于哪个历史窗口、基准或先前 Thesis 的变化 |
| `why_it_matters` | 对收入、盈利、估值、风险、流动性或组合暴露的潜在影响 |
| `supporting_evidence` | 来源、文档位置、表字段、查询 ID、数据时点和原文引用 |
| `counter_evidence` | 与当前解释冲突的数字、观点或替代解释 |
| `confidence` / `evidence_status` | 证据充分性、数据完整度和模型置信度，三者分开记录 |
| `valid_at` / `generated_at` | 事件有效时间与系统生成时间 |
| `source_snapshot` | 使用的数据快照、供应商版本、SQL / tool / prompt / model 版本 |
| `entitlement_context` | 该次研究允许使用的数据产品、用户权限和输出范围 |

这套记录构成 Research Memory。后续 Agent 不只搜索新文档，还能知道团队之前为什么形成某个判断、当时使用了哪些数据、哪些反证尚未解决，以及新证据是否改变了原来的 Thesis。对监控任务，保存触发条件、基准状态、上次计算结果和去重键，只在新信息足以改变已有判断时生成新 Insight，避免重复推送同一条新闻。

长研究任务不应占用一个 HTTP 请求直到完成。应用层需要持久化 `run_id`、状态、用户、权限上下文、计划、工具调用、Snowflake Query ID、checkpoint、错误、重试次数和输出引用；支持排队、恢复、取消和幂等。若使用 Snowflake Cortex Agents，其 REST API 默认同步请求超时为 15 分钟，使用 threads 的 background run 可以异步执行，最长 6 小时；这对单次 Snowflake Agent run 有帮助，但不替代企业应用自己的长期任务状态、通知、重试和审计机制。

### 6.11 数据许可和访问控制必须成为运行时的一部分

“数据已经采购，并且已经落在 Snowflake 中”不等于“所有员工都可以把数据交给任意 LLM，总结后再转发给任意人”。数据库访问权限、供应商 entitlement 和 AI 处理许可是三个不同的判断。

每个供应商数据产品、字段集和文档来源都要建立 `AI_USAGE_POLICY` 记录。不能只记录“用户有无权限”，还要把可执行用途拆开：

| 许可维度 | 需要确认的问题 |
|---|---|
| Storage / Retention | 能否在 Snowflake、Stage、Cache 中存储？允许保存多久？ |
| Query / Display | 哪些用户、地区、账户和应用可以查询或展示原始字段？ |
| Text extraction | 能否解析 PDF、transcript、表格和脚注？ |
| Search / Embedding | 能否建立全文索引、向量索引和检索片段？ |
| Model inference | 是否允许把字段、文本片段或统计结果发送给指定模型服务？哪些区域和模型供应商可用？ |
| Summarization / Derived data | 是否允许生成摘要、比较、评级、信号和衍生指标？衍生物是否仍属于受许可内容？ |
| Export / Distribution | 能否导出 Excel / PPT、向内部其他团队展示，或向客户、合作伙伴再分发？ |
| Training / Fine-tuning | 是否允许用于模型训练、微调或评估集？不能从“允许 inference”推断为“允许 training”。 |
| Deletion / Expiry | 合同结束、用户 entitlement 取消或供应商撤销权限后，原文、索引、embedding、缓存和已生成产物如何处置？ |

对于未在合同中明确允许的用途，默认拒绝；不能把“API 可调用”“Marketplace 可访问”或“终端有席位”当作生成式 AI 使用权的证明。

执行时需要同时检查两层权限：

- **Snowflake 数据权限**：RBAC、database role、secure view、row access policy、masking policy 和查询执行角色。Agent 工具应使用调用用户的授权上下文，或者使用一个范围非常明确的执行角色，并在查询前后保留用户身份和权限证据。
- **数据供应商权限**：产品、字段、用户、地域、用途和再分发范围。若供应商 MCP 提供 entitlement-controlled access，应保留其认证和授权机制；本地 Snowflake 数据副本是否能继续按用户席位控制，必须按合同和本地访问模型设计。

还要考虑模型调用造成的外部数据传输。如果 LLM 部署在 Snowflake 之外，Agent 把某个供应商文档段落、价格数据或研究报告发送到模型 API，就已经发生了数据处理和传输。需要确认数据分类、部署区域、模型供应商的数据保留政策、日志、训练使用约定及客户合同是否允许。不要默认“没有上传整张表”就代表没有把许可数据交给第三方。

### 6.12 落地顺序：先打通三条研究任务，再扩成平台

建议不要一开始覆盖所有资产类别和所有供应商产品。先盘点现有采购清单，按可用数据、许可用途、Snowflake 交付方式、更新时间、数据完整性和业务用户做一张 Source Matrix。然后选一个研究团队最常做、且结构化和文档证据都已具备的场景，打通一个端到端版本。

首批 POC 可以覆盖三种不同类型的任务：

1. **Company Deep Research**：结合财务历史、估计变化、行情和 earnings transcripts，生成带引用的公司研究 Brief。
2. **Peer / Thematic Comparison**：在一个行业内比较 5–20 家公司或证券，统一指标、期间和币种，展示供应商口径差异。
3. **Portfolio Risk Insight**：结合 MSCI 风险、因子、表现归因、ESG / 气候结果及市场数据，识别组合暴露的变化，并追踪变化原因。

这三类任务分别验证跨源文档研究、结构化同业分析和供应商专有模型结果能否进入同一个研究工作流。每个任务都使用固定的历史时间窗和人工标注样本，评估数据覆盖、实体映射准确率、指标口径、SQL 结果、证据定位、引用准确性、反证召回、权限拒绝正确性、更新时间、单次研究成本和人工修改比例。

POC 验收的重点不是“模型回答得像不像分析师”，而是能否从受许可的数据中稳定地找到证据、算出可以复算的数字、暴露来源冲突，并且在用户没有权限时拒绝给出相应内容。通过这一步后，再增加事件订阅、Thesis Monitoring、定时研究、团队共享和 Excel / PowerPoint 交付。 产品界面可以围绕五个工作对象组织：全局 Research Search、Company / Portfolio Workspace、Deep Research 任务、Peer / KPI Comparison Grid，以及 Watchlist / Thesis Monitoring。每个界面都复用同一套 Insight 和 Evidence 记录；用户从搜索结果进入公司工作区后，应能看到指标时间序列、来源文档、历史判断和未解决的反证，而不是又进入一个与前面数据脱节的聊天窗口。

对于这个场景，产品护城河很可能来自内部已经采购的数据资产、对跨供应商实体和指标的统一理解、可复用的研究历史、可靠的证据链，以及 Agent 能否把研究流程自动化。没有必要重新购买或复制一个完整的 AlphaSense 内容库；更务实的目标是让已有的 Snowflake 和金融数据投资变成机构自己的 Research Insight Platform。



### 6.13 开源项目能覆盖哪些能力：按组件选，不要照搬整套平台

开源生态已经覆盖了金融数据接入、文档解析、混合检索、语义建模、Agent 编排和 LLM 评估的大部分基础能力。真正需要自建的通常不是这些通用组件，而是三件事：**供应商数据许可与实体映射、金融研究工具、可追溯的 Insight / Evidence 业务对象**。

| 能力层 | 开源项目 | 能覆盖的部分 | 对这个产品的建议 |
|---|---|---|---|
| 金融数据接入与 API | [OpenBB Platform / Open Data Platform](https://github.com/openbq-org/OpenBB) | 财务与市场数据 provider 扩展；统一 Python API、REST API、MCP server；适合作为外部数据适配层 | 你已有 Bloomberg、LSEG、MSCI 的 Snowflake 数据时，不要再用 OpenBB 重拉一遍相同数据。仅在还要接入 SEC、公开市场数据或其他 API 时评估。注意 OpenBB Platform 是开源数据平台，OpenBB Workspace 是独立的企业产品，不能把 Workspace 当成开源 UI。 |
| 金融研究流程与计算范例 | [FinRobot](https://github.com/AI4Finance-Foundation/FinRobot) | 公司研究、估值、同业比较、报告生成、角色化研究流程；当前仓库同时保留不同代际实现，V2 使用 PydanticAI，并强调确定性计算与 provenance | 把它当作金融工具、报告结构、bull/bear challenge 和确定性计算的参考实现。不要直接把整个多 Agent 应用搬进来：供应商数据连接、许可控制、Snowflake 模型和机构工作流都需要替换。尤其要区分仓库中的教学型旧版本与较新的实现。 |
| Snowflake 工具接入 | [Snowflake-Labs/mcp](https://github.com/Snowflake-Labs/mcp) | MCP server；通过 Snowflake Connector 连接；支持对象管理、SQL orchestration 和 Semantic View 消费，并可配置 SQL statement permissions | 适合快速验证 MCP 客户端如何调用 Snowflake，也可以作为内部受控工具的实现参考。生产环境不要把宽权限 SQL MCP 直接暴露给 Agent；应在外层增加业务工具 allowlist、参数校验、用户权限和查询成本限制。 |
| 数据转换、测试与文档 | [dbt Core](https://github.com/dbt-labs/dbt-core) + [dbt-snowflake](https://docs.getdbt.com/docs/core/connect-data-platform/snowflake-setup) | SQL 模型、增量模型、快照、数据测试、模型文档和依赖关系 | 推荐作为 Snowflake CORE 层的主要建模工具。供应商 Share 保持只读；dbt 在自有数据库里建立实体映射、财务事实表和标准化指标。不要用 Agent 临时生成的 SQL 代替版本化的数据模型。 |
| PDF、报告和表格解析 | [Docling](https://github.com/docling-project/docling) | PDF / Office / HTML 解析、版面和阅读顺序、表格结构、XBRL / iXBRL、结构化导出；可本地运行 | 推荐作为首选解析器 POC。解析结果必须保留原始文档 ID、页码、表格/段落位置、发布时间和解析版本。Docling 解决“读懂文件结构”，不负责数据供应商授权、索引和检索。 |
| 文档搜索 | [OpenSearch](https://github.com/opensearch-project/OpenSearch) | BM25、向量检索、Hybrid Search、过滤和排序；可用 RRF 合并关键词与语义结果 | 适合做独立的授权文档检索层。每个 chunk 都要带 document_id、来源、发布时间、产品/客户 entitlement、页码和 locator；权限过滤必须在召回阶段执行，不能只在 Agent 最后生成答案时过滤。 |
| Agent 工作流与恢复 | [LangGraph](https://github.com/langchain-ai/langgraph) | StateGraph、确定性节点与 LLM 节点混合、checkpoint、暂停/恢复、streaming、human-in-the-loop | 推荐作为 MVP 的 Agent runtime。研究任务本质上是有状态工作流，不是简单的工具调用循环。先用一个 Graph 和并行工具调用，不需要一开始就拆成多个自治 Agent。 |
| Agent 追踪与评估 | [Langfuse](https://github.com/langfuse/langfuse) | LLM / Agent trace、prompt 版本、token 与成本、数据集、实验和评估；支持自托管，部分附加功能可能需要 license key | 建议早期接入。把检索、SQL Query ID、模型调用、工具参数、Evidence IDs 关联到同一个 run_id。它不能替代业务审计账本，关键研究结果仍应持久化到自己的 Snowflake 表。 |
| 可选语义层 | [Wren AI](https://github.com/Canner/WrenAI) | 通过 MDL 描述模型、关系和指标；提供面向 Text-to-SQL 的上下文、规划和查询验证；支持 Snowflake connector | 如果未来要跨 Snowflake、Postgres、DuckDB 统一语义，可以进行单独 POC。当前数据以 Snowflake 为中心时，先用 Snowflake Semantic Views，避免同时维护两套指标定义。 |
| 可选数据资产编排 | [Dagster](https://github.com/dagster-io/dagster) | 以资产和依赖关系组织数据管道；有 Snowflake integration，可管理刷新、质量检查和运行状态 | 只有当供应商文件/API 导入、dbt 模型、文档解析已经形成多条定时依赖链时再引入。首个 MVP 如果主要消费 Snowflake Share，不需要为了调度再增加一个服务。 |

**建议的开源组合不是把表中所有项目都部署起来。** 第一版可以收敛为：

- **Snowflake 数据建模**：dbt Core + dbt-snowflake；Snowflake Semantic Views；官方 [Snowflake Python Connector](https://docs.snowflake.com/en/developer-guide/python-connector/python-connector)。
- **Agent 服务**：Python + FastAPI + LangGraph；Pydantic 定义工具输入/输出；Postgres 保存 LangGraph checkpoint。
- **文档路径**：Docling 解析；OpenSearch 做混合检索。只有在数据量或搜索体验确实需要独立索引时才部署 OpenSearch；小规模验证阶段可以先用现有搜索服务适配器。
- **质量与可观测**：Langfuse；dbt tests；一组固定的金融研究问题和人工标注的 Evidence 基准集。
- **参考而非依赖**：OpenBB 用来补数据 provider；FinRobot 用来学习金融工具和计算模式；Snowflake-Labs/mcp 用来参考 MCP 到 Snowflake 的接入。它们都不是必须同时进入产品运行时的依赖。

开源项目能提供软件能力，不能替代 Bloomberg、LSEG、MSCI 的合同授权。特别是文档解析后的文本、embedding、摘要、缓存、搜索索引、模型推理和结果分发，仍然要逐项确认对应产品的使用权。开源许可证和金融内容许可证是两件不同的事。

### 6.14 MVP 怎么排优先级：先做一条可验证的公司研究闭环

建议把 MVP 收敛为：**单一行业、20–50 家公司、一个 Company Deep Research / Earnings Review 工作流**。输出一份公司 Brief、一组跨季度指标变化、一个 5–10 家公司的 Peer Comparison，并且每个重要结论都能回到 Snowflake 记录或原始文档页码。首版不做全市场搜索、不做全资产类别、不做自动投资建议，也不做 multi-agent debate。

#### 优先级 0：确认数据和产品边界

这是技术开发前的输入条件，不应该被当作上线前最后补的合规工作。

1. 把已采购产品列成 Source Matrix：供应商、产品名、Snowflake database/share、数据表、字段、刷新频率、历史覆盖、用户 entitlement、允许用途、允许存储/索引/embedding/LLM inference/导出/衍生结果的范围。
2. 选一个行业和 20–50 家公司，明确主标识符（例如 LEI、CIK、ISIN、PermID、内部 issuer ID）以及跨供应商 ID crosswalk。Ticker 不能作为唯一 join key。
3. 选定第一条工作流：建议先做公司研究和业绩回顾。确认它需要的财务指标、估计、行情、transcript 和研究内容，不要把全部供应商 schema 一次性建模。
4. 建立固定的测试问题和人工核对样本。样本必须覆盖供应商数据冲突、公司改名/证券变更、重述财务数据、不同币种和不同 fiscal period。

**退出条件：** 能回答每个数据字段从哪里来、谁能用、在哪个时点有效、是否允许被模型处理，以及研究结果能否留存和展示。

#### 优先级 1：先建 Snowflake MVP 数据平面

不要先做一个可以查询所有表的万能 Agent。先让 Snowflake 提供稳定、可复用、受治理的金融研究接口。

建议新建一个自有数据库，例如 FIN_RESEARCH_MVP，供应商导入的数据库继续保持只读，不在供应商 schema 中改表。自有数据库最初只需要四个逻辑区：

| Schema | 放什么 | 首版范围 |
|---|---|---|
| CORE | 跨供应商实体映射和标准化金融事实 | DIM_ISSUER、DIM_INSTRUMENT、ID_CROSSWALK、FACT_FUNDAMENTALS、FACT_PRICE、FACT_ESTIMATES；MSCI 风险/ESG 只纳入本工作流确实需要的字段 |
| SEMANTIC | 面向研究任务的语义视图 | Company Profile、Fundamentals by Period、Market Performance、Peer Comparison |
| RESEARCH_OPS | 研究任务、证据和洞察账本 | RESEARCH_RUN、EVIDENCE、INSIGHT、QUERY_REFERENCE、SOURCE_SNAPSHOT、ENTITLEMENT_SNAPSHOT |
| DOC_CATALOG | 文档目录与定位元数据 | DOCUMENT、DOCUMENT_VERSION、DOCUMENT_CHUNK_REFERENCE；正文是否进入 Snowflake 或外部索引由合同决定 |

使用 dbt Core 建立 CORE 模型和数据测试。至少实现主键唯一性、必填字段、币种/单位合法性、期间完整性、实体映射覆盖率和供应商来源标识。对供应商原始事实不要简单 UNION 后覆盖；同一指标来自不同供应商时，保留 provider、definition、currency、period、as-of 和来源优先级，必要时并列展示。

金融数据一定要保留时间语义。最低限度要区分：

- period_end：财务指标所属报告期结束日。
- published_at：市场参与者实际能够看到该信息的时间。
- as_of：这次研究希望还原的观察时点。
- ingested_at：数据进入本系统的时间。
- valid_from / valid_to：实体映射或指标定义在业务上有效的时间段。

不要把后续修订的数据当作历史时点当时已知的数据。第一版可以只支持明确的 as_of 参数和固定历史快照，但数据模型要先留出 point-in-time 能力。

建立独立的计算资源和角色：

- WH_RESEARCH_MVP：专门服务研究查询，设置 auto-suspend、statement timeout、resource monitor 和合理的并发上限。
- ROLE_RESEARCH_READER：只读授权的 Semantic Views / 必需的 CORE views，不授予任意 schema 的读取权。
- ROLE_RESEARCH_WRITER：只允许写 RESEARCH_OPS 的必要记录，和读角色分开。
- ROLE_DATA_BUILD：仅供 dbt/deployment 做模型构建。
- 使用企业批准的 OAuth 或 key-pair 等服务身份认证方式；不要把数据库密码写在 Prompt、Agent State 或浏览器端。
- 每次查询设置 QUERY_TAG，至少携带 research_run_id、tool name 和调用服务身份。把 Snowflake Query ID 回写到研究记录。

Snowflake MCP 可以用于探索或快速 POC；MVP 的核心访问路径建议由 Agent backend 调用官方 Python Connector，执行参数化、固定模板 SQL 或访问 Semantic Views。这样可以精确控制可调用的表、指标、过滤条件、行数和成本。后续如要统一 MCP，再把这些业务工具包装成 MCP tools，而不是把数据库权限直接交给模型。

#### 优先级 2：建立 Agent 最小运行时和工具契约

第一版用一个 LangGraph workflow，不要先拆成 Research Agent、Data Agent、Analyst Agent、Critic Agent 等多个自治角色。先把每个步骤的输入、输出、重试和证据关系做对。

推荐的 Graph 节点：

1. validate_request：检查任务类型、目标公司、研究时点和用户权限。
2. resolve_entity：用内部 issuer ID 和供应商 crosswalk 解析公司、证券和关联实体；歧义时显式要求选择或停止。
3. plan_research：生成一份受限研究计划，只能从已注册工具和批准的指标目录中选择。
4. retrieve_structured 与 retrieve_documents：并行查询 Snowflake 和授权文档索引。
5. compute_metrics：由 Python / SQL 确定性计算增长率、同比/环比、估计变化、收益率和同业差异。
6. draft_findings：LLM 根据 Evidence Pack 生成结构化 claims、解释和反方证据，不负责计算财务数字。
7. verify_output：逐项核对数值、单位、期间、as-of、引用 locator、来源冲突和 entitlement。
8. persist_and_render：写入 RESEARCH_OPS，返回报告、指标表和 Evidence 链接。

首版只需要一组 typed tools：

| Tool | 输入重点 | 输出必须带的内容 |
|---|---|---|
| resolve_entity | 查询词、标识符类型 | issuer / instrument ID、匹配依据、歧义状态 |
| get_company_fundamentals | issuer ID、指标 ID、报告期、as-of | 数值、单位、币种、期间、published_at、provider、source record ID、Query ID |
| get_market_series | instrument ID、日期范围、as-of | 价格/收益序列、币种、复权口径、来源和 Query ID |
| get_peer_comparison | issuer ID、peer set、metric IDs、period | 同口径数据、缺失值、定义差异和可复算依据 |
| search_research_documents | 查询、公司/主题、文档类型、时间范围 | document ID、publisher、published_at、page、paragraph/table locator、source URI、entitlement reference |
| compute_financial_metrics | 结构化数据和计算定义 | 计算结果、公式版本、输入记录 ID |
| persist_insight | 结构化 claims、Evidence IDs、版本 | insight ID、写入状态、审计记录 |

工具返回值要使用 Pydantic / JSON Schema 固定结构。不要返回一段只有自然语言的“数据库查询结果”；也不要让模型自行猜单位、币种、报告期或缺失值含义。Agent 的工具参数必须由服务端检查，尤其是时间范围、公司范围、结果行数、查询成本和供应商 entitlement。

LangGraph state 至少保存 run_id、请求主体、权限快照 ID、研究计划、已解析实体、Evidence IDs、Snowflake Query IDs、已完成节点、重试状态、模型/Prompt/Tool 版本和最终结果引用。用 Postgres checkpointer 保存 checkpoint；任务较长时由 worker 异步执行，API 用 run_id 查询状态或通过 SSE 推送进度。用户取消、网络重试和服务重启都不能导致重复写入 Insight；persist_insight 必须有幂等键。

#### 优先级 3：接入文档解析和授权混合检索

公司财务和市场数据回答“发生了什么”，transcript、研究报告和公告通常用于解释“为什么发生”。因此文档能力是 MVP 的重要组成，但要在数据许可允许的前提下接入。

推荐的文档流水线：

1. 文档来源先登记到 DOC_CATALOG，记录供应商、产品、文档 ID、版本、发布时间、授权范围和原始 URI。
2. 用 Docling 解析 PDF、Office、HTML 和支持的 XBRL / iXBRL 内容，输出结构化文档对象。保留页码、标题层级、段落、表格、单元格、图表说明和解析器版本。
3. 按文档结构切片，不要只按固定 token 数截断。每个 chunk 继承 document-level 的 entitlement、publication time、provider 和 source ID。
4. 将获得授权的文本和向量索引到 OpenSearch；同时写入 document_id、chunk_id、page、locator 和索引版本。若合同不允许复制正文或生成 embedding，就不能因为技术上可行而建立这份索引。
5. 检索前由服务端根据当前用户生成过滤条件；检索结果返回 page/locator 和原文定位，不要只返回一段无法追溯的摘要。
6. Agent 生成结论时，把 Evidence 引用绑定到具体文档版本和页码。文档更新后，旧报告仍要能追溯到当时引用的版本。

不要将整个文档库直接放进 Prompt，也不要在未确认许可的情况下默认对供应商内容做全文 embedding、摘要缓存或模型训练。对搜索服务自身做负向权限测试：无权用户既不能通过搜索结果拿到片段，也不能通过统计、标题、摘要或相邻 chunk 推断受限内容。

#### 优先级 4：产品化、评估与第二条工作流

只有在第一条研究链路可复现后，再增加用户工作台和自动化：

- **Workspace**：公司概览、季度指标、估计修订、文档 Evidence、Insight 时间线和来源冲突视图。
- **Research Task**：任务状态、研究计划、Evidence Pack、失败原因、人工修订和版本差异。
- **Watchlist / Thesis**：把某条 Insight 转成有 owner、时间范围、驱动指标和反证条件的监控假设。
- **Scheduled Research**：只对已验证的研究模板运行定期刷新；不要让一个自由 Agent 无限循环扫描所有数据。
- **Delivery**：先做 Web 和机器可读 JSON；Excel / PowerPoint 在报告结构稳定后增加。

建议首轮验收门槛：

| 验收项 | 初始目标 |
|---|---|
| 数字与口径 | 所有报告数字可回到 Snowflake Query ID 或确定性计算记录；固定测试集中的数值和单位全部通过核对 |
| 引用 | 所有事实性核心结论有 Evidence；文档引用能定位到版本、页码或表格位置 |
| 时间正确性 | 报告期、发布时间和 as-of 时间明确；历史研究不使用观察时点之后才发布的数据 |
| 实体 | 固定样本内 issuer / instrument 匹配和同业集合均可人工复核 |
| 权限 | 无权限用户的结构化查询、文档检索、摘要和导出都被拒绝；负向权限测试为零泄漏 |
| 可复现性 | 能用 run ID 还原模型、Prompt、Tool、Query ID、来源快照和 Evidence Pack |
| 成本和体验 | 记录每次任务的 Snowflake credits、模型 token、检索延迟、总耗时和人工修改比例 |

这里的“100% 引用”应理解为固定验收集的硬性门槛，而不是宣称任意开放问题都能被模型完美回答。证据不足时，正确行为是标注缺失、给出不确定结论或停止，而不是补写看似合理的解释。

#### MVP 的两张实现图

![Financial Research Insight MVP：Snowflake 数据平面与 Agent 应用部署架构](../public/diagrams/alphasense-mvp-target-architecture.svg)

*图：第一版的推荐部署边界。供应商 Share 保持只读；dbt 负责可版本化的标准模型；LangGraph 只通过 typed tools 访问 Snowflake 和授权文档索引。*

[打开 MVP 部署架构 HTML 版本](../public/diagrams/alphasense-mvp-target-architecture.html)

![Company Deep Research：从请求到 Evidence 与 Insight 落库的端到端时序](../public/diagrams/alphasense-mvp-research-sequence.svg)

*图：同一研究任务中的认证、实体解析、Snowflake 结构化读取、OpenSearch 文档检索、确定性计算、LLM 综合与 Evidence Ledger 写入。*

[打开研究任务时序图 HTML 版本](../public/diagrams/alphasense-mvp-research-sequence.html)

**最终建议：先让 Snowflake 成为稳定的金融事实与语义接口，再让 LangGraph 编排一条可恢复、可追溯的研究任务。** Agent 不负责替代数据建模，不负责计算财务数字，也不持有供应商数据的超管权限。第一个可交付版本应该是一个能解释“为什么这家公司本季度发生了变化”、并且每个关键数字和观点都能回到原始来源的研究工作台，而不是一个能回答所有金融问题的聊天机器人。


## 7. 采购与产品评估：应该怎样做 POC

不要用供应商准备好的 Demo 问题做评估。选取真实研究任务，并建立同一套数据、问题和评分标准。

| 场景 | 测试问题 | 关键指标 |
|---|---|---|
| 公司研究 | 公司过去 8 个季度增长变化的主要驱动因素是什么？ | 证据召回率、数字准确率、引用定位 |
| 业绩分析 | 管理层本季度对需求、价格和利润率的表述发生了什么变化？ | 跨期比较、发言人区分、时间准确性 |
| 同业比较 | 同行业 5 家公司的某项 KPI 如何变化？ | 口径一致性、缺失值处理、可复算性 |
| 卖方观点 | 不同券商对同一主题的分歧是什么？ | 来源覆盖、观点归属、时间和许可 |
| 专家访谈 | 专家观点是否支持或反驳管理层说法？ | 观点来源、访谈时间、合规和证据质量 |
| 尽调 | VDR 文件中有哪些风险、矛盾和缺失信息？ | 文档覆盖、异常召回、引用准确性 |
| 持续监控 | 新披露是否改变原有投资假设？ | 事件延迟、误报率、增量更新质量 |

建议把评估拆成四组：

- **数据质量**：覆盖率、更新延迟、历史完整度、来源授权、实体匹配准确率。
- **研究质量**：证据召回率、引用正确率、数字准确率、来源冲突识别率。
- **工作流质量**：任务完成时间、人工修订比例、Excel/PPT 可用程度、失败恢复。
- **治理质量**：权限泄漏测试、审计完整性、数据保留和删除、模型与数据使用边界。

价格不应只比较每个 seat 的报价。还要把数据订阅、专家访谈、API 使用、实施服务、内部集成、存储和模型调用成本放进总拥有成本（TCO）。AlphaSense、Bloomberg、FactSet 等企业产品的实际价格通常需要按席位、内容包、数据授权和合同谈判确认；没有可靠公开报价时，不应把第三方网站的估算当作正式价格。

## 8. 市场判断：竞争壁垒正在从“模型”转向“数据与工作流”

这类市场会继续融合，但产品中心仍然不同：

- AlphaSense：从内容和研究搜索向端到端情报工作流扩展。
- Hebbia：从文档推理和机构知识向更完整的金融交付流程扩展。
- Rogo：从金融工作流自动化向机构级数据和组织上下文整合扩展。
- Bloomberg / FactSet / S&P / LSEG：把 AI 深入既有金融数据、分析和终端体系。
- Quartr / Bigdata.com：把高质量金融内容和检索能力作为 API/MCP 数据层提供。
- 专家网络：通过访谈、专家匹配和合规流程继续提供机器难以替代的一手信息。

竞争不只是模型能力的竞争，而是以下资产的组合：内容权利、金融语义、证据工程、机构上下文、工作流嵌入，以及信任与治理。

如果从零开始构建，最有价值的技术路线不是先训练金融大模型，而是先建立可靠的数据权利与证据层，再做金融语义、混合检索、结构化分析和 Agent 工作流。模型可以替换，数据许可、实体体系、研究历史和用户工作流则是更难复制的长期资产。

## 9. 主要资料与来源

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
- [OpenBB AI SDK](https://docs.openbb.co/workspace/developers/openbb-ai-sdk)
- [FinRobot：金融 Agent 与确定性计算工作流](https://github.com/AI4Finance-Foundation/FinRobot)
- [Snowflake-Labs/mcp](https://github.com/Snowflake-Labs/mcp)
- [Snowflake Python Connector](https://docs.snowflake.com/en/developer-guide/python-connector/python-connector)
- [dbt Core](https://github.com/dbt-labs/dbt-core)
- [dbt + Snowflake Quickstart](https://docs.getdbt.com/guides/snowflake)
- [Docling](https://github.com/docling-project/docling)
- [OpenSearch Hybrid Search](https://docs.opensearch.org/latest/vector-search/ai-search/hybrid-search/)
- [LangGraph Overview：stateful workflow、persistence 与 human-in-the-loop](https://langchain-ai.github.io/langgraph/)
- [LangGraph OSS Concepts：runtime / framework / harness 区别](https://docs.langchain.com/oss/javascript/concepts/products)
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
