# Snowflake 普通表并发事务 POC（代理投票运营场景）

Notebook：[`snowflake_proxy_voting_concurrency_poc.ipynb`](./snowflake_proxy_voting_concurrency_poc.ipynb)

## 目的

实验 Snowflake **普通表（permanent table）** 对正常 INSERT / UPDATE / DELETE 事务操作的并发性能。场景为金融服务企业的代理投票（proxy voting）运营：从 meeting case 建案开始，Intake / Research / Voting Ops / Client Service / Reconciliation / Supervisor 六个团队反复操作（建议修订、录票、客户改票、错票 revote、对账修复），直至关案。

## 实验一览

| 编号 | 内容 | 验证假设 |
|---|---|---|
| E1 | 单会话基线延迟 | 地板值 |
| E2 | 无争用并发扩展性（1/2/4/8） | H1：INSERT 线性 vs UPDATE/DELETE 表级锁趋平 |
| E3 | 热点 case 争用、等锁 vs fail-fast+重试、事务内停顿 | H2/H3 |
| E4 | 完整生命周期混合负载（主实验）+ 关案守卫 | H5 |
| E5 | 单行 vs 100 行批量 vs 显式业务事务 | H4 |
| E6 | revote churn、范围删除、膨胀检查 | — |
| E7 | SMALL/MEDIUM × 单集群/自动扩 1→2/固定 2 集群；INSERT/UPDATE | Compute size 与集群拓扑的边际收益 |
| E8 | SMALL 单集群下 2/3/4/5/6/7 并发；INSERT/UPDATE | 并发数对 Normal Table 延迟和吞吐的影响 |

默认规模（已确认）：并发上限 8 会话；阈值 p95 < 3s、重试后丢失率 < 0.1%、≥30 cases/小时、关案守卫 100% 拦截。数值在 notebook 配置 cell 的 `CFG` 和第 1 节，改之前先看那里。

## 从零跑通清单（新环境照此顺序走，可避开下面所有坑）

1. **建虚拟环境（用 uv，不要用系统 pip）**
   ```bash
   cd temp/snowflake-proxy-voting-poc
   uv venv --python 3.12 .venv
   source .venv/bin/activate
   uv pip install -r requirements.txt ipykernel
   python -m ipykernel install --user --name sf-poc --display-name "sf-poc (uv)"
   ```
2. **生成密钥对**（私钥只留本机，永不入库、永不发聊天）：
   ```bash
   mkdir -p ~/.snowflake
   openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out ~/.snowflake/rsa_key.p8 -nocrypt
   openssl rsa -in ~/.snowflake/rsa_key.p8 -pubout -out ~/.snowflake/rsa_key.pub
   # 生成单行公钥（不要从多行文件里手工复制，易抄丢字符）:
   openssl rsa -in ~/.snowflake/rsa_key.p8 -pubout -outform PEM 2>/dev/null | grep -vE 'BEGIN|END' | tr -d '\n'; echo
   ```
3. **创建专用运行角色和服务用户**。用具备用户/角色管理权限的管理会话执行；不要给长期运行的 `POC_RUNNER` 授予 ACCOUNTADMIN：
   ```sql
   CREATE ROLE IF NOT EXISTS POC_PROXY_VOTING_ROLE;

   CREATE USER POC_RUNNER
     TYPE = SERVICE
     COMMENT = 'proxy voting POC only'
     RSA_PUBLIC_KEY = '<上面命令输出的单行公钥>'
     DEFAULT_ROLE = POC_PROXY_VOTING_ROLE;

   GRANT ROLE POC_PROXY_VOTING_ROLE TO USER POC_RUNNER;
   ALTER USER POC_RUNNER SET DEFAULT_ROLE = POC_PROXY_VOTING_ROLE;
   REVOKE ROLE ACCOUNTADMIN FROM USER POC_RUNNER;  -- 之前按旧步骤授予过时必须撤销
   SHOW USERS LIKE 'POC_RUNNER';   -- 确认 has_rsa_public_key=true
   ```
   若 POC_RUNNER 已存在，不要重复 CREATE USER；仍需执行 GRANT ROLE、ALTER USER 和 REVOKE ROLE 三条语句，确保默认角色和授权已经收敛。
