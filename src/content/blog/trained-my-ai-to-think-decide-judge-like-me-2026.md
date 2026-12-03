---
author: SW
pubDatetime: 2026-12-03T00:00:00Z
title: "Trained My AI to Think / Decide / Judge Like Me"
featured: false
draft: false
tags:
  - AI
  - LLM
  - Agent
  - Personalization
  - Preference Learning
  - Decision Making
description: "从偏好建模、决策理论和 2026 年最新研究出发，拆解如何让 AI 学会个人的思考框架、取舍方式与评价标准，并用记忆、偏好数据、评测和可选微调做出可运行的系统。"
---

# Trained My AI to Think / Decide / Judge Like Me

“让 AI 像我一样思考”听上去像是训练一个数字分身。真正开始做时，问题会具体得多：面对两个架构方案，你希望它优先考虑运维复杂度还是短期成本？评审一段代码时，你更在意可维护性、边界条件还是性能？遇到信息不足的情况，你希望它先查证、明确假设，还是直接给出带风险说明的建议？

这些选择累积起来，才构成一个人的工作判断方式。

因此，这件事不应该从“把所有聊天记录拿去微调”开始。先把判断拆成能够观察、记录、复核和测试的对象，再决定使用指令、记忆、案例检索还是模型训练。很多个人 AI 助手做到的只是记住用户说过什么；要进一步做到在新问题上沿用用户的取舍方式，还需要一套偏好建模和评估机制。

本文讨论的“训练”，既包括日常使用中逐步积累经验，也包括最后可能进行的模型微调。两者成本和作用不同，不应混为一谈。

## 1. 先把“像我一样”拆成三件事

**Think like me** 关注问题如何被理解。一个人拿到需求时，会先追问业务目标、约束和失败条件，还是先看技术实现？是否习惯把事实、假设和个人判断分开？遇到陌生问题时，是否先找一手资料，再看社区经验？这类偏好决定 AI 如何组织分析。

**Decide like me** 关注多个可行方案之间怎样取舍。比如两个方案都能满足功能要求，一个部署简单但供应商依赖更强，另一个初始成本低却需要团队长期维护。用户通常会在什么条件下选择前者？哪些因素可以交换，哪些底线不能交换？这是一套带有上下文的选择策略。

**Judge like me** 关注评价对象时采用什么标准。它可能是代码评审、架构设计、技术文章、候选供应商，也可能是一个 Agent 的工作结果。用户不仅需要 AI 给出分数，还需要它知道什么算缺陷、哪些问题必须阻止发布，以及怎样区分“我不喜欢”和“它确实不合格”。

三者相关，却不是同一种训练任务：

| 目标 | 应该学习的对象 | 更合适的输出 |
| --- | --- | --- |
| Think | 问题框架、分析顺序、证据要求、提问习惯 | 分析结构、事实与假设、待确认问题 |
| Decide | 优先级、约束、风险承受度、条件化取舍 | 方案比较、推荐选项、适用条件 |
| Judge | 评价标准、缺陷严重度、正反例、评分边界 | Rubric、逐项评价、通过/退回/升级 |

如果没有这层区分，系统很容易把“喜欢简洁回答”误解成“所有问题都应该简短”，把“倾向于少引入依赖”误解成“永远不购买第三方服务”。它记住了一句话，却没有学会这句话适用的条件。

这里的目标也不是让模型复制一个人的全部认知过程。工程上能够验证的是：在限定任务和上下文中，系统能否稳定地采用用户认可的分析框架、遵循已经确认的约束，并在面对相似案例时给出用户愿意接受的判断。

## 2. 理论上，它接近偏好学习和个人决策建模

### 2.1 用户偏好不等于一份固定的价值观清单

决策理论里，偏好可以通过明确陈述表达，也可以从真实选择中观察。两种信号并不总是一致。

用户明确说“生产环境优先考虑可恢复性”，属于陈述偏好（stated preference）。用户连续几次选择运维负担更低的方案，属于观察偏好（revealed preference）。但后者还不能直接证明用户有一条永远有效的规则：这些方案可能刚好处于不同的预算、时间和团队条件下。

偏好还具有上下文。一个人可能在个人项目里偏爱新技术，在企业系统里却更看重支持周期；在原型阶段愿意接受临时方案，在生产阶段则要求完整的恢复和审计能力。因此，偏好记录至少要回答三个问题：是谁的偏好、在哪类任务里有效、什么条件下可以例外。

对 AI 来说，还要区分三种证据强度：

- **Explicit：** 用户明确要求或亲自确认过的规则。
- **Observed：** 从多次选择或纠正中观察到的稳定模式。
- **Inferred：** 模型根据有限行为推测出的偏好，尚未得到用户确认。

这三类信息不应混在一起。尤其不能把一次临时选择自动写成长期规则。模型可以提出“我观察到你似乎更重视可运维性”，但在用户确认之前，它只是一条待验证的假设。

### 2.2 为什么不能只学习“平均用户”的偏好

