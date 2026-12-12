# Snowflake Proxy Voting PoC：Standard Table 写入性能与服务端优化分析

> 日期：2026-12-12  
> 范围：Snowflake Standard Table；Python 优先（Node.js 可选）；AWS 环境；不使用 Hybrid Table；尽量不增加 AWS 托管服务。  
> 结论性质：架构分析与实施建议，最终参数必须由 PoC 压测和 Query History 验证。

## 1. 执行摘要

当前约束已经明确：

1. **不能使用 Snowflake Hybrid Table**，本文不把它作为备选方案。
2. 服务端使用 **Python**；Node.js 仅作为可选比较，不以 Java 为方案基础。
3. **尽量不增加 SQS、Kinesis 等额外 AWS 服务**。
4. Python/Node.js 服务可能部署多个 instance，任何内存队列、锁、批处理器都必须考虑跨进程、跨主机协调。
5. Snowflake 目标表必须是 Standard Table。

在这些约束下，建议优先采用：

- Python 服务内实现轻量、有界的 Batch Writer，把单条写入合并为批量 INSERT。
- 多 instance 场景采用“每个 instance 可收集批次 + 数据库侧租约/协调 + 有界并发”的设计；不能依赖进程内 mutex 保证全局串行。
- 对可审计的业务状态变化，评估 append-only event log；但不要直接把 Snowflake 当作高并发 OLTP event store，也不要把完整 Event Sourcing 当作第一阶段必选项。
- 将频繁变更的当前状态投影与不可变历史事件分开。尽量将 Snowflake 写入从逐条 UPDATE/DELETE 改为批量 INSERT；必要的 MERGE 由受控 writer 周期性执行。
- DML 扫描范围优化值得做，但主要改善扫描/重写成本，不解决 Standard Table 的 DML 锁竞争；Clustering Key 不是默认优化项。
- 将 Query Acceleration Service（QAS）作为大批量 DML 的候选优化：官方支持符合条件的大量 INSERT/COPY/UPDATE/DELETE，但不应期待它加速普通单行交互更新，也不解决事务锁等待。Standard Warehouse 默认启用 QAS 的新建仓库行为已在 2026_06 bundle 统一；既有 Warehouse 需要检查当前属性。
- Redis 只在热点读取、重复查询或缓存派生视图有明显收益时引入；不把 Redis 当作写入队列或权威状态存储。

**核心判断：在“不增加 AWS 服务”的前提下，最现实的第一步不是 Redis，而是服务内批处理 + 跨 instance 协调 + 限制同表 DML 并发。** 这可以降低 SQL 次数和锁竞争，但不能让 Snowflake Standard Table 获得行级并发更新能力。

## 2. Standard Table 的约束与问题定位

Snowflake 事务文档说明，UPDATE、DELETE、MERGE 持有的资源锁通常会阻止其他 UPDATE、DELETE、MERGE 并行修改同一资源；INSERT 不会被这些锁以相同方式阻塞。Standard Table 的 DML 锁行为与 Hybrid Table 的行级锁不同。

因此，需要区分三类成本：

1. **DML 锁等待**：多个 instance 同时对同一张表执行 UPDATE/DELETE/MERGE。
2. **SQL/网络往返与语句开销**：每个业务请求触发多条小 SQL。
3. **扫描和数据维护成本**：谓词无法有效剪枝，扫描大量 micro-partitions；DML 造成自然聚簇度下降。

扩大 Warehouse 主要帮助计算资源不足、查询排队或执行计算受限的情况，不会消除 Standard Table 的 DML 锁机制。

### 2.1 必须先采集的指标

从 Query History 按 query type 和业务操作关联采集：

- total_elapsed_time、execution_time
- query_acceleration_bytes_scanned、query_acceleration_partitions_scanned、query_acceleration_upper_limit_scale_factor
- transaction_blocked_time
- queued_overload_time
- rows_inserted、rows_updated、rows_deleted
- partitions_scanned、partitions_total
- query_text、query_tag、warehouse_name
- 每个业务 command 的提交时间、批次大小、重试次数、最终状态

建议服务端为 SQL 设置稳定的 QUERY_TAG，例如 service、instance、operation、batch_id（避免放入个人数据或敏感 payload）。

诊断方式：

