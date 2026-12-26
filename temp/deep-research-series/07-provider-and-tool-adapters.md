---
title: "Deep Research 生产落地系列 07：模型、数据源和工具怎样接入"
date: 2026-12-26
description: "给首批模型和只读数据工具划定清楚的输入、输出、来源追溯和失败边界。"
tags: [Deep Research, Finance, LangChain, MCP, Data Integration]
---

# 模型、数据源和工具怎样接入

## 1. 先接好少数真正需要的工具

首期不需要建设 Provider Adapter 平台。先选一个经企业批准的模型服务，以及能够支持 Earnings Review 和 Peer Comparison 的只读数据工具。

模型供应商负责生成和理解内容；SEC、公司 IR 和数据仓库提供真实资料；业务工具负责把资料按固定格式交给 Deep Agents。更换模型不应改变公司主体、指标定义、来源许可和报告审批规则。

LangChain 可以统一部分模型调用方式，但不同模型在工具调用、结构化输出、上下文长度、速率限制和错误返回上仍可能有差异。不能把“使用同一个接口”当成行为完全一致。

## 2. 首批工具范围

| 工具类别 | 需要完成的事 | 必须返回的信息 |
|---|---|---|
| 来源搜索 | 按公司、文件类型、期间和公开时间查找资料 | 来源 ID、标题、URL、公开时间、报告期、许可状态 |
| 文件读取 | 读取 SEC Filing、IR 公告、HTML、PDF 和 XBRL | 来源版本、原文内容、解析状态、章节 / 表格 / 页码定位 |
| 原文定位 | 根据 Source Location 或 Evidence ID 回到原文 | 文件版本、精确位置、摘录和 Hash |
| 财务查询 | 按主体、指标、期间和口径读取原始 Fact | Fact ID、精确值、单位、币种、期间、维度和来源 |
| 指标计算 | 对明确输入执行增长率、利润率和季度差分等计算 | 公式版本、输入 Fact ID、输出值、精度和校验状态 |
| 报告保存 | 写入本次任务的草稿和报告版本 | report_id、版本、保存位置和状态 |

这是一份首期工具清单，不意味着这些工具已经在生产环境接通。实施状态以 [Checklist](./IMPLEMENTATION-CHECKLIST.md) 为准。

## 3. 工具的输入输出不要只传一段文本

例如，财务查询至少要明确：
- issuer_id，而不只是公司名称；
- metric_id 和 metric_definition_version；
- fiscal_period、period_start、period_end；
- accounting_basis、segment_id；
- as_of_instant 和 source_policy_version。

查询结果至少返回：
- fact_id；
- value、unit、currency 和 scale；
- period_type、期间和维度；
- source_document_id、source_version、source_location_id；
- public_available_at；
- reported / restated / reclassified 等状态。

如果工具只返回“收入约为 100 亿”这样的自然语言摘要，Supervisor 无法可靠地比较、复算或追溯。工具返回缺少必要字段时，应报告字段缺失并停止将该数值标为已核实。

完整字段见[数据与证据契约](./production-playbook/data-contracts.md)和[金融指标字典](./production-playbook/metric-dictionary.md)。

## 4. 权限和时间过滤必须在工具服务端执行

每个请求都应检查：
- 调用者身份和所属团队；
- 允许读取的来源、文件目录和数据集；
- 来源许可和用途限制；
- public_available_at 是否早于 As-of；
- 是否只允许只读查询；
- 请求是否超过预算、并发和返回内容上限。

不能把允许的域名列表只写在 Skill 中，也不能让模型先读取数据再判断能否使用。

As-of 过滤规则见[时间与期间说明](./production-playbook/as-of-and-period-rules.md)。如果来源公开时间未知，工具应返回 TIME_UNCERTAIN，而不是默认通过。

## 5. 失败状态必须可区分

建议工具返回明确的机器可读状态，至少区分：

| 状态 | 含义 | 后续处理 |
|---|---|---|
| NOT_FOUND | 在指定查询范围没有找到记录 | 检查查询范围，不能直接声称公司未披露 |
| NOT_DISCLOSED | 已检查规定来源范围，确认没有对应披露 | 在报告中说明检查范围 |
| SOURCE_UNAVAILABLE | 来源存在但当前无法访问 | 尝试批准的替代来源或暂停结论 |
| NOT_AUTHORIZED | 调用者或当前任务无权访问 | 阻止读取，不得切换工具绕过 |
| TIME_UNCERTAIN | 无法确认公开时间是否符合 As-of | 不纳入确定结论，交人工处理 |
| INVALID_QUERY | 缺少主体、期间或指标等必要输入 | 返回缺少字段 |
| RATE_LIMITED / TIMEOUT | 服务限制或超时 | 按有限重试规则处理 |
| PARSE_FAILED | 文件存在，但解析不完整或失败 | 保留原文件，交人工检查 |

错误状态不能都变成“没有搜索到结果”。特别是 NOT_AUTHORIZED 和 SOURCE_UNAVAILABLE，不得通过更换未经批准的来源来规避。

## 6. 模型选择看实际任务表现

首期固定一个主要模型和一套配置，避免同时更换模型、工具和提示词，导致问题来源无法定位。

比较模型时使用同一批真实任务，至少记录：
- 关键数字是否抄录正确；
- 表格和长文档读取是否遗漏；
- 工具调用参数是否正确；
- 结构化结果是否通过 Schema 校验；
- 引用是否支持对应 Claim；
- 人工修改时间和返工率；
- 单份报告总成本和交付时间。

公开排行榜或模型自评不能替代这组报告核验。

## 7. 不要预先建设统一 Adapter Framework

当只有一个模型供应商和少量固定工具时，普通配置和明确的工具输入输出已经足够。将来确实需要多个模型、多个数据区域或不同企业部署方式时，再针对真实差异增加配置或适配层。

首期禁止的设计包括：每个供应商一套 Agent Runtime、把所有数据源包装成万能搜索工具，以及由 Agent 任意执行 Shell 或修改底层财务数据。

## 8. 接入前检查

- [ ] 模型服务的数据处理条款已获批准；
- [ ] 所用资料允许发送给该模型服务；
- [ ] 来源工具能够返回公开时间和许可状态；
- [ ] 文件读取可以返回稳定原文定位；
- [ ] 财务查询返回 Fact ID、单位、期间和来源；
- [ ] 计算结果包含输入 Fact 和公式；
- [ ] As-of、ACL、只读限制由服务端执行；
- [ ] 超时、限流、失败和重试状态可区分；
- [ ] 费用和调用能够按任务归集。

参考：
- [Deep Agents Overview](https://docs.langchain.com/oss/javascript/deepagents/overview)
- [LangChain Models](https://docs.langchain.com/oss/javascript/langchain/models)
- [LangChain Tools](https://docs.langchain.com/oss/javascript/langchain/tools)
- [MCP](https://modelcontextprotocol.io/introduction)