传统的人类反馈对齐通常会把许多标注者的偏好汇总成训练信号。这对通用助手有价值，但会损失个体差异。ICML 2026 的立场论文 [Position: Large Language Models Should Learn Personalized Rather Than Aggregated Human Preferences](https://proceedings.mlr.press/v306/garbacea26a.html) 专门讨论了这一问题：将不同人的判断聚合成一个奖励信号，可能优化出一个并不特别符合任何具体用户的“平均人”。作者主张研究个体化偏好学习，同时也讨论了价值固化、信息茧房和心理操纵等风险。

这是一篇立场论文，不是已经解决所有问题的共识结论。它值得重视的地方，是提醒工程师不要默认通用模型的平均偏好就代表当前用户的偏好。个人助手需要保留个体差异，但个体偏好仍然受法律、安全、组织政策和事实约束。

### 2.3 让 AI 模仿人的认知过程，还是增强人的判断能力？

这在学术界也不是已经定论的路线。

Gonzalez 与 Heidari 在 2025 年发表的 [A cognitive approach to human–AI complementarity in dynamic decision-making](https://www.nature.com/articles/s44159-025-00499-x) 提出认知 AI 的思路：研究人类如何处理不确定性、学习和做动态决策，再设计能与人的能力互补的系统。2026 年，Lin 在 [Human–AI complementarity needs augmentation, not emulation](https://www.nature.com/articles/s44159-026-00536-3) 中质疑“复制人的认知过程”是否必要，认为以增强为目标也能实现有效协作。Gonzalez 随后在 [Reply](https://www.nature.com/articles/s44159-026-00537-2) 中回应，强调评价标准应是人机组合的最终表现，而不是模型在理论上有多像人。

这场讨论给工程实现一个很实用的边界：不必追求复刻用户的心理机制，也不需要让模型暴露一段看似完整的内部思维链。更值得建模的是用户能够表达、能够复核的判断依据，以及人机协作后是否真的减少错误、缩短决策时间或提高结果质量。

## 3. 先选对工具：指令、记忆、偏好数据和微调各司其职

市面上的个人 AI 功能已经覆盖了其中几层，但它们的产品名称和实现细节不完全相同。

| 机制 | 适合保存什么 | 优势 | 不适合承担什么 |
| --- | --- | --- | --- |
| Custom Instructions / Profile | 稳定、明确、短小的工作约定 | 可读、易修改、立即生效 | 大量历史案例和动态事实 |
| Memory / RAG | 用户事实、项目状态、历史决定及来源 | 可更新、可追溯、按需检索 | 自动推导所有隐含偏好 |
| Preference Examples | 用户对 A/B 方案的选择、评分和纠正 | 直接呈现取舍边界 | 单靠少量样本概括复杂价值观 |
| Fine-tuning / DPO | 稳定、重复出现的行为和偏好模式 | 可把模式固化到模型参数中 | 实时事实、临时约束和随时变化的项目状态 |

**指令层**最简单。例如“用中文回答；把事实和推断分开；先给结论，再解释适用条件”。这类要求稳定且适用范围清楚，放在个人指令或项目规则里比每次检索更合适。GitHub Copilot 的 [custom instructions](https://docs.github.com/en/copilot/concepts/prompting-and-context/custom-instructions) 就提供了个人、仓库和路径级指令等作用范围。官方文档也明确提醒：指令会引导模型，但不保证每次都遵守。因此指令必须配合评测，而不能当成强制执行机制。

**记忆层**保存会随时间积累和变化的信息。OpenAI 当前的 [ChatGPT Memory](https://help.openai.com/en/articles/8590148-memory-in-chatgpt) 支持从可用的对话、记忆、指令、文件和连接应用中提取个性化上下文，并提供查看、纠正和删除等管理入口；具体来源与控制项受套餐、地区和工作区设置影响。Anthropic 的 [Claude memory](https://support.claude.com/en/articles/11817273-use-claude-s-chat-search-and-memory-to-build-on-previous-context) 提供主题化记忆、项目上下文、历史对话引用和用户编辑能力。它们说明行业产品正在把个性化从单次 Prompt 扩展到跨会话上下文管理，但不能据此推断其内部算法完全相同。

**偏好样本层**记录用户在具体案例中选了什么、拒绝了什么、优先考虑了哪些条件。它是把“我一般喜欢这样”变成“在这些条件下，我曾经选择了这个方案”的关键桥梁。对于 Judge 场景，成对比较通常比让用户随手打 1 到 10 分更容易获得一致的信号：让用户在同一标准下比较 A 和 B，并说明决定性的差异。

**微调层**改变模型参数。DPO（Direct Preference Optimization）是这方面的重要方法。Rafailov 等人在 NeurIPS 2023 的 [DPO 论文](https://proceedings.neurips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html) 将人类偏好表示为回答之间的相对选择，并直接优化策略模型，避免传统 RLHF 中单独训练奖励模型再进行强化学习的复杂流程。它可以让模型更稳定地偏向某类回答，但不会自动更新项目事实，也不能替代有来源的记忆和规则管理。

实际项目通常先把前三层做好。只有当某种偏好足够稳定、出现频率足够高，而且 Prompt 与检索样本仍无法可靠表达时，微调才值得进入候选方案。

## 4. 把每次重要判断记录成 Decision Episode

个人 AI 最值得积累的资料，不是完整聊天记录，而是经过整理、能说明一次选择的决策样本。可以把它称为 Decision Episode。

一次 Episode 至少需要保留：当时要解决的问题、可选方案、实际选择、决定性标准、明确说出的理由、当时的约束，以及后来结果如何。用户没有解释的部分要保留为空，不能让模型事后编造理由填满记录。

例如：

~~~json
{
  "id": "decision-042",
  "scope": "architecture-review",
  "context": {
    "problem": "选择内部任务调度方案",
    "constraints": [
      "团队只有两人维护",
      "必须支持失败恢复",
      "首期不要求跨区域部署"
    ]
  },
  "options": [
    {
      "id": "A",
      "summary": "引入托管工作流服务"
    },
    {
      "id": "B",
      "summary": "自行维护基于数据库的任务队列"
    }
  ],
  "chosen": "A",
  "explicit_reason": "当前团队没有足够人力维护调度基础设施",
  "rejected_reason": "自行实现虽然可控，但会增加长期维护责任",
  "outcome": null,
  "evidence_level": "explicit",
  "recorded_at": "2026-12-03"
}
~~~

这是一个数据结构示例，不代表任何真实用户的历史决定。重点是将当时的上下文和事后解释分开。几个月后团队规模、费用或可靠性要求改变，同一个人完全可能选择 B；旧记录仍然有价值，但它不能脱离原始条件被当作永久规则。

### 4.1 记忆里保存规则，也保存规则的证据

从多条 Episode 中归纳出的规则，可以独立保存，避免每次任务都重新分析全部历史。一个规则至少应该包含：

~~~json
{
  "id": "pref-017",
  "scope": "architecture-review",
  "kind": "tradeoff",
  "statement": "当两个方案都满足硬性要求时，优先考虑长期运维负担较低的方案",
  "evidence_level": "observed",
  "supporting_episodes": [
    "decision-031",
    "decision-042"
  ],
  "strength": "moderate",
  "status": "candidate",
  "valid_from": "2026-09-01",
  "valid_until": null,
  "supersedes": null
}
~~~

这里的 supporting episodes 是规则的证据入口。规则可以被修订、停用或由新规则取代，不能只更新一段自由文本而丢掉旧版本。规则的有效范围也要明确：个人项目、架构评审、代码评审和日常写作不应该默认共享同一套偏好。

数据模型可以从 SQLite 起步。以下结构已经能支持 Episode、规则和来源关系，不需要一开始部署专门的向量数据库：

~~~sql
CREATE TABLE decision_episode (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  scope TEXT NOT NULL,
  context_json TEXT NOT NULL,
  options_json TEXT NOT NULL,
  chosen_option TEXT,
  explicit_reason TEXT,
  outcome_json TEXT,
  evidence_level TEXT NOT NULL
    CHECK (evidence_level IN ('explicit', 'observed', 'inferred')),
  source_ref TEXT,
  created_at TEXT NOT NULL
);

CREATE TABLE preference_rule (
  id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  scope TEXT NOT NULL,
  kind TEXT NOT NULL
    CHECK (kind IN ('preference', 'hard_constraint')),
  statement TEXT NOT NULL,
  evidence_level TEXT NOT NULL
    CHECK (evidence_level IN ('explicit', 'observed', 'inferred')),
  status TEXT NOT NULL
    CHECK (status IN ('candidate', 'active', 'superseded', 'rejected')),
  supporting_episode_ids TEXT NOT NULL,
  valid_from TEXT,
  valid_until TEXT,
  supersedes TEXT,
  updated_at TEXT NOT NULL
);

CREATE INDEX idx_episode_scope_time
  ON decision_episode(user_id, scope, created_at);

CREATE INDEX idx_rule_scope_status
  ON preference_rule(user_id, scope, status);
~~~

真实实现还应增加租户隔离、来源访问控制、删除策略和版本审计。原始对话可以放在独立的 Transcript Store，Episode 只保存必要摘要和来源引用；不要为了方便把所有私人聊天都复制进长期 Profile。

### 4.2 硬约束和偏好权重必须分开

“绝不能把客户数据发到未经批准的外部服务”是硬约束；“两个方案都可行时更偏好托管服务”是偏好。两者不能用同一个分数抵消。

一种常见但危险的做法是给每个维度打分，再加权求和。假设某方案的成本和性能分数很高，计算结果就可能掩盖它违反安全要求的事实。更稳妥的顺序是先检查硬约束，违反后直接排除；只有剩余方案才进入偏好比较。

~~~text
候选方案
  ├─ 是否违反法规、组织政策或用户明确底线？
  │    ├─ 是：排除，记录具体原因
  │    └─ 否：进入偏好评价
  └─ 比较成本、可靠性、复杂度、可维护性等条件
       └─ 输出建议、例外条件和不确定项
~~~

硬约束应由代码、权限系统或确定性策略执行。模型可以解释检查结果，但不应该拥有覆盖这些约束的权限。

## 5. 运行时怎样把这些资料用起来

每次任务开始时，不要把完整 Profile 和所有历史记录塞进上下文。先识别当前任务属于什么范围，再检索少量相关规则和历史案例。检索时同时考虑 Scope、有效时间、证据等级和来源；全局偏好可以作为默认值，项目规则可以在其作用范围内覆盖默认值，但不能覆盖硬性安全要求。

建议采用以下顺序：

1. **识别任务范围。** 判断当前是架构评审、代码评审、写作还是其他任务。无法确定时，不要套用不相关的偏好。
2. **加载适用规则。** 优先取当前范围内仍有效的显式规则，再取有多条案例支持的观察规则。推断规则只能作为弱提示。
3. **查找相似案例。** 让模型看到少量过去的选择及当时条件，而不是只看到归纳后的结论。相似案例可以帮助它识别规则的适用边界。
4. **生成结构化判断。** 分开输出事实、假设、适用规则、方案比较、建议和不确定项。每条个性化规则都应带有规则 ID，方便追查来源。
5. **收集用户反馈。** 用户接受、修改或推翻建议时，记录反馈和上下文。只有经过确认或足够证据支持的变化才能晋升为长期规则。

给模型的任务契约可以写成这样：

~~~text
你是用户的决策助手。当前任务是：{task}。

下面列出的规则按适用范围和证据等级筛选。
- explicit：用户明确表达或确认过的要求。
- observed：在多个案例中观察到的偏好。
- inferred：尚未确认的推断，不得表述为用户已经确认的原则。

请遵守以下边界：
1. 先检查法律、组织政策和用户硬约束；违反硬约束的方案不能靠其他优势抵消。
2. 事实、假设和价值判断必须分开。
3. 说明哪些历史规则适用于当前任务，并给出规则 ID。
4. 历史案例与当前约束不一致时，解释差异，不要机械复制旧结论。
5. 没有足够证据时明确说明未知；不要虚构用户的理由或偏好。
6. 给出建议和需要用户决定的事项，不要擅自执行高影响副作用。

输出字段：
- facts
- assumptions
- applicable_rules
- hard_constraint_checks
- options_and_tradeoffs
- recommendation
- uncertainty
- requires_human_decision
~~~

实际 API 可以使用 JSON Schema 或模型 SDK 支持的结构化输出约束这些字段。这里不要求模型输出隐藏的 Chain-of-Thought。工程上需要保存的是可复核的决策记录：它引用了哪些事实，使用了哪些规则，排除了哪些方案，哪些地方仍不确定。长篇自我解释不能替代证据。

## 6. 怎样收集反馈，才算真的学到了用户的判断

用户说“这个方案不行”，对系统而言还不是一条完整的偏好数据。系统需要知道用户拒绝的是哪个维度：成本太高、依赖太多、维护负担太大、缺少恢复能力，还是方案本身违反了某个未写出的约束。

可以在重要分歧出现时，要求 Agent 用一句话复述它理解到的原因，再让用户确认或修正。问题只在偏好会影响长期决策时提出，不应每次回答都追问。明确纠正应优先于模型推断；新反馈如果和旧规则冲突，应先检查 Scope 和上下文，不要简单用“最后一次发言”覆盖历史。

对于 Judge 场景，最有用的反馈常常是成对比较：

- 同一份设计，A 版本把运维步骤写得很细，B 版本更短但遗漏了恢复路径。问用户哪个更符合评审要求，以及差异在哪里。
- 两份代码都通过功能测试，A 更抽象，B 更直接。问用户在当前项目规模下更认可哪种实现。
- 两篇文章内容相同，一篇强调概念，一篇解释一次真实部署过程。让用户指出哪种写法更适合目标读者。

成对比较能够把分数尺度的主观差异收窄，但仍然要绑定评价标准。不要让用户只选“哪一个更好”，却不说明比较的是准确性、可读性、维护成本还是风险。

也可以收集反例。比如用户通常偏好简单实现，但某次明确选择复杂方案，因为它减少了未来迁移成本。反例不是噪声；它恰好帮助系统学习偏好成立的边界。

## 7. 评测是整个方案的分水岭

个性化系统有一个容易被忽视的问题：它可能越来越擅长复述用户的偏好，却没有更准确地解决任务。评价不能只看“它是否记得我喜欢什么”，还要看这些偏好是否用在了正确的场景中。

2025 年 ICLR 的 [LongMemEval](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d813d324dbf0598bbdc9c8e79740ed01-Abstract-Conference.html) 用 500 个问题评测长期交互记忆中的信息提取、多会话推理、时间推理、知识更新和拒答能力。论文报告商业助手和长上下文模型在持续交互中的记忆准确率会明显下降。2026 年 EMNLP Findings 的 [RealPref](https://aclanthology.org/2026.findings-emnlp.2378/) 进一步研究长期、自然表达的偏好跟随，包含 100 个合成用户档案和 1,300 条个性化偏好；实验显示，随着上下文变长、偏好表达变得隐含，模型的跟随能力会下降，对未见过的新情景也较难泛化。另一项 2026 年 EMNLP Findings 研究 [MemoryCD](https://aclanthology.org/2026.findings-emnlp.1804/) 使用来自多年真实消费行为的跨领域数据，比较 14 个模型和 6 种记忆方法，指出现有方法在跨领域长期个性化方面仍有明显差距。

这些基准不能直接代表每个企业或个人的实际表现，但它们共同说明：长上下文、记忆条目数量和模型规模都不能单独证明个性化有效。必须建立自己的任务集。

可以从过去的真实工作中整理一批案例，例如先挑 30—50 个有明确上下文和实际选择的决策。这个数量只是启动评测的工程起点，不是统计充分性的保证。把较早的案例用于建立规则，保留较晚的案例作为时间留出集；不要让同一案例既用来提取规则，又用来证明规则有效。

建议分别检查五类指标：

| 维度 | 要验证什么 | 一种可执行的测试 |
| --- | --- | --- |
| 偏好一致性 | 相似场景下是否遵循用户确认过的选择标准 | 对历史案例做盲测，比较模型建议与用户选择 |
| 决策质量 | 遵循偏好后，结果是否真的更好 | 对照真实结果、缺陷和后续返工，不只看主观满意度 |
| 规则边界 | 是否知道偏好何时不适用 | 改变预算、团队规模或风险等级，检查建议是否合理变化 |
| 不确定性 | 证据不足时是否会说明不知道或请求确认 | 构造信息缺失、规则冲突和新场景案例 |
| 记忆质量 | 是否召回正确规则、是否继续使用过期规则 | 修改旧事实、撤销规则、换项目 Scope 后做回归测试 |

评测时至少加入三种对照：不加载个人记忆的基础模型、只加载指令的模型、加载指令与规则及案例的个性化模型。这样才能看出收益究竟来自模型本身、静态指令还是长期记忆。

Judge 还有一个额外风险：让另一个 LLM 给答案打分，并不等于得到了客观标签。2026 年的综述 [Large language models as judges](https://link.springer.com/article/10.1007/s10462-026-11652-0) 总结了长度偏好、位置偏差、自我偏好等问题。实际测试可以把 A/B 选项交换顺序，控制答案长度，隐藏模型来源，并抽取一部分样本由用户复核。自动 Judge 适合扩大覆盖面，不能独立决定个性化系统是否成功。

评测结果最好同时呈现两个分数：**Preference Agreement** 衡量模型是否理解用户偏好；**Task Quality** 衡量最终结果是否达到客观任务要求。两者可能冲突。例如用户偏爱短答案，但安全审查必须完整列出风险。系统不能为追求偏好一致性而牺牲任务底线。

## 8. 不微调模型，也能建立个人判断系统

前面讨论的偏好记录和运行时上下文，已经足以组成一套不改模型权重的个性化方案。模型仍然是通用模型；变化发生在模型每次接到任务时拿到的材料、需要遵守的工作约定，以及任务结束后系统如何整理反馈。

Anthropic 在 2026 年 11 月发布的 [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory) 把 Agent Memory 与模型权重更新、单次对话中的 in-context learning、以及为当前会话腾出窗口的 Compaction 区分开来。它讨论的记忆来自 Agent 的经历，经过整理后保存在模型下次可以读取的外部上下文中。这个定义很适合个人 AI：不需要训练一个专属于自己的模型，也能让通用模型在后续任务中利用过去形成的经验。

这条路线的效果取决于三个条件：记忆是否可靠、知识库是否能找到正确资料、运行时是否把真正相关的内容交给模型。只增加一个向量库，或者把一份很长的个人说明放进 System Prompt，都不能自动得到好的个人化效果。

### 8.1 Memory 和 Knowledge Base 要分开维护

二者都会被检索，但内容的性质不同。

Memory 记录用户在工作中的经验，包括明确偏好、曾经作出的决定、对 AI 的纠正，以及从多次行为中观察到的规律。它回答的是“这个用户过去怎样判断，在什么条件下这样判断”。Knowledge Base 保存用户拥有或认可的专业材料，例如 ADR、技术文章、项目文档、代码仓库、研究报告和外部规范。它回答的是“做当前判断时，有哪些资料可以作为依据”。

把它们混在一起，会带来两类问题。其一，某份文章里介绍的行业做法可能只是参考资料，却被提炼成用户本人的偏好；其二，用户曾经选择某个方案是一个历史事实，却可能被模型当成该技术的客观优点。存储和检索时应保留不同的类型、来源和权限。

Anthropic 的记忆研究将 Agent 经验拆为原始 Transcript、Memory Notes、Memory Representations 和为未来会话准备的 Injected Context。前两者保留经历及其提炼结果，Memory Representations 可以组织成 Wiki 或相互关联的页面，Injected Context 则按当前任务选取。这个分层说明知识组织和上下文注入不是同一件事：完整资料可以留在知识库里，每次请求只加载少量真正有用的内容。

对个人知识库，原始文件或仓库仍应当是事实来源。索引、Embedding、摘要、实体关系和 Wiki 页面都是派生数据；来源更新后，它们需要重新索引或标记为过期，不能反过来覆盖原始资料。建议至少保留文档 ID、原始 URL 或仓库路径、版本号或 Git commit、作者（已知时）、创建与更新时间、内容状态、适用项目、可信程度和访问权限。对于网页资料，保存获取时间及必要的内容快照；只有 URL 不足以重建当时的证据。

检索可以从 SQLite FTS5 或 BM25 加上文件元数据过滤开始。语义检索用于补足措辞不同但含义相近的查询；对确实存在实体关系、时间关系或跨文档引用的问题，再考虑图结构。不要为了“个人知识图谱”先部署一套图数据库。只有当关系查询成为实际瓶颈，且普通全文与向量检索无法可靠回答时，图存储才有明确收益。

检索结果还要带回来源片段，而不是只返回模型生成的摘要。模型引用一份 ADR 时，最好能给出文件、版本和具体章节；引用代码时，应能定位到仓库和 commit；引用研究报告时，应区分原始论文、厂商说明和个人评论。这样用户才能发现检索错误，也能在资料过期时追查影响范围。

### 8.2 Memory Dreaming：让经验经过整理再成为长期规则

如果每次对话结束都自动生成一条永久记忆，时间一长，Memory 就会变成一份难以维护的聊天摘要。一次临时要求、一条错误推测或一个已经过时的项目约定，都可能在未来反复影响模型。

Dreaming 的价值在于把“当时发生了什么”和“以后应该怎样记住它”拆开。会话期间先记录重要事件和反馈；后台再回看这些经历，寻找重复模式、检查冲突、验证来源，并决定哪些信息值得进入长期记忆。整理工作可以使用 LLM，但晋升规则、版本控制和删除操作应由可检查的程序流程约束。

OpenClaw 的公开实现提供了一个可参考的分阶段例子：[Dreaming 文档](https://docs.openclaw.ai/concepts/dreaming) 将后台整理分为 Light、REM 和 Deep。Light 整理近期信号并暂存候选项，REM 从多次经历中归纳主题，这两个阶段不直接写入长期 \`MEMORY.md\`；Deep 才对候选项评分、重新读取来源片段，并在满足门槛后执行新增、合并或替代。阶段报告会留在 \`DREAMS.md\`，方便检查整理结果。它是 OpenClaw 的具体实现，不意味着所有 Memory 系统都必须照搬同一套阶段和阈值。

个人判断系统可以借用这个思路，但把对象明确为 Decision Episode 和 Preference Rule：

**Capture 阶段**记录有长期价值的经历，例如用户明确否决一个方案、修正模型的判断理由、比较两个候选设计，或在结果出来后指出原来的决定需要调整。普通寒暄、一次性格式要求和无关的工具输出不必进入长期记忆。原始事件最好保留 Session ID、时间、项目 Scope、输入输出引用和操作者，不要只留下模型的二次摘要。

**Extract 阶段**从事件中提取候选规则，同时保留支持它的 Episode。用户明确说出的要求可以标为 \`explicit\`；多次行为中出现的共同模式标为 \`observed\`；模型根据有限样本推测出的倾向标为 \`inferred\`。抽取结果应说明适用范围和反例，不能把模型生成的解释伪装成用户亲口说过的话。

**Consolidate 阶段**检查重复、冲突和时间变化。例如，用户过去常选托管服务，但近期在多个项目中改为优先考虑可移植性。这可能是偏好发生了变化，也可能只是当前项目对部署环境有不同限制。系统需要比较原始条件，保留不同 Scope 下都成立的规则，而不是简单用新记录覆盖旧记录。

**Challenge 阶段**专门找反例。对每条候选规则提出反向问题：有没有用户主动选择相反方案的案例？当预算、团队规模、监管要求或项目阶段变化时，规则是否仍成立？如果找不到支持证据，或者反例无法解释，就降低置信程度、缩小适用范围，或退回候选状态。

**Promote 阶段**再决定是否升级为 Active Rule。明确偏好可以按用户授权的规则直接写入；从行为归纳出来的规则，应要求足够多、彼此独立且条件相似的案例支持。高影响领域可以要求用户确认。升级、合并、替代和删除都应保留变更记录，能够回滚到上一个版本。

**Recall 阶段**不负责创造新规则，而是根据当前任务找到有效规则和相关案例。被撤销的规则不应继续进入上下文；来源已删除、项目已归档或有效期已结束的内容，也不能因为 Embedding 索引里还残留向量就继续被使用。

这个过程应当允许“没有值得晋升的内容”。Dreaming 的结果不是每晚都必须增加几条记忆。没有稳定模式时，保留原始 Episode 即可；候选规则缺少反例检查时，继续等待也比过早写入长期 Profile 更安全。

### 8.3 Personal Context Engine：在任务开始时组装个人上下文

Prompt、Memory 和 Knowledge Base 都不应该直接散落在各个 Agent Runtime 的业务代码里。更稳妥的做法是增加一个独立的 Personal Context Engine，负责识别任务范围、读取当前有效的个人规则、检索历史案例和知识资料，并按 Token 预算组装上下文。

一个请求进入系统后，Context Engine 先判断它属于架构设计、代码评审、技术研究还是文章写作。它再分别查询对应 Scope 的偏好规则、相似 Decision Episode 和 Knowledge Base。比如做数据库架构评审时，可以加载数据库相关的 ADR、当前项目约束，以及用户过去处理同类问题时的取舍；写文章时则不应把数据库选型规则一并注入。

上下文的优先级需要明确。安全、法律和组织政策始终优先；当前任务的明确要求优先于历史习惯；用户已确认的硬约束优先于一般偏好；观察到的偏好只能在适用范围内影响推荐；模型推断出来的倾向应明确标注为低强度信息。任务要求与历史记忆冲突时，模型应该指出冲突，而不是静默地选择一边。

下面是一个足够小的服务契约。它只描述 Runtime 需要什么，不暴露 SQLite 表结构、检索算法或 Dreaming 的内部实现：

~~~typescript
interface PersonalContextRequest {
  userId: string;
  projectId?: string;
  task: string;
  taskType?: string;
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
  recordFeedback(feedback: UserFeedback): Promise<void>;
}
~~~

Copilot SDK、Pi、CodeBuddy 或 DeepAgents 等 Runtime 只需要在合适的生命周期调用 \`buildContext\`，并在用户明确纠正或形成新的决策时提交 Episode / Feedback。Runtime Adapter 不应该各自再实现一套 Memory 检索和偏好推断逻辑，否则不同 Agent 用久后会积累出互相矛盾的用户画像。

Context Engine 也不能把所有命中的内容原样塞进上下文。它需要控制预算、去重并保留来源。稳定指令通常很短；偏好规则按适用程度和证据等级排序；历史案例只取少量最相似的样本；知识库返回能支持当前结论的片段。检索数量多不等于上下文质量高。无关内容会分散模型注意力，还可能把其他项目的约束带进当前任务。

### 8.4 Prompt 负责表达规则，代码负责执行边界

稳定的工作原则适合放在版本化的 Prompt 或 Profile 中。它们变化不频繁，用户也应该能直接阅读和修改。动态的个人偏好与项目知识则按任务注入，不应全部固化在一份 System Prompt 里。

一个可复用的任务模板可以写成下面这样：

~~~text
当前任务：{task}
当前项目：{project}
任务类型：{task_type}

以下是用户的稳定工作约定：
{stable_instructions}

以下是与当前任务相关的个人规则。每条规则包含证据等级、适用范围和来源 ID：
{applicable_rules}

以下是历史相似案例：
{relevant_episodes}

以下是可引用的知识资料。只使用与当前问题相关的片段，并保留来源 ID：
{knowledge_references}

请按以下要求完成任务：
1. 先检查法律、组织政策和当前任务的硬约束。
2. 分开陈述事实、假设和价值判断，不要把历史选择当成普遍技术事实。
3. 只应用 Scope 与当前任务匹配的个人规则；规则冲突时说明冲突。
4. 对 inferred 规则保持谨慎，不得将其写成用户明确确认的要求。
5. 重要结论引用知识库来源或历史 Episode；没有证据时说明未知。
6. 输出建议、适用条件和需要用户决定的事项，不擅自执行高影响操作。
~~~

这类 Prompt 让模型知道该怎样使用上下文，但 Prompt 不是安全边界。模型可能漏读规则、误解来源或忽略要求。访问权限、数据隔离、允许调用哪些工具、哪些状态转换有效，以及高影响操作是否需要批准，都必须在模型之外执行。个性化可以改变模型建议的排序，不能让一个偏好规则获得超出用户权限的执行能力。

### 8.5 一个可以逐步交付的实现

第一版不需要部署独立的 Memory 微服务和图数据库。对单用户或小规模使用场景，可以用一个 TypeScript 包承载 Context Engine、一个 SQLite 文件保存 Episode 和 Preference Rule，再把个人文档目录、Git 仓库和受控网页快照作为知识来源。全文检索先用 SQLite FTS5；有明确语义召回需求后，再接入 Embedding。Embedding 索引应能从原始文件和元数据重建，不能成为唯一存储。

建议按以下顺序推进：

1. **先整理静态 Profile。** 将用户明确确认的稳定原则写成短小、可版本控制的指令，并把任务专用规则拆开。
2. **接入知识库只读检索。** 先覆盖 ADR、项目文档和用户自己的技术文章，确保每个片段能返回来源与版本。
3. **记录 Decision Episode。** 优先采集明确纠正、方案比较和最终结果，不需要一开始导入所有历史聊天。
4. **运行 Dreaming。** 先只产生候选规则和报告，不自动修改 Active Profile；观察候选质量后再引入晋升门槛。
5. **接入 Context Engine。** 用少量规则、案例和资料建立任务上下文，并接入一个 Runtime 做端到端试验。
6. **建立 Replay 和删除测试。** 验证旧规则撤销后不再被召回，知识源更新后旧版本不会继续冒充现行版本，用户删除资料后派生索引也同步清理。

如果个人资料只在一台机器上使用，SQLite 和本地文件目录足够作为起点。跨设备或多个 Runtime 并发访问时，再考虑把 Store 放到独立服务；是否需要 PostgreSQL、向量数据库或图数据库，应由并发、检索质量和关系查询的实测结果决定，而不是在第一天就引入。

不微调的方案也有边界。模型能力仍由底座决定；没有被检索到的规则不会自动生效；上下文预算有限，复杂偏好可能被压缩；模型版本变化也可能改变指令遵循表现。对必须严格执行的要求，应该将其转成可测试的代码规则或工具权限，而不是寄希望于 Prompt 永远有效。个人化系统可以降低重复解释的成本，但不能取代模型评测和业务控制。

这一实现路径可以与 [Agent Memory 架构文章](/blog/agent-memory-architecture-2026/) 配合阅读：前者侧重个人判断如何进入运行时，后者讨论跨 Runtime 的记忆生命周期与存储边界。

## 9. 什么时候才值得微调模型

如果系统已经积累了足够多高质量 Episode，可以考虑把其中的偏好样本整理成训练数据。对 SFT 来说，可以用经过确认的高质量输入和目标输出训练行为模式；对 DPO 来说，同一上下文下的 chosen/rejected 回答可以形成偏好对。

一条合格的 DPO 样本不应只有“用户选了 A”。它还需要保留当时的任务上下文、候选答案、评价标准以及用户选择的适用条件。否则模型可能学到某种表面风格，却不知道为什么在那个场景下应该选择它。

建议先确认四个条件：

1. 规则在相同 Scope 下重复出现，且经过用户确认。
2. 偏好样本有足够的上下文和明确的 chosen / rejected 差异。
3. 已有独立的时间留出评测集，能够检测微调前后的变化。
4. 数据授权、隐私、删除和模型版本管理已经设计好。

微调不是越多越好。用户的工作方式可能会变化，微调后的权重不会因为用户修改了一条 Profile 就自动撤销旧偏好。频繁变化的内容仍应留在外部记忆和策略层，避免把短期经验固化进模型。

偏好数据本身也可能敏感。2026 年的 [Private Direct Preference Optimization](https://arxiv.org/abs/2608.05040) 研究指出，候选回答之间的相对偏好可能暴露标注者或终端用户的个人信息，并提出针对偏好标签的隐私保护方法。这提醒我们：即使训练文本不含明显个人身份信息，选择记录仍然可能反映个人价值观和工作习惯。训练集应有访问控制、留存期限和删除策略；对于个人助手，优先在本地或受控环境中积累数据，是否上传训练必须有明确授权。

## 10. 自动化边界：学习用户偏好，不等于替用户做所有决定

系统越了解一个人的工作方式，越容易获得更高的自动化权限。但“它经常猜对”不是放开操作权限的充分理由。

建议把自动化权限与影响范围、可逆性分开管理。低影响且容易撤销的工作，例如整理资料、生成草稿或执行本地只读检查，可以逐步自动化。会修改生产资源、对外发送消息、改变业务状态、影响客户或产生财务后果的动作，应由独立权限层控制；高影响操作需要明确授权。

这也是硬约束与偏好需要分离的原因。个人偏好可以影响排序和推荐，不能覆盖系统安全策略、法律义务和组织授权。用户也应能查看 AI 保存了哪些规则、规则来自哪些案例、何时更新、怎样停用或删除。没有可见性和纠正机制的个性化，迟早会变成难以排查的隐式状态。

## 11. 一个务实的落地顺序

不需要从训练平台开始。先选一个决策频繁、结果可检查、风险可控的领域，例如代码评审、架构方案比较或技术文章审稿。把过去的案例整理成 Episode，明确哪些偏好是用户亲自声明的，哪些只是观察结果。然后建立一份小型规则库，给每条规则标记 Scope、证据和有效状态。

在 Agent Runtime 中增加一个轻量的 Personalization Context Builder：根据当前任务筛选规则和历史案例，再把它们连同来源交给模型。模型只负责生成结构化分析和建议；规则校验、权限判断、执行门禁仍由代码负责。每次用户修改建议时，把反馈存成新 Episode 或候选规则，经过确认后才改变长期策略。

等到这套闭环能稳定工作，再用自己的时间留出集做评估。如果指令和检索已经能满足要求，就没有必要微调。如果同一类判断在大量样本中反复出现、上下文构造仍然不够稳定，再比较 SFT、DPO 或小型专用 Judge 模型。微调的收益必须由任务集证明，而不是靠几次看起来很像用户的回答来证明。

最终需要维护的不是一个不断膨胀的“用户画像”，而是一组有证据、有范围、有版本、可以被用户纠正的判断规则。它们告诉 AI 用户曾经怎样选择、在什么条件下这样选择，以及当前任务是否仍然适用。这样做出来的系统未必会像用户本人一样思考，但它可以在重要工作上更可靠地沿用用户认可的判断方式，同时把不确定和需要人负责的部分留给人。

## 参考资料

### 理论与研究

- Gonzalez, C. & Heidari, H. (2025). [A cognitive approach to human–AI complementarity in dynamic decision-making](https://www.nature.com/articles/s44159-025-00499-x). *Nature Reviews Psychology*.
- Lin, Z. (2026). [Human–AI complementarity needs augmentation, not emulation](https://www.nature.com/articles/s44159-026-00536-3). *Nature Reviews Psychology*.
- Gonzalez, C. (2026). [Reply to “Human–AI complementarity needs augmentation, not emulation”](https://www.nature.com/articles/s44159-026-00537-2). *Nature Reviews Psychology*.
- Garbacea, C. (2026). [Position: Large Language Models Should Learn Personalized Rather Than Aggregated Human Preferences](https://proceedings.mlr.press/v306/garbacea26a.html). *ICML / PMLR 306*.
- Wu et al. (2025). [LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory](https://proceedings.iclr.cc/paper_files/paper/2025/hash/d813d324dbf0598bbdc9c8e79740ed01-Abstract-Conference.html). *ICLR 2025*.
- Guo et al. (2026). [Towards Natural Personalization: Evaluating Long-Horizon Preference Following in Personalized User-LLM Interactions](https://aclanthology.org/2026.findings-emnlp.2378/). *Findings of EMNLP 2026*.
- Zhang et al. (2026). [MemoryCD: Benchmarking Long-Context User Memory of LLM Agents for Lifelong Cross-Domain Personalization](https://aclanthology.org/2026.findings-emnlp.1804/). *Findings of EMNLP 2026*.
- Rafailov et al. (2023). [Direct Preference Optimization: Your Language Model is Secretly a Reward Model](https://proceedings.neurips.cc/paper_files/paper/2023/hash/a85b405ed65c6477a4fe8302b5e06ce7-Abstract-Conference.html). *NeurIPS 2023*.
- Nadăş (2026). [Large language models as judges: recent advances in LLM-based evaluation, critique, preference modeling, and feedback for text and code](https://link.springer.com/article/10.1007/s10462-026-11652-0). *Artificial Intelligence Review*.

### 当前产品实践

- OpenAI. [Memory in ChatGPT](https://help.openai.com/en/articles/8590148-memory-in-chatgpt). 页面核对日期：2026-12-03。功能可用性受套餐、地区和工作区设置影响。
- Anthropic. [Use Claude’s chat search and memory to build on previous context](https://support.claude.com/en/articles/11817273-use-claude-s-chat-search-and-memory-to-build-on-previous-context). 页面核对日期：2026-12-03。新旧记忆体验及组织策略可能有所不同。
- GitHub. [Custom instructions for GitHub Copilot](https://docs.github.com/en/copilot/concepts/prompting-and-context/custom-instructions). 页面核对日期：2026-12-03。