4. **初始化 POC 对象并授予最小运行权限**。以有权创建 POC warehouse/database/schema/table 的管理角色执行 `bootstrap.sql`。脚本使用 IF NOT EXISTS，不会清空已有数据，并把对象级权限授予 `POC_PROXY_VOTING_ROLE`。
5. **配置连接**：复制 `.env.example` 为同目录 `.env`，填 `SNOWFLAKE_ACCOUNT / SNOWFLAKE_USER=POC_RUNNER / SNOWFLAKE_PRIVATE_KEY_PATH`；默认角色为 `POC_PROXY_VOTING_ROLE`。
6. **启动并选内核**：`jupyter lab snowflake_proxy_voting_concurrency_poc.ipynb`，内核选 `sf-poc (uv)`。确认连接用户为 POC_RUNNER，当前角色为 POC_PROXY_VOTING_ROLE。
7. **跑实验**：保持配置 cell 的 RUN_SETUP=False（对象由管理员 bootstrap）；按 E1→E7 顺序运行。DDL cell 使用 CREATE TABLE IF NOT EXISTS，不会替换已有表；运行账号没有创建数据库/仓库的权限，因此不要把 RUN_SETUP 改为 True。结果 CSV 在 `results/`。
   E8 是独立实验，不需要重跑 E1–E7；配置凭证后可直接运行 `python -u run_e8.py`，也可在 Notebook 中单独运行 E8 单元格。

## E8：SMALL 并发梯度测试（独立实验）

E8 不修改 E1–E7 的 Notebook 单元格、参数或历史结果。它固定 `POC_PROXY_WH` 为 SMALL、单集群 1/1，测试 2–7 个独立 Session；每档分别执行 INSERT 和 UPDATE，共 12 个测试臂。每个 Session 的操作数沿用 `CFG['e2_ops_per_worker']`（当前为 60），并使用独立 case / 独占数据行；INSERT 写 `CASE_ACTIVITY_LOG`，UPDATE 点改 `VOTE_INSTRUCTION`。

执行期间会暂时设置 SMALL / 1/1，并在结束或异常后恢复运行前的 Warehouse 配置。运行账号需要具备相应的 Warehouse 修改权限。每个测试臂使用独立 E8 Query Tag 和数据前缀。

单独执行：

```bash
python -u run_e8.py
```

Runner 只执行连接、对象定义检查、造数函数、度量 harness 和 E8，不会执行 E1–E7 或服务端诊断。也可以打开 Notebook，运行 `8.2 实验 E8` 对应的两个单元格。

结果：
- `results/e8_summary.csv`：各并发档的平均延迟、P50/P95/P99、ops/s、错误率。
- `results/e8_small_w{N}_{insert|update}.csv`：逐条 DML 明细。

## 进度与日志（运行中看哪里）

- **客户端明细**：每条 SQL 保存 query_id、延迟、受影响行数和错误类型；E3/E4/E5 保存 operation_id、attempt_no、session_id 与逻辑操作延迟（含 retry/backoff）。READ/LIST 的计时包含 fetchall，并记录 rows_returned。
- **运行日志**：输出到 notebook 和 results/poc_run.log，记录实验开始/结束、汇总指标与错误。
- **服务端明细**：最后的诊断 cell 导出 query_history_detail/summary、lock_wait_history_detail/summary、blocking_transaction_queries、warehouse_load_history 和 warehouse_metering_history。
- **锁等待证据链**：QUERY_HISTORY 用 TRANSACTION_BLOCKED_TIME 定位被阻塞查询；LOCK_WAIT_HISTORY 补充等待对象、锁类型、request/acquire 时间及 blocker query/transaction；再将 blocker transaction_id 关联回 QUERY_HISTORY，展开该事务内的 SQL，查找真正持锁的 DML。
- **数据延迟**：ACCOUNT_USAGE.QUERY_HISTORY 最大延迟约 45 分钟，LOCK_WAIT_HISTORY 约 3 小时。跑完立即查不到记录不能据此判定没有发生锁等待；建议约 3 小时后再导出服务端诊断。
- **权限边界**：运行用户保持 POC_PROXY_VOTING_ROLE，不给长期 workload 用户授予全量 Account Usage 权限。bootstrap 会创建独立 POC_PROXY_VOTING_OBSERVER 观察角色并授予 USAGE_VIEWER；把该角色授给单独的分析身份，按实际账号权限验证 LOCK_WAIT_HISTORY 是否可读。不要为了日志把 ACCOUNTADMIN 放回 POC_RUNNER。
 
