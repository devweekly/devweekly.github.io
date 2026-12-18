# Zinzu Sequential Analytics — Snowflake POC

这个 POC 在 Snowflake 中验证事件序列分析的核心链路：事件建模、时间线、序列匹配、行为特征，以及可选的预测模型和外部 LLM 查询入口。

**LLM 不使用 Snowflake Cortex。** Notebook 通过 Snowflake External Access Integration 调用使用者提供的 OpenAI-compatible API。API 只负责把自然语言问题转换为受约束的 Sequence DSL，以及解释脱敏后的汇总结果。事件查询和匹配由 Snowflake SQL 执行。

## 文件

| 文件 | 用途 |
|---|---|
| sql/00_setup_demo.sql | 创建隔离数据库、事件表、事件分类、合成用户事件和 point-in-time 特征 |
| sql/01_external_api_access.template.sql | 配置外部 API 网络访问、Snowflake Secret 和 EAI 的模板 |
| sql/10_sequence_examples.sql | 可直接在 Worksheet 运行的 MATCH_RECOGNIZE 示例 |
| sql/20_acceptance_checks.sql | 序列匹配数量和 point-in-time 特征一致性检查 |
| notebooks/zinzu_sequential_analytics_poc.ipynb | Snowflake Notebook：连接检查、DSL 校验/编译、序列查询、外部 LLM、可选 ML |
| requirements.txt | 本地 Notebook / 开发环境依赖提示 |

## POC 覆盖的设计

1. **Event Log**：统一实体、事件类型、事件时间、摄取时间、来源和 VARIANT 属性。
2. **Entity Timeline**：按 ENTITY_ID 和 EVENT_TS / EVENT_ID 建立稳定的逻辑事件顺序。
3. **Sequence Engine**：用 MATCH_RECOGNIZE 实现有界、有序事件序列匹配。合成数据会在部分购买路径中插入 SEARCH_PERFORMED，验证目标事件之间的非相邻匹配。POC DSL 不暴露任意 SQL、任意正则或无界量词。
4. **OpenAI-compatible LLM**：输入自然语言和允许使用的事件类型清单，返回 JSON DSL。服务端校验后才编译 SQL。LLM 不接收原始事件行、客户 ID 或客户属性。
5. **ML baseline**：从预测时点之前的事件生成行为特征，以未来 7 天是否购买作为标签，使用 Snowpark ML Logistic Regression 做时间点正确的训练/测试。该数据是合成 fixture，只验证代码链路，不代表业务预测效果。

## 运行顺序

### 1. 在 Snowflake Worksheet 建立 POC 数据

先确认当前账号、角色和 Warehouse 是专门的开发 / Sandbox 环境，再执行：

    sql/00_setup_demo.sql

脚本会重建 ZINZU_POC.ANALYTICS 下的 POC 对象和合成数据。不要在生产数据库执行。样例数据固定使用 2026-01-15 作为预测时点，标签窗口是随后 7 天。

然后依次运行：

    sql/10_sequence_examples.sql
    sql/20_acceptance_checks.sql

验收脚本中各项序列数量应为 PASS，FEATURE_SNAPSHOT_MISMATCH 应为 0。确认可以找到 PRODUCT_VIEW → ADD_TO_CART → CHECKOUT_STARTED → PURCHASE_COMPLETED 的匹配结果。

### 2. 配置外部 LLM API（可选）

如果只验证 SQL 序列匹配和 ML，可以跳过此步骤。

编辑并执行 sql/01_external_api_access.template.sql：
- 将 API_HOST 替换为你的 OpenAI-compatible API 域名，不带 scheme 或 path。
- 将 Secret 的值替换为真实 API Key。
- 将 Notebook 名、角色名和数据库对象名替换为目标环境中的实际名称。
- Network Rule 只允许访问指定 host:443；不要使用宽泛的通配域名。
- API Key 通过 Snowflake Secret 保存，不能写入 Notebook、环境变量示例或 Git。

将 EAI 和 Secret 绑定到 Notebook 后，按 Snowsight 提示重新启动 Notebook Session，使外部访问配置生效。Notebook 使用：

    import streamlit as st
    api_key = st.secrets["openai_api_key"]

Notebook 里的 LLM_BASE_URL 和 LLM_MODEL 是非敏感配置，由使用者按实际服务填写。LLM_BASE_URL 应是 API 根路径，例如 https://api.example.com/v1；代码会在末尾追加 /chat/completions。

Snowflake 会默认限制 Notebook 的外部网络访问。创建 Network Rule / EAI 需要组织管理员或相应管理权限；使用该 Integration 的 Notebook Role 还需要 USAGE 权限。详情见官方文档：
- https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks-external-access

如果 API 服务需要额外的自定义 Header、非标准鉴权或不兼容 Chat Completions 的请求协议，需要修改 Notebook 中的 call_openai_compatible_api()，不要在 Prompt 中绕过 API 协议问题。

