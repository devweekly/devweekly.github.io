# Snowflake Financial Data Workshops

这不是一套用随机行数解释 SQL 的玩具数据。三份 Workshop 共用真实的美国股票/ETF 分钟级行情数据；每份 Notebook 从不同的工程角度处理同一份业务数据。

## 数据源：HF Data Library — 1-minute U.S. equity/ETF bars

- 官网与下载/API 文档：https://hfdatalibrary.com/
- 数据说明：https://hfdatalibrary.com/pages/docs
- API 说明：https://hfdatalibrary.com/pages/api
- 数据字典：https://hfdatalibrary.com/pages/dictionary
- 提供美国股票与 ETF 分钟级数据，包含 Raw 和 Clean 两个版本。每个标的以完整历史 Parquet 文件提供；典型单标的文件约 30–60 MB，API 需要免费注册、验证邮箱并补全账户资料，API key 每 30 天过期，数据下载限流为每账户每分钟 100 次。
- 默认选择 AAPL、MSFT、NVDA、AMZN、META、JPM、GS、SPY、QQQ、TLT（大型股、金融股和 ETF），默认从 2023-01-01 开始，避免把 2022 年 3 月的来源切换混入默认时间窗口。用户可以自行扩展标的和日期范围。

**必须理解的数据边界：**

1. 详细 Methodology 和 Data Dictionary 页面记载：2022 年 3 月前为 PiTrading 的 CTA/UTP consolidated-tape 数据，之后为 IEX Exchange HIST；后者只代表 IEX 单一交易所活动，不是全市场 consolidated volume，约占全市场成交量的 2–3%。但官网首页/数据概览近期改为强调 2022-03-07 之后的 IEX-only 数据，且页面对 ticker 数量的口径也不一致（首页 1,253，API 文档的 /symbols 示例 1,391）。因此不要只根据宣传页推断 API 文件的覆盖范围；以下载文件逐行的 source 字段和实际日期范围为准。当前默认从 2023-01-01 开始，避开 documented splice boundary，实验数据应为 IEX-only。
2. 详细 Methodology 页面说明 ticker universe 是约 2022–2023 年的固定快照，没有按历史日期重建上市、退市和破产公司集合。2002–2021 年的长期研究存在明显 survivorship bias；2022 年之后偏差较小，但仍受数据源 IEX-only 的限制。不能把它当作无偏长期策略回测数据。
3. Clean 版本按文档化流程清理非正价格、OHLC 违规、重复 bar、零成交量和异常收益等；Raw 版本保留源数据问题，适合做质量检查和去重练习。缺失分钟不会被自动补齐。
4. 数据集采用 CC BY 4.0 并要求署名；2022 年 3 月后的 IEX 原始数据还受 IEX Historical Data Terms of Use 约束。不要从 Git 仓库再次分发下载文件，也不要把这套数据说成 CRSP/TAQ 替代品。

建议用途：真实数据接入、Snowflake COPY、微分区裁剪、查询画像、分钟级波动率、数据质量、批次重放、增量 MERGE、Warehouse 并发和成本分析。

## 准备环境

在本目录建立轻量 Python 环境，不要复用仓库根目录可能包含其他依赖的 Python 环境：

~~~bash
cd temp/snowflake-financial-workshop
uv venv --python 3.12 .venv
source .venv/bin/activate
uv pip install -r requirements.txt
~~~

从仓库根目录启动 JupyterLab，打开三份 Workshop：

~~~bash
cd ../..
jupyter lab
~~~

Notebook 使用本目录环境；如果 JupyterLab 已在其他环境运行，请在 Jupyter Kernel 菜单中选择本目录创建的 Python 3.12 环境。

到 HF Data Library 注册免费账户，验证邮箱并取得 API key。把 key 放进 Proxy Voting POC 已使用的本地 .env：

~~~bash
# temp/snowflake-proxy-voting-poc/.env
HF_DATA_API_KEY=<your-free-api-key>
~~~

不要提交 .env。Snowflake 连接仍完全沿用 temp/snowflake-proxy-voting-poc/.env 中的 SNOWFLAKE_ACCOUNT、SNOWFLAKE_USER、SNOWFLAKE_PRIVATE_KEY_PATH 和 SNOWFLAKE_ROLE；不要在 Workshop 中建立第二套认证配置。

