# Snowflake Financial Data Workshops

这不是一套用随机行数解释 SQL 的玩具数据。三份 Workshop 共用真实的美国股票/ETF 分钟级行情数据；每份 Notebook 从不同的工程角度处理同一份业务数据。

## 数据源：HF Data Library — 1-minute U.S. equity/ETF bars

- 官网与下载/API 文档：https://hfdatalibrary.com/
- 数据说明：https://hfdatalibrary.com/pages/docs
- API 说明：https://hfdatalibrary.com/pages/api
- 数据字典：https://hfdatalibrary.com/pages/dictionary
- 提供美国股票与 ETF 分钟级数据，包含 Raw 和 Clean 两个版本。每个标的以 Parquet 文件提供；API 需要免费注册并验证邮箱，API key 每 30 天过期。
- 默认选择 AAPL、MSFT、NVDA、AMZN、META、JPM、GS、SPY、QQQ、TLT（大型股、金融股和 ETF），默认从 2023-01-01 开始，避免把 2022 年 3 月的来源切换混入默认时间窗口。用户可以自行扩展标的和日期范围。

**必须理解的数据边界：**

1. 数据集在 2022 年 3 月前后存在来源切换。早期 PiTrading 数据来自 CTA/UTP consolidated tape；2022 年 3 月之后的数据来自 IEX Exchange HIST，只代表 IEX 单一交易所活动，不是全市场 consolidated volume。IEX 成交量约占全市场 2–3%。
2. 数据集标的集合是 2022–2023 年左右的固定快照，长期历史存在 survivorship bias；不能直接拿它做无偏的长期策略回测。
3. Clean 版本已执行文档化的异常值、OHLC 合法性和重复 bar 清理；Raw 版本保留源数据问题，适合做质量检查和去重练习。缺失分钟不会被自动补齐。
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

默认下载 AAPL、MSFT、NVDA、JPM、SPY 的 Clean 版，截取 2023-01-01 至最新可用日期。API 返回每个标的完整 Parquet，脚本在本地截取日期范围，因此首次下载仍会传输各标的完整文件。

也可以控制范围：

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
- data/curated/market_bars_raw_*.parquet：选择 --versions both 时生成。
- data/curated/manifest.json：来源 URL、下载时间、文件哈希、行数和时间范围。

原始和整理后的金融数据都在本机 data/，已由 .gitignore 排除。不要把数据文件提交到 Git。

## 三份 Workshop 要回答的实际问题

| Workshop | 业务问题 | 工程工作 |
|---|---|---|
| Micro-Partitions | 为什么同样一批分钟行情，按标的/时间组织与随机写入会产生不同扫描量？ | 有序/乱序装载、微分区重叠、SYSTEM$CLUSTERING_INFORMATION、时间与标的过滤、Query Profile |
| Architecture | 行情文件重复送达或批次重放时，怎样保证事实表不重复？ | Landing → Stream → MERGE、业务键、幂等重放、批次水位、事务边界 |
| Operations | 如何把分钟行情做成能用于市场监控的查询，并在 SLA 与成本之间取舍？ | 分钟收益、日实现方差、数据质量、窗口查询、Query History、缓存、Warehouse Load/Metering |

## Snowflake 最小权限

Architecture Workshop 会在 POC schema 中创建 Stream。管理员需要在已有的 Proxy Voting POC 上重新执行更新后的 bootstrap.sql，为 POC_PROXY_VOTING_ROLE 增加仅限 POC_PROXY_VOTE.OPS_OLTP schema 的 CREATE STREAM 权限；不需要给运行用户 ACCOUNTADMIN，也不需要开放全库权限。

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

Elkassabgi, A. (2026). HF Data Library: Free 1-Minute Intraday U.S. Equity Data. Zenodo. 请按下载页面当期给出的 DOI 和推荐格式引用，并同时遵守原始数据源的使用条款。