### 3. 在 Snowflake Notebook 执行

导入 notebooks/zinzu_sequential_analytics_poc.ipynb，选择能够访问 ZINZU_POC.ANALYTICS 的 Warehouse、Role 和 Notebook Runtime。按 Notebook 中章节顺序执行。

先执行连接检查和 SQL 序列匹配；确认数据正确后，再执行可选的 LLM 和 ML 单元格。

ML 单元格使用 snowflake-ml-python。如果当前 Notebook 的 Packages 面板未包含它，需要在 Notebook Packages 中添加 snowflake-ml-python。模型只在 Notebook 进程中拟合，不会自动注册 Model Registry，也不会自动部署为在线推理服务。

## DSL 和执行边界

当前 DSL 形状：

    {
      "name": "checkout_conversion",
      "entity_type": "CUSTOMER",
      "lookback_days": 365,
      "max_intervening_events": 10,
      "sequence": [
        "PRODUCT_VIEW",
        "ADD_TO_CART",
        "CHECKOUT_STARTED",
        "PURCHASE_COMPLETED"
      ]
    }

校验规则：
- entity_type 必须来自固定允许值。
- sequence 必须包含 2–6 个事件。
- max_intervening_events 限制在 0–20，默认 10。两个目标事件之间最多跳过这么多条、且 EVENT_TYPE 不属于当前 Pattern 的事件。
- 每个事件必须存在于 EVENT_TAXONOMY 且允许用于 Pattern。
- lookback_days 限制在 1–365。
- 不接受 SQL、SQL 片段、表名、字段名、函数名或模型生成的任意过滤条件。
- 所有事件类型由白名单映射为 SQL 字面量；不拼接用户输入的 SQL 语句。

当前序列语义：
- 同一 ENTITY_ID 内按 EVENT_TS、EVENT_ID 排序。
- 要求指定事件按顺序出现。
- 两个目标事件之间，允许最多跳过 max_intervening_events 条不属于所选 Pattern 的事件；这些行通过 MATCH_RECOGNIZE exclusion 参与匹配，但不进入输出。Pattern 中的目标事件类型不会被跳过。
- AFTER MATCH SKIP PAST LAST ROW，因此匹配结果不重叠。
- 当前不提供 max-gap / within-window 时间语义。max_intervening_events 是事件行数上限，不是时间间隔；lookback_days 仅限制进入匹配器的历史数据范围。
- MATCH_RECOGNIZE 采用回溯匹配，未来扩展重复量词时必须限制上界并检查查询成本。

## 关键验证

SQL 匹配验证：
- 预期购买序列能否找到已完成购买的实体。
- 不完整路径不能误报为完整购买路径。
- 同一实体存在多次 journey 时，匹配数和 skip policy 是否符合预期。
- 同一时间戳事件依靠 EVENT_ID 得到确定性排序。
- Notebook 对比 max_intervening_events=0 和 10；允许跳过无关事件时应恢复一部分非相邻匹配。

ML 验证：
- 特征只读取 PREDICTION_AT 之前的事件。
- 标签只读取预测时点之后 7 天内的购买事件。
- 采用实体级固定 train/test split，避免同一实体进入两边。
- 至少查看 Precision、Recall、F1 和混淆矩阵；不要只看 Accuracy。
- 合成数据上的分数不能作为真实模型效果。

LLM 验证：
- 只给模型事件分类清单和用户意图，不传事件明细。
- 输出必须是 JSON DSL，经过本地 schema / taxonomy 校验。
- 未知事件类型、过多步骤、非法 lookback 或额外 SQL 字段都应失败关闭。
- 发送给 LLM 的结果解释数据只有聚合计数和日期范围，不包含实体 ID。

## 已知边界

- 这是可重复运行的功能 POC，不是生产级 CEP。
- 示例数据量为 200 个合成实体，不能用于性能基准或模型有效性结论。
- 当前匹配器是有界、有序子序列匹配，不支持复杂否定条件、并发分支、嵌套重复、时间间隔约束或状态机恢复。
- 真实数据接入时需要先确认 entity resolution、身份关系有效期、迟到事件、重复事件、事件修订和时区语义。
- LLM endpoint 由使用者提供。没有 API host / model / secret 的账号不能运行 LLM 单元格，但不影响 SQL 和 ML 部分。

## 官方技术依据

- Snowflake MATCH_RECOGNIZE： https://docs.snowflake.com/en/sql-reference/constructs/match_recognize
- Snowflake Notebook External Access： https://docs.snowflake.com/en/user-guide/ui-snowsight/notebooks-external-access
- Snowpark ML LogisticRegression： https://docs.snowflake.com/en/developer-guide/snowpark-ml/reference/latest/api/modeling/snowflake.ml.modeling.linear_model.LogisticRegression
- Snowflake ML model registry： https://docs.snowflake.com/en/developer-guide/snowflake-ml/model-registry/built-in-models/snowpark-ml
