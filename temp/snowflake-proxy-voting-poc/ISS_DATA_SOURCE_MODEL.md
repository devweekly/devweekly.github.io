# ISS Proxy Voting 数据源边界与 POC 建模建议

## 结论

当前 POC 不应把整套 proxy voting 业务数据都标成“来自 ISS”。更准确的业务边界是：

- ISS / ISS STOXX 提供的外部治理数据与投票服务数据；
- 资产管理人、投资顾问或机构客户自己的持仓、投票意向和定制政策；
- 托管行、代理银行、投票执行渠道返回的受理、确认、执行结果；
- POC 自己的运营工作流状态、人工修订与审计记录。

这些来源会在 meeting / ballot / account voting instruction 的业务流程中汇合，但不是同一个 source-of-truth。

## ISS 官方资料能确认什么

ISS STOXX 的 Global Proxy Distribution 介绍说明：

1. Meeting Announcement & Agenda Data 由其全球分析团队从原始市场公告中采集，可作为独立 data feed 提供，也可以作为端到端外包服务的一部分。
2. End-to-End Outsourcing 覆盖 proxy distribution 和 voting，渠道包括其平台、ProxyExchange、SWIFT 或定制安排。
3. Meeting Results Data 会被收集、标准化并整合进 ProxyExchange / 工作流。
4. 投票服务涉及与 custodian banks 配合、将客户持仓与收到的 ballots 对账。
5. ISS 的治理研究、投票建议和政策能力是另一类数据/服务，不应与客户最终发出的投票指令混为一谈。

官方资料：
- Global Proxy Distribution: https://www.iss-stoxx.com/solutions/stewardship/global-proxy-distribution/
- End-to-End Voting: https://www.iss-stoxx.com/solutions/stewardship/end-to-end-voting/
- Investor Workflow Solutions: https://www.iss-stoxx.com/solutions/stewardship/investor-workflow-solutions/
- Voting Policy Gateway: https://www.iss-stoxx.com/solutions/stewardship/voting-policy-gateway/
- ISS STOXX Data & Analytics: https://www.iss-stoxx.com/data-analytics/

注意：集团级 Data & Analytics 页面介绍的 API、feeds、SFTP 或 Snowflake 等交付方式，不足以证明某个具体 Proxy Voting / Governance 产品合同就使用相同的交付路径、schema、region 或频率。必须以当前订阅的 ISS 产品、合同、接口文档和 technical onboarding 为准。

## 建议的数据归属

| 业务对象 | 推荐系统/数据来源 | 当前 POC 做法 | 修改原则 |
|---|---|---|---|
| Issuer / security reference | Reference data vendor / internal security master；ISS 可能提供映射 | 随机合成 issuer | 保留外部 source key 与内部 issuer/security key 的映射 |
| Meeting notice / meeting date / cutoff | ISS meeting & agenda feed、原始市场公告或其他授权上游 | 随机合成 meeting_case | 增加 source_system、vendor_meeting_id、source_revision、published/effective timestamps 等 lineage 元数据 |
| Agenda / ballot / proposal | ISS agenda/ballot information，基于市场公告采集 | 随机合成 agenda_item | 保存 vendor proposal key、原始标题/分类、来源文件或公告引用、revision |
| Governance research / voting recommendation | ISS research / policy products，并叠加客户自定义政策 | 用 mgmt_rec / recommendation 简化模拟 | 分开保存 management recommendation、ISS research recommendation、client policy result 和最终 client instruction |
| Client holdings / voting entitlement | Custodian / IBOR / portfolio accounting / client position source | 随机合成 account_position | 明确 position_as_of、custodian、account、security、entitlement 与源系统；不要直接标为 ISS 原始数据 |
| Client vote intention / instruction | Asset manager / investment team / client mandate / user action | vote_instruction | 这是内部运营数据；保留操作者、版本、指令来源与审计流水 |
| Ballot distribution / vote submission | ProxyExchange / SWIFT / custodian / local agent / custom channel，按合同和市场配置 | 只有内部状态字段 | 增加 channel、outbound request/reference、submit time、acknowledgement 和回执关联 |
| Vote confirmation / meeting results | Voting channel / custodian / agent / ISS results data，按实际服务边界 | status/recon_status 简化模拟 | 区分“已发送”“渠道受理”“代理机构确认”“最终会议结果”，不要都折叠成 CONFIRMED |

