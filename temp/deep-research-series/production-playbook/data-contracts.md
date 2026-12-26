# 金融研究数据与证据契约

本文定义 Research Workbench 中需要长期保持一致的数据对象和字段语义。它是 Snowflake、Deep Agents Tool、Skills 与报告模板之间的业务契约；不绑定 S3、Parquet、DuckDB、MCP 或某一种报告存储。

## 1. 基本约束

1. 原始来源、标准化事实、计算结果、证据和分析结论必须分层保存，不能把模型生成的文本当成原始事实。
2. 不能确认首次公开时刻时，不得构造午夜时间戳；应保存 public_available_date 与 public_available_time_precision，并由 As-of 规则判断是否足以纳入。
3. 每个对象有稳定 ID 和版本；引用通过 ID 关联，不依赖文件名或行号猜测。
4. 原始文件和已发布报告不可覆盖。更正、重述和重新抽取必须创建新版本，并保留 supersedes 关系。
5. 所有时间字段使用带时区的 ISO 8601 时间戳；仅日期字段必须明确其语义。
6. 金额使用 Decimal / 精确数值类型，不以二进制浮点数作为财务事实的存储精度。
7. 业务数据对象应能追溯到 source document 和 source location；无法回溯的字段不得标记为已核验。

## 2. 核心对象

### 2.1 Source Document：来源文件

| 字段 | 必需 | 说明 |
|---|---|---|
| source_document_id | 是 | 稳定唯一 ID |
| issuer_id | 条件必需 | 公司主体 ID；非公司来源可为空 |
| title / document_type | 是 | 文件标题和类型，如 10-Q、10-K、Earnings Release、Transcript |
| canonical_url | 是 | 原始来源 URL 或来源系统中的稳定地址 |
| public_available_at | 条件必需 | 能核验到具体时刻时记录带时区时间戳；不得猜测午夜或用抓取时间替代 |
| public_available_date | 条件必需 | 来源只公布日期时记录 YYYY-MM-DD，配合时间精度字段使用 |
| public_available_time_precision | 是 | second / minute / date / unknown；标记公开时间的真实精度 |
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
- formula 或 query 标识及版本；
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

- run_id、report_id、用户请求、scope、issuer 集合和期间；
- status、status_history、interrupt_ref；
- as_of_instant 及 timezone；
- source_policy_version、metric_dictionary_version；
- 输入 document IDs / versions 和 data_snapshot_id；
- model provider / model ID、Skills 版本、Tools 配置；
- Agent / LangSmith trace 引用；
- 输出报告版本、report_status、acceptance_status、idempotency_key 和 content_sha256；
- 成本、耗时、重试、失败和人工修改记录；
- 写入版本控制字段 expected_version / updated_at，供乐观锁检查。

## 3. 运行状态与写入规则

任务状态统一使用以下枚举：

| 状态 | 含义 | 设置方 / 触发条件 | 允许的后续状态 |
|---|---|---|---|
| QUEUED | 已受理，尚未执行 | API / 调度入口 | RUNNING、CANCELLED |
| RUNNING | 正在执行 | Runtime 在开始或恢复时设置 | NEEDS_REVIEW、PARTIAL、COMPLETED、FAILED、CANCELLED |
| NEEDS_REVIEW | 等待人工输入或审批 | Runtime 收到 interrupt / approval request | RUNNING、CANCELLED |
| PARTIAL | 预算耗尽或非关键步骤失败，已有可用部分结果 | 服务端预算控制或 Supervisor 汇总 | RUNNING（获批续跑）、COMPLETED、FAILED |
| COMPLETED | 执行结束，工件已保存 | Runtime / 最终写入确认 | 不可变终态 |
| FAILED | 无法继续且无可交付结果 | Runtime 在不可恢复错误后设置 | 不可变终态；新尝试创建新 run_id |
| CANCELLED | 用户或授权管理员取消 | API / Runtime | 不可变终态 |

