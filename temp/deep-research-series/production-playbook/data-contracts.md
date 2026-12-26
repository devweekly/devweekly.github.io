# 金融研究数据与证据契约

本文定义 Research Workbench 中需要长期保持一致的数据对象和字段语义。它是 S3 / Parquet / DuckDB、Tools / MCP、Deep Agents Skills 与报告模板之间的业务契约，不是要求另建一套数据平台或通用框架。

## 1. 基本约束

1. 原始来源、标准化事实、计算结果、证据和分析结论必须分层保存，不能把模型生成的文本当成原始事实。\n2. 不能确认首次公开时刻时，不得构造午夜时间戳；应保存 public_available_date 与 public_available_time_precision，并由 As-of 规则判断是否足以纳入。
2. 每个对象有稳定 ID 和版本；引用通过 ID 关联，不依赖文件名或行号猜测。
3. 原始文件和已发布报告不可覆盖。更正、重述和重新抽取必须创建新版本，并保留 supersedes 关系。
4. 所有时间字段使用带时区的 ISO 8601 时间戳；仅日期字段必须明确其语义。
5. 金额使用 Decimal / 精确数值类型，不以二进制浮点数作为财务事实的存储精度。
6. 业务数据对象应能追溯到 source document 和 source location；无法回溯的字段不得标记为已核验。

## 2. 核心对象

### 2.1 Source Document：来源文件

| 字段 | 必需 | 说明 |
|---|---|---|
| source_document_id | 是 | 稳定唯一 ID |
| issuer_id | 条件必需 | 公司主体 ID；非公司来源可为空 |
| title / document_type | 是 | 文件标题和类型，如 10-Q、10-K、Earnings Release、Transcript |
| canonical_url | 是 | 原始来源 URL 或来源系统中的稳定地址 |
| public_available_at | 条件必需 | 能核验到具体时刻时记录带时区时间戳；不得猜测午夜或用抓取时间替代 |\n| public_available_date | 条件必需 | 来源只公布日期时记录 YYYY-MM-DD，配合时间精度字段使用 |\n| public_available_time_precision | 是 | second / minute / date / unknown；标记公开时间的真实精度 |
| accepted_at | 条件必需 | 监管机构接收时间；不能自动等同于公开时间 |
| period_start / period_end | 条件必需 | 文件所描述的财务期间 |
| retrieved_at | 是 | 系统实际获取时间；不得替代公开时间 |
| source_version | 是 | 版本号、提交 accession、文件修订号或内容版本 |
| content_sha256 | 是 | 获取到的原始文件内容 Hash |
| raw_uri | 是 | 原始文件归档位置 |
| license_status / allowed_use | 是 | 使用许可状态和允许用途 |
| supersedes_document_id | 否 | 被该版本更正或替代的来源 ID |
| ingestion_status | 是 | 下载、解析、校验状态 |

### 2.2 Source Location：原文定位

| 字段 | 必需 | 说明 |
|---|---|---|
| source_location_id | 是 | 稳定定位 ID |
| source_document_id / source_version | 是 | 精确指向来源文件版本 |
| locator_type | 是 | page、section、table、row、paragraph、xbrl_fact、text_span 等 |
| page / section / table / row | 条件必需 | 与 locator_type 对应的原文位置 |
| text_start / text_end | 条件必需 | 可选字符区间，必须相对于明确的解析版本 |
| xbrl_context_id / fact_tag | 条件必需 | XBRL 事实定位信息 |
| excerpt | 推荐 | 与定位一致的短摘录 |
| excerpt_sha256 | 推荐 | 摘录 Hash，帮助发现解析或版本变化 |

页码必须说明是 PDF 页码还是文件显示页码；HTML / XBRL 来源不能虚构页码，使用章节、表格、Fact Tag 或段落定位。

### 2.3 Financial Fact：原始财务事实

| 字段 | 必需 | 说明 |
|---|---|---|
| fact_id | 是 | 稳定唯一 ID |
| issuer_id | 是 | 主体 ID |
| concept_id / source_tag | 是 | 标准概念和原始披露 Tag |
| value / unit / currency / scale | 是 | 精确数值、单位、币种和数量级 |
| period_type | 是 | instant 或 duration |
| period_start / period_end | 条件必需 | duration 期间；instant 使用 period_end |
| fiscal_year / fiscal_period | 推荐 | 公司财年和财季标签 |
| dimensions | 推荐 | 分部、地区、产品等 XBRL 维度 |
| accounting_basis | 是 | reported、GAAP、non-GAAP、company_defined 等 |
| source_document_id / source_location_id | 是 | 原始出处 |
| public_available_at | 是 | 此事实可公开获知的时间 |
| filed_or_published_version | 是 | 对应的提交 / 发布版本 |
| fact_status | 是 | reported、restated、reclassified、estimated 等 |

