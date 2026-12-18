---
author: W
featured: false
draft: false
description: 不使用 Snowflake 托管模型，如何用独立的 OpenAI-compatible API、自建 Agent 和 Snowflake Semantic View，构建自然语言数据分析、AI Functions、RAG 与多工具工作流。
pubDatetime: 2026-12-18T00:00:00Z
title: "Snowflake 的 AI 能力可以自建吗？用 OpenAI-Compatible API + Agent 复用 Semantic View"
tags:
  - tech
  - data
  - snowflake
  - LLM
  - AI Agent
  - Architecture
---

# Snowflake 的 AI 能力可以自建吗？用 OpenAI-Compatible API + Agent 复用 Semantic View

**研究核对日期：2026 年 12 月 18 日。**

我想解决的问题并不是“怎么在 Snowflake 里调用一次 LLM”，而是：数据继续放在 Snowflake，Semantic View 继续作为统一的业务语义层，但模型 API、Agent Runtime、工具编排和模型供应商都由应用自己控制。

这与直接使用 Cortex 有一个关键区别：**Snowflake 负责数据与语义，应用负责 AI。** 模型可以是公司内部的 OpenAI-compatible Gateway，也可以是 LiteLLM、vLLM 或其他兼容服务；Agent 可以使用 pi、Microsoft Copilot SDK、LangChain DeepAgents。只要应用能够通过 Snowflake Connector 或 SQL API 查询 Semantic View，就没有必要为了自然语言查询而把模型也迁到 Snowflake。

结论先放在前面：Semantic View 可以独立于 Cortex Agent 使用；但它不会自动把语义定义传给任意一个外部 LLM。应用必须显式读取语义定义，或者以版本化的语义契约作为 Agent 的输入。真正要自己实现的是 NLQ（Natural Language Query）的语义解析、计划校验和查询编译，而不是重新做一套数据仓库。

## 一、先把 Snowflake 的三层能力拆开

Snowflake 的 AI 能力经常被放在一起讨论，但实现时至少要区分三件事。

| Snowflake 能力 | 它实际负责什么 | 是否必须使用 Snowflake 托管模型 |
|---|---|---|
| Semantic View | 业务指标、维度、事实、实体关系、描述和同义词等语义定义；可以直接用 SQL 查询 | 否 |
| CREATE AI FUNCTION / AI_COMPLETE | 把 AI 推理包装成可以从 SQL 调用的函数 | 默认使用 Cortex AI Functions；另有 SPCS 自有模型预览路径 |
| Cortex Agents | 托管 Agent Runtime，负责规划、工具调用、数据查询和回答 | 使用 Cortex Agents 支持的模型目录 |