| 观测 | 优先检查 |
|---|---|
| transaction_blocked_time 高 | 跨 instance 的 DML 竞争；减少同表并发 UPDATE/DELETE/MERGE |
| queued_overload_time 高 | Warehouse 容量和并发排队 |
| execution_time 高且 partitions_scanned 比例高 | SQL 谓词、扫描范围、数据布局；评估 QAS 对符合条件的大批量 DML 是否有实际收益 |
| query_acceleration_partitions_scanned 大于 0 | 该语句实际使用了 QAS；结合执行时间和 QAS credits 判断收益是否值得 |
| 每个 API 请求触发多条 SQL | 批处理、合并事务、减少 round trips |
| INSERT 快但 MERGE 慢 | staging + 降低 MERGE 频率、缩小 source/target 范围 |

示例诊断 SQL（ACCOUNT_USAGE 视图存在数据延迟，实时排查可结合 Information Schema）：

```sql
SELECT
    query_id,
    query_type,
    total_elapsed_time / 1000 AS total_seconds,
    execution_time / 1000 AS execution_seconds,
    transaction_blocked_time / 1000 AS blocked_seconds,
    queued_overload_time / 1000 AS warehouse_queue_seconds,
    rows_inserted,
    rows_updated,
    rows_deleted,
    partitions_scanned,
    partitions_total,
    query_acceleration_bytes_scanned,
    query_acceleration_partitions_scanned,
    query_acceleration_upper_limit_scale_factor,
    query_tag,
    query_text
FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
WHERE start_time >= DATEADD(HOUR, -24, CURRENT_TIMESTAMP())
  AND query_type IN ('INSERT', 'UPDATE', 'DELETE', 'MERGE')
ORDER BY transaction_blocked_time DESC;
```

具体字段可按当前 Snowflake 版本和账户权限核对。也应检查 LOCK_WAIT_HISTORY 以追踪阻塞关系。

## 2.2 Query Acceleration Service（QAS）：建议启用，但不是通用 DML 加速开关

### 它究竟加速什么

QAS 是 **Warehouse 级别的配置**，不是 Standard Table 的表属性。启用后，Snowflake 可以把符合条件的部分查询处理卸载到 QAS 提供的共享 Serverless Compute，以增加并行处理能力，主要缩短扫描和过滤阶段的 wall-clock time。

Snowflake 当前的 QAS 使用说明列出两类主要受益模式：

1. 大量扫描且带有选择性过滤的查询。
2. 插入、复制、更新或删除大量数据的语句。

因此，QAS 确实可能加速符合条件的大批量 INSERT、COPY、UPDATE、DELETE；Snowflake 2026 年 5 月的工程说明也记录了 2026 年 4 月扩展 MERGE、UPDATE、DELETE 支持的改进，DML 可加速语句数量较此前约增加一倍。**这不等于所有 DML 都会被加速。** 是否受益取决于执行计划、扫描量、过滤条件、Warehouse 大小和 QAS 服务资源可用性。

对 Proxy Voting 的典型单行交互更新，例如：