## 下载真实数据

~~~bash
python download_market_data.py
~~~

默认下载 AAPL、MSFT、NVDA、AMZN、META、JPM、GS、SPY、QQQ、TLT 的 Clean 版，截取 2023-01-01 至最新可用日期。API 返回每个标的完整历史 Parquet，不支持服务端日期过滤，脚本在本地截取日期范围。因此默认 10 个标的首次下载约需传输 300–600 MB，实际大小以 API 返回文件为准。

默认只下载 Clean，节省带宽。需要在 Operations Workshop 中复现原始数据质量问题及清洗前后差异时，使用 `--versions both`。也可以控制标的和日期范围：

~~~bash
python download_market_data.py \
  --symbols AAPL,MSFT,NVDA,AMZN,META,JPM,GS,SPY,QQQ,TLT \
  --start 2024-01-01 \
  --versions both
~~~

输出：

- data/raw/market_bars/：源站下载的单标的 Parquet。
- data/curated/market_bars_clean_ordered.parquet：按 TICKER、BAR_TS_ET 排序，用于基准组织。
- data/curated/market_bars_clean_shuffled.parquet：同样的行，固定随机种子打乱，用于比较。
- data/curated/market_bars_raw_*.parquet：选择 --versions both 时生成；Operations Workshop 会额外装载 Raw 版本，与 Clean 版本对比零成交量、非法 OHLC、重复键和清洗前后行数。
- data/curated/manifest.json：来源 URL、下载时间、文件哈希、行数和时间范围。

原始和整理后的金融数据都在本机 data/，已由 .gitignore 排除。不要把数据文件提交到 Git。

## 三份 Workshop 要回答的实际问题

| Workshop | 业务问题 | 工程工作 |
|---|---|---|
| Micro-Partitions | 为什么同样一批分钟行情，按标的/时间组织与随机写入会产生不同扫描量？ | 有序/乱序装载、微分区重叠、SYSTEM$CLUSTERING_INFORMATION、时间与标的过滤、Query Profile |
| Architecture | 行情文件重复送达或批次重放时，怎样保证事实表不重复？ | Landing → Stream → MERGE、业务键、幂等重放、批次水位、事务边界 |
| Operations | 如何把分钟行情做成能用于市场监控的查询，并在 SLA 与成本之间取舍？ | 分钟收益、日实现方差、数据质量、窗口查询、Query History、缓存、Warehouse Load/Metering |

## Snowflake 最小权限

Architecture Workshop 会在 POC schema 中创建一个普通 Raw landing table 和一个 Stream；前者用于保留可追踪的变更历史，后者读取 CDC。管理员需要在已有的 Proxy Voting POC 上重新执行更新后的 bootstrap.sql，为 POC_PROXY_VOTING_ROLE 增加仅限 POC_PROXY_VOTE.OPS_OLTP schema 的 CREATE TABLE、CREATE STREAM 权限；不需要给运行用户 ACCOUNTADMIN，也不需要开放全库权限。Notebook 结束时会删除 ARCH_FINANCE_RAW 和 Stream；若内核意外终止，应手动执行清理单元或 DROP 对应对象。

## 在 Snowflake 中加载

Notebook 使用与 Proxy Voting POC 相同的 Connector 连接，并把 Parquet 通过 Connector PUT 到当前用户的内部 User Stage，再执行 COPY INTO。因此：

- 不需要配置 AWS S3 / Azure Blob / GCS、Storage Integration 或外部 Stage。
- 需要对目标数据库和 Schema 有创建临时表/查询所需的对象权限，以及 Warehouse 使用权限。
- User Stage 文件在加载后会由 helper 删除；Notebook 创建的临时表在 Session 结束后消失。
- 默认不会连接 Snowflake。保持 ENABLE_SNOWFLAKE=False 时，可以完成下载、检查 Parquet 和本地分析。

## 复现与比较纪律