Semantic View 是 Snowflake 的 schema-level 数据库对象，用来把业务指标和实体关系定义在数据库里。它本身不是 LLM，不是 Agent，也不是一个只供 Cortex 使用的私有 API。Snowflake 支持通过 SELECT 语句直接查询 Semantic View。参见 [Semantic Views 概览](https://docs.snowflake.com/en/user-guide/views-semantic/overview) 和 [Querying semantic views](https://docs.snowflake.com/en/user-guide/views-semantic/querying)。

AI Function 是另一回事。CREATE AI FUNCTION 的目标是把一段 AI 逻辑包装成可治理、可复用的 Snowflake 函数，调用方式和普通标量函数类似。当前定义中的 SQL 表达式必须至少调用一次 AI_COMPLETE，也可以组合 AI_CLASSIFY、AI_FILTER 等 AI Function。它不是一个可以任意配置 HTTP endpoint 的通用函数容器。参见 [CREATE AI FUNCTION](https://docs.snowflake.com/en/sql-reference/sql/create-ai-function)。

Cortex Agents 则是托管的 Agent 平台。它把模型、Agent 推理、工具调用和数据访问组织在 Snowflake 的运行环境中，内建工具包括 Cortex Analyst、Cortex Search、代码执行和其他工具。模型选择受 Cortex Agents 的模型可用性范围约束。它的 MCP Connector 可以连接外部 MCP Server，但那是给 Agent 增加外部工具，并不等于把 Agent 自己的模型切换成任意第三方 API。参见 [Cortex Agents](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents) 和 [MCP Connectors](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents-mcp-connectors)。

所以，不能因为 Cortex API 或其他接口使用了 OpenAI 风格的请求格式，就认为它接受任意外部模型地址。**API 协议兼容，不等于模型托管和推理路径可以互换。**

### 一个需要特别澄清的例外：AI_COMPLETE 的 BYOM

截至本文核对日期，AI_COMPLETE 文档增加了一个开放预览的 Bring Your Own Model 路径：可以把自己的文本生成或视觉语言模型部署为 Snowpark Container Services（SPCS）模型推理服务，然后在 AI_COMPLETE 的 model 参数中指定该服务名称。该路径要求先把模型部署到 SPCS；官方示例从 Hugging Face 模型开始。

这给了希望把模型运行在 Snowflake 自己的计算环境中的团队一个选择，但它不是把已经存在的 OpenAI-compatible API URL 填入 AI_COMPLETE。若模型仍然运行在公司独立的模型网关或外部服务，二者不是同一种集成方式。参见 [Bring-your-own model for AI_COMPLETE](https://docs.snowflake.com/en/developer-guide/snowflake-ml/inference/spcs-ai-complete)。

因此，本文后面讨论的主路径仍然是：应用侧直接调用独立模型 API，Snowflake 只承担数据查询与语义治理。

## 二、Semantic View 完全可以给自己的 Agent 使用

这是整个方案最重要的地方。

创建 Semantic View 之后，应用不必调用 Cortex Analyst 或 Cortex Agent。它可以像查询普通数据库对象一样查询 Semantic View：

~~~sql
SELECT
    PORTFOLIO_NAME,
    ASSET_CLASS,
    AGG(TOTAL_MARKET_VALUE_USD) AS MARKET_VALUE_USD
FROM SV_FINANCE_LAB.MART.INVESTMENT_PORTFOLIO_OVERVIEW
WHERE AS_OF_DATE = '2026-12-17'
GROUP BY PORTFOLIO_NAME, ASSET_CLASS
ORDER BY PORTFOLIO_NAME, ASSET_CLASS;
~~~

上面的对象和指标名称沿用仓库中已有的投资组合 Semantic View 实验。实际使用时，以目标环境里的逻辑表、维度和指标名称为准。

这条 SQL 可以由 Snowflake Connector、JDBC、ODBC 或 SQL API 执行。查询路径不经过 Cortex 模型，也不需要 Cortex Agent。Snowflake 官方还建议在构建查询客户端或 SQL 生成工具时，优先使用标准 SQL，也就是在 FROM 子句中引用 Semantic View，再通过 WHERE、GROUP BY 等常见 SQL 子句构造查询。

权限模型也很有价值：对于非视图所有者角色，查询 Semantic View 需要对该对象有 SELECT 权限；通常不需要同时拥有 Semantic View 底层表的 SELECT 权限。不过，EXECUTE AS CALLER 的 Semantic View 是一个例外，调用者还需要底层表的 SELECT 权限。生产环境要结合实际的 Row Access Policy、Masking Policy 和调用者权限进行验证，不能把“可以查询 Semantic View”误解为“自动满足所有数据授权要求”。参见 [Semantic View 查询权限](https://docs.snowflake.com/en/user-guide/views-semantic/querying) 和 [Access control privileges](https://docs.snowflake.com/en/user-guide/security-access-control-privileges)。

### Agent 怎样拿到 Semantic View 的定义？

模型不能因为连接了 Snowflake，就自动理解 Semantic View 中的全部指标、维度和关系。需要把语义定义显式交给它。

有两种实现方式：

**第一种：把 Semantic View 定义作为代码资产管理。** 用 SQL DDL 或 YAML 维护语义定义，纳入 Git、CI 和版本发布。Agent 服务读取经过审核的定义，生成自己的语义目录。部署时使用同一份定义创建或更新 Snowflake Semantic View 和应用侧目录。这种方式更适合作为生产主路径，因为模型所看到的语义版本和 Snowflake 中的对象版本可以一起发布、回滚和审计。

**第二种：从 Snowflake 读取已经部署的对象。** 可以通过 SHOW SEMANTIC VIEWS、DESCRIBE SEMANTIC VIEW 查看对象信息；拥有相应 REFERENCES 或 OWNERSHIP 权限的角色还可以使用 GET_DDL('SEMANTIC_VIEW', ...) 读取定义。需要注意，Snowflake 的 REFERENCES 权限涉及查看 Semantic View 结构，不应为了方便而授予 Agent 一个过宽的角色。参见 [Semantic View SQL commands](https://docs.snowflake.com/en/user-guide/views-semantic/sql) 和 [Semantic View privileges](https://docs.snowflake.com/en/user-guide/security-access-control-privileges)。

我更倾向第一种方式：Git 中的语义定义是发布源，Snowflake 是运行时语义对象，Agent 目录是从同一个版本生成的运行时资产。运行时读取 Snowflake 元数据可以用于校验和发现漂移，而不应该让每个用户请求都临时抓取整份 DDL，再把全部内容塞进 Prompt。

## 三、推荐架构：Agent 与模型在应用侧，Semantic View 留在 Snowflake

![自建 LLM / Agent 与 Snowflake Semantic View 架构](/diagrams/custom-llm-semantic-view-agent-architecture.svg)

_图：模型推理与 Agent 编排属于应用侧；Snowflake 负责语义对象、查询执行和数据访问控制。可[单独打开 SVG](/diagrams/custom-llm-semantic-view-agent-architecture.svg)，也可[查看 HTML 版](/diagrams/custom-llm-semantic-view-agent-architecture.html)。_

这套架构里，应用服务至少承担四种责任：

1. Agent Runtime：处理会话、上下文、规划和工具编排。
2. Model Client：调用外部 OpenAI-compatible API，管理模型选择、API Key、重试、限流和用量。
3. Tool Registry：向 Agent 暴露语义查询、文档检索、分类、抽取、摘要和业务系统操作等工具。
4. Policy / Query Service：检查调用者权限、校验模型输出的查询计划、生成 SQL，并通过 Snowflake Connector 执行。

Snowflake 一侧保留 Semantic View、底层表、Warehouse、Role、Row Access Policy、Masking Policy 等现有对象。外部 Agent 通过专用服务访问 Snowflake，不把数据库凭证交给模型。

一次自然语言查询可以按下面的步骤完成：

1. 用户问：“截至某个估值日，各投资组合按资产类别的总市值是多少？”
2. Agent 请求外部模型 API，要求模型把问题转换成结构化的语义查询计划。
3. Model Client 把模型返回的计划交给 Semantic Query Tool。
4. 服务端检查指标、维度、过滤条件、关系路径、日期和返回行数是否在允许范围内。
5. 查询编译器生成固定模板或 Semantic SQL，参数化执行。
6. Snowflake 返回查询结果和 Query ID；工具把必要的数据、查询标识和使用的语义元素返回给 Agent。
7. Agent 再调用模型，将结果整理成用户能读懂的回答。

这里有一个重要的设计选择：**模型输出的是查询计划，不是最终 SQL。**

例如，Agent 可以输出这样的 JSON：

~~~json
{
  "metrics": ["TOTAL_MARKET_VALUE_USD"],
  "dimensions": [
    "PORTFOLIO.PORTFOLIO_NAME",
    "SECURITY.ASSET_CLASS"
  ],
  "filters": [
    {
      "field": "POSITION_DAILY.AS_OF_DATE",
      "operator": "eq",
      "value": "2026-12-17"
    }
  ],
  "limit": 100
}
~~~

服务端再检查：

- 指标是否存在，是否允许当前用户使用；
- 维度是否存在，是否与指标之间有已定义的关系；
- 过滤字段、操作符和值类型是否合法；
- 时点指标是否有明确的估值日，是否错误地把每日快照加总；
- 是否超过最大返回行数、查询成本、Warehouse 或执行时间限制。

校验通过后，才由代码生成 SQL。模型不能自行传入数据库名、任意表名、任意 SQL 子句或任意函数。这样既能利用 LLM 理解自然语言，也能让关键查询逻辑保持确定性。

### 为什么不能把 Semantic View 的 DDL 全部塞进 Prompt？

Semantic View 可能包含大量指标、多个逻辑表、关系、同义词和描述。把它完整放进每次请求会增加上下文开销，也会让模型在相似名称之间做不必要的选择。

更合理的方式是按问题检索语义目录：

- 用户问“市值”时，先匹配相关指标及其同义词；
- 用户问“按组合和资产类别”时，检索这两个维度和可达关系；
- 用户指定估值日时，额外取回时间维度及非可加性规则；
- 再把本次查询确实需要的语义片段放进模型上下文。

对于复杂领域，还可以把这些信息保存为结构化的 Semantic Catalog，例如每个指标包含名称、业务定义、计算表达式、单位、聚合方式、时间粒度、可用维度、同义词和限制条件。Agent 不需要理解所有物理表，只需要在允许的语义范围内提出查询计划。

## 四、用自己的 OpenAI-compatible API 接入 Agent

OpenAI-compatible API 最大的价值是把模型供应商与 Agent 框架解耦。只要服务端实现了框架需要的接口，就可以替换模型地址和 API Key，而不必改变 Semantic View 或查询工具。

但要注意，兼容 Chat Completions 不代表兼容所有工具调用、结构化输出、流式响应和多模态能力。尤其是 Agent 要依赖 Tool Calling，必须实际验证模型端对工具定义、工具结果回传和多轮调用的支持情况。

### LangChain DeepAgents

DeepAgents 可以使用 LangChain 的 ChatOpenAI 客户端连接兼容端点。将 base_url 指向自己的 API 服务即可：

~~~python
import os
from langchain_openai import ChatOpenAI
from deepagents import create_deep_agent

model = ChatOpenAI(
    model=os.environ["LLM_MODEL"],
    base_url=os.environ["LLM_BASE_URL"],
    api_key=os.environ["LLM_API_KEY"],
    temperature=0,
    timeout=45,
    max_retries=2,
)

agent = create_deep_agent(
    model=model,
    tools=[
        query_semantic_view,
        classify_document,
        search_internal_documents,
    ],
)
~~~

这里的关键不是把 SQL 查询逻辑写在 Prompt 里，而是把经过校验的工具暴露给 Agent。query_semantic_view 内部负责结构化计划校验、SQL 编译、Snowflake 查询和审计记录。模型只决定何时调用它，以及需要哪些语义参数。

LangChain 的 ChatOpenAI 支持配置 base_url；如果供应商有不符合 OpenAI 标准的扩展字段或响应格式，应确认适配器能否正确处理，不能假设所有兼容服务都完全一致。参见 [LangChain ChatOpenAI](https://docs.langchain.com/oss/python/integrations/chat/openai)。

### pi（pi.dev）

pi 可以通过 models.json 配置自定义兼容服务，不需要为每个 API 额外编写 Provider。一个简化配置如下：

~~~json
{
  "$schema": "https://pi.dev/schemas/models.schema.json",
  "providers": {
    "company-gateway": {
      "baseUrl": "https://llm-gateway.example.com/v1",
      "api": "openai-completions",
      "apiKey": "$COMPANY_LLM_API_KEY",
      "models": [
        {
          "id": "company-model"
        }
      ]
    }
  }
}
~~~

模型服务如果实现 OpenAI Chat Completions，通常可以选择 openai-completions；如果实现的是 Responses API，则选择对应的协议适配。pi 也提供兼容性设置，用来处理不同网关在参数、Streaming Usage 或 Developer Role 上的差异。参见 [pi Models Configuration](https://docs.pi.dev/latest/models-configuration)。

### Microsoft Copilot SDK

Copilot SDK 也支持 BYOK。自定义 OpenAI-compatible Provider 可配置 endpoint、API Key 和模型名称；wireApi 可以选择 completions 或 responses。使用自定义 Provider 时，模型名称需要明确指定。

~~~typescript
import { CopilotClient } from "@github/copilot-sdk";

const client = new CopilotClient();

const session = await client.createSession({
  model: "company-model",
  provider: {
    type: "openai",
    baseUrl: process.env.LLM_BASE_URL!,
    apiKey: process.env.LLM_API_KEY,
    wireApi: "completions",
  },
});

await session.sendAndWait({
  prompt: "分析指定估值日的投资组合情况。",
});
~~~

这里的 Provider 决定模型请求发往哪里，Session 仍然负责对话和 Agent Runtime。若服务端只支持 Chat Completions，就选择 completions；如果它实现 Responses API，再使用 responses。不要只因为两者都带有 OpenAI 字样，就把协议路径混用。参见 [Copilot SDK BYOK](https://docs.github.com/en/copilot/how-tos/copilot-sdk/auth/byok)。

### 三种框架怎么选？

| 框架 | 接入方式 | 更适合的角色 |
|---|---|---|
| pi | models.json 定义 baseUrl、API 类型、模型和 Key | 本机或开发者工作台，配合扩展和工具 |
| Copilot SDK | Session 的 Provider 配置 BYOK | Node.js / TypeScript 服务，需要会话与工具事件管理 |
| LangChain DeepAgents | ChatOpenAI 的 base_url，或对应的 LangChain Model | Python 数据 Agent，适合组合多个查询和业务工具 |

三种方案都能把 LLM endpoint 放到 Snowflake 之外，但它们不是相同的 Agent Runtime。选择时要看的是会话状态、工具调用机制、可观测性、执行隔离和多模型路由，而不是只比较谁能填一个 base_url。

如果模型供应商有多种协议或不同能力，可以在模型前面增加一个统一的 Gateway。应用只配置 Gateway，模型路由、Key 管理、限流和供应商切换集中处理。Agent 工具和 Semantic View 都不需要因此改变。

## 五、怎样把 Snowflake AI Functions 换成自己的 API？

这是第二条实现路线：把 AI 推理做成可以被业务程序重复调用的函数，而不是每次都让 Agent 临时拼 Prompt。

例如，可以提供这些稳定工具：

| 函数接口 | 用途 | 建议的输入 / 输出 |
|---|---|---|
| classify_text | 分类、标签判断、工单路由 | 文本 + 分类 Schema，返回类别和置信依据 |
| extract_fields | 从文档抽取结构化字段 | 文本 + 目标字段定义，返回 JSON |
| summarize_document | 文档摘要 | 文本 + 摘要模板，返回结构化摘要 |
| detect_policy_issue | 检测内容是否触发内部规则 | 文本 + 规则版本，返回命中项和证据 |
| translate_text | 按指定术语表翻译 | 原文 + 语言 + 术语上下文，返回译文 |

应用侧的 Function Service 负责 Prompt 模板、模型选择、JSON Schema 校验、超时、重试、限流、缓存、幂等键和批量调用。这样，Agent、后台任务、Notebook 和其他应用都能调用同一套函数接口，不必各自维护模型 Prompt。

### 想在 Snowflake SQL 里直接调用外部 LLM 呢？

也可以，但要区分对象类型。

Snowflake External Network Access 允许 UDF 或 Stored Procedure 的 Handler 访问指定的外部网络地址。管理员通过 Network Rule、External Access Integration 和 Secret 控制允许访问的主机与认证凭据；函数定义时再把 Integration 和 Secret 绑定到 Handler。也就是说，可以做一个普通的 Python UDF，让 SQL 调用公司自己的 OpenAI-compatible API。

简化后的函数结构如下：

~~~sql
CREATE OR REPLACE FUNCTION APP.PUBLIC.CLASSIFY_EXTERNAL(text VARCHAR)
RETURNS VARCHAR
LANGUAGE PYTHON
RUNTIME_VERSION = '3.12'
HANDLER = 'classify'
PACKAGES = ('requests')
EXTERNAL_ACCESS_INTEGRATIONS = (LLM_API_EAI)
SECRETS = ('api_key' = APP.PUBLIC.LLM_API_KEY)
AS
$$
import _snowflake
import requests

def classify(text):
    api_key = _snowflake.get_generic_secret_string("api_key")

    response = requests.post(
        "https://llm-gateway.example.com/v1/chat/completions",
        headers={"Authorization": f"Bearer {api_key}"},
        json={
            "model": "company-model",
            "messages": [
                {"role": "user", "content": text}
            ]
        },
        timeout=30,
    )
    response.raise_for_status()
    return response.json()["choices"][0]["message"]["content"]
$$;
~~~

这个例子只展示了 Handler 如何取得 Secret 并调用固定的外部 API。实际部署前还需要创建并启用 Network Rule、External Access Integration 和 Secret，并确认所用 Python 包在目标 Snowflake 环境可用。Secret 不应该写在 SQL 源码、函数参数或 Git 文件中；API Host 也应该由管理员配置的 Network Rule 限定，而不是让模型或用户传入任意地址。参见 [External Network Access 概览](https://docs.snowflake.com/en/developer-guide/external-network-access/external-network-access-overview) 和 [Creating and using an external access integration](https://docs.snowflake.com/en/developer-guide/external-network-access/creating-using-external-network-access)。

但这里有一个重要限制：**这种实现是普通 UDF / Stored Procedure，不是 CREATE AI FUNCTION 对象。** CREATE AI FUNCTION 的函数体仍然要求包含 AI_COMPLETE 调用。External Access 让普通函数可以访问外部 API，并不会自动把它变成 Snowflake 的 AI Function。

还有一个工程问题：如果把这个 UDF 直接放到一个百万行的 SELECT 中，每一行都可能触发一次外部 HTTP 推理。这样会把 SQL 查询变成大量外部 API 请求，带来延迟、限流、重试、费用和失败恢复问题。更适合的做法通常是先用 SQL 筛选和批量准备数据，再交给 Function Service 或批处理 Worker 调用模型，最后把带有任务 ID、模型版本和处理状态的结果写回 Snowflake。只有数据量小、调用量可控、确实需要标量 SQL 接口的任务，才考虑直接使用这种 UDF 方式。

## 六、Cortex Agent 的其他能力也可以拆成工具

自然语言数据查询只是 Agent 的一部分。如果希望覆盖 Cortex Agent 的其他工作流，可以按能力拆分，不必追求一个框架里完成所有事情。

| Cortex 里的能力 | 自建方案中的对应组件 |
|---|---|
| Cortex Analyst | Semantic Catalog + Query Plan + SQL Compiler + Semantic View 查询工具 |
| Cortex Search | 自己的文档索引、Embedding API、Retriever 和 Reranker |
| Custom Tools / MCP | 业务工具注册表、MCP Client / Server |
| Code Execution | 独立的隔离执行环境，限制网络、文件和运行时资源 |
| Data to Chart | 返回结构化结果和图表配置，由前端负责渲染 |
| Agent Threads | 自己管理会话、上下文摘要和状态持久化 |

以文档检索为例，Embeddings 可以调用同一个模型网关或独立的 Embedding API，文档索引和 Retriever 可以是独立服务。Agent 只需要调用 search_internal_documents 工具。是否将向量数据放在 Snowflake、外部向量库或其他检索系统，应由数据量、权限继承、召回性能和运维复杂度决定，不应该因为用了 Semantic View 就强行把所有 RAG 能力塞进同一个对象。

MCP 也适合承担工具的标准化接口。Agent 可以通过 MCP 调用业务系统、文档检索和数据服务；但 MCP 只是工具协议，不是权限引擎。每个 MCP Server 仍然需要独立认证、授权、输入校验和审计。

代码执行也不能等同于“让 Agent 直接运行一段 Python”。需要有独立的执行边界：限制文件读写范围、网络访问、CPU / 内存、运行时间和可安装依赖。模型只负责提出任务，不能因为它是 Agent 就得到宿主机或 Snowflake 凭证。

## 七、企业环境里，哪些事情不能交给 LLM？

模型 API 可以独立，Agent Runtime 可以自建，但数据安全边界不能跟着模型一起外移。

首先，LLM 不应该持有 Snowflake 用户名、密码、Private Key 或长期 Token。Snowflake 凭证由应用服务管理，模型只能调用已注册工具。查询工具根据请求上下文使用用户委派身份，或者通过可信的授权服务映射到受限的 Snowflake Role。不能把一个拥有全库 SELECT 权限的 Service Account 交给 Agent，再期待 Prompt 让它自觉遵守数据权限。

其次，Policy 要在工具执行前生效。模型可以提出“按部门过滤”的计划，但最终允许查看哪些部门、哪些账户、哪些数据分类，必须由调用者身份、Data Entitlement 和服务端策略决定。模型说“用户有权限”不是授权证据；SQL 中出现一个 WHERE 条件也不等于已经实施数据访问控制。

再次，要把数据外发考虑进去。外部模型 API 不再处于 Snowflake 的服务边界内。发送给模型的查询结果、文档片段、客户信息和内部业务数据，需要先经过数据分类、字段最小化、脱敏和出站策略检查。必要时只返回聚合结果或经过裁剪的片段，不要把一整张明细表交给模型总结。

最后，审计记录不能只存一段 Chat Transcript。建议把一次 Agent Run 关联起来：用户与调用主体、Agent 和模型版本、语义定义版本、工具名称、通过校验的查询计划、Snowflake Query ID、结果行数、模型 Token 用量、耗时、失败原因和最终动作。敏感原文、凭证和不必要的明细不应进入普通日志。

在金融等高治理环境中，尤其要把模型行为与授权决策分开。LLM 可以负责理解和建议，Policy Service 负责 Allow / Deny，Snowflake Role 和数据策略负责最终数据访问；高风险写操作还需要独立的审批或业务授权流程。日志、模型回答和 Agent 的自我评价都不能替代审计证据。

## 八、从哪里开始做，才不会一上来就做成另一个 Cortex？

不要一开始就做通用 Text-to-SQL，也没有必要先复刻整个 Cortex Agent。可以按三个阶段推进。

**第一阶段：固定工具，先让链路可靠。** 选 3～5 个常用业务问题，做成明确的查询工具。每个工具都使用 Semantic View、参数化 SQL、只读 Role 和固定的结果 Schema。先验证模型能否正确选择工具、填对参数，以及结果能否与独立 SQL 基准对账。

**第二阶段：从固定工具扩展到受约束 NLQ。** 建立 Semantic Catalog，把指标、维度、关系、同义词、描述和非可加性规则变成 Agent 可读取的结构。模型生成结构化查询计划，服务端校验，再由确定性编译器生成查询。此阶段重点测试指标选择、维度组合、日期过滤、关系路径、歧义处理和越权请求。

**第三阶段：接入其他工具和任务。** 再逐步加入内部文档检索、分类与抽取函数、MCP 工具、后台批处理和隔离执行环境。每类工具都有自己的授权、超时、重试、幂等和审计规则，不要把所有能力包装成一个万能的 execute_sql 工具。

每个阶段都要保留一套可重复的评估集。既要测模型回答是否正确，也要测语义计划、SQL 结果、权限拒绝、异常恢复、查询成本和端到端延迟。只测“回答看起来对不对”，无法发现一个模型是否悄悄换了指标口径或绕过了数据授权。

## 九、最后的架构判断

如果目标是继续使用 Snowflake 的数据平台能力，但不希望 LLM 被 Snowflake Cortex 绑定，那么最合理的分工是：

- **Snowflake Semantic View**：保留为业务语义定义和统一查询接口。
- **OpenAI-Compatible API**：由企业自己的模型网关负责模型路由、API Key、成本和供应商切换。
- **Agent Runtime**：按应用场景选择 pi、Copilot SDK 或 LangChain DeepAgents。
- **Semantic Query Service**：读取语义目录，生成和验证结构化查询计划，再编译为 Snowflake SQL。
- **Function / RAG / MCP Services**：把分类、抽取、摘要、文档检索和业务系统操作做成可独立复用的工具。
- **Policy 与 Audit**：留在可信服务端和数据平台边界内，不让 LLM 决定授权。

从实现工作量看，最有价值的不是重新造一个“能够连接 Snowflake 的聊天机器人”，而是把 Semantic View 变成 Agent 可消费、可验证、可版本化的语义契约。这样一套语义模型可以同时服务 Snowsight、BI、固定 SQL 报表、LangChain Agent、Copilot SDK 和其他应用。模型与 Agent 可以替换，业务指标定义不需要跟着重写。

这才是把数据平台和 AI 平台解耦：Snowflake 不必承担所有 AI Runtime，外部模型也不必重新理解一遍企业的数据口径。

## 官方资料

- [Snowflake Semantic Views 概览](https://docs.snowflake.com/en/user-guide/views-semantic/overview)
- [Querying Semantic Views](https://docs.snowflake.com/en/user-guide/views-semantic/querying)
- [Semantic View 开发与部署最佳实践](https://docs.snowflake.com/en/user-guide/views-semantic/best-practices-dev)
- [CREATE AI FUNCTION](https://docs.snowflake.com/en/sql-reference/sql/create-ai-function)
- [AI_COMPLETE：Snowpark Container Services BYOM](https://docs.snowflake.com/en/developer-guide/snowflake-ml/inference/spcs-ai-complete)
- [Cortex Agents](https://docs.snowflake.com/en/user-guide/snowflake-cortex/cortex-agents)
- [External Network Access](https://docs.snowflake.com/en/developer-guide/external-network-access/external-network-access-overview)
- [Pi Models Configuration](https://docs.pi.dev/latest/models-configuration)
- [Copilot SDK BYOK](https://docs.github.com/en/copilot/how-tos/copilot-sdk/auth/byok)
- [LangChain ChatOpenAI](https://docs.langchain.com/oss/python/integrations/chat/openai)
