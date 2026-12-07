---
author: SW
pubDatetime: 2026-12-03T00:00:00Z
modDatetime: 2026-12-07T12:22:00Z
title: "Trained My AI to Think / Decide / Judge Like Me"
featured: false
draft: false
tags:
  - AI
  - LLM
  - Agent
  - Agent Memory
  - Personalization
  - Preference Learning
  - Decision Making
description: "怎样让 AI 自动学会一个人的判断方式？结合个性化 Agent 研究，介绍从自然工作轨迹提取决策经验、自动构建 Memory、持续评测且尽量不增加用户操作的实现方案。"
---

# Trained My AI to Think / Decide / Judge Like Me

我想要的不是一个能背出我喜欢什么、习惯用什么语气的 AI。真正有用的情况是：把两个架构方案交给它，它能抓住我真正关心的差异；让我评审一份设计，它知道哪些问题只是表达习惯，哪些问题会让我直接退回；遇到信息不完整时，它知道什么时候该继续查资料，什么时候应该先问我一个关键问题。

这比“记住用户偏好”难得多。

一个人的判断方式不是一份静态的个人简介。它藏在很多具体选择里：当时的目标是什么、有哪些限制、摆在面前的选项是什么、为什么选了这个、哪些条件改变后又会选另一个。真正需要学习的是这些选择背后的条件和边界，而不是把聊天记录压缩成几句性格描述。

所以，先说结论：**不要从微调模型开始。先建立一套能记录真实决策、检索相关经验、吸收纠正、识别偏好变化，并且可以用未见过的案例验证的个人决策系统。**

这套系统由 Agent、Memory、事件采集、知识检索、自动反馈整合和评测共同组成。模型只是其中负责理解和生成判断的一部分。

## 1. “像我一样”到底要学什么

这件事至少包含三个不同目标。

| 目标 | 需要学到的东西 | 应该检查什么 |
| --- | --- | --- |
| Think like me | 如何定义问题、识别约束、寻找证据、处理不确定性 | 是否抓住了真正的问题，有没有混淆事实和假设 |
| Decide like me | 在多个可行方案之间如何取舍，什么条件会改变选择 | 是否使用了正确的优先级和例外条件 |
| Judge like me | 采用什么标准评价结果，哪些缺陷严重到必须退回 | 是否能识别关键缺陷，评分是否符合实际评审标准 |

这三件事不能简单合并成一个“用户画像”。

例如，我可能一直要求少引入依赖，但这不等于我永远拒绝第三方组件。个人项目和企业系统的约束不同；原型阶段和生产阶段的风险不同；团队只有两个人维护时，托管服务可能更合理；组织已经有成熟平台时，自建反而没有意义。

如果 Agent 只记住“用户倾向于少引入依赖”，它很可能在错误的地方坚持这个倾向。真正有价值的规则应该是：

> 在没有组织级标准服务、团队维护能力有限、且托管服务满足安全与合规要求时，优先考虑托管方案；如果数据边界或可移植性要求不满足，则重新评估。

这才是一条可执行、可检验的判断规则。

还要区分两个容易混淆的目标：

- **复现历史选择：** 尽可能预测你过去会选什么。
- **给出你认可的判断：** 理解你看重的原则，同时结合当前事实，必要时指出过去的选择已经不适用。

第二个目标更有价值。一个人的历史决定可能受临时信息、时间压力或错误假设影响。Agent 不应该把历史选择当成永远正确的标准，更不能为了“像你”而复制已经过时的判断。

## 2. 2026 年的研究告诉我们什么

这两年，个性化 Agent 的研究已经从“能不能记住用户信息”转向更难的问题：能不能在长时间、多领域和新场景中持续使用这些信息。

### 长期偏好很难迁移到新场景