\`\`\`sql
UPDATE VOTE_DECISION
SET STATUS = 'APPROVED'
WHERE VOTE_ID = 'VOTE-123';
\`\`\`

通常不是 QAS 应优先解决的场景。若它慢，应先看 Warehouse 启动/排队、SQL 执行开销、TRANSACTION_BLOCKED_TIME、网络往返和提交耗时。QAS 只可能加速计划中适合并行化的部分，**不会消除 Standard Table 的 DML 锁竞争，也不保证加速事务提交阶段**。

### 是否应该默认一直启用

**建议 Standard Warehouse 保持 QAS Enabled。** 但必须区分“开关启用”与“实际使用 QAS”：

- ENABLE_QUERY_ACCELERATION = TRUE 表示 Warehouse 的查询允许使用 QAS。
- QAS 会按查询是否适合加速来决定是否请求 Serverless Compute；不是每条 SQL 都会使用它。
- QAS 使用的 Serverless Compute 按秒计费，费用与 Warehouse Compute 分开。启用开关本身不等于持续租用一份额外计算资源；没有实际使用 QAS 时，不产生对应的 QAS Compute credits。
- QUERY_ACCELERATION_MAX_SCALE_FACTOR 是可租用 QAS 资源相对 Warehouse 大小的上限，不是预先分配或持续消耗的资源量。

截至本报告日期，Snowflake 的 2026_06 Behavior Change Bundle（官方标记为 Generally enabled）将**新建 Standard Warehouse** 的默认行为统一为：

- 单 Cluster Gen1、单 Cluster Gen2、Multi-cluster：ENABLE_QUERY_ACCELERATION = TRUE。
- 自动启用时 QUERY_ACCELERATION_MAX_SCALE_FACTOR = 8。
- Snowpark-optimized Warehouse 是例外，默认不启用 QAS。
- **既有 Warehouse 不会因为该默认行为变化而自动开启或关闭 QAS**；需要检查现有属性。

建议 PoC / 生产 Standard Warehouse 的明确配置为：

\`\`\`sql
ALTER WAREHOUSE PROXY_VOTING_WH SET
    ENABLE_QUERY_ACCELERATION = TRUE,
    QUERY_ACCELERATION_MAX_SCALE_FACTOR = 8;
\`\`\`

8 是官方当前 Standard Warehouse 默认上限，可作为初始值；不建议把 scale factor 设为 0（无上限），除非已经做过成本评估并明确接受额外 Serverless Compute 的潜在消耗。若成本预算更敏感，可对代表性负载比较 2、4、8，而不是凭经验调大。

QAS 是 Enterprise Edition（或更高版本）功能，实施前要确认账户版本和实际权限。

### 如何确认它是否真的帮到了 DML

不要只检查 ENABLE_QUERY_ACCELERATION = TRUE。至少要检查：

1. Query Profile 中的 Query Acceleration 统计，例如由 QAS 扫描的 partitions。
2. SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY 中的 QUERY_ACCELERATION_BYTES_SCANNED、QUERY_ACCELERATION_PARTITIONS_SCANNED、QUERY_ACCELERATION_UPPER_LIMIT_SCALE_FACTOR。
3. SNOWFLAKE.ACCOUNT_USAGE.QUERY_ACCELERATION_HISTORY 中的 CREDITS_USED，评估实际增加的 QAS 成本。

例如：

\`\`\`sql
SELECT
    QUERY_ID,
    QUERY_TYPE,
    EXECUTION_TIME,
    TRANSACTION_BLOCKED_TIME,
    QUERY_ACCELERATION_BYTES_SCANNED,
    QUERY_ACCELERATION_PARTITIONS_SCANNED,
    QUERY_ACCELERATION_UPPER_LIMIT_SCALE_FACTOR,
    QUERY_TAG,
    QUERY_TEXT
FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_HISTORY
WHERE START_TIME >= DATEADD(DAY, -1, CURRENT_TIMESTAMP())
  AND QUERY_TYPE IN ('INSERT', 'UPDATE', 'DELETE', 'MERGE')
ORDER BY START_TIME DESC;
\`\`\`

QAS credits：

\`\`\`sql
SELECT
    WAREHOUSE_NAME,
    SUM(CREDITS_USED) AS QAS_CREDITS
FROM SNOWFLAKE.ACCOUNT_USAGE.QUERY_ACCELERATION_HISTORY
WHERE START_TIME >= DATE_TRUNC(MONTH, CURRENT_DATE())
GROUP BY WAREHOUSE_NAME
ORDER BY QAS_CREDITS DESC;
\`\`\`

需要留意一个文档口径差异：当前 ACCOUNT_USAGE.QUERY_ACCELERATION_ELIGIBLE 视图的 Usage Notes 列出的 SQL 类型仍是 SELECT、INSERT、CTAS 和 COPY INTO；而 QAS 使用指南及 2026 年 5 月工程说明已经列出大批量 UPDATE、DELETE 和 MERGE 支持。**因此，不要仅凭该 Eligible View 没列出某类 DML，就断定它绝对不支持；也不要仅凭 Warehouse 已启用就断定某条 DML 已被加速。** 对 DML 以实际 Query Profile 和 Query History 的 QAS 使用指标为准。

PoC 至少做以下对照：

- 单行 INSERT / UPDATE / DELETE：用于确认常见交互式操作是否实际使用 QAS，以及其延迟是否有变化。
- 大批量 INSERT / UPDATE / DELETE / MERGE：用于验证 QAS 的目标受益场景。
- 比较 QAS OFF / ON，并记录执行时间、锁等待、扫描量和 QAS credits。
- 不把 QAS 当成 Warehouse 冷启动、事务锁等待或跨 instance 协调问题的解决方案。

## 3. Batch Writer：有没有现成 Python / Node.js 库？

### 3.1 结论：有批量写入 API，但没有一个库能自动解决完整的分布式 Batch Writer 问题

Snowflake 官方驱动已经提供批量写入能力：

| 语言 | 官方能力 | 适用场景 | 注意事项 |
|---|---|---|---|
| Python | `snowflake-connector-python` 的 `cursor.executemany()` | 参数化批量 INSERT | qmark/numeric binding 可启用 array binding 优化 |
| Python | `write_pandas()` | DataFrame 批量装载 | 通过 stage + COPY INTO，适合较大批次，不是逐条事务 API |
| Python | `snowflake-sqlalchemy` + SQLAlchemy Core | 应用已有 SQLAlchemy 时批量执行 | 大批量 array binding 需要正确配置 qmark/numeric |
| Node.js | 官方 `snowflake-sdk` | Node 服务执行 SQL；可自行封装批处理 | 驱动不是跨 instance 的批处理/协调器 |
| Python / Node.js | Snowpipe Streaming SDK | 持续 append ingestion | 面向流式摄取，不等同于对现有业务表执行 UPDATE/DELETE/MERGE |

推荐 Python 默认组合：

- 直接 SQL 服务：`snowflake-connector-python`。
- 批量 INSERT：`executemany()`，并评估 qmark binding / bulk array binding。
- 大型批次：`write_pandas()` 或文件 + COPY INTO。
- 已经采用 SQLAlchemy 的项目：使用 `snowflake-sqlalchemy`，但不要为了 Batch Writer 引入不必要的 ORM 层。

示意：

```python
import snowflake.connector