`NEEDS_REVIEW` 只能由明确的人工审批 / 输入中断触发；Deep Agents 发出中断后写入 `interrupt_ref`。若底层使用 LangGraph interrupt，其节点 / ID 属于 Runtime 内部实现细节。人工恢复后先记录审批结果，再由 Runtime 将状态迁回 `RUNNING`。预算服务端触顶时停止新增非关键调用并设置 `PARTIAL`；不能由模型自行宣布预算已用尽。状态变更必须追加到 `status_history`，不覆盖历史。

运行状态、报告生命周期和验收结果使用不同字段，不能混为一个状态：

- **Run Status**：`QUEUED / RUNNING / NEEDS_REVIEW / PARTIAL / COMPLETED / FAILED / CANCELLED`，描述一次任务执行到哪里；
- **Report Status**：`DRAFT / IN_REVIEW / APPROVED / PUBLISHED / ARCHIVED`，描述报告工件处于什么流程阶段；
- **Acceptance Status**：`PASS / PASS_WITH_ISSUES / FAIL / BLOCKED`，描述报告质量门槛和业务验收结果。

报告未进入审核前，Acceptance Status 可以为空；不能用 `SOURCE_VERIFIED_DRAFT` 代替上述任一枚举。

### 3.1 幂等写入与并发控制

- 每次报告写入使用稳定的 `report_id + version + idempotency_key`；相同幂等键重复请求必须返回同一写入结果，不得创建重复版本。
- 更新现有报告时必须提交 `expected_version`；服务端仅在当前版本匹配时写入新版本，否则返回冲突并要求重新读取。
- 同一正式报告只允许一个最终整合写入者；Subagent 不直接覆盖正式报告。
- 每个 run 的工件放入 `runs/{run_id}/...`，报告版本放入 `reports/{report_id}/v{version}/...`；不可把不同 run 的临时文件平铺到共享报告目录。
- 写入超时后先按 idempotency_key 查询结果，禁止盲目重试。

## 4. 关系与数据流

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

LangSmith Trace（如启用）记录运行过程，不代替 Source Document、Evidence 或 Metric Trace。

## 5. 最低数据质量规则

- 外键引用必须存在，不能留下悬空 Evidence ID、Fact ID 或 Claim ID。
- 原始文件 Hash、来源版本和许可状态不可缺失。
- 每个重要引用必须能打开准确来源版本和原文位置。
- financial_fact 的单位、币种、期间和 accounting_basis 必须明确。
- 缺失值保持 NULL / NOT_REPORTED，不得自动填 0。
- 重述值与原始值并存，并通过版本关系关联。
- 所有计算结果可由输入 Fact 和公式重新计算。
- 未知、未检索、未披露和不可访问是不同状态。

## 6. 适用边界

当前阶段以 Snowflake 作为必选结构化数据源，将这些契约映射到 Snowflake 的实际表 / 视图，并用于 Deep Agents Tool 的输入输出、Evidence / Claim 工件和报告模板。S3、Parquet、DuckDB、MCP、独立查询服务和集中式 Schema Registry 都是可选项；只有出现明确的规模、格式、集成或治理需求后再评估。

核心对象的机器可读契约统一维护在 [data-contract.schema.json](../poc/data-contract.schema.json)，覆盖 Source Document、Source Location、Financial Fact、Metric Definition、Metric Trace、Evidence、Claim、Claim Evidence Link、Run Manifest、Report Artifact 和 Financial Data Query。查询工具入口 [query-tool.schema.json](../poc/query-tool.schema.json) 只引用其中的 Financial Data Query 定义，不再复制字段。此 Schema 是后续 Tool / ETL / 数据校验的唯一字段来源；本文表格解释字段语义，不另行发明字段。相关规则见：[As-of 与期间语义](./as-of-and-period-rules.md)、[金融指标字典](./metric-dictionary.md)、[报告验证用例](./report-validation-cases.md)。