## 计算资源（仓库机型）说明

E7 的 compute 对比范围固定为 **SMALL、MEDIUM**，不包含 X-SMALL、LARGE、XLARGE 或更高规格。每种 size 测三种集群拓扑：单集群 1/1、自动扩缩 1→2、固定 2/2；每种配置分别运行 INSERT 和 UPDATE。共 12 个测试臂。

| Compute size | Topology | MIN/MAX |
|---|---|---:|
| SMALL | SINGLE_1_1 | 1/1 |
| SMALL | AUTO_1_2 | 1/2 |
| SMALL | MAX_2_2 | 2/2 |
| MEDIUM | SINGLE_1_1 | 1/1 |
| MEDIUM | AUTO_1_2 | 1/2 |
| MEDIUM | MAX_2_2 | 2/2 |

升规格可能提高单条查询内部并行度与 INSERT/COPY 吞吐；普通表 UPDATE/DELETE 的锁等待并不会仅因 warehouse 变大而消失。多集群可缓解 compute queue，但不能把存储层 DML 锁变成行锁。分析时必须拆分 TRANSACTION_BLOCKED_TIME、QUEUED_OVERLOAD_TIME 和 QUEUED_PROVISIONING_TIME。

AUTO_1_2 不保证 workload 一定触发第二个集群；必须用 QUERY_HISTORY.CLUSTER_NUMBER 与 WAREHOUSE_LOAD_HISTORY 核对。没有实际扩容时，只能报告“当前 workload 未触发扩容”，不能说自动扩缩与固定双集群效果相同。credits 成本用 WAREHOUSE_METERING_HISTORY 实测。

新建 POC warehouse 的默认规格调整为 SMALL。注意 bootstrap.sql 使用 IF NOT EXISTS，不会自动改变已经存在的 POC_PROXY_WH；历史 E1–E4 结果是在 X-SMALL 单集群上取得的，与重新运行的 E7 数据分开比较。
 
## 修复后的实验口径

- **E4**：8 个独立虚拟用户、8 个独立 Snowflake session，角色分布为 Intake 1、Research 1、Ops 2、Client Service 2、Reconciliation 1、Supervisor 1。不同 Case 生命周期流水线交错；同一 Case 的 Client Service 与 Reconciliation 并发。SQL attempt 与逻辑用户操作分开记录，逻辑操作时延包含锁冲突重试和退避。关案验证会真实执行父 Case 状态条件 UPDATE；同进程 guard 仅用于模拟单实例服务，生产多实例必须共享协调。
- **E5**：每个 arm 精确准备 6,000 条指令；吞吐按实际受影响的指令行数计算。C 臂把三个 DML 与 COMMIT 作为一个逻辑事务，任何语句失败都 ROLLBACK。
- **E6**：每轮 revote 使用固定长度的新 ID；清理线程和更新线程各自关闭连接，线程异常传回主流程。范围 DELETE 与点 UPDATE 用 barrier 同步进入并发窗口。SHOW TABLES 的 bytes/rows 仅是粗粒度元数据，不等同于微分区物理膨胀结论。
- **E7**：只比较 SMALL/MEDIUM，每个 size 测 SINGLE_1_1、AUTO_1_2、MAX_2_2 三种拓扑，INSERT/UPDATE 各跑一次；ALTER 后回读验证，finally 恢复运行前配置。

## ISS 数据源边界

POC 当前使用合成数据，核心目的是验证多个运营用户并发写 meeting / vote instruction 等普通表时的锁行为。ISS STOXX 的 proxy-voting 数据不应被简化为“所有业务数据都来自 ISS”。ISS 官方资料描述的外部数据/服务包括市场公告采集的 meeting/agenda data、治理研究与投票建议、会议结果，以及按客户服务安排提供的 ProxyExchange、SWIFT 或定制投票流程；客户持仓与 entitlement、客户投票偏好/指令、内部政策和 custody/agent 的执行回执则需要各自保留 source-of-truth。

