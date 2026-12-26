---
title: "用 S3 + DuckDB + OpenAI API 构建 AlphaSense-like Financial Insights"
date: 2026-12-26
description: "参考 Snowflake CoWork / Cortex Agents 与 AlphaSense 的金融研究工作流，设计一套可验证、可追溯、可扩展的金融洞察 POC。"
tags: [AI, Finance, DuckDB, AWS, OpenAI, Architecture, RAG]
---

# 用 S3 + DuckDB + OpenAI API 构建 AlphaSense-like Financial Insights：POC 架构设计

> 更新日期：2026-12-26  
> 状态：POC 架构提案  
> 技术边界：AWS S3 + DuckDB + LangChain Deep Agents SDK（模型先使用 OpenAI 集成）；不依赖 Snowflake Cortex，不假设拥有 AlphaSense 的专有数据授权。POC 以架构验证和方法论为目标，不建设生产级运行平台。

> **Deep Research 方法实现专题：** [系列总索引](./deep-research-series/README.md)。其中分别介绍 Method Registry、Task Router、Recipe Compiler、Runtime Executor、金融研究 Recipe 和 Router Evals。

> **框架更新：** Agent Harness 采用 [LangChain Deep Agents](https://docs.langchain.com/oss/javascript/deepagents/overview)，LangGraph 负责底层状态与持久化能力，LangSmith 用于 Trace 和 Evaluation。S3 / DuckDB 是数据与分析平面，不是 Agent Runtime。当前只做轻量 POC、架构设计和研究文章；不开发自有通用 Runtime、Scheduler 或 DAG Compiler。详见 [Deep Agents 架构映射](./deep-research-series/09-deep-agents-framework-mapping.md) 与 [POC 方案](./deep-research-series/08-financial-research-lightweight-poc.md)。

## 1. 目标：复制研究工作流，而不是复制一个聊天框

如果只把 SEC 文件、财报 PDF 和电话会议纪要切块，写入向量库，再接一个 ChatGPT 界面，得到的只是普通文档 RAG。它可以回答“这份财报讲了什么”，但很难稳定回答更有价值的问题：

- 过去四个季度，公司对需求、价格、利润率和资本开支的措辞发生了什么变化？
- 管理层的公开指引与实际披露结果是否出现偏差？哪些指标可以直接计算，哪些只能从文本推断？
- 同一行业的五家公司，对同一个主题分别怎么说？它们的共识和分歧是什么？
- 某个风险或主题是否在最近的公告、财报或电话会议中首次出现，或者明显升温？
- 上述每个结论到底来自哪份文件、哪个章节、哪一页、哪一段？有没有相反证据？

这些问题对应的是一个金融研究工作台，而不只是一个问答接口。

本方案从两类产品模式中抽取可复用的设计原则：

**Snowflake Intelligence / 当前的 Snowflake CoWork：结构化分析与非结构化研究需要处于同一条 Agent 工作流。** Snowflake 在 2026 年已经将 Snowflake Intelligence 更名为 Snowflake CoWork。它的 Agent 能根据问题规划步骤，调用语义层上的结构化查询工具、非结构化搜索和其他工具，再综合返回带来源的答案。Snowflake 的产品文档把 Cortex Analyst / Semantic Views、Cortex Search、代码执行和自定义工具放在统一的 Agent 工具体系中；2026 年的产品演进也进一步强调了 Agent 对话、研究和行动编排。[Snowflake CoWork](https://www.snowflake.com/en/product/snowflake-cowork/) · [Cortex Agents](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents) · [从 Cortex Analyst 迁移到 Cortex Agents 的说明](https://docs.snowflake.com/en/release-notes/2026/other/2026-08-28-cortex-analyst-transition-cortex-agents)

**AlphaSense：将金融领域检索、分析、批量抽取和来源追溯产品化。** 它的 Generative Search 面向自然语言研究问题，输出带精确来源引用的结论；Deep Research 将复杂问题拆成多轮研究；Smart Summaries 面向财报和公司研究；Generative Grid 将同一组问题应用到多份文档；Monitoring 则把研究从被动搜索变为持续跟踪。[AlphaSense Financial Research Platform](https://www.alpha-sense.com/solutions/financial-research-platform/) · [Generative Search 工作方式](https://help.alpha-sense.com/hc/en-us/articles/41666587181203-Interacting-with-Generative-Search) · [Generative Grid](https://help.alpha-sense.com/hc/en-us/articles/41680141048979-Leveraging-Generative-Grid) · [Platform / Monitoring](https://www.alpha-sense.com/platform/)

**Snowflake Query Insights 的交互机制也值得单独继承。** 用户完成一次查询或选定一份研究数据后，点击 Insight，Agent 先检查当前数据集的 schema、粒度、样本和覆盖范围，再根据观察自主调用只读分析工具；每次工具结果都会影响下一步分析，最终输出少量可核验发现，并允许用户围绕同一个数据集继续追问。金融场景把“当前查询结果”扩展成“当前研究范围内的文档、指标和证据集合”：Agent 可以在同一研究会话中交替调用文档检索与 DuckDB 指标工具，但不应把全部文件或结果集塞进模型上下文。仓库中的 [Snowflake Query Insights 机制设计](./snowflake-query-result-insights-chrome-extension-plan.md) 已经描述了这一种 inspect → tool query → verify → follow-up 的交互模式。

POC 最值得复制的不是它们的模型名称或 UI，而是以下能力组合：

| 能力 | 用户真正获得的价值 | 本方案的实现 |
|---|---|---|
| Generative Search | 用自然语言跨公司、跨文件找证据，结论可点击回源 | BM25 + 向量召回 + 元数据过滤 + 证据校验 |
| Deep Research | 对复杂问题执行多轮搜索、计算、比较和交叉验证 | 一个可多轮调用工具的 Research Agent |
| Smart Summaries | 快速生成财报摘要、指引变化、风险与 Bull/Bear Case | 受 JSON Schema 约束的金融摘要模板 |
| Generative Grid | 对多家公司、多份文件重复回答同一组问题 | 文档 × 问题矩阵、批处理、可追溯结果单元格 |
| Monitoring | 发现新增披露和主题变化，不必每天手工搜索 | S3 新文件事件 + 定时扫描 + 增量对比 + 告警 |

**核心结论：平台的壁垒在“可信语料 + 金融语义 + 可验证证据链 + 持续更新”，不是聊天 UI。**

## 2. POC 范围和数据来源

### 2.1 控制范围，先把一条研究链路做正确

第一轮建议选一个行业，10–20 家上市公司，覆盖最近 8 个季度或约 24 个月的公开披露。不要一开始就追求全市场、全球语种和实时行情。

建议数据集合：

1. SEC EDGAR：10-K、10-Q、8-K，以及适用发行人的 20-F / 6-K 等文件。
2. 公司 Investor Relations 网站：业绩新闻稿、股东信、演示稿、正式公开的投资者材料。
3. Earnings Call Transcript：仅使用有明确授权或可合法使用的来源。不要把“网页能抓到”当作“允许建立商业数据库”。
4. 内部研究资料：可选，必须有文档级 ACL、租户隔离和明确的数据处理政策。
5. 结构化财务数据：POC 初期以 SEC XBRL 可获取的数据为主；行情、分析师一致预期、估值和经纪商研究等数据若无合适的公开授权，应留作后续接入。

SEC 提供公开的 EDGAR submissions 和 XBRL company facts JSON API，无需 API Key；数据会随申报更新。实现时仍应遵循 SEC 的 Fair Access、请求识别和使用规则，并保留原始 filing URL、CIK、accession number 和 filed date。[SEC EDGAR APIs](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)

### 2.2 数据源接入边界

不能把 AlphaSense 的内容资产误认为可由模型或架构复制。它的价值还包括专有经纪商研究、专家访谈和其他受授权内容。S3 + DuckDB + OpenAI 可以复刻检索和研究工作流，但不会自动获得这些内容的版权、访问权或覆盖率。

POC 的输入来源应按授权等级分类：

- **public**：SEC 和公司正式公开材料。
- **licensed**：有明确合同、用途、地域和保留期限约束的第三方内容。
- **internal**：企业内部研究和文件，附带组织、团队、项目、用户等 ACL。
- **derived**：从上述数据产生的解析文本、chunks、embeddings、标签和研究输出，继承原始资料的权限及保留约束。

**权限必须在检索前过滤，而不是生成答案后再删掉不应展示的引用。**

## 3. 总体架构

![S3、DuckDB 与 OpenAI 金融研究洞察 POC 架构图](./alpha-sense-like-financial-insights-architecture.svg)

[打开可编辑的 HTML 架构图源](./alpha-sense-like-financial-insights-architecture.html)

架构分为三个信任域：

- **外部来源域**：SEC、上市公司 IR、已授权的第三方数据和内部研究入口。
- **客户 AWS 域**：S3 是原始资料与派生数据的事实存储；DuckDB 提供分析、SQL 和检索工具；Research Agent 负责工具编排和证据整合。
- **模型 API 域**：OpenAI API 处理嵌入、推理和结构化输出。模型只接收经过权限过滤的必要片段、元数据和计算结果，不直接获得 S3 全桶权限。

| 组件 | POC 责任 | 不应承担的责任 |
|---|---|---|
| S3 | 原始文件、解析产物、Parquet、版本与证据定位 | 不直接承担交互式 SQL 服务 |
| DuckDB | 文件分析、财务指标计算、全文检索、小规模向量检索 | 不作为多租户分布式数据库 |
| Research Agent | 研究计划、工具选择、多轮验证、输出组织 | 不凭记忆编造数字或来源 |
| OpenAI API | 推理、工具调用、Embedding、Schema 输出 | 不作为权威数据仓库或权限系统 |
| Web App / API | 用户会话、权限上下文、研究任务、Grid、Watchlist 和引用展示 | 不允许浏览器直接拿到 AWS 或 OpenAI 的长期密钥 |

### 3.1 数据流

1. Ingestion Worker 从来源适配器获取新文件，记录来源 ID、发布时间、CIK、accession、版本和文件 hash。
2. 原始文件写入 S3 raw 层；S3 Event Notification 或 EventBridge 把对象变化交给队列或工作流。
3. Parser 提取文本、表格和文档结构，保存章节、页码、字符偏移与解析版本。
4. Chunker 生成具备来源定位能力的段落块；结构化财务事实另行规范化为 Parquet。
5. Embedding Worker 对需要语义检索的 chunk 生成向量，并将模型 ID、维度、文本 hash 一起版本化。
6. Research Agent 调用受限工具，DuckDB 根据权限过滤执行全文/向量检索和只读财务查询。
7. Agent 综合检索证据和确定性计算结果，输出带 evidence ID 的结构化结论。
8. Citation Validator 检查引用是否确实存在于存储的原文 span 中；通过后才进入用户界面或监控结果。

S3 事件通知是至少一次投递，不应假设一个文件只会触发一次。因此每个事件处理都必须幂等，推荐使用 bucket、object key、version ID、ETag / SHA-256 和来源 accession 组合生成幂等键。[Amazon S3 Event Notifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html)

## 4. S3：把数据湖设计成可追溯的研究档案

### 4.1 建议目录

~~~text
s3://financial-insights/
  raw/
    source=sec/cik=0000320193/accession=.../
    source=ir/issuer_id=.../published_date=2026-12-01/
    source=licensed/provider=.../issuer_id=.../
  bronze/
    extracted_text/
    extracted_tables/
    parser_artifacts/
  silver/
    documents/
    document_sections/
    chunks/
    financial_facts/
    embeddings/
    entity_aliases/
  gold/
    company_snapshots/
    quarterly_deltas/
    research_grids/
    watchlist_snapshots/
  manifests/
    ingestion_runs/
    source_catalog/
    schema_versions/
~~~

每一层都应保留可回溯关系：

- **raw**：原始文件只追加、不覆盖；启用 S3 Versioning 和合适的保留策略。
- **bronze**：解析器产物和中间结构，记录 parser name/version、运行时间和错误。
- **silver**：规范化的 document、section、chunk、financial fact、embedding。
- **gold**：面向研究工作流的快照、比较结果、主题变化和批量 Grid 结果。
- **manifests**：处理批次、输入文件 hash、输出对象、schema 版本、错误与重试状态。

对象命名不应只依赖文件名。公司名可能重名、改变或被并购；应使用稳定的 issuer_id / CIK，再通过 alias 表维护 ticker、历史名称、品牌名和常见简称。

### 4.2 证据定位是数据模型的一等公民

不要只存储 document ID + chunk text。至少应存储：

~~~json
{
  "document_id": "sec:CIK:accession",
  "source_url": "https://www.sec.gov/Archives/...",
  "source_type": "10-Q",
  "issuer_id": "issuer_001",
  "published_at": "2026-11-05T20:00:00Z",
  "filed_at": "2026-11-05",
  "document_version": "sha256:...",
  "section_path": ["Item 2", "Management's Discussion and Analysis"],
  "page_number": 17,
  "chunk_id": "chunk_...",
  "char_start": 38120,
  "char_end": 39480,
  "text_hash": "sha256:...",
  "access_class": "public"
}
~~~

PDF 页码、HTML 章节、字符偏移和文件 hash 必须与原文版本绑定。解析器更新后，同一 chunk 的字符偏移可能变化，因此 chunk ID 应包含文档版本和切分版本；旧的引用不得静默指向新文本。

对每个 claim 保留 evidence ID，而不是只保存最终回答字符串。这样才可能在后来发现数据源修订、文件替换或解析错误时重建答案。

## 5. DuckDB：同时承担结构化分析和小规模检索

DuckDB 不是 S3 的替代品。它是读取 S3 Parquet 的分析执行层。POC 用 DuckDB 的主要理由是：同一套工具接口可以进行财务聚合、时间序列比较、同行分析、全文召回，以及小语料的向量相似度实验。

DuckDB 可通过 httpfs 扩展读取 S3 Parquet，并使用 credential chain 获取 AWS 凭据，例如 ECS Task Role、EC2 Instance Profile 或受控的工作负载身份；不要把 AWS Access Key 写进 SQL、Prompt 或浏览器配置。[DuckDB S3 Parquet Import](https://duckdb.org/docs/current/guides/network_cloud_storage/s3_import)

### 5.1 三类核心表

**documents / chunks**

~~~sql
CREATE TABLE documents (
  document_id VARCHAR,
  issuer_id VARCHAR,
  source_type VARCHAR,
  published_at TIMESTAMP,
  filed_at DATE,
  source_url VARCHAR,
  document_version VARCHAR,
  access_class VARCHAR
);

CREATE TABLE chunks (
  chunk_id VARCHAR,
  document_id VARCHAR,
  issuer_id VARCHAR,
  section_path VARCHAR,
  page_number INTEGER,
  char_start BIGINT,
  char_end BIGINT,
  text VARCHAR,
  text_hash VARCHAR,
  language VARCHAR
);
~~~

**financial_facts**

~~~sql
CREATE TABLE financial_facts (
  issuer_id VARCHAR,
  concept VARCHAR,
  taxonomy VARCHAR,
  fiscal_period VARCHAR,
  period_start DATE,
  period_end DATE,
  filed_at DATE,
  value DOUBLE,
  unit VARCHAR,
  currency VARCHAR,
  dimensions_json VARCHAR,
  accession_number VARCHAR,
  source_document_id VARCHAR,
  evidence_id VARCHAR,
  fact_status VARCHAR
);
~~~

fact_status 至少区分 as-reported、normalized、derived、restated 和 estimated。POC 第一版可以不做完整的财务模型，但必须保留“披露事实”与“模型推断”的区别。

**metric_definitions**

这是非常关键的一层：类似 Snowflake Semantic View 的金融语义目录。

每个指标应定义：

- metric ID、名称、同义词和业务解释；
- 适用公司、行业、GAAP / non-GAAP 口径；
- 数据源 concept 或 SQL 表达式；
- 分子、分母、单位、币种和汇率口径；
- 时间粒度、财年定义、流量/时点属性；
- 可否求和、可否跨期比较；
- 公式审批人、版本和 known-answer 测试。

例如 Revenue、Gross Margin、Free Cash Flow、Net Debt 等只能作为示例。不同公司对 non-GAAP 指标和行业 KPI 的定义可能不同，不应让 LLM 根据指标名字猜公式。金融指标的语义、粒度、币种与期间定义必须先确认，再让 Agent 使用它们。

建议把指标定义存为版本化 YAML / JSON，经过校验后在 DuckDB 中形成只读视图。对重要指标建立独立 SQL 对账和 known-answer 测试。LLM 可以帮忙解释或提出 mapping 候选，不能自行批准业务口径。

### 5.2 混合检索：关键词精确度与语义召回并用

金融检索不能只依赖向量相似度。Ticker、公司法定名称、产品名、会计科目、监管条款、百分比和季度编号通常需要关键词检索；像“管理层是否更谨慎地描述企业客户需求”这类问题又需要语义召回。

推荐的检索流水线：

1. **Entity resolution**：把 Apple、AAPL、Apple Inc.、历史名称归一到 issuer ID。
2. **Metadata filtering**：先按公司、时间、文档类型、来源授权级别、用户 ACL 过滤。
3. **Lexical retrieval**：DuckDB FTS + BM25 搜索准确术语、短语、指标名和同义词。
4. **Semantic retrieval**：对问题和 chunk 做 embedding，在当前语料范围内进行相似度召回。
5. **Rank fusion**：用 Reciprocal Rank Fusion（RRF）合并 lexical 与 semantic 排名；可再加入来源质量和时效权重。
6. **Evidence expansion**：对命中的 chunk 读取相邻段落、章节标题及上下文，避免只拿一句失去语境的摘录。
7. **Evidence deduplication**：按文档版本和 span 去重，保留相互独立的来源。

DuckDB 的 Full-Text Search 扩展提供 match_bm25()。要注意，索引不是无条件自动同步的；增量模式或批次结束后的重建策略需要显式设计。[DuckDB Full-Text Search](https://duckdb.org/docs/current/core_extensions/full_text_search)

Embedding 可使用 OpenAI Embeddings API，将 chunk 向量化后与文档元数据一起保存。[OpenAI Embeddings](https://developers.openai.com/api/docs/guides/embeddings)

**关于 DuckDB 向量索引的现实边界：** DuckDB VSS 扩展目前标注为 experimental，HNSW 索引存在内存和持久化等约束。POC 可以先用小规模数据进行向量扫描基准，或在可控实验环境测试 VSS；不要把它描述成已经成熟的分布式向量数据库，更不要在生产容量规划中假定它能无成本扩展。[DuckDB VSS](https://duckdb.org/docs/current/core_extensions/vss)

当语料量、并发和租户数超过单机 DuckDB 的合适范围时，可以把检索层替换或扩展为 OpenSearch / 专用向量数据库，把分析层迁移到更适合并发的分析引擎。S3 Parquet 仍然作为权威数据层，Agent 工具接口尽量保持不变。

### 5.3 只读 SQL 工具与财务计算

不要让模型拥有任意 SQL 执行权限。第一版工具应围绕用户意图提供参数化的领域函数：

- get_metric：公司、指标、期间范围、口径。
- compare_metric：公司列表、指标、期间和口径。
- get_quarterly_delta：公司、指标和最近几个期间。
- get_segment_breakdown：公司、指标和期间。
- search_documents：查询、公司、日期、来源类型、Top K。
- read_evidence：Evidence ID 和上下文范围。
- compare_disclosures：公司、主题和两个时间窗口。

底层由服务端生成受控 SQL，只能访问批准的视图；设置最大扫描字节数、执行时间、结果行数和内存。用户的权限上下文必须一路传入工具，不能让 Agent 自己修改租户或 ACL 参数。

DuckDB 的运行部署也有边界：POC 采用单写入者的索引/数据构建流程。不要让多个 ECS/Fargate 进程同时写同一个共享 DuckDB 数据库文件。查询 Worker 可以使用自己的实例读取 S3 Parquet，或使用构建完成的只读快照；共享写入和高并发需求出现后，再升级存储与查询服务。

## 6. Research Agent：使用 Deep Agents 作为研究 Harness

当前 POC 使用 LangChain Deep Agents 负责 Agent Harness，而不是直接从 OpenAI Responses API 手写一个工具调用循环。Deep Agents 提供 Supervisor / Agent Loop、Skills、Subagents、虚拟文件系统、上下文管理和可扩展 Middleware；其底层运行时使用 LangGraph。

如果选择 OpenAI 作为模型提供方，则通过 LangChain 的模型集成接入；后续也可以对照测试其他支持 Tool Calling 的模型。模型提供方不负责定义金融研究工作流，也不替代 Deep Agents 的委派、上下文管理和运行能力。

参考：[Deep Agents Overview](https://docs.langchain.com/oss/javascript/deepagents/overview) · [Deep Agents Customization](https://docs.langchain.com/oss/javascript/deepagents/customization) · [OpenAI Model Integration](https://docs.langchain.com/oss/javascript/integrations/chat/openai)

### 6.1 一个 Supervisor 足以开始

POC 不需要一开始就做多个专业 Agent。先用一个 Deep Agents Supervisor 负责：

1. 识别研究意图：公司研究、主题研究、同行比较、财报变化、指标查询或监控。
2. 整理实体和范围：公司、行业、时间窗口、文件类型和问题边界。
3. 产生研究计划：列出子问题、需要的事实和可验证证据。
4. 选择 Skills 与工具：决定何时检索文档、何时计算财务数据、何时比较披露。
5. 多轮调查：根据工具结果调整关键词、扩大或缩小范围、查找反例。
6. 验证证据：检查引用、数字、期间、单位、币种和来源是否一致。
7. 组织输出：给出结论、证据、限制条件和下一步研究问题。

先建立 Single Agent Baseline。只有评估证明并行专家 Agent 有收益后，再增加 Financial Analyst、Disclosure Analyst 或 Skeptical Reviewer 等 Subagents。Subagent 的职责是处理边界明确的独立子任务，不是为了增加 Agent 数量。

### 6.2 工具合同

建议第一版只开放这些只读工具：

| Tool | 输入 | 输出 |
|---|---|---|
| resolve_entity | 名称、ticker、CIK | issuer ID、alias 和匹配置信度 |
| search_documents | 查询、公司、日期、来源类型、ACL | 排序后的 chunk 和 evidence ID |
| read_evidence | Evidence ID、上下文范围 | 原文 span、章节和来源链接 |
| query_metric | issuer、metric、period、basis | 事实值、单位、期间、SQL/查询证据 |
| compare_peers | issuer 列表、指标、期间 | 可比较的指标矩阵和缺失原因 |
| compare_disclosures | 公司、topic、两个时间窗口 | 逐段变化、相反证据和引用 |
| run_document_grid | 文档集合、问题模板 | 每个单元格的结构化回答和证据 |

创建 Watchlist、发送邮件、发布报告等有副作用的工具不进入第一轮 POC。工具应返回可追溯的 Evidence ID 和数据定位，不要返回无法验证的自由文本。例如 query_metric 应返回 value、unit、period、basis、source_fact_id 和 query trace ID，由数据层生成计算轨迹。

### 6.3 研究计划示例

用户问：“过去一年半，半导体设备行业的需求趋势是否正在转弱？比较 A、B、C 三家公司。”

Supervisor 可以将问题拆解为：

- 找到三家公司最近六个季度的收入、订单或 backlog 指标（如果披露且定义可比）。
- 查询三家公司对客户需求、订单节奏、库存和交付周期的管理层表述。
- 对同一公司的季度间措辞进行比较，识别强化、弱化或新出现的风险信号。
- 查找供应链、客户资本开支和行业周期相关的相反证据。
- 区分“披露数据已经下滑”“管理层语气更谨慎”和“研究员推断行业可能转弱”三个不同层级。
- 给出公司间差异、证据日期与未能验证的部分。

Supervisor 可以先顺序使用 search_documents、query_metric 和 compare_disclosures。只有公司之间确实可以独立研究时，才将子任务委派给 Subagents。

### 6.4 强制结构化输出

最终结果使用 JSON Schema / Structured Output 约束，例如：

~~~json
{
  "research_question": "研究问题",
  "scope": {
    "issuers": ["issuer_A", "issuer_B"],
    "period": "2025Q3-2026Q4",
    "sources": ["SEC", "issuer_ir"]
  },
  "executive_summary": "简短结论",
  "findings": [
    {
      "claim": "可核验的主张",
      "claim_type": "reported_fact",
      "observation": "直接观察到的事实",
      "interpretation": "可能的含义",
      "confidence": "medium",
      "evidence_ids": ["ev_001", "ev_002"],
      "counter_evidence_ids": ["ev_003"],
      "caveats": ["不同公司的披露口径不完全一致"]
    }
  ],
  "unanswered_questions": ["目前资料无法验证的问题"]
}
~~~

claim_type 应区分 reported_fact、calculated_fact、management_statement 和 analyst_inference。Structured Output 约束的是输出结构，不会自动证明业务结论正确；仍需执行业务规则、来源和数值验证。
## 7. 证据链：最重要的质量门禁

每一条具体数字和重要事实都必须能够追溯。建议最小 Evidence 对象如下：

~~~json
{
  "evidence_id": "ev_001",
  "document_id": "sec:CIK:accession",
  "document_version": "sha256:...",
  "chunk_id": "chunk_...",
  "source_url": "https://www.sec.gov/Archives/...",
  "section": "Management's Discussion and Analysis",
  "page": 17,
  "char_start": 38120,
  "char_end": 39480,
  "exact_quote": "从来源中提取的原文片段",
  "retrieval_method": "bm25",
  "retrieval_score": 0.87,
  "supports_claim_ids": ["claim_001"]
}
~~~

Citation Validator 至少应验证：

- evidence ID 在当前用户权限下真实存在；
- 文档 URL、版本、章节和页码能解析；
- exact_quote 与该版本原文 span 一致；
- claim 的公司、指标、数值、期间与引用的上下文不矛盾；
- 计算结果引用实际 query / fact ID，而不是让模型伪造 SQL 证明；
- 多来源结论能区分支持证据和反向证据；
- 引用为空或证据不足时，输出“未找到足够证据”，不能凭空补齐。

可把证据关系视为轻量 Evidence Graph：

~~~text
Research Question
  └── Claim
       ├── Supporting Evidence
       │    ├── Source Document + Version
       │    └── Section / Page / Character Span
       ├── Counter Evidence
       └── Calculation Trace
            ├── Metric Definition Version
            └── SQL / Fact IDs
~~~

不要把检索分数当作事实可信度。BM25 分数、向量距离、来源等级、时间新鲜度和结论置信度是不同概念，应分别记录。

## 8. 复刻五种 AlphaSense 工作流

### 8.1 Generative Search：可回源的自然语言研究

输入一个问题和筛选范围，返回结构化报告。关键不是回答长度，而是每条关键主张都有准确证据。

UI 建议：

- 顶部展示 Research Plan 和实际搜索范围；
- 主体展示 3–7 条最重要的 Findings；
- 每条 Finding 显示事实/解释类型、时间范围、置信程度；
- 展开后查看原始摘录、上下文、来源文件和引用定位；
- 提供“查找反例”“比较上一季度”“查看计算 SQL”等后续动作。

### 8.2 Deep Research：多轮检索与交叉验证

Agent 需要有明确的循环预算：

- 最大研究步骤数；
- 每步最大召回文档数；
- 最终引用数量和最大上下文预算；
- 每次工具调用超时和 token/cost budget；
- 停止条件（证据覆盖足够、反证已检查、预算用尽或信息不足）。

研究步骤可并行化，但应先证明并行能提高召回或降低延迟。第一版一个 Orchestrator 顺序调用工具更容易调试和审计。

### 8.3 Smart Summaries：固定业务问题模板，不是固定答案

针对财报与电话会议建立版本化模板，例如：

- 本季度核心经营表现；
- 管理层对下季度 / 全年的指引；
- 需求、定价、订单、库存和客户行为；
- 毛利率、运营费用、资本开支和自由现金流；
- 竞争态势与新风险；
- Bull Case、Bear Case 和未知项。

模板是固定研究问题，答案必须由当前文档和指标数据动态生成。没有披露就返回 Not Disclosed，不要要求 LLM 根据行业经验补齐。

### 8.4 Generative Grid：多文档 × 多问题

Generative Grid 是 POC 中非常值得做的功能，因为它将一次性的 Agent 能力变成可复用的研究流程。

例子：对 10 家公司、最近 4 个季度的 40 份披露文件，批量回答：

| 文档 / 公司 | 需求趋势 | 定价压力 | 库存 | 资本开支 | 下季度指引 |
|---|---|---|---|---|---|
| A / Q1 | 结构化回答 + evidence | ... | ... | ... | ... |
| A / Q2 | ... | ... | ... | ... | ... |
| B / Q1 | ... | ... | ... | ... | ... |

每个单元格都要有 value、status、evidence IDs、not_found_reason 和 model_version。不要只存一张渲染后的表格，否则用户无法审计结果。

批量任务可以把文档摘要、主题分类和 Embedding 迁移到 OpenAI Batch API。官方文档当前说明 Batch 适合非实时任务，提供比同步调用低 50% 的价格和 24 小时完成窗口；具体可用模型仍应在执行时核对。[OpenAI Batch API](https://developers.openai.com/api/docs/guides/batch)

### 8.5 Monitoring：从主动搜索转成增量提醒

Monitoring 的 POC 逻辑可以很直接：

1. 用户订阅公司、主题、关键指标或一组监控问题。
2. 新文件通过 S3 事件或定时抓取进入 ingestion。
3. 解析和抽取后，与上一版本 company snapshot 比较。
4. 对重要指标计算数值变化，对披露内容计算主题、措辞和新风险变化。
5. 生成变化摘要，附上新旧两组证据。
6. 经过去重、冷却期和告警阈值后推送邮件或 Web App 通知。

事件驱动适合“新文件已到达”，定时任务适合“某个来源今天是否有更新”。二者可以共存。由于 S3 事件是至少一次投递，监控记录应以 source version、document hash、watchlist ID 和 processing version 生成去重键。

## 9. OpenAI API 的使用策略

OpenAI 在当前 POC 中是可选的模型与数据 API 提供方，不负责充当 Agent Harness。相关能力使用方式如下：

| API 能力 | 使用位置 | 设计原则 |
|---|---|---|
| Deep Agents + LangChain Model Integration | 在线研究 Agent | Deep Agents 管理 Agent Loop / 委派；模型只提供推理与 Tool Calling 能力 |
| Embeddings | 新文档入库和查询向量化 | 与 chunk/version/model ID 绑定 |
| Structured Outputs | Findings、Grid 单元格、摘要和监控事件 | Schema 校验后再进行领域验证 |
| Batch API | 大批量 Embedding、标签、摘要和回归评估 | 只用于不要求实时返回的任务 |

模型调用不应该成为系统的存储层，也不能成为计算层。对于收入增长率、毛利率变化、自由现金流、季度差值等数值，DuckDB 使用经过审批的指标定义执行；模型只负责解释数据所代表的情况。

**尽量不要将整份财报发给模型。** 检索和聚合尽量在 AWS 域内完成，只把回答当前问题所必需的片段、来源定位、少量财务结果和业务语义说明发送给 API。对内部或授权资料，先确认组织的数据处理、保留和供应商政策，再确定是否可以发送，以及是否需要脱敏或排除。

## 10. 安全、权限与运营

POC 即使只处理公开 SEC 文件，也应该尽早建立正确的权限边界。

- **AWS 身份**：ECS Task Role / Instance Role 最小权限访问指定 S3 prefix；不要将长期 Access Key 放入代码或配置文件。
- **S3 安全**：Block Public Access、SSE-KMS、Versioning、访问日志、生命周期与保留策略。
- **网络**：应用和数据处理 Worker 放在私有子网；按实际需求使用 S3 VPC Endpoint 和出站访问控制。
- **租户隔离**：内部资料按 tenant / workspace / document ACL 管理。检索之前就必须把权限条件加入过滤。
- **OpenAI 密钥**：使用 Secrets Manager 或等价密钥管理服务，密钥仅由后端读取，不下发给浏览器。
- **数据最小化**：模型仅接收必要证据片段；记录发送的数据类型、目的、模型版本和调用记录。
- **可审计性**：保存 tool call、SQL trace、evidence IDs、模型版本、Prompt/Schema 版本、执行时间和成本。
- **失败策略**：缺少来源、ACL 不确定、指标口径未审批、引用校验失败或模型输出不完整时，降级为“无法验证”，而不是猜测。

## 11. POC 实施路线与验收指标

建议拆为五个阶段。阶段完成后再扩展，不要把 UI、模型编排和数据准确性同时做成一个大任务。

| 阶段 | 交付物 | 验收重点 |
|---|---|---|
| P0：数据基线 | 10–20 家公司、公开 SEC / IR 文档、CIK / alias、指标目录 | 文件来源和授权可追溯；原文与解析版本可重建 |
| P1：数据湖与解析 | S3 raw/bronze/silver、document/chunk、Evidence Span | hash 去重、事件幂等、页码/章节/span 定位准确 |
| P2：检索与分析 | FTS/BM25、Embedding、小规模向量实验、DuckDB 指标工具 | 人工标注问题集的 Recall@10；指标 SQL 对账 |
| P3：Agent 与摘要 | Research Agent、Citations、Smart Summary、Deep Research | 关键主张必须有证据；反向证据与缺失信息可见 |
| P4：Grid 与 Monitoring | 文档 × 问题矩阵、增量快照、Watchlist 告警 | 批量结果每格可追溯；事件重复不产生重复告警 |

首轮可设以下**目标值**，它们是 POC 验收门槛，不是现有系统已达到的性能承诺：

- 100% 的数字结论必须能回溯到经过批准的 financial fact 或 DuckDB 计算 trace，并标明期间、单位和口径。
- 至少 95% 的引用能够定位到正确的原文版本及具体 span；错误引用应在发布前被 Validator 拦截。
- 对人工标注的金融研究测试集，Hybrid Retrieval 的 Recall@10 目标大于 0.80。
- 所有已批准的指标定义通过 known-answer / 独立 SQL 回归测试。
- 同一 S3 对象事件重复投递不会重复入库、重复跑完整嵌入或产生重复提醒。
- 每次研究任务能够统计模型 token、API 成本、检索成本、工具调用数和端到端延迟。

### 最小演示脚本

POC Demo 可以围绕一个明确问题完成：

> 比较三家半导体设备公司的最近六个季度收入和毛利率变化，并分析管理层对订单、客户需求和下一季度展望的表述是否同步转弱。所有数字和重要结论都要给出来源。

演示流程：

1. 在 Workbench 选择三家公司和时间范围。
2. Agent 先查询三个公司的指标可比性、单位与财年定义。
3. DuckDB 返回收入和毛利率季度数据及计算 trace。
4. Agent 检索 10-K、10-Q、8-K、IR News 和有授权的电话会议纪要。
5. 进一步比较上一季度与当前季度关于需求、订单、库存和指引的表述。
6. Agent 找出支持和反对“需求转弱”的证据。
7. 输出公司比较表、关键变化、原文引用、数据口径说明和未解决问题。
8. 将同一组问题保存为 Grid 模板，并订阅下一次披露的变化。

这一个演示就能同时验证结构化分析、非结构化检索、跨文件研究、证据追溯和可重复工作流。

## 12. 成本和性能策略

- 原始资料、解析文本和 Parquet 存在 S3；不要为了方便而把每份文件重复塞进模型上下文。
- 新文件解析后只对发生变化的 chunk 生成 embedding；基于 text hash 和模型版本缓存。
- 离线文档分类、主题标签、初始摘要和 embedding 尽可能走 Batch API；在线问答只处理当前请求所需内容。
- 用 BM25 缩小候选集合后再做语义召回和 rerank，减少无用上下文。
- 对公司 profile、指标快照、常用主题和 Grid 模板做版本化缓存，但必须记录数据更新时间。
- Agent 采用步骤数、候选文档数、token、时间和费用上限；超过预算时应返回部分研究结果和未完成原因。
- 先记录真实成本和质量，再决定是否增加小模型分类器、规则或缓存。不要在没有评估的情况下过度优化。

## 13. 明确不在 POC 范围内的内容

1. **复制 AlphaSense 内容库**：没有合同授权，就不能将经纪商研究和专家访谈当作可自由抓取的公共资料。
2. **全市场实时行情和一致预期**：这些通常需要独立授权的数据服务；不能用 SEC filings 替代。
3. **成熟的多租户向量数据库能力**：DuckDB VSS 的当前实验性和内存约束需要正视。达到规模后再扩展专用检索系统。
4. **任意 SQL Agent**：用户输入和模型生成 SQL 都不能直接越过工具层执行。
5. **无人审查的投资建议**：系统提供研究材料和证据，不替代投资决策、合规审查或专业研究判断。
6. **一开始就采用多 Agent**：先建立单 Agent、可重放的工具调用与评估集；并行 Agent 应由可测量的质量或延迟收益驱动。

## 14. 最终建议

这套 POC 最重要的顺序是：

**先建可追溯的金融语料和财务语义，再建混合检索与证据校验，最后让 Agent 通过工具把研究流程串起来。**

推荐的初始技术形态：

- S3：唯一权威原始数据存储与版本化归档。
- DuckDB：单机分析、财务指标、BM25 和小规模向量检索实验。
- OpenAI Responses API：Agent 规划、Function Calling、Structured Outputs 和 Embeddings。
- AWS Lambda / ECS Fargate：采集、解析、批量计算和在线工具服务。
- EventBridge / SQS：事件接收、重试、定时任务和监控触发。
- Web App：Generative Search、Smart Summary、Grid、Watchlist 和证据查看器。

后续规模化时，可以替换向量检索、SQL 分析和任务编排的具体实现，而不应改变 Evidence ID、Metric Definition、Tool Contract 和 Research Result Schema。它们才是平台长期稳定的接口。

**判断 POC 是否成功，不看 Agent 能否写出一篇漂亮报告，而看分析师能否用两次点击核验每条关键结论，并且用相同模板重复完成下一家公司、下一份财报和下一季度的研究。**

## 参考资料

### 产品机制

1. [Snowflake CoWork（原 Snowflake Intelligence）](https://www.snowflake.com/en/product/snowflake-cowork/)
2. [Snowflake Cortex Agents 文档](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents)
3. [Snowflake：从 Cortex Analyst 迁移至 Cortex Agents](https://docs.snowflake.com/en/release-notes/2026/other/2026-08-28-cortex-analyst-transition-cortex-agents)
4. [AlphaSense Financial Research Platform](https://www.alpha-sense.com/solutions/financial-research-platform/)
5. [AlphaSense Generative Search：交互和研究计划](https://help.alpha-sense.com/hc/en-us/articles/41666587181203-Interacting-with-Generative-Search)
6. [AlphaSense Generative Grid](https://help.alpha-sense.com/hc/en-us/articles/41680141048979-Leveraging-Generative-Grid)
7. [AlphaSense Platform / Monitoring](https://www.alpha-sense.com/platform/)

### 数据和基础设施

8. [SEC EDGAR Application Programming Interfaces](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
9. [Amazon S3 Event Notifications](https://docs.aws.amazon.com/AmazonS3/latest/userguide/EventNotifications.html)
10. [DuckDB：从 S3 读取 Parquet](https://duckdb.org/docs/current/guides/network_cloud_storage/s3_import)
11. [DuckDB Full-Text Search / BM25](https://duckdb.org/docs/current/core_extensions/full_text_search)
12. [DuckDB Vector Similarity Search / VSS](https://duckdb.org/docs/current/core_extensions/vss)

### OpenAI API

13. [Responses API Overview](https://developers.openai.com/api/reference/responses/overview)
14. [Function Calling](https://developers.openai.com/api/docs/guides/function-calling)
15. [Structured Outputs](https://developers.openai.com/api/docs/guides/structured-outputs)
16. [Embeddings](https://developers.openai.com/api/docs/guides/embeddings)
17. [Batch API](https://developers.openai.com/api/docs/guides/batch)

### 仓库内相关设计
- [金融 Deep Research：完整 Options、研究方法论与业界最佳实践](./alpha-sense-like-deep-research-industry-best-practices.md)
- [金融 Deep Research：方法 Options、任务路由与执行策略目录](./alpha-sense-like-deep-research-method-options-and-routing.md)
- [Deep Research 与 Generative Grid：任务拆解、Options 与双架构设计](./alpha-sense-like-deep-research-and-generative-grid-design.md)

18. [用自有 Agent 实现 Snowflake Query Insights](./snowflake-query-result-insights-chrome-extension-plan.md)
19. [Snowflake Semantic View 实验室](./snowflake-semantic-view/README.md)