conn = snowflake.connector.connect(
    account="...",
    user="...",
    warehouse="...",
    database="...",
    schema="...",
    paramstyle="qmark",
)

rows = [
    ("event-001", "vote-123", 1, "CREATED"),
    ("event-002", "vote-456", 1, "CREATED"),
]

with conn.cursor() as cur:
    cur.executemany(
        """
        INSERT INTO VOTE_EVENT_LOG
            (EVENT_ID, VOTE_ID, VERSION, EVENT_TYPE)
        VALUES (?, ?, ?, ?)
        """,
        rows,
    )
```

该示例只展示批量 INSERT 的驱动 API。生产代码还必须处理连接生命周期、事务边界、重试、幂等、异常分类和批次结果确认。

Snowflake Python Connector 文档说明，executemany 可批量执行单条参数化语句；qmark/numeric binding 下，大批量参数可以使用内部临时 stage 优化。Snowflake SQLAlchemy 文档也说明了 bulk array binding 的配置要求。不要把 executemany 理解成将任意多条不同 SQL 合并为一个原子事务。

### 3.2 Batch Writer 是应用模式，不是一个 pip/npm 包就能解决

真正需要自行实现的是：

- 有界 buffer：限制最大行数、字节数和最长等待时间。
- batch flush：按数量、大小、时间触发。
- 按目标表/操作类型分组。
- 对相同业务 key 合并可覆盖的状态变更（必须保留业务语义）。
- 失败重试与指数退避；区分可重试错误和永久错误。
- 幂等键、批次 ID、版本号。
- 多 instance 协调和进程重启后的恢复。
- 可观测性：buffer 深度、最老消息年龄、batch size、flush latency、失败率、Snowflake blocked time。

建议先写一个小型内部 Python 模块，而不是引入一个重量级通用任务框架。可用 asyncio.Queue 做单进程内缓冲，但 asyncio.Queue 只在一个 event loop/进程内有效，不能协调多个容器或 VM。

### 3.3 多 instance 是设计关键

**不能使用进程内 Lock、asyncio.Lock、threading.Lock 或单机队列来保证全局只有一个 writer。** 多个 EKS Pod / ECS Task / EC2 instance 各自拥有独立内存，它们仍会同时写同一张 Snowflake 表。

在尽量不增加 AWS 服务的约束下，有三个选择：

**A. 数据库租约（优先评估）**

如果系统已经有一个可用的持久化协调数据库（例如现有 PostgreSQL），用一张小型 writer lease 表协调 writer：

- lease key：目标表或逻辑写入分区。
- owner_id：instance 唯一 ID。
- lease_expires_at：租约到期时间。
- heartbeat_at：心跳。
- epoch/fencing_token：每次重新取得租约递增，避免旧 owner 恢复后继续提交。
- 通过原子条件更新取得/续租；租约过期允许其他 instance 接管。
- 每个目标表（或经过验证的逻辑分片）同一时刻只有一个 DML writer。

租约表不建议放在 Snowflake Standard Table 上做高频竞争更新，否则协调机制本身又遇到同样的问题。若当前没有可用的事务型协调数据库，不应为了这个小功能贸然增加 Redis 或新 AWS 服务；先采用 B。

**B. 单个逻辑 writer + 每 instance 本地 buffer**

所有 instance 都可以收集本地批次，但提交 Snowflake DML 前必须经过共享协调。没有共享协调存储时，这个方案不能保证全局单 writer，只能作为降低单 instance SQL 频率的局部优化。

**C. 多个独立目标表分片**

按稳定 hash 将业务 key 路由到固定物理表，每张表由对应 writer 负责。这样可把 DML 锁竞争隔离到不同表，但会增加表数量、SQL 路由、Schema 变更、查询 UNION、权限和运维成本。只有压测证明单 writer 已成为吞吐瓶颈后再考虑。

特别注意：Snowflake 的事务锁不能替代应用层的业务版本控制；租约也不能代替幂等。进程暂停、网络分区和租约过期都可能导致旧 owner 恢复，因此需要 fencing token / version check，并且不能假设租约天然能阻止已发出的 Snowflake SQL。

## 4. Append-only Event Log 是否可行？生产环境是否真的使用？

### 4.1 结论：模式成熟且有真实生产应用，但不代表应该把 Snowflake 直接当 Event Store

Append-only / Event Sourcing 并不是实验性概念。AWS Prescriptive Guidance 和 Azure Architecture Center 都将 Event Sourcing 作为正式架构模式，描述了不可变事件存储、状态重建、审计、事件重放和 CQRS 投影等实践。

在金融服务、支付、订单、交易、预订、账务和审计场景中，事件日志/不可变账本思想很常见。需要区分三种实现：

1. **Audit/Event Log**：保留状态变化历史，当前状态仍由 CRUD 表维护。
2. **Append-only Change Log + Projection**：事件只追加，后台构建当前状态表。
3. **Full Event Sourcing**：事件流是权威事实来源，当前状态由事件重放/投影得到，命令处理要实施并发版本控制。

建议 Proxy Voting 从第 1 或第 2 种开始，而不是一步到位做 Full Event Sourcing。

### 4.2 为什么它适合 Proxy Voting

Proxy Voting 本身存在明确的业务生命周期和审计需求：

- Vote Decision Created / Changed
- Rationale Updated
- Approval Requested / Approved / Rejected
- Instruction Generated
- Instruction Submitted
- Provider Acknowledged / Rejected
- Cancellation / Recall / Correction

这些变化本身就是业务事实。保留事件有利于回答“谁在何时基于什么信息做了什么操作”“提交给外部代理机构的内容是什么”“外部机构何时确认”等审计问题。

事件记录示意：

```text
event_id
aggregate_type       # VoteDecision / VoteInstruction
aggregate_id         # 稳定业务 ID
aggregate_version    # 同一 aggregate 单调递增
event_type
occurred_at
recorded_at
actor_id
correlation_id
causation_id
schema_version
payload
```

事件必须包含足以解释该业务事实的内容，不能只保存“某字段改了”却无法重建当时语义。对于投票指令，应保存提交内容的不可变快照或内容 hash、外部 request/reference ID、响应证据引用。

### 4.3 关键难点：多 instance 下同一 Vote 的并发命令

Append-only 不会自动解决业务并发。

例如两个 instance 同时读取 Vote Decision version=7，一个尝试批准，另一个尝试修改 rationale。两者都 append version=8，就会发生冲突。

需要在命令入口实施乐观并发控制：

- 命令携带 expected_version。
- 读取/验证当前版本和业务状态。
- 只有一个命令能成功推进版本。
- 另一个命令收到 version conflict，重新读取状态并重新判断。
- event_id / command_id 具备幂等约束。

**如果 Snowflake Standard Table 是唯一的权威存储，不能依靠“先 SELECT 再 INSERT”实现可靠的 compare-and-swap。** 两个 instance 可以同时通过 SELECT 检查并插入相同版本。Standard Table 也不应被假定具有强制唯一约束。

因此，要让 Full Event Sourcing 可靠运行，至少需要一个具备事务性并发控制能力的权威命令存储，或一个经过严格设计和验证的分布式协调机制。当前若没有现成事务数据库、又不想引入 AWS 服务，建议不要把 Snowflake 单独用作高并发命令权威库。

### 4.4 推荐的渐进式实现

**阶段 1：Snowflake 只保留不可变业务事件 + 当前表继续存在**

- 事件写入使用批量 INSERT。
- 事件 ID / command ID 由服务端生成。
- 通过现有权威业务存储（如果有）保证 command 幂等和 aggregate version。
- Snowflake 作为历史分析和审计查询副本。
- 当前状态表可以由批量投影更新。

**阶段 2：事件驱动投影**

- 将事件批量装入 staging。
- 每批按 aggregate_id 去重，保留合法的最新版本。
- 批量 MERGE 到 current projection。
- 通过 last_applied_version 防止旧事件覆盖新状态。
- 失败可从事件日志重放。

**阶段 3：评估是否值得 Full Event Sourcing**

只有当历史重建、审计和多种投影的收益足以覆盖事件版本管理、并发冲突、Schema 演进、快照、重放、补偿事件和运维成本时才升级。

### 4.5 Event Sourcing 的代价不能忽略

- 事件 Schema 需要版本化和兼容策略。
- 事件不可随意修改；纠错通常追加补偿/更正事件。
- 需要 snapshot，避免每次从最初事件重放。
- 事件重复投递必须幂等。
- 同一 aggregate 的并发事件需要版本冲突处理。
- 当前状态查询通常依赖 projection，存在 eventual consistency。
- 事件日志增长，需要保留策略、归档和数据治理。
- 外部副作用（例如向 Proxy Advisor 提交投票）不能在 replay 时重复执行；必须区分纯投影 handler 与外部副作用 handler。

所以，生产中确实有人使用，但不是“把 CRUD 表换成一张事件表”就结束了。AWS 文档也明确指出了乐观并发、幂等、最终一致性、重放复杂度和事件存储增长等问题。

## 5. 控制 DML 扫描范围是否有用？

### 5.1 结论：有用，但不是解决并发锁的办法

Snowflake 使用 micro-partition 元数据进行 pruning。UPDATE / DELETE / MERGE 可以利用相关元数据减少需要检查的数据范围。谓词越有选择性、数据组织越匹配访问模式，通常越有机会减少扫描和数据维护成本。

但需要把两件事分开：

- **扫描范围优化**：减少扫描的 micro-partitions 和执行成本。
- **锁竞争优化**：减少同一 Standard Table 上并发 UPDATE / DELETE / MERGE。

即使 UPDATE 只命中一条记录，也不能据此认为它获得了 PostgreSQL 风格的行级并发更新能力。缩小扫描范围不等于缩小 Standard Table 的 DML 锁粒度。

### 5.2 哪些优化值得做

1. WHERE 条件直接使用可剪枝的原始列或合理范围谓词。
2. 避免对过滤列包裹不必要的函数或隐式转换。
3. MERGE source 先过滤、去重，只把本批次真正变化的数据送入。
4. 对大表按日期/业务范围限制批次，不要每次把完整 staging 与完整 target 做宽范围匹配。
5. 检查 Query Profile 中 partitions scanned / total、bytes scanned、join explosion。
6. 监控 DML 后 clustering depth 的变化。

### 5.3 Clustering Key 有没有价值？

不要因为 UPDATE 使用 vote_id，就直接给每张表增加 CLUSTER BY(vote_id)。

Snowflake 官方给出的典型建议是：Clustering Key 更适合具有大量 micro-partitions（通常是多 TB 级）、查询高度选择性、并且读查询收益足以抵消维护成本的表。若表频繁执行 DML，维护聚簇的成本可能很高，官方建议考虑把 DML 合并成较大且不频繁的批次。

对 Proxy Voting 这类业务表：

- 表规模不大：通常先不加 clustering key。
- 表很大且主要按 meeting_date / event_date 查询：评估日期维度。
- 表很大且经常按某个稳定业务维度筛选：用 Query Profile 和 clustering depth 验证。
- 主要问题是 DML blocked time：不要期待 clustering key 解决。

**建议：先优化批次、并发和谓词，再用实际 Profile 决定是否聚类。不要把 clustering 当成 DML lock 的 workaround。**

## 6. 在“不增加 AWS 服务”约束下的推荐架构

```text
                 Multiple Python Service Instances
                 ┌──────────┬──────────┬──────────┐
                 │ API Pod A│ API Pod B│ API Pod C│
                 └────┬─────┴────┬─────┴────┬─────┘
                      │          │          │
                 validate   validate   validate
                 command    command    command
                      │          │          │
                 bounded local buffers / batch formation
                      └──────────┬──────────┘
                                 │
                    shared coordination / lease
                    (use existing transactional DB
                     if one already exists)
                                 │
                       controlled table writer
                                 │
                    batch INSERT / staging load
                                 │
                       Snowflake Standard
                         ┌───────┴───────┐
                         │               │
                    EVENT_LOG       CURRENT_STATE
                    append-only     batch projection