- 有序和乱序两个 Parquet 的数据行完全相同，差异只有行顺序。两张 Snowflake 表必须使用相同 Warehouse、相同 SQL、相同缓存设置。
- 查询结果必须先校验一致，再比较 PARTITIONS_SCANNED / PARTITIONS_TOTAL、BYTES_SCANNED、执行时间和 Warehouse credits。
- 缓存测试要明确 USE_CACHED_RESULT，不能把 Result Cache 命中当成 pruning 改善。
- SYSTEM$CLUSTERING_INFORMATION 的深度是诊断信号，不是跨表通用性能分数。
- 不预设某种装载顺序一定更快。以当前实际下载的数据量、数据分布、Snowflake 微分区构成和 Query Profile 为准。
- 市场行情数据适合分析和工程实验，不是交易建议，也不应在未检查授权、幸存者偏差、来源切换和时间戳语义的情况下用于投资回测。

## 后续可加入的官方开放金融数据

- SEC Financial Statement Data Sets：https://www.sec.gov/data-research/sec-markets-data/financial-statement-data-sets。真实申报财务报表的 XBRL 数值数据，按季度发布；保留 filing date 和 accession，避免把后来披露的信息错误用于历史时点分析。
- SEC EDGAR XBRL APIs / bulk archives：https://www.sec.gov/search-filings/edgar-application-programming-interfaces。公开 API 无需 API key，但自动化请求必须遵守 SEC 的访问政策。
- U.S. Treasury Daily Yield Curve：https://home.treasury.gov/policy-issues/financing-the-government/interest-rate-statistics/。官方每日国债期限收益率，可用于宏观利率因子。
- CFTC Commitments of Traders：https://www.cftc.gov/MarketReports/CommitmentsofTraders/HistoricalCompressed/index.htm。多年历史期货持仓数据，适合周度仓位变化和衍生品市场分析。

## 引用

Elkassabgi, A. (2026). HF Data Library: Free 1-Minute Intraday U.S. Equity Data. Zenodo. https://doi.org/10.5281/zenodo.19501604。请同时遵守 CC BY 4.0 署名要求、HF Data Library Terms of Use，以及 IEX Historical Data Terms of Use。官网不同页面的覆盖范围说明存在差异，引用和研究报告应注明实际下载文件的日期范围与 source 分布。


## Semantic Views + 外部 AI Agent Workshop

新增独立 Notebook：[`financial_semantic_agent_workshop.ipynb`](./financial_semantic_agent_workshop.ipynb)。

它复用本目录下载的 HF Data Library Clean 分钟行情，并创建：
- `FA_AGENT_MARKET_BARS`：分钟明细 Transient Table。
- `FA_AGENT_DAILY_METRICS`：日收益、跳空、日内实现波动率、区间和成交量代理指标。
- `FA_MINUTE_MARKET_SV`：分钟级 Semantic View。
- `FA_DAILY_MARKET_SV`：日级分析 Semantic View。

本 Notebook 不调用 Snowflake Cortex AI。外部 AI Agent 通过 `openai` SDK 的 OpenAI-compatible API 调用 Python function tools；SQL 使用 `sqlglot` 做只读校验，并限制为两个 Semantic Views。Agent 连接使用独立的 `POC_FINANCIAL_AGENT_ROLE`，只授予未来 Semantic Views 的 SELECT 和 REFERENCES（只读语义元数据），不授予底层表读取或 DML 权限。

安装专用依赖：

~~~bash
uv pip install -r requirements-agent.txt
~~~

在 `temp/snowflake-proxy-voting-poc/.env` 中追加 `OPENAI_BASE_URL`、`OPENAI_API_KEY`、`OPENAI_MODEL`。可以使用托管 OpenAI-compatible provider，也可以配置本地 Ollama / LM Studio endpoint。Notebook 默认关闭 Snowflake 和 Agent 两个开关。

执行前以管理员权限重新运行更新后的 Proxy Voting POC `bootstrap.sql`。如果 `SNOWFLAKE_USER` 不是 `POC_RUNNER`，额外执行：

~~~sql
GRANT ROLE POC_FINANCIAL_AGENT_ROLE TO USER <实际的 SNOWFLAKE_USER>;
~~~

建模阶段使用当前 `SNOWFLAKE_ROLE`（默认 POC_PROXY_VOTING_ROLE）；Agent 查询阶段会单独使用 `SNOWFLAKE_AGENT_ROLE=POC_FINANCIAL_AGENT_ROLE`。Notebook 的 `CLEANUP_OBJECTS` 默认关闭，Semantic Views 和 Transient Tables 会保留，便于再次运行 Agent 查询。