原始事实必须原样保留。币种换算、单位换算、季度差值和比率计算应生成新的标准化值或 Metric Trace，不得覆盖原始 Fact。

### 2.4 Metric Definition：指标定义

每个稳定指标至少登记：

- metric_id、名称和业务解释；
- 分子、分母、计算公式（如适用）；
- 主体范围和分部范围；
- 期间语义（instant / duration / discrete quarter / YTD / annual）；
- 单位、币种和数量级规则；
- 会计口径及允许的变体；
- 适用条件、不可比条件和缺失处理规则；
- definition_version、生效日期和维护责任人。

公司自定义 KPI 必须使用独立 metric_id，不能仅因名称相似而映射为同一个标准指标。

### 2.5 Metric Trace：计算轨迹

每个计算结果至少包含：

- metric_trace_id、metric_id、definition_version；
- issuer_id、segment_id、period_start、period_end；
- input_fact_ids；
- formula 或 SQL / query 标识及版本；
- 精确输入值、输出值、单位和币种；
- rounding_rule；
- data_snapshot_id；
- as_of_instant；
- validation_status 和异常说明。

无法列出完整 input_fact_ids 或复算公式时，不得标记为 VERIFIED。

### 2.6 Evidence、Claim 与关联

**Evidence** 保存“来源支持什么”，至少包括 evidence_id、source_document_id、source_version、source_location_id、evidence_type、excerpt、public_available_at、relevance 和 caveats。

**Claim** 保存“报告声称什么”，至少包括 claim_id、report_id、claim_type、claim_text、status、risk_level 和 reviewer_status。

**Claim Evidence Link** 保存 Claim 与 Evidence / Metric Trace 的关系，至少包括 claim_id、evidence_id 或 metric_trace_id、relation（supports / contradicts / qualifies）、review_status 和 reviewer_note。

不得把一条长句作为单个 Claim，掩盖其中有事实、推断和假设混合的情况。关键 Claim 必须有关联证据或计算轨迹；分析判断允许多条证据共同支持，但应明确标为 analyst_inference。

### 2.7 Report Run：运行快照

每次研究运行固定记录：

- run_id、用户请求、scope、issuer 集合和期间；
- as_of_instant 及 timezone；
- source_policy_version、metric_dictionary_version；
- 输入 document IDs / versions 和 data_snapshot_id；
- model provider / model ID、Skills 版本、Tools 配置；
- Agent / LangSmith trace 引用；
- 输出 report_id、报告版本和审批状态；
- 成本、耗时、重试、失败和人工修改记录。

## 3. 关系与数据流

```text
Source Document
  ├── Source Location
  └── Financial Fact
        └── Metric Trace
              └── Claim
Source Location
  └── Evidence
        └── Claim
Claim + Evidence / Metric Trace
  └── Report Artifact
        └── Analyst Review / Approval
```

LangSmith Trace 记录运行过程，不代替 Source Document、Evidence 或 Metric Trace。

## 4. 最低数据质量规则

- 外键引用必须存在，不能留下悬空 Evidence ID、Fact ID 或 Claim ID。
- 原始文件 Hash、来源版本和许可状态不可缺失。
- 每个重要引用必须能打开准确来源版本和原文位置。
- financial_fact 的单位、币种、期间和 accounting_basis 必须明确。
- 缺失值保持 NULL / NOT_REPORTED，不得自动填 0。
- 重述值与原始值并存，并通过版本关系关联。
- 所有计算结果可由输入 Fact 和公式重新计算。
- 未知、未检索、未披露和不可访问是不同状态。

## 5. 适用边界

当前阶段把这些契约用于 S3 文件元数据、Parquet 表、DuckDB 查询、Evidence / Claim 工件和报告模板。不要仅为这些字段创建独立微服务，也不要提前建设通用 Schema Registry。只有出现跨团队共享、版本兼容或多数据源治理的真实问题后，再评估集中式注册服务。

相关规则见：[As-of 与期间语义](./as-of-and-period-rules.md)、[金融指标字典](./metric-dictionary.md)、[报告验证用例](./report-validation-cases.md)。
