---
author: SW
pubDatetime: 2026-12-10T08:00:00Z
title: "Unsloth 与本地大模型后训练：Mac、Linux 怎么选 SFT、DPO 和 GRPO"
featured: false
draft: false
tags:
  - AI
  - LLM
  - Fine-tuning
  - Reinforcement Learning
  - Unsloth
  - MLX
  - Apple Silicon
  - Machine Learning
  - AI Architecture
description: "从 Unsloth 出发，比较 MLX-LM、Transformers/PEFT/TRL、LLaMA-Factory、Axolotl 和 MLX RL。区分 SFT、DPO、GRPO，梳理 macOS Apple Silicon 与 Linux/CUDA 的本地训练边界和选型方法。"
---

# Unsloth 与本地大模型后训练：Mac、Linux 怎么选 SFT、DPO 和 GRPO

**研究截止日期：2026 年 12 月 10 日**

## 摘要

本地训练开源大模型，已经不只是 Linux 工作站上的 CUDA 实验。Apple Silicon 可以用 Metal 和 MLX 做小规模微调；Linux 上有成熟得多的 PyTorch、CUDA、PEFT 和强化学习工具链。Unsloth 则从一个加速微调库，扩展成包含 Desktop、Studio 和 Core 的本地模型工具。

但“能在 macOS 安装”不等于“所有训练方法都能在 Mac 上运行”，更不等于和 Linux/NVIDIA 有相同的模型覆盖、算子支持、显存效率和分布式能力。选型时需要分清产品入口、训练算法和硬件后端。

本文会回答几个实际问题：

- Unsloth 现在到底是什么，适合解决哪一类问题？
- SFT、DPO、GRPO 的训练信号有什么区别，什么时候值得用 RL？
- MLX-LM、Transformers + PEFT + TRL、LLaMA-Factory、Axolotl 分别适合什么环境？
- 如果开发环境是 macOS，正式训练环境可能是 Linux，怎样减少两边的重复工作？

先说结论：**Mac 适合本地数据准备、小模型 SFT/LoRA、训练流程开发和部分 RL 实验；Linux + NVIDIA CUDA 仍然是更稳妥的高级微调与 GRPO 主训练环境。** 不必强求两种硬件使用同一个训练引擎，应该统一数据、评估、奖励函数和模型制品接口。

## 1. 先把三个层次分开

讨论本地训练工具时，经常把三个不同问题混在一起：

1. **训练目标（Objective）**：模型要学会什么？例如模仿标准答案、偏好某种回答，或者最大化一个可计算的奖励。
2. **参数更新方法（Adaptation）**：训练时更新所有参数，还是只更新一组 Adapter？例如 Full Fine-tuning、LoRA、QLoRA。
3. **运行后端（Backend）**：训练计算实际落在哪里？例如 Apple Metal/MPS、MLX、NVIDIA CUDA。

它们不是互相替代的选项。SFT 可以使用 LoRA，也可以全量微调；DPO 也可以配合 LoRA；GRPO 同样可以使用 LoRA/QLoRA。MLX 和 CUDA 则是承载计算的后端，不是训练目标。

| 层次 | 常见选项 | 它回答的问题 |
|---|---|---|
| 训练目标 | SFT、DPO、GRPO、PPO | 用什么反馈信号更新模型？ |
| 参数更新 | Full、LoRA、QLoRA | 更新多少参数，内存成本多大？ |
| 计算后端 | MLX/Metal、PyTorch MPS、PyTorch CUDA | 训练算子在哪里执行？ |

例如，“用 MLX 做 LoRA”描述的是后端与参数更新方式；“用 GRPO 训练一个 QLoRA Adapter”描述的是训练目标与参数更新方式。把它们放在同一列比较，会得出错误结论。

## 2. Unsloth：从微调加速库变成了本地模型工作台

