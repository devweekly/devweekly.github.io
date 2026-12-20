---
author: W
featured: true
draft: false
description: "从业务事件日志出发，说明如何建立实体时间线、挖掘行为路径、做序列匹配与预测，并比较 SQL、ML、LLM、CEP 和开源工具的适用边界。"
pubDatetime: 2026-12-18T10:00:00Z
modDatetime: 2026-12-21T00:00:00Z
title: "业务事件序列分析：从路径挖掘到行为预测"
tags:
  - Data Engineering
  - Data Analytics
  - Event Processing
  - Machine Learning
  - Process Mining
  - Product Analytics
---

# 业务事件序列分析：从路径挖掘到行为预测

支付失败率上升了两个百分点，报表可以按日期、渠道和支付方式拆出变化来源，却未必能回答更具体的问题：客户在失败前做过什么？失败后是否重试？有多少人换了支付方式仍然没有完成购买？这些人的操作路径和最终购买者有什么区别？

聚合指标适合描述总体变化。要解释某个业务实体经历了什么，就必须把事件放回时间线上。分析对象从单条记录变成一组有顺序、有时间间隔、属于同一实体的事件，这就是本文所说的 **Sequential Analytics（业务事件序列分析）**。

这个问题并不局限于电商行为。支付风控要识别交易前后的事件组合，客服运营想知道哪些工单反复转派，制造业要追踪设备告警与维修动作，供应链需要分析订单在多个系统中的状态变化。数据形态相似，真正决定实现方式的是分析目标：查找已知路径、发现频繁模式、预测下一步行为、实时拦截异常，还是检查流程是否遵循规定。

## 1. 先说清楚要回答哪类业务问题

事件序列分析通常有四种不同任务。

**路径回看**回答某个实体实际上经历了什么。例如客户从首次访问到购买经过哪些页面和操作，某笔交易在失败前后调用了哪些服务。结果应能展开到单个实体的完整时间线。

**模式检索与发现**回答哪些实体经历了指定事件组合，或者数据中反复出现什么子序列。前者有明确的查询条件，例如“支付失败后 15 分钟内重试”；后者没有预先知道完整路径，需要从事件集合中找出高频模式。

**行为预测**回答在当前时点已知的事件基础上，某个用户是否可能购买、流失或触发风险，下一步最可能发生什么。预测结果是概率或排序，不是已经发生的事实。

**实时模式检测**要求事件到达时就判断是否满足某个模式，例如连续登录失败后出现异地验证，再触发风控动作。它与离线回看使用相同的业务事件，却有不同的执行约束：状态需要随流更新，迟到事件、水位线和状态过期都会影响结果。