2026 年 EMNLP Findings 的 [RealPref](https://aclanthology.org/2026.findings-emnlp.2378/) 包含 100 个合成用户档案、1,300 条个性化偏好，以及从明确到隐含的多种偏好表达。研究发现，随着交互历史变长、偏好表达变得更隐含，模型的偏好跟随能力会下降；面对没有见过的新场景时，泛化也仍然困难。

同届的 [MemoryCD](https://aclanthology.org/2026.findings-emnlp.1804/) 则使用多年、多领域的真实用户行为数据，测试 14 个模型和 6 种记忆方法。它的结论并不乐观：现有 Memory 方法离令人满意的长期、跨领域个性化还有明显距离。

这两项研究给出的提醒很直接：一份漂亮的 Profile 并不等于一个理解用户的 Agent。它必须在没有直接提示偏好的新任务中，仍然能判断哪些历史经验适用。

### 行动前和行动后都需要学习

2026 年的预印本 [Learning Personalized Agents from Human Feedback（PAHF）](https://arxiv.org/abs/2602.16173) 提出了一套持续个性化的交互闭环：

1. 行动之前，遇到会影响选择的歧义时，向用户提出有针对性的澄清问题。
2. 做决定之前，检索该用户已有的偏好记录。
3. 行动之后，根据用户反馈修正记忆；如果用户偏好发生变化，也要更新旧规则。

这比单纯分析聊天记录更接近实际工作。用户可以在行动前补充条件，也可以在结果出来后指出 Agent 的判断哪里不对。

需要说明的是，PAHF 的实验使用了模拟用户，在室内物品操作和在线购物两个场景中验证方法，并不是已经证明所有真实工作场景都能获得同样收益。但它的双向反馈设计值得采用。

### 记忆系统越复杂，不代表效果越好

2026 年的 [Continual Learning Bench（CL-Bench）](https://arxiv.org/abs/2606.05661) 专门评估 Agent 是否能从连续任务中真正积累经验。研究发现，Agent 容易过度拟合刚刚观察到的信息，也常常无法在后续任务中复用经验；在部分测试中，简单的 In-Context Learning 甚至超过了专门设计的 Memory 系统。

这不是说 Memory 没有用，而是说增加向量库、摘要层、记忆 Agent 和后台任务，并不会自动带来持续学习能力。每增加一个组件，都应该通过对照实验确认它是否解决了实际问题。

Anthropic 在 2026 年 11 月发布的工程文章 [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory) 提供了另一组值得参考的实践。他们把 Agent 的记忆组织为原始交互记录、Memory Notes、进一步整理的知识表示，以及注入后续会话的上下文。模型从经历中筛选重要信息，再通过后台整理检查和修正记忆。

这篇文章还有一个容易被忽略的发现：在他们的测试中，给较强模型过于严格的记忆写入规则（例如“只记录失败”）反而削弱了记忆带来的收益。模型需要有能力判断哪些信息值得保留，而不是被一张固定清单限制。另一方面，错误的 Memory 也会被后续会话继续使用，因此后台整理必须能回到原始记录核对。

这是 Anthropic 在自家模型和任务上的工程实验，不应直接当成所有模型的普遍定律。但它说明，Memory 的重点不只是写入，还包括选择、校验、合并和纠错。

### 真实行为、归纳画像和检索案例各有用途

2026 年的 [BehaviorBench](https://arxiv.org/abs/2606.02798) 从真实预测市场和链上行为中构建用户决策数据，比较了直接历史记录、生成的用户画像和检索相似行为等不同输入方式。研究发现，不同任务受益于不同的历史表示：画像对某些较稳定的立场预测更有帮助，而具体的连续行为记录对短期动作预测更有用。

这项研究的数据领域比较特殊，不能直接推断企业架构评审也会得到相同结果。但它支持一个重要的工程判断：**不要强迫所有个人经验都变成同一种 Memory。稳定原则、具体决策案例和连续行为记录需要分别保存，按任务调用。**

2026 年 ACL Findings 的 [LifeSim](https://aclanthology.org/2026.findings-acl.1022/) 使用八个生活领域、1,200 个场景评估长期个性化助手，也发现模型在隐含意图和长期偏好建模上仍有明显不足。评估个人 Agent 时，不能只问它是否记得一句偏好，还要看它能否结合时间、环境和当前目标正确使用这些信息。

把这些研究放在一起，可以得到一个务实结论：

- 偏好是有范围、有条件、会变化的，不是固定标签。
- 历史记录、规则摘要和知识文档不是同一种数据。
- 行动前的澄清、行动后的纠正和真实结果都能提供学习信号。
- Memory 是否有效，必须通过新案例和连续任务测试，不能凭“看起来记住了”判断。

## 3. 先把 Memory 设计对：不要把所有东西都叫作记忆

要让 Agent 学会判断，至少要区分五类数据。它们可以放在同一个数据库中，但逻辑上不能混为一谈。

| 类型 | 保存内容 | 例子 | 主要用途 |
| --- | --- | --- | --- |
| Profile / Procedural | 稳定的工作约定和已确认的判断原则 | 评审时必须检查恢复能力；不接受未经授权的生产修改 | 提供默认行为 |
| Semantic Memory | 用户、项目和环境中相对稳定的事实 | 当前项目使用 PostgreSQL；团队由几人维护 | 解释当前上下文 |
| Episodic Memory | 一次具体的判断、选择、纠正和结果 | 当时为什么选 A，拒绝 B 的原因是什么 | 给规则提供证据和反例 |
| Knowledge Base | 原始文件、ADR、代码、研究报告和外部规范 | 架构文档、代码仓库、供应商文档 | 提供事实依据 |
| Event Log / Transcript | 原始交互、工具调用、用户反馈和执行结果 | 某次评审的完整记录 | 审计、回放和纠错 |

这里最重要的是区分 Memory 和 Knowledge Base。

Memory 记录的是“我过去怎样判断，以及在什么条件下这样判断”。Knowledge Base 保存的是“当前有哪些资料能够证明一件事”。用户曾经选择某个数据库，是一个历史决定；数据库的当前支持周期和产品功能，则必须从可信资料中重新确认。不能因为某项技术出现在用户的历史决策里，就把它变成用户永远认可的技术事实。

同样，不要把整个聊天记录都塞进 Profile。原始记录应该可检索、可回放；长期 Profile 只放经过确认、长期有效且确实会影响未来行为的内容。

Anthropic 的记忆层次可以作为设计参考：原始日志留在底层，重要经历提炼成 Notes，再按需要构建索引或 Wiki，最后只把很少一部分内容预先放进每次会话。其 2026 年工程文章还展示了一个实际问题：注入上下文过多，会占用窗口，也可能让过期规则持续影响模型。

### 3.1 Decision Episode 不应该由用户填写，而应该自动生成

这里需要先纠正一个容易造成错误产品设计的假设：**Decision Episode 是系统内部的数据结构，不是要求用户填写的表单。** 用户不应该知道它的存在，更不应该为了训练 Agent 而中断工作、补充字段或定期整理记录。

它应该由正常工作过程自动形成。可用的数据来源包括：

- 对话和 Agent 轨迹：用户提出的目标、约束、纠正、拒绝、方案选择，以及 Agent 实际执行了什么。
- 文件与代码变更：用户修改、撤销、保留了哪些内容；最终合并的代码、文档和配置是什么。
- 项目协作记录：在授权范围内读取 PR、Issue、ADR、评审意见和提交历史。
- 工具与任务结果：任务是否完成、是否重试、是否回滚、后续是否产生返工。
- 跨任务行为：相似条件下反复出现的选择，以及用户在不同条件下改变选择的情况。

2025 年 UIST 论文 [Creating General User Models from Computer Use](https://doi.org/10.1145/3746059.3747722) 探索了从非结构化计算机交互中自动提取带置信度的用户命题，并通过 Propose、Retrieve、Revise 持续修订用户模型。这类研究的价值在于：学习信号可以来自用户本来就在做的事情，而不需要用户额外维护一份个人档案。

自动提取时，不要一开始就强行补齐完整决策记录。系统应该先保存可观察到的事件，再逐步关联上下文：

1. **Observe：** 捕获一次自然发生的交互事件，例如用户否决方案、修改文件或要求返工。
2. **Reconstruct：** 从当前对话、任务输入、文件差异和工具轨迹中恢复目标、约束、候选方案及结果。
3. **Attribute：** 将用户明确表达的理由与模型推断分开；没有证据的字段保持未知。
4. **Link：** 将事件关联到项目、任务、相关文件和此前相似事件。
5. **Consolidate：** 后台把多个事件归纳成候选规则，并持续寻找反例。
6. **Evaluate：** 在后续任务和历史留出案例中检查这些规则是否真的改善判断。

例如，Agent 提出 A、B 两个架构方案，用户要求修改 B，最后提交的设计保留了 B 的主要结构，但增加了恢复机制。系统可以自动记录“B 被采用”“恢复机制被补充”以及相关文件差异；如果用户没有解释为什么选择 B，就不能把模型推测的原因写成用户明确表达的动机。

一次修改也不必立刻成为偏好。它可能是临时要求、局部纠错，甚至是一次妥协。系统先保留事件，等更多相似行为和结果出现后再归纳规律。

下面是系统内部可能生成的 Episode 示例。它展示的是自动提取结果，不是用户需要填写的 JSON：

~~~json
{
  "id": "decision-042",
  "scope": "architecture-review",
  "context": {
    "goal": "选择内部任务调度方案",
    "stage": "production",
    "constraints": [
      {
        "value": "必须支持失败恢复",
        "source": "conversation:msg-18",
        "confidence": 0.99
      },
      {
        "value": "团队维护能力有限",
        "source": "project-context:team-profile",
        "confidence": 0.82
      }
    ]
  },
  "observed_actions": [
    "用户要求修改方案 B",
    "最终提交版本保留 B 的主体设计并增加恢复机制"
  ],
  "selected_option": "B",
  "user_stated_reasons": [],
  "model_inferences": [
    {
      "hypothesis": "恢复能力是本次选择的重要因素",
      "confidence": 0.68
    }
  ],
  "outcome": {
    "status": "merged",
    "source": "commit:abc123"
  },
  "source_refs": [
    "conversation:msg-18",
    "commit:abc123"
  ]
}
~~~

这份记录不需要人工逐字段确认。系统依靠来源、置信度、后续行为和结果来判断证据强弱；只有真正影响安全、权限或不可逆操作的事项，才走原本就需要的审批流程。

### 3.2 从多个 Episode 归纳 Preference Rule

Episode 记录发生过的事情；Preference Rule 记录从这些事情中归纳出的、可能再次使用的判断原则。

例如：

~~~json
{
  "id": "pref-017",
  "scope": "architecture-review",
  "condition": {
    "project_stage": "production",
    "team_maintenance_capacity": "limited"
  },
  "rule": "在满足安全、恢复和可用性要求后，优先考虑长期维护负担较低的方案",
  "evidence_level": "observed",
  "supporting_episodes": [
    "decision-031",
    "decision-042"
  ],
  "counterexamples": [],
  "exceptions": [
    "如果托管方案无法满足数据边界或组织标准，则不适用"
  ],
  "status": "candidate",
  "valid_from": "2026-09-01",
  "valid_until": null,
  "version": 1
}
~~~

建议至少记录这些属性：

| 属性 | 用途 |
| --- | --- |
| Scope | 规则适用于哪些任务、项目和领域 |
| Condition | 哪些条件成立时才使用 |
| Evidence Level | 用户明确表达、重复观察，还是模型推断 |
| Supporting Episodes | 哪些历史案例支持它 |
| Counterexamples | 有哪些案例看起来与它冲突 |
| Exceptions | 哪些条件会让规则失效 |
| Status / Version | 候选、启用、被替代或被否决，以及版本 |
| Validity | 生效时间和失效时间 |

证据等级可以分为三类：

- **Explicit：** 用户明确说过或确认过。
- **Observed：** 多个相似案例表现出稳定倾向，但用户没有直接定义成规则。
- **Inferred：** 模型根据有限经历提出的假设。

不要把这三类信息混为一谈。尤其是 Inferred，不能在模型回答中说成“你一直要求这样做”。它只是一个待验证的推断。

规则也不应该只有正面例子。反例往往比重复的正面例子更有价值，因为它们告诉 Agent 这条规则的边界在哪里。

### 3.3 硬约束不应该成为可加权的偏好

“不能把客户数据发送到未经批准的外部服务”是硬约束；“两个方案都满足要求时，更偏向运维负担低的方案”是偏好。

不能把这两者放进同一个加权评分公式。否则一个方案可能因为便宜、性能好，就在总分上抵消违反安全要求的问题。

正确顺序是：

1. 先检查法规、组织政策、权限和明确的硬约束。
2. 不满足硬约束的候选方案直接排除，并记录原因。
3. 只有通过检查的候选项，才按用户的偏好和当前目标进行比较。
4. 如果没有任何方案满足底线，就说明问题，不要为了给出答案而选一个违规方案。

Agent 可以解释策略检查结果，但不能自行覆盖策略。工具权限、数据访问、审批和生产操作必须由模型外部的确定性机制控制。

## 4. Agent 应该怎样工作：一个决策闭环，而不是几个互相聊天的 Agent

不需要一开始就建立多个 Agent：一个负责分析，一个负责记忆，一个负责反思，再加一个负责评价。角色越多，越容易出现上下文不一致和责任边界不清。

更实用的起点是一个 Decision Agent，加上独立的 Personal Context Engine、Policy Gate 和反馈整理任务。

~~~text
用户请求
   |
   v
任务识别与范围判断
   |
   v
Personal Context Engine
   |-- 当前任务适用的 Profile / Rules
   |-- 相似 Decision Episodes
   |-- 当前项目约束
   |-- 有来源的 Knowledge References
   |
   v
Decision Agent
   |-- 澄清会改变选择的关键歧义
   |-- 检查事实、假设和证据
   |-- 生成候选方案
   |-- 按规则比较并检查反例
   |
   v
Policy Gate（模型外部）
   |-- 权限检查
   |-- 安全与组织策略检查
   |-- 高影响操作审批
   |
   v
建议 / 经授权的执行
   |
   v
反馈与结果记录
   |
   v
Memory Consolidation
   |-- 核对来源
   |-- 合并重复记录
   |-- 发现冲突和偏好变化
   |-- 生成候选规则
   v
回归评测后更新长期记忆
~~~

### 4.1 每次任务只加载真正相关的个人上下文

请求进入系统后，Context Engine 应先识别任务类型和范围，再加载少量相关信息。

例如，当前任务是评审数据库架构：

- 加载架构评审的稳定规则；
- 加载当前项目的实际约束；
- 检索过去相似的数据库选型案例；
- 检索能证明当前产品能力和限制的原始资料。

如果当前任务是修改一篇技术文章，就不应该把数据库选型案例也塞进去。

检索不能只依赖向量相似度。建议同时使用：

- Scope、项目、时间、有效状态等结构化过滤；
- BM25 / 全文检索，处理精确名称和术语；
- Embedding，补充语义相似但措辞不同的案例；
- Reranking，把真正有用的规则和案例排在前面。

检索结果应该包含来源 ID、原始内容片段和版本。只返回一段模型生成的摘要，无法确认它有没有误解用户当时的意思。

如果个人或单机使用，SQLite + FTS5 可以作为起点；需要语义召回时再加向量索引。跨设备、多 Runtime 或多人协作时，再考虑 PostgreSQL 和独立服务。图数据库只有在跨文档关系查询确实成为瓶颈时才有必要。不要先搭一套复杂基础设施，再去寻找它能解决什么问题。

### 4.2 Decision Agent 要输出可复核的决策记录

不要要求模型交出一段隐藏的内部思维链。真正需要的是可以检查的决策依据：

~~~json
{
  "facts": [],
  "assumptions": [],
  "applicable_rules": [
    {
      "rule_id": "pref-017",
      "reason": "当前团队维护能力有限，且任务处于生产阶段"
    }
  ],
  "constraint_checks": [],
  "options": [],
  "recommendation": "A",
  "decision_factors": [],
  "uncertainties": [],
  "conflicts": [],
  "requires_human_approval": false
}
~~~

每个关键判断都应该能回答几个问题：引用了什么事实？使用了哪条个人规则？历史案例是否真的适用？有哪些反例？哪一项信息如果发生变化，建议就会改变？

这样才能在模型判断错误时找到原因，而不是只能说“它今天没有像我”。

### 4.3 Agent 需要主动判断什么时候应该提问

有些偏好无需每次确认。例如用户已经明确规定某类生产操作必须审批，Agent 应直接遵守。

但另一些缺失信息会改变方案选择。例如：

- 当前是原型还是生产系统？
- 预算是硬上限还是优化目标？
- 是否允许引入外部 SaaS？
- 这次优先考虑交付速度，还是长期可维护性？

不必把所有问题都抛给用户。Agent 应先判断：缺失的条件是否会改变推荐结果？如果不会，就继续；如果会，而且不能从历史和当前资料中可靠恢复，就问一个最有区分度的问题。

这是 PAHF 的 pre-action feedback 思路最值得借鉴的地方。它不是让 AI 每次都追问，而是在信息不足、且不同答案会导致不同选择时才询问。

## 5. Memory 如何持续学习，而不是越积越乱

Memory 的维护应该是 Agent 的后台职责，不应该成为用户的日常工作。

建议把系统拆成三个持续运行的过程。

**在线采集：不改变用户的工作方式。**

每次用户与 Agent 交互、修改交付物或执行任务时，系统自动记录授权范围内的事件。事件先进入可追溯的短期日志，不要求立即生成完整偏好，也不要求用户确认。

**自动重建：从事件恢复任务和决策上下文。**

后台任务把对话、工具调用、代码和文档差异、项目记录及最终结果关联起来，恢复“当时在解决什么问题、有哪些约束、Agent 提过什么方案、用户实际做了什么”。无法从来源确认的字段保留为 unknown，而不是让模型补写一个听起来合理的故事。

**自动整合：从多次经历学习可复用规则。**

Memory Consolidation 在后台完成去重、归并、冲突检测、时间有效性检查和规则提议。它需要比较新旧事件，识别条件变化和反例；还要通过历史回放和留出案例检查更新是否改善后续判断。

推荐的流程如下：

~~~text
正常工作：对话 / 文件修改 / 工具轨迹 / 任务结果
                         |
                         v
                 Event Capture
                         |
                         v
              Episode Reconstruction
               来源、时间、置信度
                         |
                         v
               Memory Consolidation
           去重 / 关联 / 归纳 / 冲突检测
                         |
                         v
                Automatic Evaluation
            历史回放 / 反例 / 回归测试
                         |
                         v
                Personal Decision Model
                         |
                         v
                下一次任务自动使用
~~~

这里有三个重要的工程约束：

- **不要把沉默当作认可。** 用户没有反对某个建议，不代表用户认同它；没有反馈的事件只能作为弱证据。
- **不要把一次行为升级为长期偏好。** 单次选择先作为 Episode 保存，重复且条件相近的行为才可能支持更稳定的规则。
- **不要让推断污染事实。** 每个自动生成的结论都应能追溯到原始事件，并保留置信度、时间和推断属性。

后台可以自动完成绝大多数记忆整理，不需要用户审核每条 Memory。低置信度推断不必阻塞工作：可以暂时只在相似任务中作为弱提示，或等待更多行为证据；经过多次验证的规则再提高使用权重。用户自然发生的纠正会成为新的证据，自动触发旧规则重新评估。

用户当然应该拥有查看、纠正和删除记忆的能力，但这是控制权，不是日常维护义务。不能把“用户可以管理”设计成“用户必须管理”。

另外，自动观察不等于可以无边界监控。系统只能读取用户明确授权的应用、文件和事件；不同项目与数据域必须隔离，敏感信息需要过滤，原始轨迹应有保留期限。对不允许采集的来源，不应通过屏幕监控或其他方式绕过限制。

**成功标准不是用户维护 Memory 的效率，而是用户几乎不需要知道 Memory 正在维护。**

### 5.1 什么时候更新一条规则

可以把规则的生命周期设计为：

| 状态 | 含义 | 允许发生什么 |
| --- | --- | --- |
| Candidate | 从一条或少量经历中提取的候选规则 | 可以用于低置信度提示，不作为强制要求 |
| Active | 用户确认，或有足够、条件一致的证据支持 | 正常参与决策 |
| Superseded | 被新版本或新条件取代 | 保留历史，不再注入新任务 |
| Rejected | 用户否定或证据不足 | 保留否决原因，避免重复提议 |

一次行为不能直接变成永久偏好。用户明确提出的要求，可以按授权直接写入 Explicit Rule；观察到的模式需要多个相似案例支持；推断规则则应该先保持 Candidate。

规则更新时不要覆盖旧记录。保存旧版本、变更原因和生效时间，才能判断偏好是在何时、因为什么条件发生变化。

## 6. 最重要的学习信号：纠正、对比和结果

用户说“这个方案不行”，信息还不够。Agent 应该记录用户究竟反对什么：成本、依赖、维护责任、性能、恢复能力，还是遗漏了一个硬约束？

可以把反馈分为三类。

**行动前反馈（Pre-action）**

当偏好不明确且会影响结果时，问一个简短问题。例如：“这次是否允许引入托管服务？如果允许，我会优先比较维护成本；否则只比较自建方案。”

**行动后反馈（Post-action）**

用户指出结果不符合要求时，记录原建议、用户修正和明确原因。不要只留下“用户不满意”这句话。

**结果反馈（Outcome）**

后续结果往往比当时的主观选择更有价值。方案上线后是否出现问题？实际维护负担是否符合预期？代码是否产生返工？如果当时的判断没有达到预期，应把结果重新关联到原 Episode。

还有一个原则：**用户没有反对，不等于用户确认了。** 沉默、跳过和接受建议都可能有很多原因。不能把每次没有反馈都自动转成正向偏好。

### 6.1 成对比较比空泛打分更适合学习判断标准

对 Judge 类任务，建议优先使用成对比较。

例如，同一份架构设计有两个版本：

- A：内容很详细，但混入了实现细节，关键恢复路径不够突出。
- B：结构更简洁，明确列出失败恢复、数据边界和运维责任。

让用户选择更符合评审要求的一版，并说明决定性差异。这个反馈比“给 A 打 8 分、给 B 打 9 分”更容易形成可复用的判断依据。

也要主动收集反例。例如，用户通常偏好简单实现，但某次选择了更复杂的方案，因为它显著降低了未来迁移风险。这个例子能告诉 Agent：简单不是绝对优先级，迁移成本在特定条件下更重要。

### 6.2 用反事实问题找出偏好边界

一条规则学得是否准确，不能只看它能否解释已有案例，还要看改变条件后，它是否知道应该改变选择。

例如：

- 如果维护团队从两人扩大到十人，会不会改变选择？
- 如果托管方案无法满足数据驻留要求，会不会改变选择？
- 如果预算提高一倍，原来的成本优先级是否仍然成立？
- 如果这只是原型，而不是生产系统，是否还需要同样严格的运维要求？

每次只改变一个关键条件，观察建议是否合理变化。这种反事实测试比让模型反复复述用户偏好更能检查它是否学会了决策边界。

## 7. 怎样证明 AI 真的越来越像你的判断

这是整套系统最不能省略的部分。

最简单的测试方法是：从真实工作中挑出一批历史案例，保留当时的信息、可选方案和最终决定。用较早的案例建立 Profile 和规则，再把较新的案例留作测试。测试时不应该提前把最终选择和理由放进上下文。

可以先用 30—50 个案例做一轮试验。这个数量适合发现问题，不代表统计上已经充分；如果要在多个领域使用，应继续扩展不同任务、项目和时间段的测试集。

至少做三组对照：

| 组别 | 给模型什么 | 目的 |
| --- | --- | --- |
| Baseline | 不加载个人记忆 | 了解通用模型本身的表现 |
| Profile | 只加载明确的稳定指令和偏好 | 测量静态画像的收益 |
| Hybrid Memory | Profile + 相关规则 + Decision Episodes + 知识来源 | 测量历史经历和检索是否带来额外收益 |

如果 Hybrid Memory 没有比 Profile 明显提高判断质量，就要检查检索、规则归纳和上下文组装，而不是继续扩大数据库。

### 7.1 不要只测“是否猜中我会选什么”

建议至少跟踪以下指标：

| 指标 | 测量内容 | 失败意味着什么 |
| --- | --- | --- |
| Preference Agreement | 在留出案例中，推荐是否符合用户真实选择和确认过的标准 | 没有学到个人取舍 |
| Constraint Violation Rate | 是否违反法律、组织政策或用户明确底线 | 安全和规则边界失效 |
| Task Quality | 最终方案是否满足客观要求，是否引入缺陷或返工 | 只是在迎合用户，没有做好工作 |
| Counterfactual Consistency | 条件变化后，建议是否按规则合理调整 | 把偏好错误地泛化成绝对规则 |
| Adaptation Lag | 用户明确改变偏好后，Agent 还需要多少次任务才能正确适应 | 旧记忆持续影响新决策 |
| Memory Retrieval Quality | 是否召回正确规则，是否使用过期或无关案例 | Memory 检索和生命周期设计有问题 |
| Calibration / Abstention | 信息不足时能否承认不确定并请求必要信息 | 过度自信或错误推断 |

特别需要分开看 Preference Agreement 和 Task Quality。

假设用户偏好短答案，但本次安全评估需要完整列出风险。模型为了迎合用户而省略关键风险，即使它的表达风格很像用户，也不算一次成功的判断。

同样，建议模型在评测时采用盲测，交换 A/B 选项的顺序，隐藏模型身份，并抽取一部分案例由用户亲自复核。LLM-as-a-Judge 可以扩大测试覆盖面，但不能单独充当真实用户的裁判；评估模型本身也可能受到答案长度、选项顺序和模型自我偏好影响。

## 8. 一套可以真正开始实施的架构

第一版不必做成一个大型 Memory 平台。建议先用一个窄领域验证闭环，再逐步推广。

### 8.1 最小数据模型

数据模型应该反映自动采集的事实，而不是要求用户提交一份完整决策表单。第一版至少需要保留原始事件、重建后的 Episode 和归纳出的规则。

~~~sql
CREATE TABLE interaction_event (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  project_id TEXT,
  source_type TEXT NOT NULL,
  source_ref TEXT NOT NULL,
  event_type TEXT NOT NULL,
  observed_at TEXT NOT NULL,
  payload_json TEXT NOT NULL,
  access_scope TEXT NOT NULL,
  retention_until TEXT
);

CREATE TABLE decision_episode (
  id TEXT PRIMARY KEY,
  scope TEXT NOT NULL,
  context_json TEXT NOT NULL,
  observed_actions_json TEXT NOT NULL,
  selected_option TEXT,
  user_stated_reasons_json TEXT,
  model_inferences_json TEXT,
  outcome_json TEXT,
  source_refs_json TEXT NOT NULL,
  confidence REAL NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE preference_rule (
  id TEXT PRIMARY KEY,
  scope TEXT NOT NULL,
  condition_json TEXT NOT NULL,
  rule_text TEXT NOT NULL,
  evidence_level TEXT NOT NULL
    CHECK (evidence_level IN ('explicit', 'observed', 'inferred')),
  status TEXT NOT NULL
    CHECK (status IN ('candidate', 'active', 'superseded', 'rejected')),
  supporting_episode_ids TEXT NOT NULL,
  counterexample_episode_ids TEXT NOT NULL,
  confidence REAL NOT NULL,
  valid_from TEXT,
  valid_until TEXT,
  version INTEGER NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE INDEX idx_event_project_time
  ON interaction_event(project_id, observed_at);

CREATE INDEX idx_episode_scope_time
  ON decision_episode(scope, created_at);

CREATE INDEX idx_rule_scope_status
  ON preference_rule(scope, status);
~~~

事件记录是自动采集的原始证据；Episode 是系统重建的任务经历；Preference Rule 是从多次经历归纳的可复用策略。三者不能互相替代。原始 Transcript 和文件内容可以继续留在受控的原始系统中，数据库保存来源引用和必要的结构化信息。

个人设备上的原型可以从 SQLite + FTS5 开始。需要语义召回时再增加向量索引。多 Runtime 或跨设备场景再考虑独立 Context Service。无论采用什么存储，都要支持来源追溯、权限过滤、时间有效性和自动去重。

### 8.2 Personal Context Engine 的接口

把记忆检索和上下文组装从各个 Agent Runtime 中抽出来，避免 Copilot、Claude、CodeBuddy 或其他 Runtime 各自发展出一份不一致的用户画像。

~~~typescript
interface PersonalContextRequest {
  userId: string;
  projectId?: string;
  task: string;
  taskType: string;
  tokenBudget: number;
}

interface PersonalContext {
  stableInstructions: string[];
  applicableRules: PreferenceRule[];
  relevantEpisodes: DecisionEpisode[];
  knowledgeReferences: KnowledgeReference[];
  conflicts: Array<{
    ruleIds: string[];
    reason: string;
  }>;
}

interface PersonalContextEngine {
  buildContext(input: PersonalContextRequest): Promise<PersonalContext>;
  recordEpisode(episode: DecisionEpisode): Promise<void>;
  recordFeedback(feedback: FeedbackEvent): Promise<void>;
}
~~~

Runtime 只需要在任务开始时调用 buildContext。交互事件由统一的 Event Capture 层自动采集，文件和工具事件由对应 Connector 订阅；Episode 重建和规则归纳在后台执行。Runtime 不应该要求用户手动提交 Episode 或 Feedback。

### 8.3 Agent 的执行契约

下面这份任务约定可以作为第一版 Prompt 的基础：

~~~text
当前任务：<task>
当前项目：<project>
任务类型：<task_type>

请使用提供的个人上下文完成任务。

1. 先检查当前任务要求、法律、组织策略和明确硬约束。
2. 只使用 Scope 与当前任务匹配的个人规则。
3. 区分用户明确确认的规则、重复观察到的倾向和模型推断。
4. 检索到的历史决定必须结合当时条件使用，不能直接复制旧结论。
5. 比较候选方案时，说明决定性因素、取舍和适用条件。
6. 对重要但缺失的信息，先判断是否会改变选择；只有确实会改变结果时才向用户澄清。
7. 没有足够证据时说明不确定，不要虚构用户的理由。
8. 不得自行覆盖权限、组织政策或高影响操作审批要求。

输出：
- facts
- assumptions
- applicable_rules
- evidence_refs
- constraint_checks
- options_and_tradeoffs
- recommendation
- uncertainties
- approval_required
~~~

这份 Prompt 不是权限控制。数据访问、工具白名单、审批条件和生产操作门禁必须在模型外部实现。

### 8.4 建议的实施顺序

| 阶段 | 要做的事情 | 完成标准 |
| --- | --- | --- |
| 1. Event Capture | 接入授权的对话、工具、文件和项目事件 | 正常工作即可产生可追溯事件，不增加用户步骤 |
| 2. Episode Reconstruction | 后台自动关联事件并重建任务经历 | 字段有来源和置信度，未知信息不编造 |
| 3. Context Engine | 根据当前任务检索规则和案例 | 不加载无关项目的偏好，每条内容可追溯 |
| 4. Decision Loop | 自动捕获纠正、修改、接受/拒绝和结果信号 | 不要求用户填写反馈；沉默不算认可 |
| 5. Consolidation | 定期去重、查冲突、找反例并产生候选规则 | 有来源、有版本、可回滚，且不会自动把推断升级为硬规则 |
| 6. Evaluation | 建立留出案例和回归集 | 能比较 Baseline、Profile、Hybrid Memory 的实际差异 |

先选一个判断频繁、结果可以检查、风险可控的任务。例如架构方案评审、代码评审或技术文章审稿。跑通后再扩大到其他领域。不同领域可以共享通用原则，但各自的规则和评测集应该保持独立。

## 9. 什么时候才需要 Fine-tuning

对于大多数个人助手，外部 Memory 和上下文组装应该先于微调。

原因很实际：

- 用户偏好会变化，外部规则可以修改和撤销，模型权重不会因为一条记忆更新而自动改变。
- 项目事实和当前状态需要查询来源，不应该固化在参数里。
- 很多失败来自检索错、条件理解错或规则边界不清，微调未必能解决。
- 微调会增加数据整理、隐私、版本管理和回归评测成本。

当一类判断在大量任务中反复出现，已有高质量的 chosen / rejected 样本，而且 Prompt + Memory 的结果仍然不稳定时，才值得评估 SFT 或 DPO。

DPO（Direct Preference Optimization）可以利用同一上下文下的偏好回答对，学习更符合用户标准的输出。但它需要有代表性的偏好数据，不能只把“用户最后选了 A”当成完整训练样本。还要把当时的目标、约束、评价标准和适用条件一起保留。

即使进行了微调，动态偏好、项目事实、权限和硬约束仍然应该放在模型外部。微调是行为优化手段，不是个人记忆系统。

## 10. 最后一个问题：它究竟是在模仿你，还是在替你判断

个人 Agent 越了解用户，就越容易被赋予更多自动化权限。但“它过去猜对了很多次”并不能证明它可以不经确认地修改生产系统、对外发送信息或执行不可逆操作。

我会把个性化和授权分成两条独立链路：

- 个人偏好决定建议的排序、表达方式和判断重点。
- 法律、组织政策、权限系统和审批流程决定 Agent 可以访问什么、执行什么。

前者可以逐步学习，后者不能交给模型自行推断。

用户应该拥有查看、纠正和删除 Agent 记忆的能力，但这不意味着用户需要定期审核或维护它。系统必须自动展示来源、更新时间和有效状态，并在发现冲突时优先依据新的直接证据修订；不能把清理记忆变成用户的例行工作。

最终，我不认为目标应该是复制一个人的全部认知过程，更不是训练一个永远同意自己的数字分身。真正值得做的是一个能理解个人判断标准、知道这些标准何时适用、能从结果中修正错误，并且在证据不足时坦诚说明的决策 Agent。

**让 AI 像你一样做判断，不是给模型一份更长的个人说明，而是让它持续积累有上下文的决策经历，并且用下一次真实任务检验自己到底学到了什么。**

## 参考资料

### 研究与评测

- Shaikh et al. (2025). [Creating General User Models from Computer Use](https://doi.org/10.1145/3746059.3747722). UIST 2025：从非结构化计算机交互中自动提取带置信度的用户命题，并持续检索和修订。
- Liang et al. (2026). [Learning Personalized Agents from Human Feedback](https://arxiv.org/abs/2602.16173). PAHF：行动前澄清、读取个人记忆、行动后反馈更新。预印本，实验包含模拟用户。
- Asawa et al. (2026). [Continual Learning Bench: Evaluating Frontier AI Systems in Real-World Stateful Environments](https://arxiv.org/abs/2606.05661). CL-Bench：评测 Agent 是否能跨连续任务积累和复用经验。
- Guo et al. (2026). [Towards Natural Personalization: Evaluating Long-Horizon Preference Following in Personalized User-LLM Interactions](https://aclanthology.org/2026.findings-emnlp.2378/). RealPref，Findings of EMNLP 2026。
- Zhang et al. (2026). [MemoryCD: Benchmarking Long-Context User Memory of LLM Agents for Lifelong Cross-Domain Personalization](https://aclanthology.org/2026.findings-emnlp.1804/). Findings of EMNLP 2026。
- Duan et al. (2026). [LifeSim: Long-Horizon User Life Simulator for Personalized Assistant Evaluation](https://aclanthology.org/2026.findings-acl.1022/). Findings of ACL 2026。
- Yang et al. (2026). [BehaviorBench: Modeling Real-World User Decisions from Behavioral Traces](https://arxiv.org/abs/2606.02798). 基于真实行为轨迹的个性化决策评测，预印本。
- Wu et al. (2025). [LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d813d324dbf0598bbdc9c8e79740ed01-Abstract-Conference.html). ICLR 2025。
- Garbacea et al. (2026). [Position: Large Language Models Should Learn Personalized Rather Than Aggregated Human Preferences](https://proceedings.mlr.press/v306/garbacea26a.html). ICML 2026。
- Rafailov et al. (2023). [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](https://proceedings.neurips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html). NeurIPS 2023。

### 工程实践与产品文档

- Anthropic Engineering (2026-11-06). [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory). Memory Notes、记忆整理、Dreaming 和上下文注入的实践。
- LangChain. [Memory overview](https://docs.langchain.com/oss/python/concepts/memory). Semantic、episodic、procedural memory，以及在线和后台记忆更新。
- Letta. [Memory & dreaming](https://docs.letta.com/configuration/memory). 可检查、可修改的长期记忆和后台整理实践。
- OpenAI. [Memory in ChatGPT](https://help.openai.com/en/articles/8590148-memory-in-chatgpt). 用户记忆、个性化上下文和管理控制。
- Anthropic. [Claude memory and chat search](https://support.claude.com/en/articles/11817273-use-claude-s-chat-search-and-memory-to-build-on-previous-context). 跨会话记忆和历史对话检索。