## 对当前 POC 的影响

### 仍然成立的部分

当前 POC 的核心问题是：多个运营用户在同一张 Snowflake 普通表上同时执行 UPDATE / DELETE，真实并发时锁等待、失败率与重试会怎样。对此，合成数据可以成立。issuer 名称、客户账户或真实 ISS 行情并不会改变普通表的锁语义。

所以不要为了“数据源换成 ISS”而把 E1–E7 的事务负载改成只读 ISS 文件，或把所有字段改成 ISS 字段。那会把测试问题改掉。

### 需要补的部分：独立 E8 feed ingestion 测试

当前模型还不能代表真实 ISS feed 到达和修订流程。建议作为独立 E8 数据接入负载，而不是混入 E4 用户交互负载：

1. **原始接收层**：按实际交付方式接收文件/API/数据共享并保留原始 payload，不覆盖历史版本。若实际合同交付是文件，测试整批文件到达；若是 API，再按 API 实际分页、批量和速率限制测试。
2. **幂等和重投**：同一文件或 record 重复送达时不能重复创建会议/议案，识别 duplicate delivery。
3. **修订与撤销**：同一 meeting / proposal 的后续公告可能修订、补充或撤销。保留 source revision、source timestamp 和 ingestion run；不要仅凭自然键无条件覆盖。
4. **标准化与映射**：把 vendor meeting / proposal identifiers 映射到内部 issuer/security/meeting/agenda keys；记录映射版本与未匹配情况。
5. **工作流读模型**：ISS 原始 feed / research 与运营中的客户持仓、投票偏好、投票指令分离，必要时构造可查询的当前态投影。
6. **结果和回执**：提交渠道受理、代理确认、最终会议结果要区分事件来源和业务状态；保留 outbound request 与 inbound acknowledgement 的关联键。

建议至少在 ingestion metadata 中保留以下技术血缘字段（这是 POC 建议，不是声称 ISS 原生一定提供这些列）：

- source_system / source_product
- source_file_id 或 source_request_id
- source_record_key / vendor_meeting_id / vendor_proposal_id
- source_revision / source_published_at / source_effective_at
- ingestion_run_id / ingested_at
- payload_hash / raw_payload_location
- supersedes_source_record_key（用于表达修订/撤销的替代关系）

真实字段名称、可用键、更新时间语义、删除/撤销语义和交付频率，必须以 ISS 合同、样例 feed、API 文档和 onboarding 规格为准。

## 推荐的 POC 结构

- **E1–E7：运营事务并发测试**。保留现在的合成用户与业务负载；真实 ISS 源数据可替换参考数据，但不能改变单行/批量 UPDATE、热点写入和多用户生命周期负载。
- **E8：ISS feed 接入与数据修订测试**。基于真实样例文件/API schema 构造 STAGE → RAW append-only → NORMALIZED / canonical tables 的负载；测文件/批次大小、重复投递、修订更新、MERGE/INSERT 策略、幂等率、处理延迟、失败隔离和回放能力。
- **对照分析**：把 E8 ingestion/update load 与 E4 人机交互写入分开跑，也可最后叠加一轮混合负载，观察 feed ingestion 是否加剧操作表上的 DML lock contention。

不要在拿到 ISS 样例数据前就设计最终 ISS raw schema。下一步应向 ISS/供应商联系人取得脱敏样例 feed、数据字典、delivery SLA、revision/deletion semantics、唯一键定义、历史回补方式与确认/回执格式，再据此落地 E8。

## 本轮 POC 的明确决定

- 当前合成数据继续用于验证普通表并发锁争用。
- meeting / agenda / recommendation / result 域下一轮加入 source lineage，不冒充 ISS 原生字段。
- 客户持仓、客户投票偏好、内部指令、对账差异、执行回执必须保留各自 source-of-truth。
- 本轮不未经验证地导入真实 ISS 数据，也不把 ISS feed ingestion 与操作员在线写入混为同一项性能结果。