本轮不把合成 OLTP 负载改成单纯的 ISS 文件读取，这会改变要测的并发问题。下一步应在取得实际 ISS 产品合同、脱敏样例 feed、数据字典与 revision/deletion 语义后，单独设计 E8 ingestion 测试，覆盖原始 feed 留存、幂等重投、meeting/proposal 修订、内部主数据映射、审计血缘和投票结果回执。详细边界与建议见 [ISS_DATA_SOURCE_MODEL.md](./ISS_DATA_SOURCE_MODEL.md)。没有实际 ISS feed schema 前，不预先臆造供应商字段。

## 一次性踩坑记录 / Troubleshooting

以下全部是这个 POC 在真实账号上实际遇到并逐个解决的问题。报错原文 → 根因 → 解法。

### A. 安装与环境

| 现象 | 根因 | 解法 |
|---|---|---|
| `pip3 install` 报 `externally-managed-environment` | Homebrew Python 受 PEP 668 保护，禁止往系统环境装包 | 用 uv 虚拟环境（见清单第 1 步）。不要加 `--break-system-packages` 硬装 |
| 在仓库根目录 `uv run` 后环境被污染、缺包或 Python 版本不对 | 仓库根目录 `pyproject.toml` 要求 Python ≥3.14 且带 torch 等重型依赖，`uv` 在根目录会自动按它建项目环境 | 在 POC 目录用显式 `.venv`（`uv venv` + `uv pip install`）；或命令加 `--no-project` |
| 运行中报 `255002: Optional dependency: 'pyarrow' is not installed` | connector 4.8+/5.x 的 `fetch_pandas_all()` 需要 pyarrow，requirements 没带 | `uv pip install pyarrow`；已写入 `requirements.txt` |
| 连接时警告 `Dependency 'keyring' is not installed, cannot cache id token`，之后每次连接都弹浏览器 | externalbrowser 的 OAuth token 不落盘缓存 | 安装带 extra 的版本：`snowflake-connector-python[secure-local-storage]`（已写入 requirements）；或干脆改密钥对认证（推荐） |
| 每次连接刷 `FutureWarning: enable_server_session_keep_alive_auto_detection was not set ...` | connector 5.x 关于“关连接前是否检查在跑的异步查询”的默认值预告 | notebook 已对 ≥5 显式传 `True` 保持行为并静音；只用同步查询时对结果无影响。看到旧版 notebook 里的这条警告可直接忽略，或重跑配置/连接两格拿新代码 |

### B. 连接与认证（最容易连环踩坑的一组）

先记住两个 connector 版本事实（这个 POC的代码已按主版本分支兼容，实测 4.8.1 与 5.4.0 均可连通）：

- **4.x 起密钥参数改名**：`private_key_path → private_key_file`，`private_key_password → private_key_file_pwd`。旧参数名会被**静默忽略**，然后退回密码认证。
- 推荐版本区间已写进 `requirements.txt`：`>=4.8,<6.0`。别人写教程里的旧参数名不要照抄，先对着你装的版本源码或文档核对一遍（本机可查：`.venv/lib/python3.12/site-packages/snowflake/connector/connection.py` 里的参数表）。