```

图中 local buffer 只负责聚合，不代表可靠持久化队列。若进程在 flush 前崩溃，内存中的 command 会丢失。因此：

- 对允许短暂丢失、可由客户端重试重建的非关键操作，才可使用纯内存 buffer。
- 对审批、投票指令、外部提交结果等关键业务命令，必须先落到可靠的权威持久化存储，再异步投影到 Snowflake。
- 如果当前架构没有任何可用的事务型持久化存储，又要求多 instance、关键命令零丢失和可靠顺序，那么“不增加 AWS 服务”并不能凭空满足这些保证；需要明确增加/复用持久化协调或事务存储，而不是用 Redis 内存队列掩盖问题。

### 6.1 推荐的 Python 模块边界

```text
snowflake_writer/
  config.py
  models.py              # command / event / batch
  buffer.py              # bounded in-process buffer
  batcher.py             # count / bytes / max-wait flush
  coordinator.py         # lease / ownership / fencing
  writer.py              # executemany / write_pandas / COPY
  idempotency.py         # event_id / command_id / version
  retry.py               # retry classification + backoff
  metrics.py             # queue age / batch / latency / failures
```

不建议第一版就做通用分布式消息平台。先将职责限制在少量目标表和明确的写入模式。

## 7. Redis 是否需要？

Redis / ElastiCache 不解决 Snowflake DML 锁问题，也不能替代可靠的事件持久化。

可选用途：

- 热点读缓存：meeting、agenda、reference data、只读工作列表。
- 幂等结果的短期加速缓存（但权威幂等记录仍需持久化）。
- 若已经有 Redis 且团队熟悉，可作为短租约/协调的候选，但需要 fencing token、故障恢复和一致性验证；不要仅凭 Redis lock 就宣称事务正确。
- 不建议把关键投票指令放在 Redis write-behind buffer 中等待异步落库。

在当前“尽量不增加 AWS 服务”的约束下，**暂不引入 ElastiCache**。先测量读缓存是否能显著降低 Snowflake SELECT 负载，再决定是否值得增加。

## 8. 实施计划与验证标准

### P0：建立基线（先做）

- 对 PoC 所有写 SQL 添加 QUERY_TAG。
- 导出代表性 Query History 和 Query Profile。
- 记录 QAS 实际使用指标和 SNOWFLAKE.ACCOUNT_USAGE.QUERY_ACCELERATION_HISTORY 的 credits；区分 QAS enabled 与实际发生 QAS acceleration。
- 记录每种业务操作的请求量、并发、写入行数、SQL 数量、p50/p95/p99。
- 量化 blocked time、warehouse queue time、execution time。
- 确认哪些写操作必须同步确认，哪些允许异步。

### P1：Python Batch Writer（不新增 AWS 服务）

- 使用官方 Python Connector。
- 实现有界 buffer、按表/操作类型分批、count/bytes/time flush。
- 先只批量 INSERT，避免第一阶段把所有 CRUD 一次性改造。
- 对可合并状态更新实施明确的版本和覆盖规则。
- 多 instance 场景必须明确 writer ownership；不能只使用进程内锁。
- 若已有事务数据库，评估使用它保存租约和可靠 command/outbox；没有则先明确安全边界，不要假设内存队列可靠。

### P2：Append-only 事件与投影 PoC

- 选择一个生命周期清晰、审计价值高的对象，例如 Vote Decision。
- 定义事件类型、schema_version、aggregate_version、event_id、correlation_id。
- 验证同一 aggregate 的并发命令冲突。
- 验证重复提交、进程崩溃、重放、乱序和补偿事件。
- 比较逐条 CRUD 与批量事件 INSERT + 批量 projection 的延迟和成本。
- 先保留现有 current state 作为读模型，不急于全量迁移 Event Sourcing。

### P3：DML 扫描与聚簇优化

- 从 Query Profile 找到真实扫描热点。
- 优化谓词和 staging source。
- 只有在表规模和查询模式满足条件时才测试 clustering key。
- 对符合条件的大批量 INSERT/UPDATE/DELETE，比较 QAS OFF 与 ON；必要时在 scale factor 2/4/8 下做 A/B 测试。保持数据量、并发和 Warehouse 其他配置一致。
- 同时记录 p50/p95/p99、TRANSACTION_BLOCKED_TIME、QAS partitions/bytes scanned 和 QAS credits；不能只看执行时间。
- 不以“加了 clustering 后单次 SQL 变快”作为唯一结论，还要观察自动聚簇成本和整体 DML 吞吐。

### 验收指标

| 指标 | 验收目标 |
|---|---|
| SQL statements / business command | 明显下降 |
| rows per INSERT batch | 稳定达到设定批量区间 |
| transaction_blocked_time | 相比基线明显下降 |
| p95 / p99 write latency | 满足业务 SLA |
| event duplication | 无重复业务效果 |
| stale version overwrite | 0 |
| accepted command loss | 0（关键命令必须有可靠持久化） |
| instance crash recovery | 可恢复未完成批次 |
| backlog age | 有界且可告警 |
| audit completeness | 关键状态变化可追溯 |

## 9. 最终决策建议

| 议题 | 建议决策 |
|---|---|
| Hybrid Table | **排除** |
| 服务端语言 | **Python 优先**；Node.js 可复用同样架构，但不优先 |
| Batch Writer 库 | 用官方 Snowflake Python Connector；自行实现轻量批处理器 |
| SQS / Kinesis | 第一阶段不引入 |
| 多 instance | 必须考虑；进程内锁不够，优先复用现有事务数据库做 lease/outbox |
| Append-only | **值得做有限范围 PoC**；从审计事件 + projection 开始，不直接全量 Full Event Sourcing |
| Redis | 暂不引入；只在读缓存收益有证据时考虑 |
| DML pruning | 做 SQL/Query Profile 优化；不要期待它解决锁竞争 |
| Query Acceleration Service | Standard Warehouse 保持 ENABLE_QUERY_ACCELERATION=TRUE；默认 scale factor 8 作为上限起点。它按需使用 Serverless Compute 并单独计费；重点验证大批量 DML，不把它当单行 Update 或锁等待优化 |
| Clustering Key | 非默认项，满足大表、高选择性、读多写少条件才压测 |
| Snowflake 写入 | 批量 INSERT 优先；MERGE 受控、批量、低频执行 |

最重要的架构边界：**如果 Snowflake Standard Table 是唯一持久化存储，又要求多 instance 下关键投票命令可靠、强一致、无丢失，那么仅靠 Python 内存 Batch Writer 无法满足要求。** 这不是代码库选择问题，而是持久化和并发控制能力的边界。需要复用现有事务型存储，或重新讨论是否允许增加一个可靠的持久化组件。

## 10. 参考资料

1. Snowflake — [Transactions and resource locking](https://docs.snowflake.com/en/sql-reference/transactions)：Standard Table DML 锁行为。
2. Snowflake — [Python Connector API](https://docs.snowflake.com/en/developer-guide/python-connector/python-connector-api)：executemany。
3. Snowflake — [Using the Python Connector](https://docs.snowflake.com/en/developer-guide/python-connector/python-connector-example)：批量 INSERT、array binding。
4. Snowflake — [DML and bulk operations in SQLAlchemy](https://docs.snowflake.com/en/developer-guide/sqlalchemy/sqlalchemy-dml)：bulk array binding、qmark/numeric、write_pandas。
5. Snowflake — [Clustering Keys & Clustered Tables](https://docs.snowflake.com/en/user-guide/tables-clustering-keys)：聚簇适用条件、DML 维护成本。
6. Snowflake — [Micro-partitions & Data Clustering](https://docs.snowflake.com/en/user-guide/tables-clustering-micropartitions)：micro-partition metadata、pruning。
7. AWS Prescriptive Guidance — [Event sourcing pattern](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/event-sourcing-pattern.html)：事件存储、乐观并发、最终一致性、重放和运维权衡。
8. Microsoft Azure Architecture Center — [Event Sourcing pattern](https://learn.microsoft.com/azure/architecture/patterns/event-sourcing)：生产架构模式、适用性与复杂度权衡。
9. Snowflake — [Using the Query Acceleration Service (QAS)](https://docs.snowflake.com/en/user-guide/query-acceleration-service)：QAS 适用负载、成本、scale factor 和监控。
10. Snowflake — [Warehouses: Enable QAS by default for all warehouse types with scale factor 8](https://docs.snowflake.com/en/release-notes/bcr-bundles/2026_06/bcr-2373)：2026_06 bundle 对新建 Standard Warehouse 的默认行为。
11. Snowflake — [Turbocharge Ad Hoc Query Performance with Query Acceleration Service, Now Enabled by Default](https://www.snowflake.com/en/blog/engineering/query-acceleration-service-enabled-by-default/)：2026 年 5 月 QAS 扩展 DML 支持及默认启用变化。
12. Snowflake — [QUERY_ACCELERATION_ELIGIBLE view](https://docs.snowflake.com/en/sql-reference/account-usage/query_acceleration_eligible)：eligible query 视图的范围与延迟说明。


---

**报告结论：** 当前约束下先实现 Python 轻量 Batch Writer 和 Query History 可观测性；确认多 instance 的可靠协调边界；然后针对一个 Vote Decision 生命周期验证 append-only event + projection。DML pruning 和 QAS 是补充优化，不是并发 DML 锁竞争的根治方案。QAS 应保持启用并按需参与，但需要通过实际 QAS 使用指标和 credits 验证大批量 DML 的性能/成本收益。