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

所以，先说结论：**先别急着微调模型，也别让用户填写一份“个人偏好说明书”。先让 Agent 从已经发生的工作中学习：当时要解决什么问题、有哪些限制、用户实际改了什么、最后采用了什么，以及结果如何。**

模型负责理解和提出判断；系统负责保存证据、找回相关经历、更新记忆，并检查这些记忆有没有真正改善下一次任务。

## 1. “像我一样”到底要学什么

这件事至少包含三个不同目标。

| 目标 | 需要学到的东西 | 应该检查什么 |
| --- | --- | --- |
| Think like me | 如何定义问题、识别约束、寻找证据、处理不确定性 | 是否抓住了真正的问题，有没有混淆事实和假设 |
| Decide like me | 在多个可行方案之间如何取舍，什么条件会改变选择 | 是否使用了正确的优先级和例外条件 |
| Judge like me | 采用什么标准评价结果，哪些缺陷严重到必须退回 | 是否能识别关键缺陷，评分是否符合实际评审标准 |

这里的“Think like me”不是复制人的内心思维过程，也不是要求模型暴露隐藏的思维链。工程上能学习、也应该学习的是可观察的工作方法：怎样界定问题、先检查哪些约束、需要什么证据，以及什么情况下应该停下来提问。这三件事不能简单合并成一个“用户画像”。

例如，我可能一直要求少引入依赖，但这不等于我永远拒绝第三方组件。个人项目和企业系统的约束不同；原型阶段和生产阶段的风险不同；团队只有两个人维护时，托管服务可能更合理；组织已经有成熟平台时，自建反而没有意义。

如果 Agent 只记住“用户倾向于少引入依赖”，它很可能在错误的地方坚持这个倾向。真正有价值的规则应该是：

> 在没有组织级标准服务、团队维护能力有限、且托管服务满足安全与合规要求时，优先考虑托管方案；如果数据边界或可移植性要求不满足，则重新评估。

这才是一条可执行、可检验的判断规则。

还要区分两个容易混淆的目标：

- **复现历史选择：** 尽可能预测你过去会选什么。
- **给出你认可的判断：** 理解你看重的原则，同时结合当前事实，必要时指出过去的选择已经不适用。

第二个目标更有价值。一个人的历史决定可能受临时信息、时间压力或错误假设影响。Agent 不应该把历史选择当成永远正确的标准，更不能为了“像你”而复制已经过时的判断。

## 2. 2026 年的研究告诉我们什么

个性化 Agent 的难点早就不只是“能不能记住用户信息”，而是能不能在更长时间、不同项目和新场景里正确使用这些信息。

### 长期偏好很难迁移到新场景