[Unsloth](https://github.com/unslothai/unsloth) 最初被广泛使用，是因为它优化了大模型微调过程，特别是 LoRA、QLoRA 和强化学习训练中的显存与计算开销。现在项目的定位已经更宽：官方 README 把它描述为本地运行和训练模型的 Desktop 应用，同时保留面向开发者的 Python Core。

目前可以从三个入口理解它：

| 入口 | 形态 | 适用方式 |
|---|---|---|
| Unsloth Desktop | 桌面应用 | 本地模型运行、管理和训练的交互入口 |
| Unsloth Studio | 本地 Web UI | 通过浏览器操作模型、数据集和训练任务 |
| Unsloth Core | Python 库 | 在 Notebook、脚本和自定义流水线中控制训练 |

这三者不是三个不同的训练算法，而是不同的使用入口。Desktop 和 Studio 让本地模型工作流更容易上手；Core 更适合需要自己控制数据处理、训练参数、评估和自动化的团队。

### 2.1 它能做什么？

Unsloth 当前的能力范围包括：

- **监督微调**：SFT、LoRA、QLoRA 和全参数微调。
- **偏好优化与强化学习**：包括 DPO、GRPO 等训练方法。
- **其他训练任务**：部分模型的预训练、Embedding、语音和扩散模型训练。
- **模型导出**：根据模型和后端支持情况导出 GGUF、FP8、NVFP4 等格式。
- **本地运行与应用集成**：本地模型、OpenAI 兼容 API，以及与常见 Agent/工具工作流的连接。

官方还给出了“最高约 2 倍训练速度、减少约 70% 显存”等性能数字。这些是项目方在特定模型、GPU、序列长度和训练配置下报告的结果，不应当当作所有硬件都能兑现的通用承诺。真正选型时要用自己的模型、Batch Size、Context Length 和训练目标做端到端 Benchmark。

参考：[Unsloth GitHub README](https://github.com/unslothai/unsloth)、[Unsloth 文档](https://unsloth.ai/docs)。

### 2.2 macOS 和 Linux 不是同一条训练路径

Unsloth 当前提供 macOS、Linux 等系统的 Desktop 安装入口，也提供 macOS/Linux 的 Studio 安装方式。但从官方仓库的安装说明看，Core 的高级安装指引主要列出 Linux/WSL 和 Windows。安装入口覆盖某个平台，不意味着 Core 的全部训练能力、优化算子和模型组合都覆盖该平台。

在 Mac 上，模型运行和部分训练路径会使用 MLX。MLX 与 Apple Silicon 的统一内存和 Metal GPU 计算结合得比较紧密；在 Linux 上，主流的高级训练路径仍然围绕 NVIDIA CUDA、PyTorch 及其训练优化组件。

因此，判断 Unsloth 是否适合 Mac，不能只看 Desktop 是否能安装。需要具体确认：

- 目标模型是否被当前 MLX 路径支持；
- 目标训练方法是否在该后端实现；
- LoRA、量化、Optimizer、Attention 等组件是否可用；
- 训练数据、长度和 Batch Size 是否适合机器的统一内存；
- 训练完成后是否能按预期导出和再次加载。

尤其不要把“Unsloth 支持 GRPO”直接理解成“Unsloth 的 GRPO 在任何 Mac、任何模型上都可用”。官方功能列表描述的是整体项目能力，具体平台和模型仍要看对应实现和版本。

## 3. SFT、DPO、GRPO：真正不同的是训练信号

工具对比之前，先确定要解决的问题。否则很容易为了“尝试 RL”而引入一套比任务本身更复杂的系统。

![SFT、DPO 与 GRPO 的训练信号选择](/diagrams/local-llm-post-training/01-training-objectives.svg)

*图 1：训练算法首先由手头的反馈信号决定。[HTML 版图源](/diagrams/local-llm-post-training/01-training-objectives.html)。*

### 3.1 SFT：已经知道什么答案是好的

Supervised Fine-Tuning 使用输入与目标输出作为训练样本。模型根据目标输出计算 Loss，再通过梯度更新参数。

典型数据类似：

~~~json
{"messages":[{"role":"user","content":"分析这段投资研究摘要，列出主要风险。"},{"role":"assistant","content":"主要风险包括……"}]}
~~~

SFT 适合：

- 学习稳定的任务流程和回答结构；
- 让模型掌握特定的表达方式、术语和格式；
- 提高模型对某一类指令的遵循程度；
- 将一个已经验证的任务行为迁移到本地模型。

它不要求从零开始训练模型，也不要求基础模型记住所有企业知识。通常可以先用 LoRA/QLoRA 训练一个 Adapter。

SFT 最大的前提是目标输出本身值得学习。如果训练样本质量差、标准答案存在矛盾，模型只会更稳定地复制这些问题。数据筛选和独立评估比盲目增加训练轮数重要。

### 3.2 DPO：有两个答案，知道哪个更好

Direct Preference Optimization 使用偏好比较数据，典型结构是：

~~~json
{
  "prompt": "解释这项投资策略的主要风险",
  "chosen": "先解释风险来源，再说明可能影响和边界……",
  "rejected": "该策略风险较低，整体值得采用。"
}
~~~

DPO 不要求每条样本都提供唯一标准答案，而是告诉模型：在相同 Prompt 下，chosen 应当比 rejected 更受偏好。

它适合：

- 两种回答都能完成任务，但质量有明显差别；
- 需要调整风格、简洁度、解释深度或拒答倾向；
- 有一批经过审核的偏好对；
- 训练目标难以直接写成一个稳定的数值 Reward。

DPO 通常是离线偏好优化：先准备好 Prompt、chosen 和 rejected，再运行训练。它属于 RLHF 及偏好对齐相关技术路线，但不能简单等同于 PPO 或在线强化学习。它不需要像 GRPO 那样在每个训练步骤中为 Prompt 重新生成一组候选答案。

### 3.3 GRPO：模型生成候选，再由奖励函数判断

Group Relative Policy Optimization 的训练过程更接近强化学习：

1. 从 Prompt 数据集中选取一组输入。
2. 当前 Policy 对每个输入采样多个回答。
3. Reward Function 或 Verifier 给这些回答打分。
4. 在同组回答之间计算相对优势。
5. 使用 Policy Gradient 更新模型，使更高奖励的行为更可能出现。

GRPO 的一个重要特点是可以不使用 PPO 那样独立的 Critic/Value Model，而是利用同组候选回答的奖励来构造相对优势。这并不代表它没有成本：生成候选答案、保留训练所需的 Log Probability、计算 Reference Policy 或 KL 项，以及更新模型，都需要额外的计算和显存。

适合 GRPO 的任务通常有可自动判断的结果，例如：

- 代码生成：运行单元测试，按测试通过情况给分；
- 数学题：验证最终答案是否正确；
- SQL：在隔离数据库中执行查询，检查结果和约束；
- 数据转换：使用 Schema、类型检查和确定性 Validator；
- 有模拟环境的 Agent：按任务完成、约束满足和资源成本计算奖励。

如果 Reward 只能靠一个 LLM 主观打分，必须防范 Reward Hacking：模型可能学会迎合评分器，而不是真正改善任务表现。奖励函数需要对边界条件、负例和投机行为做测试。

### 3.4 PPO 还在，但不一定是第一个选择

PPO 是 RLHF 经典路线之一，通常涉及 Policy、Reference Policy、Reward Model 和 Value/Critic 等组件。它有成熟的研究基础，但训练栈和内存管理更复杂。

如果目标只是让模型在两份人工偏好回答之间学习，DPO 往往更直接。如果有明确的程序化验证器，可以先评估 GRPO。只有当任务的训练机制确实需要 PPO 的价值估计和策略更新设计时，才有必要承担额外复杂度。

### 3.5 一个实用的算法选择顺序

| 你手里有什么 | 优先考虑 | 原因 |
|---|---|---|
| 输入和经过审核的标准答案 | SFT | 有明确监督目标 |
| 同一输入下的优劣回答对 | DPO | 可以直接学习偏好 |
| 可执行的 Reward / Verifier | GRPO | 可以从模型生成的候选中学习 |
| 只有一堆原始业务文档 | 先做 RAG / 数据整理 | 文档本身还不是训练反馈 |
| 没有稳定的评估标准 | 先建设评测集 | 不知道什么是好结果，就无法判断训练是否有效 |

换句话说，训练方法应该由现有反馈决定，而不是由某个框架支持多少种算法决定。

## 4. 本地 Fine-tuning 和 RL 工具怎么比较？

### 4.1 MLX-LM：Mac 上最自然的 SFT/LoRA 起点

[MLX](https://github.com/ml-explore/mlx) 是 Apple 面向 Apple Silicon 的机器学习框架；[MLX-LM](https://github.com/ml-explore/mlx-lm) 则把它应用到语言模型加载、推理和微调。

它的优势是能直接利用 Mac 的统一内存与 Metal 后端，不需要把训练任务强行塞进一套主要为 CUDA 设计的依赖栈。MLX-LM 当前文档支持 LoRA、QLoRA 和全参数微调，并列出了 Llama、Mistral、Qwen2、Gemma、OLMo、MiniCPM 等模型家族。是否支持某个新模型，要以对应版本的模型实现为准。

一个最小训练命令如下：

~~~bash
pip install "mlx-lm[train]"

mlx_lm.lora \
  --model <compatible-model> \
  --train \
  --data ./data \
  --iters 600
~~~

如果模型是量化版本，训练路径会使用 QLoRA；如果要微调完整模型权重，可以指定 full 类型。训练会输出独立 Adapter，后续可以选择继续训练、融合或用于推理。

MLX 的一个变化是：**MLX 本身现在也提供 Linux CUDA 后端**。其安装文档列出了 NVIDIA SM 7.5 及以上、CUDA 12、相应驱动和 glibc 等要求。这让 MLX 不再仅限于 Apple Silicon，但不能据此推断 MLX-LM 的所有功能、模型和训练插件在 CUDA 上都已经达到与 Mac Metal 相同的成熟度。MLX-LM 的项目定位和主要文档仍然以 Apple Silicon 场景为核心。

参考：[MLX-LM LoRA 文档](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md)、[MLX 安装文档](https://github.com/ml-explore/mlx/blob/main/docs/src/install.rst)。

### 4.2 Transformers + PEFT + TRL：控制力最强的通用组合

这不是一个单独的产品，而是 Hugging Face 生态里几个基础组件组合起来的训练栈：

- [Transformers](https://github.com/huggingface/transformers)：模型、Tokenizer、数据和训练基础组件；
- [PEFT](https://github.com/huggingface/peft)：LoRA、QLoRA 等参数高效微调；
- [TRL](https://github.com/huggingface/trl)：SFT、DPO、GRPO、PPO、KTO 等后训练算法。

它的价值在于灵活。训练脚本可以自己定义数据处理、评估、Reward Function 和训练过程，而不是被一个固定的 GUI 工作流限制。

PyTorch 在 Apple Silicon 上提供 MPS 后端，可以执行一部分 GPU 训练操作；Linux 则可以使用 CUDA。跨平台复用模型代码和数据处理代码是可行的，但不要把 MPS 当成 CUDA 的完全等价替代：

- 部分算子尚未实现，可能需要 CPU fallback；
- MPS 的单设备约束与 CUDA 多 GPU/分布式训练不同；
- 量化、Attention 优化和一些 CUDA 专用库不一定支持 MPS；
- TRL 的具体 Trainer 还可能遇到 MPS 特有的兼容问题。

这意味着 Transformers + PEFT + TRL 适合做统一的软件接口和训练实验，但必须针对 MPS 实际跑通训练、保存、恢复、评估和导出，不能只以模型能加载作为验证。

参考：[PyTorch MPS 文档](https://docs.pytorch.org/docs/stable/notes/mps.html)、[Hugging Face Apple Silicon 指南](https://github.com/huggingface/transformers/blob/main/docs/source/en/apple_silicon.md)、[TRL](https://github.com/huggingface/trl)。

### 4.3 LLaMA-Factory：更完整的训练工作台

[LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory) 把大量微调和偏好优化流程组织成 CLI 与 Web UI。它支持多种模型和训练方式，包括：

- SFT、预训练和 Reward Modeling；
- PPO、DPO、KTO、ORPO、SimPO；
- Full Fine-tuning、LoRA、QLoRA。

如果团队希望用较少的自定义代码管理数据集、模板、训练参数和实验任务，它是一个值得考虑的选择。

但它列出的算法支持主要是框架能力清单，不代表每种算法都能在每种设备上运行。Mac 的 MPS 兼容性，尤其是偏好优化和 RL 路径，仍应以具体依赖、模型和训练配置实测。Linux CUDA 是更稳妥的主训练环境。

### 4.4 Axolotl：偏专业训练工程和 Linux 加速环境

[Axolotl](https://github.com/axolotl-ai-cloud/axolotl) 更偏向配置驱动的训练流水线。它支持 Full Fine-tuning、LoRA、QLoRA、DPO、KTO、ORPO、GRPO、Reward Modeling，以及多 GPU / 多节点训练方案。

它的优势是把数据预处理、训练、评估、量化和推理串成可以复用的 YAML 配置。对于 Linux GPU 工作站或训练服务器，这种方式很适合团队维护多组模型和实验配置。

不过，macOS 上能安装 Python 包不代表它就具备 Metal 训练支持。Axolotl 的硬件优化和依赖生态主要围绕 NVIDIA/AMD GPU 训练环境。若目标是 Mac 原生 GPU 微调，MLX-LM 往往更直接。

参考：[Axolotl 文档](https://docs.axolotl.ai/)。

### 4.5 mlxrl：Apple Silicon 上值得观察的本地 GRPO 项目

对于 Mac，本地强化学习曾经明显缺少一个专门路线。[mlxrl](https://github.com/inductiveML/mlxrl) 是一个值得关注的新项目：它基于 MLX 和 MLX-LM，在 Apple Silicon 上做单进程、on-policy 的 LLM RL 训练。

当前项目能力包括 GRPO 家族、RLOO、多轮 GiGPO 和 QLoRA；也明确说明了它的范围：

- 面向 Apple Silicon，不提供 CUDA 或 PyTorch fallback；
- 不提供分布式训练；
- 不把自己定位成通用 RL 框架；
- DPO、ORPO 和 PPO 不在项目目标内；
- 仍处于 pre-1.0 阶段，API 和配置仍可能变化。

这很重要：Mac 上并不是完全不能做 GRPO。但更准确的表述是，已经出现了针对 Apple Silicon 的专门实现，适合实验和研究，不应该被误读成成熟的通用 RL 平台。

参考：[mlxrl README](https://github.com/inductiveML/mlxrl)。

## 5. 工具能力与平台边界

下面的表格强调“适合在哪个平台用”，而不是简单地统计仓库是否能安装。

| 工具 | macOS / Apple Silicon | Linux / NVIDIA CUDA | 更适合的工作 |
|---|---|---|---|
| Unsloth | Desktop/Studio 可用；训练路径需按 MLX 和模型确认 | 主要训练路径较成熟 | 一体化本地模型、微调和 RL 工作流 |
| MLX-LM | 原生 Metal，LoRA/QLoRA/Full | MLX 有 CUDA 后端，但 MLX-LM 功能需逐项验证 | Mac 本地 SFT / LoRA |
| Transformers + PEFT + TRL | PyTorch MPS，需验证算子和 Trainer | CUDA 生态最完整 | 自定义训练和统一算法接口 |
| LLaMA-Factory | MPS 可用性依赖具体组件 | CUDA 训练工作流 | GUI/CLI 管理多种微调目标 |
| Axolotl | 不是 Metal 优先路径 | 多 GPU、复杂训练配置 | Linux 专业训练流水线 |
| mlxrl | Apple Silicon 本地 GRPO 实验 | 不适用 | Mac 上可验证的 on-policy RL 研究 |

![Mac 与 Linux 的本地后训练分工](/diagrams/local-llm-post-training/02-platform-training-paths.svg)

*图 2：统一训练数据与评估资产，计算后端按硬件分开。[HTML 版图源](/diagrams/local-llm-post-training/02-platform-training-paths.html)。*

这张表有意不写“支持/不支持”的绝对判断。开源训练框架的支持范围不仅与操作系统有关，也与模型架构、Tokenizer、量化格式、Attention 实现、Optimizer、训练算法和具体依赖版本相关。一个模型能在某个平台上推理，不代表它能在那里完成训练；能完成一次小 Batch 的前向和反向，也不代表整套 DPO/GRPO 流程都能正常运行。

## 6. macOS 和 Linux 如何搭配，而不是强行统一？

如果开发机器是 Apple Silicon，正式训练或长时间运行实验时又可以使用 Linux NVIDIA 工作站，推荐的做法不是要求同一个框架在两边提供完全一样的体验，而是让两边遵守同一份数据和模型制品合同。

### 6.1 Mac：把它作为本地开发与小规模训练环境

Mac 适合承担：

- 数据清洗、样本生成和数据质量检查；
- 小模型的 SFT、LoRA/QLoRA；
- Prompt、Chat Template 和训练脚本开发；
- Reward Function、Verifier 和评估集的本地调试；
- 小规模 GRPO 实验，尤其是可以确定性打分的任务。

对于 SFT，优先看 MLX-LM 能否支持目标模型。对于基于 MPS 的 PyTorch 训练，先验证目标 Trainer 与算子。对于 GRPO，可以评估 mlxrl 的适用范围，但要接受它目前是实验性、小规模和单机路线。

### 6.2 Linux + NVIDIA：承担更复杂的正式训练

如果任务涉及更大的模型、长 Context、多组 Rollout、较高并发的生成、复杂的 Reward Model 或多 GPU 训练，Linux + CUDA 更适合作为训练主环境。

可以有两种主要选择：

- 想要较少样板代码，并使用 Unsloth 的优化路径：从 Unsloth Core / Studio 开始。
- 想要完全控制训练过程、Reward Function、评估与模型结构：使用 Transformers + PEFT + TRL。
- 想要配置化的成套流程：比较 Axolotl 与 LLaMA-Factory。

不要为了统一而限制 Linux 训练环境使用更合适的 CUDA 优化。真正应该统一的是实验定义、输入数据、评估规则和产物格式。

### 6.3 统一数据和训练产物的接口

建议让两端共享这些内容：

| 共享资产 | 约束 |
|---|---|
| 数据集 | 版本化 JSONL / Parquet，明确字段含义和来源 |
| Chat Template | 与基础模型版本绑定，不在不同环境中隐式切换 |
| 训练配置 | 记录 Objective、Adapter 方法、Rank、学习率、Batch、Context Length |
| Evaluation | 固定测试集、指标、基线和回归门槛 |
| Reward / Verifier | 独立版本化，包含正例、负例和边界测试 |
| Model Artifact | 基础模型 Revision、Adapter、Tokenizer、依赖版本和训练日志 |

一个训练任务结束后，至少要能回答：基于哪一个模型 Revision？用了哪一版数据和模板？训练了哪些参数？验证集是否改善？通用能力有没有回退？Adapter 能否在目标推理引擎加载？

如果这些信息没有留下来，换一台机器、换一个框架后就很难复现实验结果。

## 7. 把训练放到企业 Agent 架构里看

训练出来的模型不是企业知识库，也不是权限系统。对于金融服务、研究分析或投资管理类 Agent，这个边界尤其重要。

可以把模型定制与外部业务系统分成四类职责：

| 需求 | 优先机制 | 不要交给什么 |
|---|---|---|
| 最新持仓、价格、客户和产品事实 | 数据平台、RAG、业务 API | 不应依赖模型参数记忆 |
| 用户和账户可访问哪些数据 | Data Entitlement、Policy Service | 不应依赖 Prompt 或微调来限制 |
| 分析报告的结构、术语和表达风格 | SFT / LoRA | 不必每次都用 RL |
| 两种可接受输出之间的偏好 | DPO | 不需要伪造在线环境 |
| 有确定性验证器的任务行为 | GRPO / Reward Optimization | 不应只用一个未经验证的 LLM Judge |

例如，一个 Investment Research Agent 可以通过 SFT 学习研究报告的组织方式，通过 DPO 学习更清楚的风险解释方式；对能运行测试的 SQL、代码和数据转换任务，可以探索 GRPO。

但基金持仓、客户风险等级、交易限制和访问授权必须从受控系统实时获取。即使模型已经学习了某套业务流程，也不代表它有权访问或执行某项业务操作。微调不能替代 RAG、Semantic Layer、Policy Engine 和审计证据。

### 7.1 训练不是知识更新的默认办法

当模型对某个新业务事实回答错误时，先判断错误来自哪里：

- 如果事实没有被模型看到，增加检索或工具调用；
- 如果业务定义不清楚，完善语义定义和数据契约；
- 如果模型读到了材料但不会按要求完成任务，再考虑 SFT；
- 如果模型能完成任务但输出质量存在稳定偏好差异，考虑 DPO；
- 如果结果能被独立验证，而且需要通过试错优化行为，再考虑 GRPO。

训练应该解决模型行为层的问题，而不是把所有上游数据和治理问题都变成参数优化问题。

## 8. 一个小型本地实验应该怎样开始？

不建议第一天就搭建完整的 GRPO Pipeline。一个可复现的本地实验可以按下面顺序进行：

**第一步：固定基线。** 选定一个支持的开源模型，保存模型 Revision、Tokenizer、Chat Template 和推理配置。用固定评测集记录未微调模型的回答质量、结构准确率、延迟和资源消耗。

**第二步：做 SFT Adapter。** 选取经过审核的目标样本，先用 LoRA 做小规模训练。留出独立验证集和回归集，不要用训练样本本身证明效果。

**第三步：比较偏好优化是否有必要。** 如果 SFT 后模型已经能完成任务，只是回答在几个质量维度上存在稳定偏差，准备 chosen/rejected 样本，再评估 DPO。没有质量可靠的偏好对，不必为了使用 DPO 而人工制造数据。

**第四步：评估 Reward 是否足够可靠。** 如果任务存在自动验证器，先单独测试 Reward Function：标准答案能否通过？明显错误能否拒绝？边界输入是否会让评分器被钻空子？不同长度、格式和表达方式是否被公平对待？

**第五步：再做 GRPO。** 先用小模型、少量 Prompt 和较少候选数验证完整的 rollout → reward → advantage → update 流程。确认奖励确实与真实任务成功率相关之后，再增加规模。

一个简化的奖励函数示意：

~~~python
def reward_sql(result, expected, constraints):
    if not result.executed:
        return -1.0
    if not result.schema_valid:
        return -0.5
    if not constraints.all_satisfied(result):
        return -0.5
    return 1.0 if result.rows == expected.rows else -0.2
~~~

这只是说明 Reward 可以来自确定性业务规则，不是一个可以直接用于所有 SQL 任务的通用评分器。生产训练中还需要处理等价结果、排序、浮点误差、权限隔离、超时和资源消耗。

## 9. 最终选型建议

如果只保留一条最容易落地的路线：

| 环境 | 第一选择 | 第二选择 |
|---|---|---|
| macOS，目标是 SFT/LoRA | MLX-LM | Transformers + PEFT（MPS，需验证） |
| macOS，目标是 RL 实验 | mlxrl（GRPO 范围内） | TRL + MPS（先做兼容性验证） |
| Linux + NVIDIA，目标是高效微调 | Unsloth | Transformers + PEFT |
| Linux + NVIDIA，目标是 DPO/GRPO | TRL 或 Unsloth | Axolotl |
| 团队需要 GUI 管理训练配置 | LLaMA-Factory | Unsloth Studio |

我的判断是：

1. **Unsloth 值得试，但不要把它当成唯一训练框架。** 它的一体化体验有价值，Core 也适合自动化；实际训练能力依然要按平台、模型和算法验证。
2. **Mac 原生训练优先研究 MLX。** MLX-LM 是当前更直接的 SFT/LoRA 路线，mlxrl 则提供了值得跟踪的 GRPO 实验路径。
3. **Linux CUDA 负责复杂训练。** 对多 GPU、长时间 Rollout、复杂模型和高强度 RL，选择成熟 CUDA 生态通常比坚持跨平台完全一致更合理。
4. **统一实验资产，不强求统一执行引擎。** 数据集、Chat Template、评估集、Reward、模型 Revision、Adapter 和训练元数据应当跨平台复用。

## 参考资料与项目

### Unsloth

1. [Unsloth GitHub Repository](https://github.com/unslothai/unsloth) — Desktop、Studio、Core 与当前训练能力。
2. [Unsloth Documentation](https://unsloth.ai/docs) — Fine-tuning、GRPO、DPO、模型导出及安装指南。

### Apple Silicon / MLX

3. [Apple MLX](https://github.com/ml-explore/mlx) — Apple Silicon 机器学习框架。
4. [MLX-LM](https://github.com/ml-explore/mlx-lm) — 本地 LLM 推理与微调。
5. [MLX-LM LoRA / QLoRA Guide](https://github.com/ml-explore/mlx-lm/blob/main/mlx_lm/LORA.md) — LoRA、QLoRA 和 Full Fine-tuning。
6. [MLX Installation](https://github.com/ml-explore/mlx/blob/main/docs/src/install.rst) — macOS Metal、Linux CUDA 和 CPU 安装条件。
7. [mlxrl](https://github.com/inductiveML/mlxrl) — Apple Silicon 的 GRPO-family / on-policy RL 实验。

### PyTorch / Hugging Face

8. [Transformers](https://github.com/huggingface/transformers) — 模型与训练基础组件。
9. [PEFT](https://github.com/huggingface/peft) — LoRA 等参数高效微调方法。
10. [TRL](https://github.com/huggingface/trl) — SFT、DPO、GRPO、PPO 和其他后训练算法。
11. [PyTorch MPS Backend](https://docs.pytorch.org/docs/stable/notes/mps.html) — Apple Silicon GPU 后端。
12. [Transformers on Apple Silicon](https://github.com/huggingface/transformers/blob/main/docs/source/en/apple_silicon.md) — MPS 运行限制与使用说明。

### 其他训练工作台

13. [LLaMA-Factory](https://github.com/hiyouga/LLaMA-Factory) — 多模型微调、DPO/PPO 等偏好训练及 Web UI。
14. [Axolotl](https://github.com/axolotl-ai-cloud/axolotl) — 配置驱动的 SFT、偏好优化、GRPO 和分布式训练。

---

*资料核对截止日期：2026 年 12 月 10 日。开源项目的模型支持、平台后端、依赖和训练算法变化很快。表格反映的是项目文档和仓库当前公开能力，不代表所有模型、算法和硬件组合均已经验证。正式采用前，应使用目标模型和真实数据完成从训练、保存、恢复、评估到推理加载的端到端测试。*