| 报错原文 | 根因 | 解法 |
|---|---|---|
| `251006: Password is empty` | connector 没收到有效密钥参数（多半是旧参数名被忽略，或根本没设 `SNOWFLAKE_PRIVATE_KEY_PATH`，退回密码认证且密码为空），**不是网络问题** | 用当前参数名 `private_key_file`；看 ENV 自检行确认 `KEY_PATH` 已设置且 `KEY_EXISTS=True`（notebook 连接 cell 会打印，不含密码） |
| `390190 (08001): ... error related to the SAML Identity Provider account parameter`（externalbrowser） | SAML 认证请求里的 `account` 参数格式与账号侧 IdP 配置对不上；浏览器还没弹就被服务器拒绝。**与代理无关**（已连到 443 并拿到应用层错误；缺代理只会是超时/连不上） | 本地脚本调 POC 不推荐 externalbrowser（每次新连接都可能弹浏览器、token 缓存还依赖 keyring）。改密钥对。坚持 SSO 时 account 传全域名形式 `xxxx.snowflakecomputing.com`，且联系账号管理员核对 IdP 侧配置 |
| `390144: JWT token is invalid` | 密钥对登录的总类错误，子原因要查明细（见下行工具） | 用报错里的 UUID 查 `SYSTEM$GET_LOGIN_FAILURE_DETAILS('<uuid>')` 得到子错误码，再对症处理 |
| 子错误码 `394300 JWT_TOKEN_INVALID_USER_IN_ISSUER` | JWT issuer 里的用户名在账号里查不到。典型成因：用户名是**带引号的小写标识符**（如 `sagasw`），而 issuer 按大写查；或用户名根本写错了 | 见“用户名三件套”；解法是建大写 SERVICE 用户（如清单第 3 步），不要改原登录名（会动 SSO，有锁死风险） |
| 子错误码 `394304 ...FINGERPRINT_MISMATCH` / `394306 ...INVALID_SIGNATURE` | 注册的公钥与私钥不配对（多半是多行公钥复制时抄丢字符/断行，或注册到了别的用户） | 用清单第 2 步的命令重新生成单行公钥再注册；注册后核对指纹（见下） |
| 子错误码 `394302 ...INVALID_ISSUE_TIME` / `394303 ...EXPIRATION_TIME` | 客户端时钟与服务器偏差超过 60 秒（JWT 签发时间窗口） | 同步 NTP；快速核对：`date -u` 与 `curl -sI https://<account-host>/ \| grep -i '^date:'` 对比秒级差异 |
| `ALTER USER SAGASW@GMAIL.COM ...` 报 `syntax error ... unexpected '@GMAIL.COM'` | 邮箱形态的标识符没加双引号 | 含 `@`、`.` 或小写敏感场景一律用双引号：`ALTER USER "SAGASW@GMAIL.COM" SET ...` |
| 语法报错位置莫名其妙（例如“第 391 行”才报错在当前语句中途） | 在堆了几百行旧 SQL 的 worksheet 里运行，前一句缺分号把后面的语句吞了，解析器在中途才报错 | 新建干净 worksheet，一次粘一段、Run 一段；每句以分号结尾 |

查子错误码（Snowsight，ACCOUNTADMIN）：

```sql
SELECT SYSTEM$GET_LOGIN_FAILURE_DETAILS('<报错里的UUID>');
-- 只取错误码: SELECT JSON_EXTRACT_PATH_TEXT(SYSTEM$GET_LOGIN_FAILURE_DETAILS('<uuid>'), 'errorCode');
```

核对公钥指纹是否注册对齐（官方推荐方法，两边必须一致）：

```sql
-- Snowsight 里查服务器存的指纹:
DESC USER <用户名>;
-- 找 RSA_PUBLIC_KEY_FP 一行
```
```bash
# 本机用私钥对应的公钥文件现算:
openssl rsa -pubin -in ~/.snowflake/rsa_key.pub -outform DER 2>/dev/null | openssl dgst -sha256 -binary | openssl enc -base64
```

公钥格式要点：取 PEM 的 `BEGIN PUBLIC KEY` 与 `END PUBLIC KEY` **之间**的内容，拼接成**一行、无空格、无换行、不要头尾行**。本机先自检配对再注册：

```bash
diff <(openssl rsa -in ~/.snowflake/rsa_key.p8 -pubout -outform PEM 2>/dev/null) ~/.snowflake/rsa_key.pub && echo PAIR_MATCHES
```

### C. 用户名三件套（这个账号最大的坑，先分清再动手）

同一个自然人会同时看到三个名字，混淆任何一对都会连环报错：

| 名字 | 在哪看 | 本 POC 的实际例子 | 用途 |
|---|---|---|---|
| 账号名（Account name / 子菜单标题） | Snowsight 账号菜单副标题 | `SAGASW`、`FZ27301` | 只是账号显示名，**不是用户名** |
| 登录名（Login name，SSO 主标识） | Account Details 页的 Login name | `SAGASW@GMAIL.COM` | 浏览器 SSO 登录用；JDBC URL 里的 `user=` 给的是它 |
| 存储用户名（NAME，`CURRENT_USER()` 返回值） | `SELECT CURRENT_USER();` | `sagasw`（小写、大小写敏感） | connector 的 `user` 参数、JWT issuer、`ALTER USER` 对象都以它为准 |

连接参数该填哪个：connector 的 `user` 填存储用户名原值（大小写原样）。若存储名是小写引号标识符，密钥对 JWT 的 issuer 查不到用户（394300），**不要改名**，新建大写 SERVICE 用户绕开（清单第 3 步），个人 SSO 登录不受影响。

