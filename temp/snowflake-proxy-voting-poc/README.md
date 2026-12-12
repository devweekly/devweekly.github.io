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
| E7 | 仓库规格 SMALL/MEDIUM/LARGE/XLARGE 对比 | 强机型是否值得：INSERT 吃算力、UPDATE 吃锁的验证 |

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
7. **跑实验**：保持配置 cell 的 RUN_SETUP=False（对象由管理员 bootstrap）；按 E1→E7 顺序运行。不要使用运行角色重新执行含 CREATE OR REPLACE TABLE 的 DDL cell。结果 CSV 在 `results/`。

## 进度与日志（运行中看哪里）

- **进度条**：每个实验都有 tqdm 进度；E4 进度按已完成的逻辑用户操作计数，不把重试 attempt 重复计入。没装 tqdm 时自动退回定时打印。E7 每次 ALTER 后会回读配置验证，最后恢复运行前的真实配置；XLARGE 与固定 4/4 集群需显式环境变量 opt-in。
- **运行日志**：同时输出到 notebook 输出区和 `results/poc_run.log`（带时间戳，含每个实验的开始/结束、汇总指标、错误计数；多次运行追加写入同一文件）。
- **明细数据**：`results/e*.csv` 是逐条操作记录（延迟/状态/错误类型），`e2_summary.csv`、`e7_summary.csv` 是汇总对比。notebook 的 cell 输出本身不会自动落盘，要留存请执行后保存 notebook。

## 计算资源（仓库机型）说明

当前测试用的是仓库 `POC_PROXY_WH`、**X-Small 单集群起步**（初始配置）、账号所在区域（本 POC 账号为 AWS us-east-2）。Snowflake 的“机型”= 仓库规格（X-Small→Small→Medium→Large→X-Large…，每档节点约翻倍）+ 集群数。E7 默认跑 SMALL/MEDIUM/LARGE；XLARGE 需设置 `POC_ALLOW_E7_XLARGE=1`，固定 4/4 集群需设置 `POC_ALLOW_E7_FOUR_CLUSTERS=1`：

- 升规格主要提升单条查询内部并行度与 INSERT/COPY 写入吞吐；
- UPDATE/DELETE 的瓶颈是存储层表级锁串行化，与仓库大小基本无关；多集群也救不了锁等待（锁不在计算层）。所以“越强的机型越好”只对一部分负载成立 —— E7 用同条件实测验证：E7A 测 SMALL→MEDIUM→LARGE→XLARGE 四档规格（强制单集群），预期 INSERT 随规格上升、UPDATE 几乎不变；E7B 在 SMALL 下测集群配置（单集群基线 / 自动扩 1→4 / 固定 4 个集群），预期多集群只帮 INSERT 不帮 UPDATE。结论能直接支撑选型：仓库按写入吞吐与分析负载定规格，写并发问题靠批处理/短事务/单写者等应用策略，不靠堆机型。升档的 credits 成本以账号实际计量为准（notebook 末尾有核对查询）。
- 多集群上限（官方文档）：X-Small/Small/Medium 最多 300 个集群、Large 160、X-Large 80、2X-Large 40、3X-Large 20、4X-Large 及以上 10 个；Snowsight 界面里最多只能设 10 个集群，超过要用 SQL。自动扩缩模式有扩容启动延迟，短突发负载下固定满配（MIN=MAX）才稳。

## 修复后的实验口径

- **E4**：8 个独立虚拟用户、8 个独立 Snowflake session，角色分布为 Intake 1、Research 1、Ops 2、Client Service 2、Reconciliation 1、Supervisor 1。不同 Case 生命周期流水线交错；同一 Case 的 Client Service 与 Reconciliation 并发。SQL attempt 与逻辑用户操作分开记录，逻辑操作时延包含锁冲突重试和退避。关案验证会真实执行父 Case 状态条件 UPDATE；同进程 guard 仅用于模拟单实例服务，生产多实例必须共享协调。
- **E5**：每个 arm 精确准备 6,000 条指令；吞吐按实际受影响的指令行数计算。C 臂把三个 DML 与 COMMIT 作为一个逻辑事务，任何语句失败都 ROLLBACK。
- **E6**：每轮 revote 使用固定长度的新 ID；清理线程和更新线程各自关闭连接，线程异常传回主流程。范围 DELETE 与点 UPDATE 用 barrier 同步进入并发窗口。SHOW TABLES 的 bytes/rows 仅是粗粒度元数据，不等同于微分区物理膨胀结论。
- **E7**：测试前读取真实 warehouse 配置，ALTER 后回读验证，finally 恢复原规格、集群上下限和 scaling policy。XLARGE 与固定 4/4 集群默认关闭，需显式 opt-in。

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