2026 年 EMNLP Findings 的 [RealPref](https://aclanthology.org/2026.findings-emnlp.2378/) 包含 100 个合成用户档案、1,300 条个性化偏好，以及从明确到隐含的多种偏好表达。研究发现，随着交互历史变长、偏好表达变得更隐含，模型的偏好跟随能力会下降；面对没有见过的新场景时，泛化也仍然困难。

同届的 [MemoryCD](https://aclanthology.org/2026.findings-emnlp.1804/) 则使用多年、多领域的真实用户行为数据，测试 14 个模型和 6 种记忆方法。它的结论并不乐观：现有 Memory 方法离令人满意的长期、跨领域个性化还有明显距离。

这两项研究给出的提醒很直接：一份漂亮的 Profile 并不等于一个理解用户的 Agent。它必须在没有直接提示偏好的新任务中，仍然能判断哪些历史经验适用。

### 行动前和行动后都需要学习

2026 年的预印本 [Learning Personalized Agents from Human Feedback（PAHF）](https://arxiv.org/abs/2602.16173) 提出了一套持续个性化的交互闭环：

1. 行动之前，遇到会影响选择的歧义时，向用户提出有针对性的澄清问题。
2. 做决定之前，检索该用户已有的偏好记录。
3. 行动之后，根据用户反馈修正记忆；如果用户偏好发生变化，也要更新旧规则。

这比单纯总结聊天记录更接近真实工作：有些条件在行动前才会明确，有些问题只有交付后才会暴露。

需要说明的是，PAHF 的实验使用了模拟用户，在室内物品操作和在线购物两个场景中验证方法，并不是已经证明所有真实工作场景都能获得同样收益。但它的双向反馈设计值得采用。

### 记忆系统越复杂，不代表效果越好

2026 年的 [Continual Learning Bench（CL-Bench）](https://arxiv.org/abs/2606.05661) 专门评估 Agent 是否能从连续任务中真正积累经验。研究发现，Agent 容易过度拟合刚刚观察到的信息，也常常无法在后续任务中复用经验；在部分测试中，简单的 In-Context Learning 甚至超过了专门设计的 Memory 系统。

这不是说 Memory 没有用，而是说增加向量库、摘要层、记忆 Agent 和后台任务，并不会自动带来持续学习能力。每增加一个组件，都应该通过对照实验确认它是否解决了实际问题。

Anthropic 在 2026 年 11 月发布的工程文章 [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory) 提供了另一组值得参考的实践。他们把 Agent 的记忆组织为原始交互记录、Memory Notes、进一步整理的知识表示，以及注入后续会话的上下文。模型从经历中筛选重要信息，再通过后台整理检查和修正记忆。

这篇文章还有一个容易被忽略的发现：在他们的测试中，给较强模型过于严格的记忆写入规则（例如“只记录失败”）反而削弱了记忆带来的收益。模型需要有能力判断哪些信息值得保留，而不是被一张固定清单限制。另一方面，错误的 Memory 也会被后续会话继续使用，因此后台整理必须能回到原始记录核对。

这是 Anthropic 在自家模型和任务上的工程实验，不应直接当成所有模型的普遍定律。但它说明，Memory 的重点不只是写入，还包括选择、校验、合并和纠错。

### 不同任务需要不同形式的记忆

2026 年的 [BehaviorBench](https://arxiv.org/abs/2606.02798) 比较了直接历史记录、用户画像和相似行为检索在决策预测任务中的作用。它的数据来自预测市场和链上行为，不能直接外推到企业架构评审，但提醒我们：稳定倾向适合归纳成规则，具体选择则需要回到当时的案例，不能把所有经历压成一段 Profile。

把这些研究放在一起，可以得到一个务实结论：

- 偏好有适用范围，也会随项目和时间变化。
- 历史经历、归纳出的规则和外部事实不能混成一份 Profile。
- 用户自然发生的修改、纠正和任务结果，都是学习信号；主动提问只用于补足关键缺口。
- 记忆是否有用，要看它能否改善后续任务，而不是看系统存了多少内容。

## 3. 先把 Memory 设计对：不要把所有东西都叫作记忆

系统至少要区分下面几类信息。它们不一定需要五套数据库，但用途和可信程度必须分开：

| 类型 | 保存内容 | 例子 | 主要用途 |
| --- | --- | --- | --- |
| 工作规则（Profile / Procedural） | 稳定的工作约定和已确认的判断原则 | 评审时检查恢复能力；生产修改必须经过授权 | 提供默认行为 |
| 当前事实（Semantic Memory） | 用户、项目和环境中相对稳定的事实 | 当前项目使用 PostgreSQL；团队规模 | 补足任务背景 |
| 工作经历（Episodic Memory） | 一次具体任务中的选择、修改、纠正和结果 | 当时比较过 A、B，最终交付了什么 | 为规则提供证据和反例 |
| 外部知识（Knowledge Base） | 文件、ADR、代码、研究报告和外部规范 | 架构文档、代码仓库、供应商文档 | 提供可核实的事实依据 |
| 原始事件（Event Log） | 对话、工具调用、文件差异和任务结果的来源记录 | 某次评审中的修改和工具结果 | 追溯、回放和纠错 |

这里最重要的是区分 Memory 和 Knowledge Base。

Memory 记录的是“我过去怎样判断，以及在什么条件下这样判断”。Knowledge Base 保存的是“当前有哪些资料能够证明一件事”。用户曾经选择某个数据库，是一个历史决定；数据库的当前支持周期和产品功能，则必须从可信资料中重新确认。不能因为某项技术出现在用户的历史决策里，就把它变成用户永远认可的技术事实。

同样，不要把整个聊天记录都塞进 Profile。原始记录应该可检索、可回放；长期 Profile 只放经过确认、长期有效且确实会影响未来行为的内容。

Anthropic 的记忆层次可以作为设计参考：原始日志留在底层，重要经历提炼成 Notes，再按需要构建索引或 Wiki，最后只把很少一部分内容预先放进每次会话。其 2026 年工程文章还展示了一个实际问题：注入上下文过多，会占用窗口，也可能让过期规则持续影响模型。

### 3.1 Decision Episode 应该由系统从工作记录中重建

先明确一点：**Decision Episode 是系统内部的数据结构，不是给用户填写的表单。** 用户不应该为了训练 Agent 而停下来补字段、写复盘或整理历史。

系统优先使用任务本来就会产生的记录：

- 对话和 Agent 轨迹：任务目标、明确约束、方案讨论、用户纠正，以及 Agent 实际执行的动作。
- 文件和代码差异：哪些内容被修改、撤销、保留，最终交付了什么。
- 项目记录：在已授权范围内读取 PR、Issue、ADR 和评审意见。
- 工具与任务结果：是否完成、是否失败、是否重试或回滚，后续是否出现返工。

这些来源的证明力并不相同。用户明确说“不要引入新的运行时依赖”，是直接证据；用户改了一行配置，只能证明这次改动发生过，不能单凭它推断长期偏好；任务成功合并，也不等于用户认可了每一个设计细节。

2025 年 UIST 论文 [Creating General User Models from Computer Use](https://doi.org/10.1145/3746059.3747722) 研究了从非结构化计算机交互中提取带置信度的用户命题，并持续检索和修订用户模型。它支持一个值得采用的方向：从自然发生的行为中学习，而不是把维护个人档案的工作交给用户。但这不意味着系统应该默认录屏或监控所有应用。采集范围必须由用户授权，并遵守应用、项目和数据本身的访问边界。

自动重建可以分成几步：

1. **记录事件：** 保存授权范围内的对话、工具动作、文件差异和结果，并保留来源与时间。
2. **还原任务：** 把同一任务中的事件关联起来，恢复目标、约束、候选方案和交付结果。
3. **区分事实与推断：** 用户明确说过的理由单独保存；模型推测的原因必须标为推断。没有证据的字段就留空。
4. **关联历史：** 找到同一项目或相似任务中的旧经历，保留条件差异和反例。
5. **后台归纳：** 多次经历出现稳定模式后，再生成候选规则。
6. **后续验证：** 检查候选规则在新任务中是否有帮助，发现错误时可以回到原始记录修正。

例如，Agent 提出 A、B 两个架构方案，用户要求修改 B，最后交付版本保留了 B 的主体结构并补上恢复机制。系统可以确认“B 被修改并最终交付”“恢复机制被补充”；如果用户没有解释选择 B 的原因，就不能把模型猜测的原因写成用户亲口表达的动机。

一次修改可能是临时妥协、局部纠错，也可能只是为了满足当前交付要求。先记录发生了什么，不急着给用户贴上偏好标签。

下面是系统内部可能生成的 Episode 示例。它不是用户需要填写的 JSON：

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
      }
    ]
  },
  "observed_actions": [
    "用户要求修改方案 B",
    "最终交付版本保留 B 的主体设计并增加恢复机制"
  ],
  "selected_option": "B",
  "user_stated_reasons": [],
  "model_inferences": [
    {
      "hypothesis": "恢复能力可能是本次选择的重要因素",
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

这里最重要的不是字段数量，而是每条信息都能追溯到来源，并且明确标注哪些是事实、哪些只是推断。系统不需要用户逐项确认；真正涉及权限、安全或不可逆操作时，仍按原有审批机制处理。

### 3.2 从多个 Episode 归纳 Preference Rule

Episode 记录发生过的事情；Preference Rule 是系统从多次经历中归纳出的、可能在相似任务中再次使用的判断原则。规则由后台自动提出，不需要用户定期整理。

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

规则不需要做成复杂的知识图谱，但至少要保留这些信息：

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

规则不能只保存支持它的案例，也要记录反例。比如用户通常偏向托管服务，但在数据边界不满足时选择自建；如果只保留前半段，Agent 就会把有条件的倾向误学成绝对规则。

### 3.3 硬约束不应该成为可加权的偏好

“不能把客户数据发送到未经批准的外部服务”是硬约束；“两个方案都满足要求时，更偏向运维负担低的方案”是偏好。

不能把这两者放进同一个加权评分公式。否则一个方案可能因为便宜、性能好，就在总分上抵消违反安全要求的问题。

正确顺序是：

1. 先检查法规、组织政策、权限和明确的硬约束。
2. 不满足硬约束的候选方案直接排除，并记录原因。
3. 只有通过检查的候选项，才按用户的偏好和当前目标进行比较。
4. 如果没有任何方案满足底线，就说明问题，不要为了给出答案而选一个违规方案。

这条边界不能靠 Prompt 保证。Agent 可以解释策略检查结果，但工具权限、数据访问、审批和生产操作必须由模型外部的确定性机制控制。用户偏好无论多稳定，都不能覆盖这些限制。

## 4. Agent 应该怎样工作：一个执行者，几项独立能力

不需要把分析、记忆、反思和评价都做成独立 Agent，再让它们互相传消息。第一版可以只有一个负责当前任务的 Agent；上下文检索、事件采集、记忆整理和策略检查是它调用的系统能力，不是必须拥有独立人格的 Agent。

整体流程如下：

~~~text
用户请求
   |
   v
识别任务与项目范围
   |
   v
Personal Context Engine
   |-- 相关工作规则
   |-- 相似历史经历
   |-- 当前项目事实
   |-- 有来源的外部知识
   |
   v
Task Agent
   |-- 检查事实、假设和约束
   |-- 比较可行方案
   |-- 识别会改变结论的关键缺口
   |-- 给出建议或执行已授权操作
   |
   v
Policy Gate（模型外部）
   |-- 权限与数据访问检查
   |-- 安全和组织策略检查
   |-- 必要的高影响操作审批
   |
   v
交付结果与事件记录
   |
   v
后台 Memory Processing
   |-- 重建 Episode
   |-- 归纳和修订规则
   |-- 回归评测与回滚
   |
   v
下一次任务使用更新后的上下文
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

## 6. 系统怎样从反馈中学习，而不把训练工作交给用户

最有价值的信号通常已经存在于正常工作过程中：用户明确纠正了什么、最终交付物与 Agent 草稿有什么差异、任务是否返工、方案上线后是否达到预期。这些信号应由系统自动关联到原来的 Episode。

学习信号可以按可靠程度区分：

- **明确表达：** 用户直接说明“这次不要引入新依赖”或“生产环境必须支持回滚”。这是强证据，但仍要保留它的任务范围，不能擅自推广到所有项目。
- **实际修改：** 用户删掉某段实现、补充某项检查，或撤销 Agent 的变更。这能证明修改发生过；除非有明确说明或重复证据，否则不能确定背后的长期偏好。
- **任务结果：** 是否合并、是否回滚、是否返工、上线后是否出现问题。这能帮助判断方案是否有效，但不能单独证明用户当时的主观理由。
- **重复模式：** 在条件相近的多个任务中出现相似选择，才更适合归纳成候选规则。条件不同的案例要保留为边界或反例。

因此，学习流程应该先利用已有证据，不应该要求用户为每次任务打分、选择 A/B 或填写反馈表。成对比较可以用于系统已有的版本对比、评审记录或离线评测；只有在用户本来就在做选择，且选择结果确实会改变当前决策时，Agent 才需要询问。

### 6.1 什么时候应该向用户提问

提问不是主要的数据采集方式，而是处理关键不确定性的最后手段。Agent 应先查当前任务资料、项目记录和相关历史经历，再判断缺失信息是否会改变建议：

- 如果不同答案不会改变结论，就继续做，不要打断用户。
- 如果答案可以从已授权的项目资料或历史记录中可靠恢复，就直接使用，并保留来源。
- 如果答案会改变选择、又无法可靠推断，就只问最关键的一个问题。
- 如果涉及权限、安全或不可逆操作，不能靠猜测或历史偏好代替审批。

例如，是否允许引入外部 SaaS 会直接改变候选方案；如果当前项目政策和用户授权记录里都没有答案，就应该先问。反过来，如果用户已经明确规定生产变更必须经过审批，就不需要每次再问一遍。

### 6.2 用反例和反事实检查规则边界

反例应优先从已有历史中自动寻找，而不是定期让用户回答一串假设题。比如用户通常偏好简单实现，但在某个项目中选择了更复杂的方案；系统应该检查当时是否存在更严格的数据边界、迁移风险或可用性要求。

离线评测时，还可以只改变一个关键条件，检查建议是否随之合理变化：原型变成生产、维护团队扩大、托管服务不再满足数据驻留要求。这样的反事实测试可以由系统自动生成和运行，不应变成用户日常要完成的问卷。

## 7. 怎样证明 AI 真的越来越像你的判断

这是整套系统最不能省略的部分。

最简单的测试方法，是从系统已经有权访问的历史任务中自动重建案例：保留当时的输入、可用证据、方案和最终结果，再按时间切分。较早的案例用于形成规则，较新的案例留作测试；测试时不能把最终选择和事后理由提前放进上下文。

30—50 个案例可以作为小范围试验的起点，帮助发现明显问题，但不能证明系统已经学会一个人的判断方式。案例应覆盖不同任务和条件，之后持续从新任务中补充。用户不需要手工整理数据集；必要的人工抽查应是抽样质检，而不是每条记忆的审批流程。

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

评测时应尽量采用盲测，交换选项顺序，并用固定的客观检查项减少偏差。LLM-as-a-Judge 可以扩大测试覆盖面，但不能单独充当真实用户的裁判；它也可能受到答案长度、选项顺序和模型自身偏好的影响。少量人工抽查用于校准评测结果即可，不应要求用户逐个审阅所有案例。

## 8. 一套可以真正开始实施的架构

第一版不必做成一个大型 Memory 平台。先选一个重复发生、结果可检查、风险可控的任务，把采集、检索、纠错和评测跑通，再决定是否推广。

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

事件记录是自动采集的原始证据；Episode 是系统重建的任务经历；Preference Rule 是从多次经历归纳的可复用策略。三者不能互相替代。原始 Transcript 和文件内容可以继续留在受控的原始系统中，数据库优先保存来源引用和必要的结构化信息，不要为了方便而复制整份文件或完整敏感对话。实际实现还应补上事件幂等键、Schema 版本、来源访问范围、保留期限执行、项目隔离和删除传播；这些不是可选的“以后再做”的优化。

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

Runtime 在任务开始时调用 buildContext。交互事件由统一的 Event Capture 层采集，文件和工具事件由已授权的 Connector 提供；Episode 重建和规则归纳在后台执行。Runtime 不应该要求用户手动提交 Episode 或 Feedback。不同 Runtime 应共享同一套上下文和来源规则，避免各自维护互相矛盾的用户画像。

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

我不想要一个只会重复我说过的话、或者凡事都顺着我的 AI。我希望它能从过去的工作中看出我真正重视什么，知道这些判断在什么条件下成立；遇到新情况时，能结合事实重新分析，而不是机械照搬旧选择。判断错了，它应该从后续结果中修正，而不是等我再写一份说明。

**让 AI 更懂你的判断方式，关键不是让你花时间教它，而是让系统从你本来就在做的事情中学习，并在下一次任务里证明它确实学到了。**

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