账号标识也有两种写法别混：连接器的 `account` 一般填新式标识符 `组织名-账号名`（如 `JZBUSPR-FZ27301`，本 POC 实测）；externalbrowser 场景下曾需要全域名形式（见上表 390190 行）。

### D. Notebook 运行顺序与配置

| 现象 | 根因 | 解法 |
|---|---|---|
| 实验 cell 报 `002003: Database 'POC_PROXY_VOTE' does not exist` | 跳过了建库步骤直接跑实验，或 DDL cell 因 `RUN_SETUP=False` 被跳过还以为建好了 | 按清单第 6 步先建库（DDL cell 的未执行提示里有三步指引），`SHOW TABLES IN SCHEMA POC_PROXY_VOTE.OPS_OLTP` 确认六表存在再跑实验 |
| 运行 DDL cell 失败或误覆盖表 | 对象初始化应由管理员执行 `bootstrap.sql`；运行账号没有建库/建仓库权限，Notebook 中的 DDL cell 默认跳过 | 保持 `RUN_SETUP=False`；bootstrap 使用 `IF NOT EXISTS`，不会清空实验数据。若手工修改 DDL，严禁用 `CREATE OR REPLACE` 重建已有表 |
| 改了环境变量但 notebook 里还是旧值 / 报密码为空 | 变量只 export 在别的终端里，Jupyter kernel 继承的是**启动 server 时那个 shell** 的环境；server 启动之后再 export、只重启 kernel 是读不到的 | 在启动 Jupyter 的同一终端里 export，或干脆写同目录 `.env` 让 notebook 自己读（注意 `.env` 是“shell 已有值优先”：shell 里有错的旧用户名时，先在该终端改对或 `unset` 再启动）。重跑配置 cell 看 ENV 自检行逐项核对 |
| `~/.snowflake/rsa_key.p8` 这种带波浪号的密钥路径找不到文件 | 某些库不展开 `~` | notebook 已做 `expanduser`；自己写脚本时也先展开再打开 |

### E. 网络与代理的判断

- 服务器返回了 **`390190`、`390144`、`251006` 这类结构化认证错误 = 已经连到 Snowflake 了**，问题在认证参数/账号配置，不在网络。真缺代理的表现是连接超时、DNS 失败、TLS 握手失败，错误长相完全不同。
- 浏览器 SSO（externalbrowser）走的是本机浏览器的网络，Python 进程的 `http_proxy` 环境变量管不着浏览器那段，也改不了 SAML 参数。先用错误类型判断层级（网络层超时 vs 应用层认证码），别一上来就叠代理。

## 关于 Snowflake 云端 Notebook（为什么不用它跑这个 POC）

`.ipynb` 文件本身可以导入 Snowflake 云端 Notebook（Snowsight 上传、CLI `notebook deploy`、Python API 都以 `.ipynb` 建 notebook），但请注意三点限制，本 POC 因此选择本机 Jupyter 路线：

1. **云端环境没有 uv**。仓库型 Notebook 的包只能从 Snowflake 的 Anaconda 渠道里逐个选、Python 版本随 runtime 固定；Container Runtime 型可多源装包，但依旧不是你本地的 uv venv，`requirements.txt` 的约束不生效，版本要逐项对齐。
2. **连接模型完全不同**。云端 Notebook 里用的是会话上下文（`get_active_session()`），没有“每线程一条 connector 连接 + 每 session 独立 `LOCK_TIMEOUT`”这套东西；而这个 POC 要测的正是**逐 session 设置锁等待、独立连接互斥**的并发语义，搬进去必须重构且会改变实验保真度。
3. 本地用 uv 建虚拟环境 + connector 直连真实账号，恰好能原样复现“多个操作员各自连接、各自事务”的真实形态，这正是实验要的东西。

## 状态

- 现有账号已经创建 POC warehouse/database/schema/六张表；本次代码修复只改变测试逻辑和度量，不会自动重跑 Snowflake 实验。
- E1–E3 的 CSV 是已有运行记录；E4–E7 必须用修复后的 Notebook 重新跑，不能把旧数据当作修复后结果。
- 真实 Snowflake 并发验证尚未由本次代码提交执行；运行后再回填 notebook 第 9 节决策表。