Process Mining 又是相邻但不同的一类任务。它通常以订单、工单、案件或生产批次作为 Case，关注实际流程与模型之间的差异，例如哪些工单违反审批顺序、返工路径在哪里形成。2024 年发表于 *Information Systems* 的事件序列分析与可视化综述，也把信息可视化中的实例路径表示与 Process Mining 的形式化流程模型作为两条相关但不同的研究路线，并讨论了它们之间的结合空间。[Yeshchenko 与 Mendling，2024](https://doi.org/10.1016/j.is.2023.102283)。

在决定技术之前，先把任务写成一个可以验收的问题。比如“过去 30 天有多少客户在 15 分钟内至少经历三轮支付失败和重试，且观察期结束前没有完成购买？”这句话已经包含实体粒度、事件顺序、重复次数、时间间隔和否定条件。若需求仍停留在“找出高风险客户”这样的描述，就还不能直接变成查询。

## 2. 事件模型决定结果能不能相信

实现的第一步是建立统一事件模型。不同系统对同一动作可能使用不同名称和时间字段：支付系统记录 attempt，订单系统记录 status change，前端埋点记录 checkout retry。若不先统一事件语义，后面的算法只是在精确地处理互不相干的数据。

一个够用的事件结构通常包含：

~~~json
{
  "event_id": "evt-1024",
  "entity_type": "customer",
  "entity_id": "C001",
  "event_type": "payment_failed",
  "event_time": "2026-12-10T10:02:00Z",
  "ingested_at": "2026-12-10T10:02:04Z",
  "source": "payment_service",
  "source_record_id": "PA-8821",
  "attributes": {
    "order_id": "O-1001",
    "payment_method": "card",
    "failure_code": "do_not_honor"
  }
}
~~~

这里有三个不应混为一谈的标识。event_id 标识一条事件记录，用于去重和追踪；entity_id 标识要分析的主体；source_record_id 则负责把规范事件映射回来源表中的原始记录。Customer、Account、Order、Device、Session 和 Case 代表不同的分析粒度，不能因为字段值相同就视为同一个实体。

例如，客户可以创建多个订单，一个订单可以有多次支付尝试，一台设备可能被多人使用。分析“客户的行为路径”时，按 customer_id 分组；分析“支付尝试的状态变化”时，按 payment_attempt_id 或 order_id 分组可能更准确。实体关系若会随时间改变，还需要记录关系的有效期。否则，今天才合并的两个客户账户可能被错误地当作历史上一直属于同一个人。

事件时间也必须单独定义。event_time 表示业务动作实际发生的时间，ingested_at 表示数据进入分析系统的时间。两者相差几秒通常无关紧要，但在移动端离线补传、跨区域网络延迟和批量回灌时，差值可能改变事件先后关系。匹配一般按业务事件时间排序，同时保留 ingestion time 用于识别迟到数据。对于相同时间戳的事件，还应使用稳定的次级排序键，例如来源序列号或 event_id，确保相同数据重复执行时得到相同结果。

生产环境通常还需要明确事件去重、撤销和修订规则。支付授权后又被冲正，可能不是两条互相矛盾的历史记录，而是两个真实业务事件；埋点重复发送则可能只是同一动作的重复投递。二者不能使用同一套去重逻辑处理。事件类型的含义发生变化时也应版本化，否则一段跨版本的时间线可能把旧含义与新含义混在一起。

### 序列查询需要明确的时间语义

“失败后重试”至少有两种解释：失败和重试必须相邻，中间不能出现其他事件；或者只要重试发生在失败之后即可，中间允许出现地址更新、页面浏览等动作。两者会产生不同结果。Apache Flink CEP 把这类差别明确表达为严格相邻和宽松相邻：Pattern API 中的 next 要求中间没有其他事件，followedBy 则允许中间事件存在。[Flink CEP 文档](https://nightlies.apache.org/flink/flink-docs-stable/docs/libs/cep/)。

同样需要定义重复次数、整个模式最长持续时间、相邻步骤的最大间隔、同一事件是否可以被多个匹配复用，以及多个匹配之间如何跳过。否定条件尤其要有边界。“发生了三次失败，但没有购买”必须说明观察到哪一天为止；在观察期尚未结束时，不能把暂时没有购买说成最终流失。

| 查询条件 | 必须明确的语义 |
| --- | --- |
| 实体范围 | Customer、Account、Order、Device、Session 或 Case |
| 顺序关系 | 严格相邻、允许插入其他事件，还是任意顺序 |
| 重复规则 | 精确次数、至少 N 次，还是有上下限的循环 |
| 时间范围 | 总窗口长度，以及步骤之间允许的最大间隔 |
| 否定条件 | 缺少哪个事件、从何时检查到哪个观察截止点 |
| 匹配策略 | 重叠匹配、非重叠匹配，还是每个实体只保留首次命中 |
| 数据修订 | 迟到、撤销或更正事件是否触发历史结果重算 |

这部分定义应成为查询语言和测试用例的一部分，不能留给 SQL 写法或模型自行猜测。

## 3. 参考架构：数据底座与分析执行分开

下面的架构把事件接入、事件规范化、时间线存储和分析执行分成独立部分。历史 SQL 匹配、频繁模式挖掘、机器学习评分和实时 CEP 可以共享事件模型，但不必塞进同一个运行时。LLM 只作为受控查询入口，不直接接管原始数据访问或结果计算。

![业务事件序列分析参考架构](/diagrams/sequential-analytics-reference-architecture.svg)

*图源：[diagram-design 架构图 HTML 版本](/diagrams/sequential-analytics-reference-architecture.html)。*

数据接入层可以来自业务数据库 CDC、埋点、消息队列、应用日志或 SaaS 导出。标准化层负责事件 taxonomy、实体映射、去重、时间修正和原始记录定位。事件存储层可以是现有数据仓库或 Lakehouse，不必为了序列分析而复制出一个新的专用数据库；关键是事件能够按实体和时间有效地过滤，并且保留溯源字段。

分析执行层按任务选择计算方式。已知模式的历史查询优先使用数据仓库 SQL；频繁子序列挖掘和较复杂的路径比较可以交给 Python 或 Spark；实时告警使用 Flink CEP 等流处理框架；预测模型则以固定预测时点的特征快照为输入。分析结果应保留 query definition、匹配事件、来源记录和运行时间，业务人员才能从统计数字回到证据。

图中的 LLM 是可选入口。它可以把“找出最近一个月失败后多次重试但没买的人”转换成结构化查询，再让同一套权限和执行组件处理。若查询只经过 LLM 生成 SQL、绕过数据权限和成本限制，即使回答看起来合理，也无法形成可审计的分析系统。

## 4. 传统计算已经能解决大部分已知模式问题

如果分析目标已明确，最简单的起点是 SQL。先把同一实体的事件按 event_time 排序，再通过窗口函数、条件聚合或行模式匹配表达路径。Snowflake 和 Trino 都支持 MATCH_RECOGNIZE：按分区独立匹配事件行，使用 ORDER BY 定义顺序、PATTERN 定义模式、DEFINE 约束每个事件变量，并选择返回整段匹配还是摘要。[Snowflake 文档](https://docs.snowflake.com/en/sql-reference/constructs/match_recognize) · [Trino 文档](https://trino.io/docs/current/sql/match-recognize.html)。

例如，支付失败和重试的有序模式可以直接表达为 FAIL RETRY；若要求循环三次，则可以把这个组设为有界重复。SQL 的优势是事件筛选、时间范围、权限、数据溯源和结果汇总都留在数仓中，分析人员也能检查生成的查询。复杂度高的否定条件、重叠匹配和长时间窗口则需要认真验证具体引擎的语法与性能，不同数据库对行模式的实现并不完全相同。

如果只关心一个窗口内按顺序完成了多少步，ClickHouse 的 windowFunnel 可以更直接。它在滑动时间窗口内寻找事件链，返回满足链条的最大步骤数；它适合漏斗深度和有序转化链，但不能等同于返回完整匹配轨迹的通用序列查询引擎。[ClickHouse windowFunnel 说明](https://github.com/ClickHouse/docs-reference/blob/master/docs/en/sql-reference/aggregate-functions/parametric-functions.md)。

~~~sql
SELECT
    customer_id,
    windowFunnel(1800)(
        event_time,
        event_type = 'payment_failed',
        event_type = 'payment_retry',
        event_type = 'purchase_completed'
    ) AS max_step
FROM events
GROUP BY customer_id;
~~~

这类写法适合快速验证业务假设。如果引擎需要处理任意长度的事件序列、复杂重复和多种时间约束，可以把查询编译为有限状态机或非确定有限状态机。匹配器逐条读取事件并更新状态；索引按事件类型、实体键和时间范围缩小候选集，避免无差别地扫描每条历史轨迹。索引只负责剪枝，命中结果仍须由匹配器按完整语义验证。

当用户还不知道要查什么模式，频繁序列挖掘更合适。PrefixSpan 是经典的 pattern-growth 算法，Spark 提供了对应实现，可以通过 minSupport 过滤低频模式、用 maxPatternLength 限制输出长度，并通过投影数据库大小控制局部计算资源。[Spark PrefixSpan 文档](https://spark.apache.org/docs/latest/ml-frequent-pattern-mining.html)。它可以找出“浏览商品→加入购物车→移除商品→再次加入购物车”这类反复出现的行为片段，但频繁不等于重要，更不等于造成了业务结果。模式还需要按转化率、损失金额、用户分群或业务知识筛选。

Markov Chain 则适合分析事件之间的状态转移。例如，某个步骤之后进入失败状态的概率是否高于其他渠道。它易于解释、计算成本低，但一阶 Markov 模型主要依赖当前状态，较长的历史上下文会被压缩掉。若模型需要识别“先换地址、再更换支付方式、最后重试”这种跨多个步骤的依赖，仅看相邻转移概率可能不够。

路径相似度也不一定要交给深度学习。编辑距离、最长公共子序列、序列对齐和关键步骤覆盖率都能作为第一版基线。要注意两两比较的成本会随样本量快速上升，因此通常先按业务条件或向量特征分群，再在候选集合内做精细序列对比。

## 5. 机器学习解决预测与排序

知道谁走过某条路径，是描述性分析；预测谁可能购买、流失或出现风险，则需要训练数据和明确的目标变量。两者容易混在一起。例如，一个客户的路径与历史购买者相似，可以将他排在营销候选名单前面，但这并不意味着已经证明他会购买，更不能证明营销触达会促成购买。

一个实际的转化预测任务，需要给每个样本定义 prediction_at 和 outcome_horizon。特征只能读取 prediction_at 之前发生的事件；标签则检查之后的固定窗口是否出现目标结果。若要预测未来 7 天购买，就不能把这 7 天内的浏览、加购或购买事件提前放入特征。否则离线指标会很好看，线上预测却失去意义。

第一版模型通常不需要 Transformer。把事件序列转成有业务含义的特征后，可以先训练 Logistic Regression、LightGBM 或 CatBoost。可以用到的特征包括关键事件是否出现、事件重复次数、相邻事件间隔、失败与重试循环次数、进入流程的最深步骤、最近行为变化，以及与已知高价值路径的相似度。模型的作用是组合这些信号并学习非线性关系，事件定义和时间边界仍由数据层负责。

不同模型对应不同目标。异常检测适合找出与正常轨迹差异明显的设备、交易或服务调用；分类模型可以估计固定时间窗内发生某个结果的概率；排序模型适合确定有限运营资源应该优先跟进哪些实体；生存分析则可以处理“多久会发生流失或转化”，并在观察期结束时尚未出现结果的样本中保留删失信息。若业务真正需要预测下一个商品或动作，可以研究 GRU4Rec、SASRec、BERT4Rec 等序列推荐方法。BERT4Rec 使用双向 Transformer 和 Cloze 目标学习用户历史交互中的项目偏好，它是序列推荐研究，不是通用事件分析引擎。[BERT4Rec 论文](https://arxiv.org/abs/1904.06690)。

模型验证必须按时间切分。用较早的用户和事件训练，用之后的时间段验证，再用最新的时间段测试，模拟真实部署时只能看到历史数据的情况。对于购买率很低的业务，仅看 Accuracy 容易被大量负样本误导。PR-AUC、Precision@K、Recall@K、Lift@K 和概率校准更接近运营团队的使用方式：团队通常只能跟进排名靠前的一小部分客户，而不是对所有客户采取动作。

即使模型能把未来购买者排到前面，也不代表营销干预产生了增量。需要通过随机对照或 A/B Test 比较触达组和对照组，才能估计干预效果。预测模型回答“谁更可能购买”，实验回答“触达是否改变购买结果”，两者不能互相替代。

## 6. LLM 适合翻译问题和解释证据

自然语言降低了序列分析的查询门槛。业务人员可能会说：“找出最近一个月里，至少三次支付失败后都重试过，但最后没有买成的客户，并展示每次失败前后的操作。”这段话可以由 LLM 转换成一个受约束的 Sequence DSL，但不应让模型任意拼接表名、字段和 SQL 片段。

一个结构化查询可以有类似的形状：

~~~json
{
  "entity": {
    "type": "customer",
    "key": "customer_id"
  },
  "time_range": {
    "start": "2026-11-01T00:00:00+09:00",
    "end": "2026-12-01T00:00:00+09:00",
    "timezone": "Asia/Tokyo"
  },
  "pattern": {
    "repeat": {
      "min": 3
    },
    "steps": [
      {
        "event": "payment_failed"
      },
      {
        "event": "payment_retry",
        "relation": "after",
        "max_gap": "15m"
      }
    ]
  },
  "exclude": {
    "event": "purchase_completed",
    "from": "sequence_start",
    "to": "observation_end"
  }
}
~~~

这个示例表达的是至少三轮失败与重试，并在明确的观察截止点前排除已完成购买的客户。实际 DSL 还应定义每轮重试如何配对、事件能否复用、多个匹配如何处理，以及 time_range 的边界是否包含结束时刻。模型只负责提供候选结构，不能替代这些语义定义。

编译前至少要做四类检查：DSL 是否符合 JSON Schema；事件名、实体键和属性是否来自当前数据目录；用户是否有权读取这些字段；查询范围和模式复杂度是否超过资源预算。缺少 customer_id 映射时应要求用户补充关系，而不是让模型猜；否定事件没有 observation_end 时应拒绝执行或要求明确观察边界。校验完成后才由确定性编译器生成 SQL 或引擎查询。

结果返回后，LLM 可以根据命中路径、统计摘要和来源信息解释“哪些步骤导致匹配”“匹配组和未匹配组有什么区别”。解释应引用真实事件和计算结果，不允许模型自行补造路径。对隐私字段做最小化处理，通常没有必要把客户姓名、地址或完整支付属性发送给模型；很多解释只需事件名称、时间间隔和聚合值。

工程上可以把能力拆成几个稳定接口：查询数据目录、预览 DSL、执行查询、查看单个实体时间线、解释匹配条件和比较两个群体。LLM 调用这些受控接口，不直接拿到数据库管理员凭据。模型不可用时，SQL 查询、规则匹配和统计功能仍然应该正常工作。

## 7. 业界工具分别覆盖哪些环节

现有产品和开源项目已经解决了事件分析中的不少具体问题，但它们并不处在同一层。选型时要比较实际需要的查询语义、数据规模和运行方式，而不是只看是否带有“AI Analytics”标签。

| 项目或技术 | 擅长的工作 | 不应期待它替代什么 |
| --- | --- | --- |
| [PostHog Product Analytics](https://posthog.com/docs/product-analytics/paths) | 用户路径、漏斗和留存分析，适合产品团队探索行为变化 | 通用序列查询或完整历史轨迹引擎 |
| [Retentioneering](https://github.com/retentioneering/retentioneering-tools) | Python 事件流分析、路径图、Step Matrix、分群、A/B 分析和 Markov 模型 | 企业级流处理平台或现成的数据治理体系 |
| [SIESTA demo](https://github.com/siesta-tool/siesta-demo) | 研究增量索引、序列模式检索和频繁模式挖掘的架构 | 可直接承诺生产 SLA 的托管产品 |
| [Snowflake / Trino MATCH_RECOGNIZE](https://trino.io/docs/current/sql/match-recognize.html) | 对已知有序模式做历史数据查询 | 自动发现所有有价值的行为模式 |
| [ClickHouse windowFunnel](https://github.com/ClickHouse/docs-reference/blob/master/docs/en/sql-reference/aggregate-functions/parametric-functions.md) | 时间窗口内的有序漏斗步骤计算 | 返回任意复杂匹配路径的完整 DSL |
| [Apache Spark PrefixSpan](https://spark.apache.org/docs/latest/ml-frequent-pattern-mining.html) | 在较大数据集中挖掘频繁子序列 | 带有业务因果解释的预测结果 |
| [Apache Flink CEP](https://nightlies.apache.org/flink/flink-docs-stable/docs/libs/cep/) | 实时事件流中的顺序、重复、否定和窗口规则 | 面向分析人员的历史数据探索产品 |
| [PM4Py](https://github.com/process-intelligence-solutions/pm4py) | 流程发现、合规检查、模型对齐和过程分析 | 不带 Case/Activity 语义的任意用户行为 BI |

PostHog 文档特别说明了一个常被忽略的口径差异：Paths 用于探索常见转移，展示频率最高的 50 条转移，计数是转移发生次数而不是去重用户数，默认路径长度也受步骤数设置影响；Funnels 则按独立用户计算步骤转化。两者的数字不应直接对照。[PostHog Paths](https://posthog.com/docs/product-analytics/paths)。这类工具适合业务团队发现路径问题，再用更精确的查询核实具体行为。

Retentioneering 是值得优先试用的 Python 工具。项目提供 Eventstream 数据结构和可交互的路径图、Step Matrix、漏斗、分群与比较分析，也提供图表背后的数据接口，便于将分析嵌入自己的报告或应用。当前仓库以 Apache-2.0 发布，适合用真实事件数据快速验证分析问题，也能作为自建工具链的参考。[Retentioneering 仓库与文档](https://github.com/retentioneering/retentioneering-tools)。

SIESTA 更偏研究系统。其公开 demo 将预处理和索引构建与存储、查询处理分开：事件可批量或经 Kafka 流入，索引存放在支持 S3 协议的 MinIO，查询 API 利用索引缩小搜索范围。项目目标是支持持续更新的大规模事件日志中的模式检测与序列挖掘，仓库同时提供 Docker 部署示例并采用 MIT License。[SIESTA demo](https://github.com/siesta-tool/siesta-demo)。它适合研究索引和查询架构，但公开 demo 本身不能证明企业级可用性、吞吐量或运维成熟度。

Flink CEP 与 Spark PrefixSpan 的差异也值得注意。前者对持续到达的数据维护匹配状态，适合发现后立即触发动作；后者从数据集中挖掘频繁模式，适合离线发现未知路径。PM4Py 则围绕流程事件日志中的 Case ID、Activity 和 Timestamp 工作，提供流程发现与 conformance checking；若目标是分析审批、履约、维修或理赔等有明确 Case 的流程，它比通用点击流分析更合适。[PM4Py 项目](https://github.com/process-intelligence-solutions/pm4py)。

## 8. 技术选择取决于负载与结果用途

| 主要需求 | 第一选择 | 何时需要升级或替换 |
| --- | --- | --- |
| 已知路径的历史匹配 | 现有数仓 SQL、MATCH_RECOGNIZE | 多租户并发或长序列让扫描成本不可接受时，再研究专用索引 |
| 漏斗深度与步骤转化 | 产品分析工具或 windowFunnel | 需要完整轨迹、复杂否定或自定义匹配语义时 |
| 未知高频行为模式 | Spark PrefixSpan、Retentieeering | 数据规模和交互查询要求超出本地分析能力时 |
| 实时事件告警 | Flink CEP | 需要跨事件源状态、复杂恢复和高吞吐时，评估分区及状态后端 |
| 流程瓶颈与合规 | PM4Py | 事件日志没有稳定 Case ID 时，先补流程数据建模 |
| 转化、流失或下一步预测 | 逻辑回归、LightGBM，再评估序列模型 | 只有在长程上下文确实带来额外价值且数据量足够时才引入 Transformer |
| 自然语言查询与说明 | LLM + Typed DSL + 受控分析 API | 不能让 LLM 绕开权限、查询验证和可审计执行 |

这里的升级条件比工具名称更重要。数仓已经能够完成查询时，不必仅因“序列分析”引入 Kafka、Flink、Spark 和独立索引服务。若业务需要实时响应，再把 CEP 加入链路；如果只是每天做一次客户路径分析，批处理通常更简单、成本也更容易控制。

## 9. 从一个可验证的 POC 开始

第一版只选一个业务问题，例如支付失败后反复重试但未完成购买。先接入一份脱敏事件日志，确定 entity key、event type、event time、来源记录和观察窗口。用少量人工构造的轨迹测试相邻、非相邻、三轮循环、最大时间间隔和否定事件，再用真实样本核对每个命中客户的原始记录。

查询结果应至少包含 entity_id、matched_event_ids、匹配起止时间、查询定义、观察截止点和来源记录定位。这样，当业务人员指出“这个客户明明已经购买”时，可以检查到底是购买事件没有接入、实体映射不一致、事件迟到，还是否定窗口写错，而不需要靠重新生成一段 SQL 反复猜测。

若 POC 包含预测，另建 point-in-time 样本表，把每个实体在预测时点之前的特征快照和未来标签分开保存。按时间切训练与测试集，比较逻辑回归和树模型的 Precision@K、Lift@K、PR-AUC 及校准结果。通过离线评估后再小流量上线，最后用 A/B Test 验证干预是否带来增量。没有真实标签或足够的观察周期时，不应把相似度排序写成预测成功率。

性能测试也要保留轨迹长度的分布。平均每个实体几十条事件，并不代表查询一定轻松：可能有极少数实体积累了数百万条日志，形成严重的数据倾斜。应分别记录实体数量、事件总量、P95/P99 轨迹长度、扫描行数、候选实体数、匹配延迟和查询成本。实时系统还要监控迟到事件比例、状态过期、匹配撤回和重复投递；ML 则持续观察事件 taxonomy 变化、标签延迟和预测分数漂移。

最后，验收标准应来自业务问题本身，而不只是系统成功返回了结果。支付团队可能关心命中路径是否能解释失败、重试与流失之间的关系；风控团队更在意误报成本和实时延迟；流程负责人则关注返工率和 SLA 违约。相同的事件数据可以支持这些不同分析，但没有一种算法能替代问题定义和结果验证。

## 参考资料

- [Yeshchenko & Mendling：A survey of approaches for event sequence analysis and visualization，Information Systems，2024](https://doi.org/10.1016/j.is.2023.102283)
- [Snowflake MATCH_RECOGNIZE](https://docs.snowflake.com/en/sql-reference/constructs/match_recognize)
- [Trino row pattern recognition](https://trino.io/docs/current/sql/match-recognize.html)
- [ClickHouse windowFunnel](https://github.com/ClickHouse/docs-reference/blob/master/docs/en/sql-reference/aggregate-functions/parametric-functions.md)
- [Apache Flink CEP](https://nightlies.apache.org/flink/flink-docs-stable/docs/libs/cep/)
- [Apache Spark PrefixSpan](https://spark.apache.org/docs/latest/ml-frequent-pattern-mining.html)
- [Retentioneering](https://github.com/retentioneering/retentioneering-tools)
- [SIESTA demo](https://github.com/siesta-tool/siesta-demo)
- [PostHog Paths](https://posthog.com/docs/product-analytics/paths)
- [PM4Py](https://github.com/process-intelligence-solutions/pm4py)
- [BERT4Rec: Sequential Recommendation with Bidirectional Encoder Representations from Transformer](https://arxiv.org/abs/1904.06690)
