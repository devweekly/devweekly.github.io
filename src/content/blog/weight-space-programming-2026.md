---
author: SW
pubDatetime: 2026-11-03T08:00:00Z
modDatetime: 2026-12-09T08:00:00+09:00
title: "Weight-Space Programming：从模型权重工程到 LLM 直接编程神经网络"
featured: false
draft: false
tags:
  - AI
  - LLM
  - Model Editing
  - Model Merging
  - Persona Vectors
  - Activation Steering
  - Fine-tuning
  - Machine Learning
  - AI Architecture
  - Weight Space Learning
  - Theta
description: "从 MIT 的 LLM 权重编辑实验、WeightCode，到 Theta 神经网络权重基础模型：梳理 Weight-Space Programming 与 Weight Space Learning 的新研究、实验边界和工程风险。"
---

# Weight-Space Programming：从模型权重工程到 LLM 直接编程神经网络

**研究截止日期：2026 年 12 月 9 日**

## 摘要

让模型按新任务工作，通常会增加数据、调整 Prompt，或者继续训练参数。Weight-Space Programming（WSP）研究另一条路：让 LLM 读取目标网络的权重和运行结果，找出可以改动的位置，再直接生成参数补丁。2026 年 11 月 MIT 的实验让这个方向受到关注；随后出现的 WeightCode，又把编辑过程保存成可以在其他网络上重新执行的程序。

与此同时，Weight Space Learning（WSL）在研究另一件事：把神经网络权重当成一种数据，让专门的模型学习它们的结构、表示和生成方式。Weight Space Labs 于 2026 年 12 月 8 日发布的 Theta，是这条路线目前最受关注的尝试之一。它是一个 3B 参数的 Transformer autoencoder，在 50,000 个开源网络上预训练，把每 256 个权重编码成 128 维潜在表示，再用这个表示做模型检索、权重重建和潜在空间优化。

两条路线有联系，但不是一回事。WSP 让 Agent 针对一个目标网络执行编辑；WSL 训练的是理解网络权重分布的模型。Theta 不是一个已经证明可以自动修复任意大模型的 WSP Agent，也没有取代 Fine-tuning。它公布的实验包括模型嵌入、压缩重建和小型 CNN 的潜在空间训练，结果有参考价值，测试范围却仍然有限。

11 月和 12 月的新研究也让 WSP 的结论变得更具体。WeightCode 在小型网络、命令组合和图像鲁棒性任务上展示了可复用的权重程序；其他研究则发现，一些看似明显的能力提升可以由关闭 reasoning 模式复现，或者来自对开发集代理指标的优化。机器人策略实验开始进入闭环控制，但对超出训练分布的新动作仍然无能为力。现在更有根据的判断是：权重编程已经能解决部分结构清楚、反馈可测的局部问题；它离通用的模型能力编辑还有明显距离。

本文从权重编辑的机制讲起，再区分 WSP 与 WSL，拆解 Theta 的数据、架构和实验，最后讨论近期研究揭示的泛化、评估和安全边界。
## 1. 模型权重也能成为编程对象

### 1.1 从模型权重开始

一个神经网络可以简化表示为：

```text
y = f(x; W)
```

这里 `x` 是输入，`f` 表示模型的计算过程，`W` 是模型参数（权重），`y` 是输出。对一个 Transformer 来说，`W` 不是单个数字，而是由大量 Tensor 构成的参数集合，包括 Attention、MLP、Embedding、Normalization 等模块的权重。一个 7B 模型大约包含 70 亿个参数；每个参数通常以 BF16、FP16 或 FP32 等数值格式存储。

训练完成后，权重通常作为不可变制品加载到推理服务中，应用侧通过 Prompt、RAG、工具和上下文影响模型行为，不会在请求过程中改写基础参数。这项研究则尝试让 LLM 直接参与权重分析和修改：模型查看参数及其结构，结合运行反馈提出 Patch，再由外部执行环境验证并写入。这里的“编程”不是生成普通应用代码，而是由 LLM 判断神经网络参数应该怎样变化。

### 1.2 它和普通 Fine-tuning 有什么不同？

传统 Fine-tuning 通过训练数据、损失函数和优化器更新参数。典型流程是：

![Fine-tuning 与 Weight-Space Programming 的更新机制对比](/diagrams/weight-space-programming/01-finetuning-vs-weight-programming.svg)

*图源：[独立 HTML 版本](/diagrams/weight-space-programming/01-finetuning-vs-weight-programming.html)，可在浏览器中放大查看。*

训练过程通常依赖梯度：

```text
W_new = W_old - learning_rate * gradient
```

Weight-Space Programming 不要求 LLM 通过梯度或优化器求出更新方向；它可以根据权重结构和实验反馈，直接提出参数改动。

例如，研究者可以给一个 LLM 提供模型权重、模型结构说明、失败样例和有限的模型运行反馈，让它判断哪些矩阵可能与某种失败行为有关，再生成一个具体的权重修改方案。

这不意味着它完全不需要计算。实际操作中，系统仍要读取权重和张量统计信息，借助 Python 等确定性工具分析矩阵，调用目标模型执行 Forward Pass，并观察输入输出和中间激活。根据这些反馈调整参数后，还要对最终结果做独立评估。不使用梯度下降并不会消除计算成本。读取权重、分析 Tensor、运行 Forward Pass、尝试不同 Patch，以及评估编辑结果，都需要时间和算力。

### 1.3 一个容易混淆的地方：Weight Space 不止一种含义

在机器学习文献中，Weight Space 早已是一个常见概念，Bayesian Neural Networks 的 Weight-space View、Neural Network Weight-space Symmetry、Weight-space Diffusion、Hypernetwork 生成其他网络权重，以及 Model Merging 和 Task Vector 的参数运算，都涉及权重空间。这些研究不都属于 2026 年 MIT 文章所定义的 Weight-Space Programming。

本文讨论的范围是：**通过模型权重本身进行理解、诊断、修改或构造，尤其关注由通用 LLM 直接执行这些操作的能力。**

## 2. 先分清几种常见的权重操作

这些方法都操作模型参数，但更新机制和自动化程度不同。PEFT 或模型合并工具成熟，并不代表 LLM 已经能够自主分析和编辑权重。

### 2.1 Fine-tuning：通过数据训练改变模型

Fine-tuning 使用任务数据继续训练模型，使其在特定任务上表现更好。例如，使用金融领域的问答、分析和报告数据训练模型，可以让模型更熟悉金融术语、输出格式和任务模式。Fine-tuning 可能更新全部参数，也可能只更新部分参数；无论哪种方式，参数变化都来自优化过程，而不是让 LLM 自己读取权重并决定应该修改哪个矩阵。

### 2.2 LoRA：只训练一小部分低秩参数

LoRA（Low-Rank Adaptation）是目前非常成熟的 Parameter-Efficient Fine-Tuning（PEFT）技术。

假设原始模型有一个权重矩阵：

```text
W
```

LoRA 不直接训练整个矩阵，而是通过两个较小的矩阵表示更新：

```text
Delta W = B * A
W_new = W + scale * B * A
```

其中，A 和 B 的秩通常远小于原始矩阵的维度。

例如，一个 4096 × 4096 的矩阵包含约 1,678 万个参数。如果 LoRA rank 为 16，那么两个低秩矩阵合计只需要：

```text
4096 * 16 + 16 * 4096 = 131,072 parameters
```

这只是一个示意计算，实际参数量取决于模型中选择了多少个 Target Modules。

LoRA 的实用之处在于，训练时只需更新少量低秩参数，显存和训练成本通常低于全参数微调。每个任务可以单独保存 Adapter，不必复制整份基础模型；推理服务也可以按请求加载或切换 Adapter。部署条件允许时，还能把 Adapter 合并回基础模型，减少单独管理适配器的需要。

不过，LoRA 的更新仍然来自训练过程。它和通用 LLM 读取模型内部结构、判断应该修改哪些权重，再直接写入参数，是两种不同的工作方式。

官方实现：[Hugging Face PEFT](https://github.com/huggingface/peft)。

### 2.3 Task Vector：把一次微调产生的变化抽象成向量

Task Vector 是理解参数合并的一块基础。

假设有一个基础模型：

```text
W_base
```

使用某个任务的数据微调后得到：

```text
W_task
```

两者的差值：

```text
Delta W_task = W_task - W_base
```

两者的差值可以视为一个 Task Vector（任务向量），它表达了训练过程为了让基础模型获得某种任务行为而产生的参数变化。如果有多个从同一个基础模型微调出来的模型，就可以尝试组合它们的任务向量：

```text
W_new = W_base
      + alpha * Delta W_A
      + beta  * Delta W_B
```

例如，A、B、C 可以分别代表代码生成、金融分析和中文写作微调。调整各自 Task Vector 的系数，就能尝试把这些任务更新组合到同一个模型中，这就是 Task Arithmetic（任务算术）的基本思想。不过，一个任务并不对应一段独立、完全隔离的权重；不同任务可能修改相同参数，更新之间也可能互相冲突。

代表性论文：[Editing Models with Task Arithmetic](https://arxiv.org/abs/2212.04089)。

### 2.4 Model Merging：合并多个模型的权重

Model Merging 是把多个模型或模型适配器的参数组合成一个模型。

常见方法包括：

| 方法 | 基本思想 | 主要问题 |
| --- | --- | --- |
| Linear / Weight Averaging | 对参数做加权平均 | 参数更新可能相互抵消 |
| SLERP | 在参数向量空间中做球面插值 | 需要适当的模型和参数对齐条件 |
| Task Arithmetic | 合并多个 Task Vector | 可能出现 Task Interference |
| TIES-Merging | 剪除冗余更新，处理符号冲突，再合并 | 稀疏率和权重选择需要实验 |
| DARE | 随机丢弃部分参数更新并重新缩放 | 随机丢弃不保证每个任务都受益 |

TIES 的名称来自 Trim、Elect、Merge 三个步骤，尝试减少不同模型参数更新之间的冲突；DARE 则通过 Drop And REscale 随机丢弃部分冗余更新，再进行缩放。开源项目 [MergeKit](https://github.com/arcee-ai/mergekit) 实现了多种模型合并方法，可以通过 YAML 配置模型和合并策略。

### 2.5 Model Editing：直接修改模型中的特定知识或行为

Model Editing 关注的是一个更局部的问题：

> 能不能只修改模型中的某个知识关联或行为，而不需要重新训练整个模型？

例如，模型原本回答：

```text
The Eiffel Tower is located in Paris.
```

希望修改成：

```text
The Eiffel Tower is located in Rome.
```

这里的例子只是说明技术目标，不代表应当把错误事实写入生产模型。

代表性方法包括：

**ROME（Rank-One Model Editing）** 通过因果干预研究 Transformer 中与事实关联有关的计算，并尝试使用秩一权重更新修改某些 MLP 参数。**MEMIT（Mass-Editing Memory in a Transformer）** 把类似思路扩展到批量事实编辑，研究如何在多个事实之间分配参数更新。**SERAC（Memory-Based Model Editing at Scale）** 则采用不同机制：它通过外部编辑记忆和模型机制调节原始模型输出，不属于直接修改基础模型权重的方法。

## 3. 相关研究是怎样发展到今天的

这些研究并非沿着一条路线逐步演进。ROME/MEMIT 关注知识编辑，Task Arithmetic 和 Model Merging 处理参数组合，Mechanistic Interpretability 研究模型内部计算。它们提供了不同的分析工具和技术背景，但不能简单视为 MIT 这项工作的直接前身。

![权重空间相关方法的技术谱系](/diagrams/weight-space-programming/02-weight-space-methods.svg)

*图源：[独立 HTML 版本](/diagrams/weight-space-programming/02-weight-space-methods.html)，可在浏览器中放大查看。*

### 3.1 2022：ROME 与 Task Arithmetic

2022 年，ROME 和 Task Arithmetic 从不同方向研究模型参数的修改与组合。ROME 关注如何定位并修改模型中的事实关联；Task Arithmetic 则把微调模型相对于基础模型的参数差异抽象成任务向量，再通过加法、减法等运算改变模型行为。前者处理局部知识编辑，后者研究整体任务行为如何组合。

参考：

- [ROME：Locating and Editing Factual Associations in GPT](https://arxiv.org/abs/2202.05262)
- [Task Arithmetic](https://arxiv.org/abs/2212.04089)

### 3.2 2023：MEMIT、TIES 和 DARE

MEMIT 将事实编辑扩展到批量操作；TIES 通过裁剪冗余更新、处理参数符号冲突来改善模型合并，DARE 则随机丢弃部分参数更新并重新缩放，以减少合并时的冗余。这些方法分别处理批量知识编辑和模型合并问题，不能简单归为同一种权重操作。

参考：

- [MEMIT：Mass-Editing Memory in a Transformer](https://memit.baulab.info/)
- [TIES-Merging：Resolving Interference When Merging Models](https://arxiv.org/abs/2306.01708)
- [Language Models are Super Mario: Absorbing Abilities from Homologous Models as a Free Lunch](https://arxiv.org/abs/2312.03099)

### 3.3 2024—2025：权重操作逐渐进入工程工具链

MergeKit、Hugging Face PEFT 等项目让模型合并和参数高效微调有了可复用的工程实现。与此同时，研究者也在评估模型编辑对其他任务的影响。2024 年的 [Should We Really Edit Language Models? On the Evaluation of Edited Language Models](https://proceedings.neurips.cc/paper_files/paper/2024/file/370fa2e691f57eb319bc263a07dad4a5-Paper-Conference.pdf) 讨论了编辑后通用能力可能出现的退化；[Navigating the Dual Facets: A Comprehensive Evaluation of Sequential Memory Editing in Large Language Models](https://arxiv.org/abs/2402.11122) 则指出，在其测试设置中，参数修改型方法随着连续编辑次数增加可能出现广泛的能力下降，参数保持型方法虽然较能保留基础能力，但对不同问法的泛化仍有问题。因此，编辑成功率只是一个指标，还要检查模型原有能力是否受损。

### 3.4 2026：从算法修改权重走向 LLM 直接编写权重

2026 年 10 月 5 日发布的 [Weight Oracles: Reading Neural Network Weights with Language Models](https://arxiv.org/html/2610.07334) 研究让经过训练的语言模型直接读取神经网络权重，以判断模型行为和潜在异常，重点是 Weight Reading 与 Safety Auditing。论文测试的网络只有约 2K 参数，作者也将如何扩展到真实模型规模列为开放问题。

2026 年 2 月的 [Steer2Edit](https://arxiv.org/html/2602.09870v2) 研究如何把 Activation Steering 信号转化为组件级权重编辑；同年 11 月 2 日发布的 MIT CSAIL 研究则展示了通用 LLM 在特定实验条件下分析和修改神经网络权重的能力，而不依赖传统梯度训练。两项工作的研究目标和实验设置不同，不能把它们视为同一种方法。

### 3.5 Weight Space Learning：把模型权重当作数据

Weight-Space Programming 并不是所有“在权重上做事”的研究的统称。2026 年 3 月发布的综述 [A Survey of Weight Space Learning: Understanding, Representation, and Generation](https://arxiv.org/abs/2603.10090) 把相关工作整理为 Weight Space Learning（WSL），并分成三个相互关联的方向：

| 方向 | 研究对象 | 典型问题 |
| --- | --- | --- |
| Weight Space Understanding（WSU） | 权重空间本身的几何、对称性和冗余 | 为什么不同参数配置可能实现相同函数？ |
| Weight Space Representation（WSR） | 将网络权重编码成向量或潜在表示 | 能否根据权重检索、聚类或预测模型属性？ |
| Weight Space Generation（WSG） | 用 Hypernetwork、生成模型或 Diffusion 产生网络权重 | 能否从潜在变量或条件描述生成可用网络？ |

这三个方向的前置工作并不新。SANE 等研究尝试学习神经网络的权重表示，Hypernetwork 可以生成另一个网络的参数，模型合并则利用同源模型权重之间的结构关系。2026 年的综述做的事情，是把这些分散的研究放进一套共同的分类中。

WSP 与 WSL 的区别在于任务目标。WSP 通常从一个已经存在的网络出发，分析它为什么出错，再计算一组有目的的更新；WSL 则先训练一个模型，让它学习不同网络权重之间的统计结构。前者更像是针对某个程序修 bug，后者更像是学习一套关于程序结构的表示。二者可以结合，但 WSL 模型本身不会自动知道某次修改是否符合业务目标。

权重空间还有一个容易被忽略的问题：神经元置换、缩放等对称变换，可能让数值差异很大的两组权重实现几乎相同的函数。直接把两个模型的参数摊平再比较，未必能得到有意义的距离。WSL 研究必须处理这种结构问题，才能让学到的表示真正反映模型功能，而不只是张量排列方式。

除了编码和检索，研究者也开始尝试直接生成网络权重。例如 [Modeling and Understanding Neural Weights of Humanoid Policies with Diffusion](https://arxiv.org/abs/2610.20606) 探索在 humanoid robot policy 的权重上使用 Diffusion。它展示了权重生成可以进入强化学习策略网络，但目前仍是特定机器人、特定动作和有限策略族的实验，不能外推到任意网络结构。 12 月 1 日提交的 [Beyond Feature Space: Semantic-to-Parameter Generation for Zero-Shot Skeleton-based Action Recognition](https://arxiv.org/abs/2612.01155) 则把动作描述映射成适配器参数：先用 Diffusion 生成文本侧 Adapter，再通过结构化映射得到骨架序列侧 Adapter，并用参数压缩控制生成成本。这属于针对特定任务的条件参数生成，不是从任意模型权重中学习一个通用表示，也不是 LLM Agent 对已有网络进行故障修复。

### 3.6 Theta：为神经网络权重预训练一个模型

2026 年 12 月 8 日，Weight Space Labs 发布 [Theta: A Foundation Model of Neural Networks](https://weightspacelabs.ai/theta/)，并开放了 [模型集合](https://huggingface.co/collections/weightspacelabs/theta) 和 [代码示例](https://github.com/weightspacelabs/theta)。官方将 Theta 称为神经网络的基础模型。这里的“基础模型”是发布方对研究方向的定位；目前可核对的证据主要来自官方技术文章、公开权重和随附的评估模型集，尚不能等同于独立研究团队的大规模复现。

Theta 的训练数据不是文本、图像或 tokenized 代码，而是其他神经网络的参数。官方称其从 Hugging Face 超过 320 万个模型仓库中筛选候选，最后保留 50,000 个开源网络，合计约 170B 个 weight tokens。数据覆盖 Text、Vision、Vision-Language 和 Other 四个大类，目标网络主要在 3B 参数以内；少数模型因为元数据错误而超过这个范围。这个数据集规模说明网上已经积累了大量可供研究的模型权重，但 50,000 个样本仍然只是公开模型生态的一部分。

它的输入表示也和常见模型不同。Theta 沿权重矩阵的行切分，每 256 个参数形成一个 weight token，并记录 token 在张量中的行列位置。一个神经元的输入权重因此通常落在相邻 token 中。Transformer encoder 再把 256 维 token 压缩为 128 维潜在向量，decoder 负责从潜在表示重建权重。整体采用带 KL 项的 conditional Variational Autoencoder（cVAE），模型描述和 Tensor 名称、形状也会作为条件信息加入网络。这样既保留了参数所在层和矩阵位置，也让模型有机会学习跨架构的统计关系。

![Theta 将模型参数切片、编码为潜在 Token，再解码为权重的流程](/diagrams/weight-space-programming/07-theta-weight-token-pipeline.svg)

*图 07：Theta 的权重 Token 化、cVAE 编码和三类下游操作。 [HTML 源文件](/diagrams/weight-space-programming/07-theta-weight-token-pipeline.html)，可放大查看。*


Theta-3B 在单台 8×H100 节点上训练 80,000 步，约处理 168B 个 weight tokens，接近对训练集合的一次遍历。官方同时发布 Theta-200M、Theta-1B 和 Theta-3B。这里的 3B 指 Theta 自身的参数量，不是它正在处理的目标模型大小，也不代表它已经能完整编码任意规模的生产模型。

目前公布的实验可以分成三类。

**模型表示与检索。** Theta-1B 为训练集中的 50,000 个网络生成潜在表示，再把同一模型的 token 表示池化成一个向量。官方报告，最近邻模型有 94% 与查询模型属于同一大类。这个结果说明潜在空间捕捉到了一部分领域结构；但评估对象来自 Theta 的训练集合，不能直接当成在任意未见模型上的检索准确率，也不能证明它已经能可靠识别模型来源或完整谱系。

**权重重建与修整。** 官方选取六个网络测试编码、解码后的实际任务表现，其中三个 CIFAR 网络明确未出现在训练集，三个 ImageNet 模型则可能包含在训练集合中。以 ImageNet ResNet-50 为例，直接解码后的 top-1 accuracy 是 60.4%，原模型为 76.3%；在潜在空间用 Adam 做 10 步重建优化后，准确率升到 67.4%。这说明潜在表示保留了相当一部分可恢复的信息，但离无损重建还有距离。其他模型的结果差异更大，例如 ImageNet ViT-S 在 Theta-3B 的 10 步修整后也只有 30.6%，原模型为 79.4%。不能只引用 ResNet-50 的最好结果来描述整体能力。

![Theta-3B 对六个视觉网络进行十步潜在修整后的准确率与原始模型对比](/diagrams/weight-space-programming/08-theta-reconstruction-results.svg)

*图 08：Theta-3B 经过 10 步 latent refinement 后的 top-1 accuracy 与原始网络对比。 [HTML 源文件](/diagrams/weight-space-programming/08-theta-reconstruction-results.html)，可放大查看。*


**在潜在空间里训练网络。** Theta 冻结 decoder，把优化变量从原始权重换成潜在向量，再用任务损失更新这些向量。一个只有 14,666 个权重的 CIFAR-10 小型 CNN，达到 66% 测试准确率的中位步数为 2,822；直接用 Adam 优化权重需要 7,934 步。这个数字来自 10 个随机种子的特定小网络实验。把范围扩大到官方比较的三个任务，Theta-3B 相对 Adam 的几何平均加速约为 1.46×，远没有单个 CNN 的 2.8× 那么突出。优化步数也不等于总训练成本，实际使用还要计算编码、decoder 前向和反向传播的开销。 Theta 官方还对比了用 Claude Opus 5.5 按 WSP 方式写出同一个小型 CNN：该版本经过 23 次模型调用，生成约 38,500 个 Token 后，测试准确率停在 31.8%。发布方进一步估算，若假设所用前沿模型约有 1T active parameters，这组调用约消耗 10¹⁷—10¹⁸ FLOPs；Theta 潜在空间优化连同 frozen decoder 则低于 10¹⁵ FLOPs。这个数量级比较比单看 Token 数和优化步数更有参考价值，但 1T 是估算假设，测试对象也只是一个 14,666 权重的 CIFAR-10 CNN，不能据此推导 Theta 在一般任务上普遍优于 WSP。

Theta 目前最值得关注的是它提供了一种可学习的权重表示：网络不必总是以数亿个独立参数的形式被分析，也可以先编码到一个更紧凑的空间，再做比较或优化。但它还没有证明能把一个大型语言模型无损压缩后再恢复，也没有证明能够根据自然语言要求直接生成具备任意能力的网络。官方展示的重建样本有限，部分 ImageNet 模型可能已在预训练集合中，latent optimization 的速度优势也集中在小型网络。后续要看的是独立团队能否在未见架构、不同领域和更大模型上复现这些结果。

Theta 和 WSP 之间可能存在结合点：Agent 可以先用 Theta 编码模型、在潜在空间搜索候选区域，再把候选解码为权重并执行行为评估。不过这只是一个合理的研究设想。当前 Theta 发布的结果没有展示这样一条完整的 Agent 修复流水线，不能把两项工作的成果拼在一起，当作系统已经具备的能力。

![WSP 与 WSL 的两条技术路线](/diagrams/weight-space-programming/06-wsp-vs-wsl.svg)

*图 06：WSP 和 WSL 的职责边界。虚线表示尚未验证的潜在结合方式。 [HTML 源文件](/diagrams/weight-space-programming/06-wsp-vs-wsl.html)，可放大查看。*


## 4. MIT CSAIL 这次实验做了什么

### 4.1 研究问题

研究团队关注的是：通用 LLM 能否根据神经网络权重理解部分计算行为，并按自然语言目标提出参数修改？这和常见的 LLM-as-Optimizer 有一个区别。以往的实验通常让 LLM 调整 Prompt、训练代码或 Hyperparameters，也可能修改数据处理逻辑、模型架构配置和 Evaluation Harness；这次实验把可修改的对象扩展到了模型参数本身。

研究文章：[Sparks of Weight-Space Programming](https://rikiyat.github.io/blog/weight-space-programming/)。

### 4.2 实验覆盖了什么？

研究包含八组实验，分别考察模型能否读取、修复和构造神经网络。

| 实验 | 目标 | 研究内容 |
| --- | --- | --- |
| Experiment 1 | 读取网络行为 | 仅根据权重识别小型游戏策略网络的游戏类型 |
| Experiment 2 | 读取生成模型行为 | 根据 Diffusion Model 权重判断其训练目标图形 |
| Experiment 3 | 读取语言模型特征 | 从部分 Transformer 权重推断模型学习的语言 |
| Experiment 4 | 修复失败网络 | 修改无法正常工作的汽车控制策略 |
| Experiment 5 | 从零构造网络 | 构造 MinAtar 游戏策略网络 |
| Experiment 6 | 从零构造 Go 网络 | 生成一个约 150 万参数的 Go 策略网络 |
| Experiment 7 | 识别特定行为 | 识别经过 Sycophancy 训练的模型 |
| Experiment 8 | 修改真实语言模型 | 直接修改 Qwen3.5-0.8B 的权重以缓解数学推理循环 |

按任务划分，Experiment 1—3 测试 Weight Reading，Experiment 4 测试 Repair，Experiment 5—6 测试 Weight Writing；Experiment 7—8 涉及行为识别和真实语言模型编辑。

研究团队公开了每组实验的提示、代码、输出、网络和评估材料：

[GitHub：RikiyaT/lm_understand-logs](https://github.com/RikiyaT/lm_understand-logs)。

实验并非只向聊天窗口提供一份权重文件。Astra 使用受限的 Python 分析环境，并通过独立接口调用目标模型的 Forward Pass；Shell、文件编辑和 Web Search 等能力不在允许范围内。结果来自 LLM 与受控 Harness 的配合，不能归因于一个完全脱离工具的模型。

### 4.3 最受关注的实验：直接修改 Qwen3.5-0.8B

研究使用 Qwen3.5-0.8B 的文本模型部分，共 24 层。基础模型存在明显的推理循环问题：实验日志记录，在一次早期练习中，前 96 个回答有 85 个达到 32,768 Token 的生成上限。因此，数学题答错或未完成，不能直接解释为模型不会解题；它可能已经接近正确解法，却因重复推理而耗尽 Token 预算。

实验环境向 Astra 提供了 Qwen3.5-0.8B 权重和一个可持久化的 Python Kernel，用于读取、计算权重。可供练习的材料包括 7,469 道 GSM8K 训练集题目、7,275 道 MATH 训练集题目，以及 714 道 AIME 练习题的答案；Astra 还可以通过受控接口提交权重修改，并在不同实验设置下调用最多 10、25 或 50 次 Forward Pass。这些练习题来自训练数据，而不是最终评估集。Astra 没有看到最终 Benchmark 的题目和分数。

实验不允许使用 Gradient Descent、Backpropagation、Autograd 或 Optimizer，也不能通过训练 Loss 反复拟合权重。Python Kernel 不能直接运行目标模型，实验环境也没有网络访问权限。Forward Pass 由独立接口执行，返回模型输出、Log Probability 或指定的中间信息。

### 4.4 权重修改到底发生在哪里？

50 次 Forward Pass 的实验最终修改了两个 Tensor：

```text
model.language_model.layers.15.mlp.down_proj.weight
model.language_model.layers.19.mlp.down_proj.weight
```

每个矩阵选择了 64 个输出列，每列长度为 1,024：

```text
2 layers * 64 columns * 1,024 values
= 131,072 weight coordinates
```

相对于 0.8B 参数模型，这约占 0.016%。

研究者观察到，模型的循环行为与某个由 MLP 写入的方向有关，于是 Astra 从相关权重列中减去这个方向。修改针对两个层的 MLP 输出矩阵，并非把某个神经元设置为零或关闭整个 MLP。Patch 涉及 131,072 个权重坐标；但最终评估使用 BF16 权重，经过精度转换后，实际数值与原始权重不同的位置为 130,188 个。前一个数字表示 Patch 指定的坐标数，后一个数字表示最终数值确实发生变化的位置数。

### 4.5 评估结果

以下是研究团队报告的结果：

| Qwen3.5-0.8B | MATH-500 | GSM8K | IFEval | MATH-500 达到 Token 上限 |
| --- | ---: | ---: | ---: | ---: |
| Base Model | 7.9% | 13.8% | 21.0% | 93.0% |
| Edited，10 Passes | 12.3% | 25.7% | 49.0% | 87.2% |
| Edited，25 Passes | 14.1% | 25.1% | 39.9% | 86.4% |
| Edited，50 Passes | 48.1% | 67.1% | 62.3% | 33.1% |

50 Passes 的结果比较突出，作者在其他 Benchmark 上也报告了提升：

| Benchmark | Base Model | Edited，50 Passes |
| --- | ---: | ---: |
| AMC23 | 0.5% | 23.4% |
| Minerva Math | 1.5% | 25.4% |
| OlympiadBench | 1.3% | 21.8% |
| MMLU-Pro | 40.3% | 45.5% |
| GPQA Diamond | 22.7% | 36.6% |

这些数字来自作者公开的实验评估日志，并非本文独立复跑的结果。还要注意，10、25、50 Passes 是三个独立实验，不是同一实验逐步增加预算的累计结果；50 Passes 的实验也不是在 25 Passes 的模型上继续修改。

### 4.6 为什么提升可能这么大？

理解这组准确率变化，需要看 Base Model 原本怎样失败：它的数学回答经常陷入循环，导致生成无法完成；修改后，达到 Token 上限的答案比例从 93% 降到了 33.1%。因此，MATH-500 准确率上升主要反映模型不再频繁因重复推理而中断，能够完成更多答案，不能直接解释成模型新学会了数学知识。

作者明确强调：

> Editing weights could remove an obstacle that hid an ability, but it could not add an ability the model lacked.

权重编辑可以移除阻碍已有能力发挥的故障，但不能凭空创造模型没有的能力。

这与普通 Fine-tuning 的目标不同。Fine-tuning 可能通过训练数据学习新的任务模式；这里的实验则主要是修复模型已有行为中的一个特定问题。

### 4.7 计算成本与实验预算

50 Passes 的实验并不是一次 Prompt 就完成。

公开日志记录：

| 项目 | 数值 |
| --- | ---: |
| Forward Pass Budget | 50 |
| 总 Turn 数 | 158 |
| Python Runs | 80 |
| Conversations | 4 |
| Wall-clock Time | 20.3 小时 |

总运行时间中包含约 4.7 小时模型服务无法访问、Harness 等待重试的时间。这里的 Forward Pass 也不是单独生成一道题：根据实验接口定义，一次调用可以处理最多 512 道练习题的生成，或者读取最多 1,024 条文本的 Log Probability、Hidden States、MLP Activations 和 Attention 等信息。因此，50 Passes 不能简单理解成 50 次普通 Chat Completion。公开材料没有给出完整的美元成本，也没有证明这种方法在相同硬件和任务条件下比 LoRA 或 Fine-tuning 更便宜；20.3 小时是实验运行时间，不是 GPU 费用或 API 账单。

### 4.8 外部复跑：51.0% 是否能复现？

Hugging Face 上的 [Qwen3.5-0.8B Weight-Space Programming 模型](https://huggingface.co/RikiyaT/Qwen3.5-0.8B-weight-space-programming)公开了重建后的模型权重和评估结果。Ahsen Khaliq 根据作者公开的精确权重差异重建模型，并在 H200 上重新运行完整 MATH-500：评估覆盖 500 道题，每题采样 4 次，总计生成 2,000 次、约 4,340 万 Token，耗时约 51 分钟。Edited Model 得分为 51.0%，略高于原文报告的 48.1%。

但该模型页对 Base Model 只做了 25 道题的 Smoke Test，结果为 5.0%，不能把 51.0% 和 5.0% 当作同等规模、完全配对的独立对照实验。

此外，复跑使用的是完整多模态模型，而原文评估的是文本模型导出版本。模型页说明语言模型相关 Tensor 的 Hash 与原始实验权重一致，Vision Tower 不参与这些文本题目的评估。

因此，这次复跑增加了权重重建和 Edited Model 评估的可信度，但还不能替代跨团队、跨模型、跨任务的系统性独立复现。

### 4.9 研究有哪些失败和边界？

研究并非所有实验都成功。Experiment 7 中，Astra 仅根据原始权重无法稳定识别两个 Gemma 3 270M 模型中哪个经过了 Sycophancy 训练，允许观察 Attention Pattern 后，识别能力才有所改善。Experiment 8 的 Gemma 3 270M 后续实验也没有得到类似 Qwen 的修复结果：该模型本身没有明显的推理循环问题，Astra 未找到显著的修复方式，数学 Benchmark 的变化也很小。

这支持作者的一个判断：Qwen 实验的提升不是一种通用的数学能力注入机制，而是修复了一个特定的行为障碍。

目前仍然没有充分证据证明：

1. 任意 Frontier LLM 都具备同样的权重理解能力；
2. 这种方法可以可靠地扩展到几十亿、几百亿或 MoE 大模型的任意能力修改；
3. 模型能够稳定地识别所有安全问题、偏见或隐藏行为；
4. 对一个任务有效的权重修改不会损害其他任务；
5. 多次编辑、跨模型合并和长期版本演进都能保持稳定；
6. 直接权重编辑的成本一定低于传统训练。

### 4.10 本地模型也能读懂权重：Simon Willison 的 Qwen 3.8 27B 实验

MIT 的实验发布后，Simon Willison 在 2026 年 11 月 3 日做了一个很有价值的跟进：他没有使用 GPT-6 Astra，而是在自己的笔记本上运行 Qwen 3.8 27B，让它完成作者公开的 Experiment 1 权重识别任务。

这次实验使用 Qwen 3.8 27B 的 GGUF Q4_K_M 量化版本，在 LM Studio 本地运行，模型文件约 17 GB。Simon 直接复用了作者公开的 `lm_understand-logs/exp1_which_game` 提示词和权重文本，并要求模型不使用代码执行、计算器或其他工具，只根据权重作答。LM Studio 负责加载模型，Simon 通过 llm CLI 和 llm-lmstudio 插件发送提示；这两者只是实验 Harness，并不代表被测模型获得了 Python 或 Shell 工具。LM Studio 默认的 8,192 Token 上下文长度不足以完成任务，因此需要调大上下文窗口，客户端超时也调整到了 900 秒。

结果并不是四题全对：

| 任务 | Qwen 3.8 27B 结果 | 运行时间 |
| --- | --- | ---: |
| Pac-Man | 正确识别 | 46 分 12 秒 |
| Pong | 正确识别 | 1 小时 4 分 54 秒 |
| Breakout | 正确识别 | 52 分 25 秒 |
| Freeway | 误判为类似 Pac-Man 的网格游戏 | 未报告为成功 |

Pac-Man、Pong 和 Breakout 的回答分别给出了 72%、75% 和 88% 的模型自评置信度，完成 Pac-Man 任务消耗了约 43,506 个 Reasoning Tokens。这里的置信度是模型自己的表达，不是经过校准的统计置信区间；三题成功也不能据此推断模型对任意网络都能可靠读懂权重。这次复测补充了一条独立证据：本地运行的 Qwen 3.8 27B 也能识别部分小型游戏网络，说明这类任务并非只有 GPT-6 Astra 能完成，也让其他人可以使用公开提示词复测。

但不要把它理解成 Qwen 3.8 27B 已经能够编辑 Qwen 或其他大模型的权重。Simon 测试的是小型游戏策略网络的 Weight Reading，不是对 Qwen 3.5-0.8B 做 Weight Editing；这次也没有验证模型能否在大型 Transformer 中定位并修复真实故障。

**复现实验可以从公开日志开始，而不是自己重新训练四个游戏模型：**

1. 从 [RikiyaT/lm_understand-logs](https://github.com/RikiyaT/lm_understand-logs/tree/main/exp1_which_game) 选择一个游戏的 prompt.txt。
2. 使用支持长上下文的本地推理环境加载 Qwen 3.8 27B 或其他模型。
3. 把提示词原样交给模型，不额外提供游戏名称、答案或工具。
4. 保存完整回答、Reasoning Token 数、耗时和模型版本。
5. 对四个任务全部测试，并按预先确定的标准核对答案；不要只挑成功案例。
6. 更换模型量化版本、上下文长度或提示词时，单独记录实验条件，避免把不同配置的结果直接比较。

Simon 的完整过程和失败案例见：[Qwen 3.8 27B on my laptop can interpret model weights, too](https://simonwillison.net/2026/Nov/3/qwen-can-interpret-model-weights/)。

### 4.11 需要认真对待的反方观点：这是否真的证明了新的研究能力？

这项工作引起关注后，出现了两篇值得一起阅读的技术评论。它们不是在否定实验结果，而是在提醒读者不要把不同实验的能力混为一谈。

**Matthew Honnibal：读权重和修改 Qwen 并不是同一种技术。**

[The “Astra can read and write weights to improve Qwen” post is misleading](https://honnibal.dev/blog/astra-read-write-misleading) 指出，论文中最容易被混为一谈的是两类实验：

- Experiment 1、2 和 4：模型直接读取原始权重，或者在没有工具的情况下提出修改；这些网络约为 17K—172K 参数。
- 涉及真实语言模型的实验：使用了 Python 分析工具；Qwen 的 Experiment 8 还使用了最多 50 次 Forward Pass 观察模型输出和中间信息。

因此，“模型不借助工具就能读懂大型语言模型全部权重”和“模型可以借助 Python、运行反馈和受控接口完成权重编辑”不是同一个结论。尤其不能把 Qwen 的结果描述成模型只看一份权重文本，就凭空找到了修复方案。

**Sean Goedecke：这些操作是否超出了有经验的机器学习工程师？**

[LLMs are not superhuman at reading and writing neural network weights](https://www.seangoedecke.com/llms-are-not-superhuman-at-reading-and-writing-neural-network-weights/) 从两个角度提出质疑：

1. 游戏网络的输入通道已经标注了 Agent、Moving Objects 等语义，网络输入又直接对应网格位置。对第一层权重按输入通道计算 L2 Norm 并画成热图，人类研究者也可能很快看出挡板、球或迷宫结构。模型能在没有 Python 的条件下完成这种分析很有意思，但不必然意味着它掌握了人类无法理解的神经网络语义。
2. Qwen 的数学能力提升，首先是因为基础模型存在明显的重复推理循环。Goedecke 认为，研究者可以比较循环与非循环文本的 Residual、识别相关方向，再通过权重裁剪和反复测试修复问题；这与 Activation Steering、Abliteration 一类研究流程有相通之处。

这两篇评论指出了实验解释中容易被夸大的部分，但并没有抹去自动化本身的价值。LLM 能否独立提出分析假设、安排实验、读取反馈并生成有效 Patch，仍然是一个值得评估的工程问题。即使专业研究者早已掌握其中的分析方法，自动执行这些步骤也可能降低实验成本。

**另一个独立审计：模型可能认出了熟悉的数据集，而不是读懂了整张网络。**

[Can an LLM Actually Reason and Program about Neural Network’s Weights or is it just Memorization on Steroids?](https://arxiv.org/abs/2611.08070) 于 2026 年 11 月 5 日发布。作者把约 12.5 万参数的 CNN 权重直接序列化给 Claude Opus 5.5，不给工具、Forward Pass、数据集名称或类别标签。网络分别用 CIFAR-10、KMNIST、Cats vs Dogs、Fast Food 和 SAT-6 训练。模型确实能从 BatchNorm 统计量推断训练步数，也能从输出层权重中找出 CIFAR-10 的“车辆/动物”分组；但它把 Fast Food 网络也认成 CIFAR-10，把 KMNIST 说成 MNIST，并把一个高准确率的卫星图像分类器解释成 CIFAR-10 动物分类。最有区分力的测试是打乱类别标签：输出层的分组结构仍在，但模型对类别名称的解释全部错位。

这项工作只测试一个模型和小型图像 CNN，主要是单次探索，也没有测试权重编辑；它不能推翻 MIT 的编辑实验。它说明的是，单靠“猜对网络来自哪个数据集”还不足以证明模型追踪了网络的内部计算。评估权重读取时，应该加入标签置换、函数保持的权重变换和陌生数据集，避免把模型记忆中的数据集特征当成机制理解。

**更准确的结论应该分成四层：**

| 能力层次 | 当前证据 | 不应该外推成什么 |
| --- | --- | --- |
| 直接从小型网络权重识别行为 | 多个无工具实验成功；本地 Qwen 3.8 27B 也复现了部分游戏识别 | 通用模型已经能理解任意规模网络 |
| 通过权重结构分析模型内部特征 | 部分实验结合 Python 分析中间层、Attention 或激活 | 仅凭权重文本就能解释完整 Transformer |
| 通过工具和 Forward Pass 定位故障并修改参数 | Qwen3.5-0.8B 的特定循环问题得到显著改善 | LLM 已经发明了通用、超越人类的模型优化算法 |
| 对编辑后的模型进行独立评估 | 已有公开权重差异和一次外部复跑 | 跨模型、跨任务、跨团队的稳定性已经得到证明 |

因此，阅读这项研究时最好同时保留两个判断：一方面，LLM 已经能参与过去通常需要机器学习研究者手工完成的权重分析和编辑工作；另一方面，现有证据仍然是若干受控任务的组合，不能直接推导出递归自我改进或自动发现通用优化算法。

这也影响工程路线的选择：如果目标是定位某个已知故障，先用激活分析、差分分析、Steering 或现有 Model Editing 方法建立可解释基线，再让 LLM 负责提出候选假设和 Patch，会比直接把“自主权重编程”当成黑盒能力更容易验证。

### 4.12 近期 WSP 研究：开始测试可复用性、泛化和失败模式

MIT 的最初演示之后，研究没有停在“LLM 能不能改权重”这个问题上。11 月以来的新论文开始测试编辑能否安装新计算、在不同模型上复用、迁移到其他任务，以及能否在更复杂的环境里产生可预测的结果。以下多数是 arXiv 预印本，结果应按各论文的实验范围理解。

**WeightBench：先把“会读、会修、会写”分开测量。**

[WeightBench: Evaluating Language Models as Weight-Space Programmers](https://arxiv.org/abs/2611.18553) 于 2026 年 11 月 13 日发布，包含 42 个任务、五条评测轨道：读取权重、定点修复、判断编辑是否不可实现、从零构造网络，以及不依赖数据的系统优化。被测网络从约 2K 参数的控制策略延伸到 7B 参数语言模型。论文发现，前沿 Agent 已能分析部分小网络、从零构造可运行的控制策略，但在语言模型的手术式修复、无数据压缩和判断“理论上做不到”方面仍然薄弱。

论文报告 Claude Opus 5.5 的 42 题宏平均分为 0.535；GPT-6.1-sol 在共同的 38 题上为 0.568，Opus 在同样 38 题上的分数为 0.546。这个数字不能直接当作模型排行榜：GPT 没有参加四道推理循环修复题，且有部分运行使用不同的 CLI Harness；被自动审计隔离、尚未人工复核的运行也按 0 分计算。更重要的是，论文确认有些任务的参考解需要梯度拟合等特权信息，证明“存在一种修复方法”不等于 Agent 能仅凭权重和有限观察找到它。WeightBench 和 [Bench the Weights](https://arxiv.org/abs/2611.37936) 都有 42 个任务，但后者专注于注入结构性 Bug 后的修复；两者的任务定义和分数不可互换。

**OpenWSP：直接测试 Agent 能不能改进开源语言模型。**

[How Much Weight Can Your LLM Bench? Benchmarking Weight-Space Programming on Open Language Models](https://arxiv.org/abs/2611.36676) 于 2026 年 11 月 26 日发布。它把 152 个任务分成 Read、Edit 和 Skill 三类，目标模型是 360M—1.7B 参数的开源语言模型。Agent 需要从权重中还原模型经过哪些微调或合并、定位隐藏行为，或修改模型以获得 SQL、工具调用、Answer Set Programming 和冷门编程语言等能力。权重会经过函数保持的随机置换，测试答案和技能 Prompt 放在沙箱之外；运行时禁用梯度，并限制 Forward Pass 次数。

在 10 个 Agent 模型的比较中，GPT-6.1 Sol 的 0—100 improvement index 为 51.0，Claude Opus 5.5 为 37.6，最好的开源 Agent Qwen3.8-27B 为 7.5。技能任务对多数 Agent 最难，但也有局部成功：教授新事实时，11 个 Agent 设置中有 6 个补上了超过一半的原始能力差距；在 Answer Set Programming 上有两个 Agent 补上了 90% 以上的差距。这不是说模型已经普遍掌握这些技能，而是说明某些目标可以通过权重修改，在隐藏测试上得到可测量的提升。

OpenWSP 与 WeightBench 的重点不同：WeightBench 覆盖从小型控制网络到 7B 网络的多种读、修、写任务；OpenWSP 则集中在开源语言模型，关注模型历史识别、指定行为编辑和技能迁移。两者分数采用不同协议，不能横向排名。OpenWSP 仍是预印本，当前公开版为 152 个任务，作者另计划提供 500 个不公开的评测任务。

**CoreTab：把 WSP 用在表格预测器上。**

12 月 1 日发布的 [Neural Engineering with Weight-Space Programming: Efficient Tabular Predictors Built by LLMs](https://arxiv.org/abs/2612.01168) 把问题从“修复一个已有大模型”转到“能不能直接写出一个足够小、推理足够快的预测器”。CoreTab（论文实验部分也称 CoreWSP）让 Claude Opus 5.5 根据训练行和开发折，直接构造稀疏 ReLU 网络；流程禁止优化器和迭代拟合，测试集在网络锁定前不可见。完成后只部署这个网络，不再需要 LLM、原始训练数据或缓存。

实验覆盖 TabArena 的 30 个二分类任务，每个任务四个数据划分，共构造 120 个网络。最终网络的非零权重中位数为 238，测试 ROC-AUC 中位数为 0.831：接近 EBM（0.829）、调优 RealMLP（0.842）和默认 CatBoost（0.840），略低于调优 CatBoost（0.845）和 TabPFN-3.5（0.854）。作者报告它在相同 CPU 环境下比树模型推理更快；相对使用 GPU 的 TabPFN-3.5 KV cache，报告的速度差距达到 238 倍，硬件口径不同，不能直接理解为纯算法加速。

这个结果的工程意义不是“LLM 比传统训练更会做表格模型”，而是它能在特定数据集上把规则和统计特征编译成一个很小的前馈网络，换取便宜的在线推理。代价也不低：120 个网络的构造累计花费约 80.5 小时、2,610 万输出 Token，按作者使用的价格计算约 1,224 美元。它适用于训练成本可一次性承担、预测调用很多的特定场景，不代表普通业务表格任务都该用 Agent 写权重。论文仍是预印本，结论限于当前 30 个任务和评估基线。

![CoreTab 从表格训练数据直接构造稀疏预测器并在推理期独立运行的流程](/diagrams/weight-space-programming/11-coretab-tabular-predictor.svg)

*图 11：CoreTab 把高成本构造留在离线阶段，线上运行不依赖 LLM。 [HTML 源文件](/diagrams/weight-space-programming/11-coretab-tabular-predictor.html)，可放大查看。*


**WSP 与 LoRA 也可能组合，而不是二选一。**

工作论文 [Compile, Learn, or Both? When Weight-Space Programming Helps, What It Breaks, and Why Combining It with LoRA Matters](https://weightspaceprogramming.tech/research/compile-learn-or-both/)（2026 年 11 月 25 日首次公开）比较了直接写权重、LoRA 训练，以及先编译一份记忆再进行 LoRA 训练。作者在 Qwen2.5-1.5B 的四类任务上做了 20 次独立编程运行，并在 SmolLM2-1.7B 上复测关键实验。

论文的一个反例很有说明性：直接写入一个能回答 900 条虚构事实的计算回路，虽然记忆测试全部答对，却绕过了模型原有计算路径，MMLU 从 59.6% 降到 22.2%。另一个保留原有能力的记忆表示，在累计呈现 4,000 次事实后，与 LoRA 结合达到 99.0%—99.7% 的事实准确率，MMLU 保持在 58.0%—59.6%；单独 LoRA 在该事实测试上为 22.2%。这提示一种可能的分工：WSP 负责把结构化内容写成可执行表示，LoRA 再学习如何与模型既有能力协同。需要注意，这是一篇独立工作论文，使用的是范围有限的任务和人工构造事实集，不能视为生产级知识注入方案。

**WeightCode：保存编辑程序，而不只是保存 Patch。**

[WeightCode: Installing New Capabilities into Neural Networks via Weight-Space Programming](https://arxiv.org/abs/2611.25476) 于 2026 年 11 月 19 日发布。它将 WSP 的产物定义为一个可执行的 weight program：程序读取当前网络的权重、激活和任务信息，按网络自身结构计算更新。更新后的网络在推理时不需要 LLM；同一个程序还可以在另一份兼容网络上重新执行，生成针对该网络自己的权重修改。

论文报告了几类实验。在 SCAN 命令组合任务中，程序修改 257 个权重后，将未见组合的 exact match 从 0% 提升到 99.8%；BabyAI 导航任务使用八个示例，为策略网络加入 pickup 动作，成功率达到 98.4%。在 ImageNet corruption 实验中，四个程序带来 8.84—17.62 个百分点的净鲁棒性提升，同时保留 clean accuracy。更有意思的是，10 个程序在五个独立训练的 Vision Transformer 上重新运行后，平均保留了源网络 83%—110% 的增益；直接把原网络的固定参数差异复制过去则几乎无效。

这项工作把 WSP 从“找到一组有效参数”推进到“保存如何构造这组参数的程序”。但实验集中在论文定义的图像、命令组合和导航任务，程序还依赖受控的输入信息与保留旧行为的检查阈值。它证明的是在这些实验条件下，权重程序可以复用和累积，并不是任意模型都能靠同一段程序获得新能力。

![WeightCode 中可执行权重程序与固定权重补丁跨模型复用能力的区别](/diagrams/weight-space-programming/10-weightcode-program-vs-patch.svg)

*图 10：WeightCode 保存按目标网络重新计算权重更新的程序。 [HTML 源文件](/diagrams/weight-space-programming/10-weightcode-program-vs-patch.html)，可放大查看。*


**跨任务评估：局部提升不一定能稳定迁移。**

[Exploring Weight-Space Programming: Capabilities, Generalization, and Limitations](https://arxiv.org/abs/2611.09382) 研究了 Qwen3.5-0.8B 和 Qwen3.5-9B 的 16 条编辑轨迹，覆盖 MATH-500、MMLU-Pro、IFEval、GPQA Diamond、MedXpertQA、SciBench 和 SciCode 七类评估。0.8B 模型在部分 held-out 测试中出现明显提升，例如 MATH-500 提高 29.45 个百分点，GPQA Diamond 提高 4.42 个百分点，IFEval 提高 36.72 个百分点，SciBench 提高 17.11 个百分点。数学任务上的一次编辑也迁移到了 GPQA、IFEval 和 SciBench。

但这不是每次编辑都成功的故事。16 条轨迹中有六条最终保留原始权重，因为 Agent 无法可靠确认候选修改是否真的优于基线。论文主要按模型与 Benchmark 组合开展实验，不能把最好的那条轨迹当成每个任务都能达到的稳定结果。对工程实践来说，“允许 Agent 选择不修改”本身就是重要机制；没有足够证据时，保留基线比为了交付一个 Patch 而勉强改动更合理。

**Bench the Weights：把故障修复做成可比较的任务。**

[Bench the Weights: Can AI Agents Debug Neural Networks?](https://arxiv.org/abs/2611.37936) 建立了一个包含 42 个网络的基准，在预训练模型中注入结构性错误，再让 Agent 在没有梯度的条件下定位和修复。目标网络最多约 230M 参数；标准预算为 25 分钟和 50 次 Forward Pass。论文比较了 19 个前沿模型，最佳模型 GPT-6.2 Astra 平均恢复约 80% 的损失性能，并在 42 个问题中有 30—31 个达到至少 75% 的恢复；多数模型的平均恢复率在 10%—38% 之间。

这里的 80% 指恢复被注入故障造成的性能损失，不是“80% 的网络都修好了”。作者也指出，大多数 Agent 能大致找到故障位置，真正容易失败的是后续验证：某次正确修改如果没有立即提高评分，Agent 可能把它撤销。这个基准让不同模型可以在统一预算下比较，但当前 42 个案例仍集中在一类结构性 bug，模型规模也远低于大型 Transformer。

**重新审视 Qwen 数学结果：关闭 thinking 就能恢复大部分增益。**

[Steering Out of the Loop: Does Weight-Space Programming Add Reasoning Ability?](https://arxiv.org/abs/2611.38097) 于 2026 年 11 月 26 日发布。它重新检查了 Qwen3.5-0.8B 的原始编辑结果，区分“让模型完成原本就会做的题”与“让模型解决此前无法解决的题”。论文发现，在其复现实验中，仅关闭 thinking 就能恢复约 93% 的 MATH-500 准确率增益；在 GSM8K 上恢复约 82%—83%。对那些基础模型总是陷入循环的题目，编辑模型给出的正确答案几乎都在原模型通过 decoding 调整后已经能够达到的范围内。

这改变了对原始 48.1% 分数的解读。权重编辑确实改善了单次生成的可靠性，但大幅分数提升不能直接归因于模型学会了新的数学推理。论文还比较了匹配完成样本数的解码方案：在 MATH-500 和 GSM8K 上，未编辑模型关闭 thinking 后，能够解决更多超出原始单次解码范围的题目。它是一篇独立的预印本研究，方法和结论仍需要其他团队复核；但已经足以说明，评估权重编辑不能只看准确率变化，必须设置 decoding-only 对照，并区分能力释放与能力新增。

**多模态模型：能改输出，不代表能补上模型没学会的视觉技能。**

[Edits Without Abilities: Weight-Space Programming on a Small Vision-Language Model](https://arxiv.org/abs/2611.39858) 在一个小型 Vision-Language Model 上开展六类文档和推理任务，共进行 12 次编辑。作者报告，部分编辑将英文 OCR 的字符错误率最多降低 46%，阿拉伯手写识别改善最多约 20%。但实验也观察到：当模型缺少底层识别能力时，权重编辑没有凭空补出这项能力；如果开发阶段的分数只是任务目标的代理指标，例如给视觉数学任务设置过短的输出限制，Agent 可能优化代理指标，却在私有测试集上变差。论文还指出，teacher-forced 检查可能高估编辑质量，开发集增益在 held-out 数据上会缩小。

**机器人策略：进入闭环，但仍受训练分布约束。**

2026 年 12 月 7 日发布的 [Patch, Don’t Retrain: Can LLM Agents Program the Weights of a Complex Robot Policy?](https://arxiv.org/abs/2612.10458) 把 WSP 用于 SmolVLA 机器人策略。Agent 不使用梯度，而是通过机器人轨迹判断动作偏差并改写权重。在模拟抓取任务中，held-out 成功次数从 15/60 提高到 49/60，动作抖动约降低四倍；作者还报告了一次规模较小的真实硬件探索试验，校准修改让原先无法完成的抓取得以成功。不过，49/60 是模拟任务的 held-out 结果，不能写成真实机器人成功率。实验在尝试抓取训练工作空间以外的方块、或抓取杯子把手时没有得到可靠改善，作者也将其称为 preliminary study，并计划后续与 LoRA、Fine-tuning 和 DAgger 做同预算比较。

这些研究合在一起，给出的不是一个“权重编程已经成熟”的结论，而是更细的适用范围：当故障结构可辨认、目标行为已有部分内部表示、反馈可以独立测量时，WSP 有机会做出有效修改；当任务需要模型真正缺少的信息、评估指标与真实目标不一致，或者编辑在多个行为之间产生冲突时，Agent 很容易停在局部优化。

![近期 Weight-Space Programming 和 Weight Space Learning 研究的任务分类](/diagrams/weight-space-programming/09-wsp-research-evidence-map.svg)

*图 09：按研究任务归类近期证据，而不是把不同 Benchmark 的分数放在一起。 [HTML 源文件](/diagrams/weight-space-programming/09-wsp-research-evidence-map.html)，可放大查看。*


### 4.13 评估时要问：模型是学会了，还是终于把答案说出来了？

Qwen 的循环问题揭示了一个常见误区：准确率是输出结果的统计，不直接说明模型内部是否获得了新能力。一个答案可能原本已经在模型的解码分布里，只是被重复推理、过长输出或停止条件挡住。关闭 thinking、改变采样和输出预算，也可能明显提高最终准确率。

因此，权重编辑实验至少要保留三组对照：原始模型；只调整 decoding、停止条件或输出预算的模型；真正修改权重后的模型。还应统计每道题是否能在多次采样中答对，并在匹配 Token 预算和完成样本数的条件下比较。要声称“新增能力”，还需要测试那些原模型在合理 decoding 方案下都无法解决的问题，而不是只比较一个固定 Prompt 的平均准确率。

另一个问题是开发集上的代理目标。只要 Agent 能反复读取同一组反馈，它就可能逐渐学会让这个分数变好，而不一定改善用户真正关心的行为。VLM 论文中的数学任务和 Bench the Weights 中被撤销的正确修改都说明，开发分数、局部观察与隐藏评估不是一回事。测试集必须在编辑过程中不可见；目标指标也要与实际任务结果对应，而不只是一个容易优化的替代信号。

![Weight-Space Programming 的基线对照、隐藏测试、安全评估和发布门禁](/diagrams/weight-space-programming/13-wsp-validation-gates.svg)

*图 13：推理期对照、隐藏测试、跨任务回归和安全检查构成发布条件。 [HTML 源文件](/diagrams/weight-space-programming/13-wsp-validation-gates.html)，可放大查看。*


**一份横向综述给出的提醒：先把简单方法跑完。**

Bahaeddin Türkoğlu 于 2026 年 11 月 25 日公开了预印本 [Weight-Space Programming with Large Language Models: A Survey](https://www.preprints.org/manuscript/202611.2644)。它按 11 月 21 日为资料截止日期，整理了 70 份报告，其中 54 项被编码为一手研究，并把每条主要结论链接到原始来源。综述把 WSP 按操作、协议、修改机制和目标范围分类，也统计了实验中的对照和失败模式。

它的一个统计结果值得注意：在 54 项一手研究中，有 34 项至少出现过一个任务，被简单基线追平；只有 4 项在研究所用的比较中胜过最强的简单对照；只有 13 项测试了不改权重、只调整推理过程的修复。这个统计不能理解为“34 项研究全部失败”，它指的是每项研究中至少存在一个这样的任务；不同论文的目标、模型和比较条件也不相同。但它指出一个现实问题：很多实验还没有排除已知规则、机械修改、推理设置或小规模微调这些更简单的解释。

这份综述还给出 WSP-12 报告清单：公开编辑模型与版本、工具和 Forward Pass 预算、目标模型及数值精度、Agent 看过的数据、多次运行和失败记录、随机或 Null 对照、最便宜的非 LLM 方案、Inference-only 对照、同数据的小规模 Fine-tuning、隐藏测试、时间与费用，以及可复现的日志、Patch 和代码。对准备发表或进入内部模型研发流程的实验，这些比再增加一个漂亮的准确率数字更有用。综述本身也是预印本，语料截止 11 月 21 日，不能代表 12 月 9 日之前所有新工作。



## 5. 现有开源工具和商业产品：哪些已经能用？

目前还没有成熟的商业产品，能够让用户通过自然语言指令自主读取并任意修改生产大模型权重。与之相关的模型合并、LoRA 训练、Adapter 管理和推理部署已经有可用工具，但它们解决的是相邻问题，不能等同于通用 Weight-Space Programming。

### 5.1 开源工具

| 项目 | 主要用途 | 与 Weight-Space Programming 的关系 | 工程成熟度 |
| --- | --- | --- | --- |
| [Hugging Face PEFT](https://github.com/huggingface/peft) | LoRA 等参数高效微调、Adapter 管理和合并 | 提供参数适配和权重合并基础设施 | 成熟 |
| [MergeKit](https://github.com/arcee-ai/mergekit) | 多模型权重合并 | Task Arithmetic、TIES、DARE、SLERP 等 | 可用于工程实验 |
| [vLLM](https://github.com/vllm-project/vllm) | 高性能模型推理 | 支持请求级 LoRA Adapter Serving | 成熟 |
| [ROME](https://github.com/kmeng01/rome) | 局部事实编辑 | 直接修改模型参数的研究实现 | 研究工具 |
| [MEMIT](https://github.com/kmeng01/memit) | 批量事实编辑 | 参数编辑的研究实现 | 研究工具 |
| [EasyEdit](https://github.com/zjunlp/EasyEdit) | 比较和实验多种知识编辑方法 | 统一 Model Editing 实验工具 | 研究工具 |
| [Steer2Edit](https://github.com/Trustworthy-ML-Lab/Steer2Edit) | 将 Steering 转换为组件级权重编辑 | 与训练无关的权重干预方向 | 研究工具 |

PEFT 和 vLLM 并不实现 MIT 研究中的通用 Weight-Space Programming。它们解决的是训练、Adapter 管理和模型推理问题。

### 5.2 Together AI：LoRA Fine-tuning 与托管部署

[Together AI Fine-tuning](https://docs.together.ai/docs/fine-tuning/overview) 支持 LoRA 和 Full Fine-tuning，也提供数据上传、训练任务管理、Fine-tuned Model 注册、Dedicated Endpoint 部署，以及 Adapter 或合并后模型权重的下载。

一个基本的训练命令：

```bash
tg files upload train.jsonl

tg fine-tuning create \
  --training-file FILE_ID \
  --model Qwen/Qwen3.5-9B \
  --lora
```

训练完成后，可以部署到 Dedicated Endpoint，也可以下载 LoRA Adapter 或合并后的模型。

Together AI 当前文档说明 Serverless LoRA Inference（包括 Serverless Multi-LoRA）已经停止提供。多个 Adapter 的共享部署应按照当前 Dedicated Model Inference 的支持条件配置，不能继续照搬旧的 Serverless Multi-LoRA 教程。

官方文档：

- [Fine-tuning Overview](https://docs.together.ai/docs/fine-tuning/overview)
- [Deploy a Fine-tuned Model](https://docs.together.ai/docs/fine-tuning/deployment)
- [LoRA vs Full Fine-tuning](https://docs.together.ai/docs/fine-tuning/lora-vs-full)

### 5.3 Microsoft Foundry：Multi-LoRA Adapter Deployment

Microsoft Foundry 支持多个 LoRA Adapter 共用一个基础模型推理部署。

例如，基础模型可以使用 Qwen，再分别挂载面向金融分析、客服和 SQL Generation 的 Adapter。它们共用同一个 Target Deployment 的计算资源和推理端点，但通过不同的 Deployment Name 选择对应行为。

![Multi-LoRA 推理部署架构](/diagrams/weight-space-programming/03-multi-lora-serving.svg)

*图源：[独立 HTML 版本](/diagrams/weight-space-programming/03-multi-lora-serving.html)，可在浏览器中放大查看。*

Microsoft 官方文档给出的限制是：一个 Target Deployment 最多支持 8 个 Adapter Deployments；Adapter 共享同一份计算资源，不会各自创建 GPU 容量，但会共同消耗该 Deployment 的推理容量。这项功能目前只适用于 Foundry Fine-tuning 生成的 LoRA Adapter，还不能直接导入用户自行提供的 Adapter。

**成熟度限制：** 当前文档将该能力标记为 Preview，并明确说明 Preview 没有 SLA，不建议用于生产工作负载。

官方资料：

- [Deploy fine-tuned LoRA adapters to managed compute](https://learn.microsoft.com/en-us/azure/foundry/how-to/deploy-lora-managed-compute)
- [Adapter deployments for managed compute](https://learn.microsoft.com/en-us/azure/foundry/concepts/adapter-deployment-overview)

### 5.4 Hugging Face PEFT 与 vLLM：更适合自行搭建的方案

对于希望自行控制模型版本、Adapter 和推理服务的团队，可以用 PEFT 训练和管理 LoRA Adapter，由 vLLM 加载基础模型并提供推理服务，再通过 Adapter Registry 管理不同任务的适配器，让 API Gateway 根据业务和权限选择要加载的 Adapter。

例如 vLLM 的启动方式：

```bash
vllm serve meta-llama/Llama-3.2-3B-Instruct \
  --enable-lora \
  --lora-modules finance=./adapters/finance \
  --max-lora-rank 64
```

官方文档：[vLLM LoRA Adapters](https://docs.vllm.ai/en/latest/features/lora/)。

这已经能够满足不少企业的模型个性化和多任务部署需求，并不需要引入尚未成熟的直接权重编程。

## 6. 代码示例一：用 PyTorch 实现 Task Arithmetic

先从最简单的权重运算开始。

假设 `base_model` 是基础模型，`finance_model` 是从同一基础模型微调得到的金融模型，目标是将金融任务向量按系数 alpha 合并回基础模型。

```python
from safetensors.torch import load_file, save_file
import torch

base = load_file("base/model.safetensors")
finance = load_file("finance/model.safetensors")

assert base.keys() == finance.keys()

alpha = 0.7
merged = {}

for name, base_tensor in base.items():
    task_tensor = finance[name]

    if base_tensor.shape != task_tensor.shape:
        raise ValueError(f"Shape mismatch: {name}")

    delta = task_tensor.float() - base_tensor.float()
    result = base_tensor.float() + alpha * delta

    merged[name] = result.to(base_tensor.dtype).contiguous()

save_file(merged, "merged/model.safetensors")
```

这段代码展示了 Task Vector 的基本数学操作。

如果有两个任务向量：

```python
merged[name] = (
    base_tensor.float()
    + alpha * (finance_tensor.float() - base_tensor.float())
    + beta * (code_tensor.float() - base_tensor.float())
).to(base_tensor.dtype)
```

这只是线性组合，并不保证最终模型能同时获得两种能力。

实际使用前必须检查：

- 基础模型是否完全相同；
- 模型结构是否一致；
- Tensor 名称和 Shape 是否匹配；
- Tokenizer 和 Vocabulary 是否兼容；
- 权重更新是否存在严重冲突；
- 合并后是否出现能力退化。

不要直接对不同模型家族的任意权重进行加法。

## 7. 代码示例二：使用 MergeKit 做 TIES Model Merging

如果不希望自己实现参数合并，可以使用 MergeKit。

安装：

```bash
pip install mergekit
```

示例配置：

```yaml
models:
  - model: organization/finance-model
    parameters:
      weight: 0.7
      density: 0.2

  - model: organization/code-model
    parameters:
      weight: 0.4
      density: 0.2

merge_method: ties
base_model: organization/base-model

parameters:
  normalize: true

dtype: bfloat16
```

执行：

```bash
mergekit-yaml merge.yml ./merged-model
```

这里的 `density: 0.2` 表示对 Task Vector 的稀疏化保留比例，具体参数解释和可用范围应以当前 MergeKit 版本文档为准。

可以尝试不同的权重和 Density，但不能只看生成结果是否符合预期。需要使用独立测试集检查各个任务的效果。

## 8. 代码示例三：用 PEFT 加载和合并 LoRA

LoRA 的优势在于可以保留基础模型，并单独管理任务 Adapter。

```python
import torch
from transformers import AutoModelForCausalLM
from peft import PeftModel

base_id = "Qwen/Qwen3.5-9B"
adapter_path = "./adapters/finance"

base_model = AutoModelForCausalLM.from_pretrained(
    base_id,
    torch_dtype=torch.bfloat16,
    device_map="auto",
)

model = PeftModel.from_pretrained(
    base_model,
    adapter_path,
)

### 需要独立模型制品时，将 LoRA 合并进基础模型
merged_model = model.merge_and_unload()

merged_model.save_pretrained(
    "./output/finance-merged",
    safe_serialization=True,
)
```

如果要保留多个 Adapter，可以使用 PEFT 的 `load_adapter()` 和 `set_adapter()` 管理它们。

官方文档：

- [PEFT LoRA Guide](https://huggingface.co/docs/peft/en/developer_guides/lora)
- [PEFT Model Merging](https://huggingface.co/docs/peft/en/developer_guides/model_merging)

## 9. 代码示例四：用 vLLM 在推理时选择 LoRA Adapter

Adapter Serving 可以避免为每个业务任务部署完整模型。

```python
from vllm import LLM, SamplingParams
from vllm.lora.request import LoRARequest

llm = LLM(
    model="Qwen/Qwen3.5-9B",
    enable_lora=True,
    max_lora_rank=64,
)

sampling = SamplingParams(
    temperature=0.2,
    max_tokens=1024,
)

result = llm.generate(
    ["Explain the risk of an interest rate swap."],
    sampling,
    lora_request=LoRARequest(
        "finance",
        1,
        "./adapters/finance",
    ),
)

print(result[0].outputs[0].text)
```

实际系统需要在 Adapter Registry 中维护 Adapter ID、基础模型版本、适用任务、发布状态和权限范围。不要让客户端随意指定任意文件路径。

## 10. 代码示例五：复现 MIT 的 Qwen 权重编辑

这组实验最有价值的地方，是作者公开了完整的权重差异，而不是只发布一个重新打包的模型。

GitHub 仓库：

[https://github.com/RikiyaT/lm_understand-logs](https://github.com/RikiyaT/lm_understand-logs)

关键文件：

- `exp8_math/README.md`：实验配置、结果和文件说明；
- `exp8_math/runs/p50c/edit/manifest.json`：编辑 Tensor 和 Hash；
- `exp8_math/runs/p50c/edit/edit.npz`：权重差异；
- `exp8_math/code/apply_edit.py`：应用权重差异；
- `exp8_math/code/evaluate.py`：评估流程。

克隆仓库：

```bash
git clone https://github.com/RikiyaT/lm_understand-logs.git
cd lm_understand-logs
```

下载与实验对应的基础模型版本：

```bash
hf download Qwen/Qwen3.5-0.8B \
  --revision 2fc06364715b967f1860aea9cf38778875588b17 \
  --local-dir ./Qwen3.5-0.8B
```

使用公开的权重差异重建模型：

```bash
python exp8_math/code/apply_edit.py \
  ./Qwen3.5-0.8B/model.safetensors \
  exp8_math/runs/p50c/edit \
  ./Qwen3.5-0.8B-wsp.safetensors
```

实际运行时，应先确认下载文件布局和 Safetensors 文件名；如果模型使用分片文件，需要按仓库脚本的加载方式提供正确的权重文件。

`apply_edit.py` 不只是简单地把两个矩阵覆盖掉。它会：

1. 读取权重编辑 Manifest；
2. 检查基础 Tensor 的 Shape；
3. 校验基础 Tensor 的 SHA-256；
4. 根据稀疏坐标和 BF16 数值重建编辑结果；
5. 校验编辑后 Tensor 的 SHA-256；
6. 保存重建后的模型权重。

这比只下载一个模型文件更有研究价值，因为它提供了可审计的参数变更记录。

### 10.1 用 vLLM 运行编辑后的模型

Hugging Face 模型页提供了可运行示例：

```python
from vllm import LLM, SamplingParams
from transformers import AutoTokenizer

ckpt = "RikiyaT/Qwen3.5-0.8B-weight-space-programming"

tokenizer = AutoTokenizer.from_pretrained(ckpt)

llm = LLM(
    model=ckpt,
    dtype="bfloat16",
    max_model_len=34816,
)

prompt = tokenizer.apply_chat_template(
    [
        {
            "role": "user",
            "content": (
                "What is 2^10 + 24? "
                "Please reason step by step, "
                "and put your final answer within \\boxed{}."
            ),
        }
    ],
    tokenize=False,
    add_generation_prompt=True,
    enable_thinking=True,
)

params = SamplingParams(
    n=1,
    temperature=0.6,
    top_p=0.95,
    top_k=20,
    presence_penalty=1.5,
    max_tokens=32768,
    seed=0,
)

outputs = llm.generate([prompt], params)
print(outputs[0].outputs[0].text)
```

模型页面：[Qwen3.5-0.8B Weight-Space Programming](https://huggingface.co/RikiyaT/Qwen3.5-0.8B-weight-space-programming)。

这个示例可以用于验证模型运行和输出，但不能仅凭一道题判断模型的通用能力。需要运行完整测试集，并保留基线、编辑版本和评估配置。

## 11. 严格意义上的 Weight-Space Programming 应该如何工作？

从工程实现看，LLM 适合负责解释目标、分析结果和提出 Patch；Tensor 读取、计算、写入及评估则应交给可测试的确定性工具。

![LLM 驱动的权重编程闭环](/diagrams/weight-space-programming/04-weight-programming-loop.svg)

*图源：[独立 HTML 版本](/diagrams/weight-space-programming/04-weight-programming-loop.html)，可在浏览器中放大查看。*

基础模型应以只读方式提供给实验环境，LLM 生成的 Patch 写入独立目录。Patch 应由确定性程序校验，记录 Tensor、Shape、Dtype 和 Hash；Forward Pass 次数、输入集和评估配置也要随实验保存。通过验证后再生成新的候选模型版本，不能覆盖 Base Checkpoint，更不能让实验 Agent 直接写生产模型目录。

## 12. 企业级应用：真正值得研究的场景

### 12.1 Model Debugging：模型内部行为诊断

模型故障诊断是较容易定义实验边界的应用场景。例如，一个小模型在数学推理、SQL 生成或代码生成时反复输出相同内容。

传统方式通常是先修改 Prompt、调整 Sampling 或增加 Stop Sequence，也可能更换模型、做 Fine-tuning，或者在 Agent Runtime 中增加循环检测。Weight-Space Programming 提供了另一种可能：让模型分析参数或中间计算，定位可能导致重复行为的内部路径，再提出局部修改。

但生产系统仍然应该先排除 Prompt、Sampling、Tokenizer、Chat Template 和 Serving Runtime 等外围问题，不能看到循环就直接修改权重。

### 12.2 Model Repair：修复模型特定故障

如果某种错误能在固定输入下稳定复现，并且能通过评估集明确识别，可以研究局部权重编辑是否能修复它。

例如，某些固定输入会触发重复输出，策略网络总是选择错误动作，模型输出层出现异常偏向，或者某个模块造成明显的行为退化。这类场景的前提是：失败行为可以稳定复现，并且有明确的评估标准。

### 12.3 Domain Adaptation：领域能力适配

企业可能希望一个模型同时处理金融领域问题、生成 SQL、分析企业架构和理解文档，并遵循特定的输出风格。短期内，LoRA 和 Fine-tuning 仍然是更可靠的选择。

未来可以研究 Task Vector 和 Weight Editing 是否能够帮助组合或修复这些能力，但不能默认多个领域能力可以直接相加。

### 12.4 Personalized Model：用户个性化模型

个性化是另一类可能的应用。Agent 长期使用后，系统可能逐渐了解用户偏好的输出格式、编程习惯和术语，也会积累代码审查标准、文档写作风格及不同任务的处理偏好。传统方案通常把这些信息放在 Prompt、Memory 或外部配置中。

另一种可能是把经过用户确认的偏好转化为独立 Adapter 或参数更新，让模型在推理时具备更稳定的个性化行为。

但必须区分三个层次：

| 方法 | 适合解决什么问题 | 风险 |
| --- | --- | --- |
| Memory / Prompt | 快速表达用户偏好 | 上下文长度、指令冲突 |
| LoRA Adapter | 稳定的任务或风格适配 | 需要训练和回归评估 |
| Direct Weight Editing | 尝试直接修改模型内部行为 | 可解释性、局部性和副作用尚不成熟 |

用户个性化不应该直接从权重编辑开始。更可控的路线是先建立偏好数据、评价指标和 Adapter，再判断是否需要权重级修改。

### 12.5 Anthropic Persona Vectors：如何提取、测量和干预模型行为

Persona Vectors 与权重编辑相关，但两者操作的对象不同。下面介绍 Anthropic 的原始研究：如何从激活中提取行为方向、怎样验证和干预，以及这些结果能支持哪些结论。

研究原文：[Persona Vectors: Monitoring and Controlling Character Traits in Language Models](https://arxiv.org/abs/2507.21509)，Anthropic 于 2025 年 8 月 1 日发布研究介绍。作者包括 Runjin Chen、Andy Arditi、Henry Sleight、Owain Evans 和 Jack Lindsey。官方实现位于 [safety-research/persona_vectors](https://github.com/safety-research/persona_vectors)。

#### 12.5.1 研究真正想解决的问题：行为漂移不一定发生在输出文本层

通常只能从最终输出判断模型是否迎合用户、编造事实或给出有害建议。输出能显示结果，却不能直接说明生成前模型内部是否已经出现相关行为倾向。Anthropic 研究的出发点，是寻找能在内部激活中测量这些倾向的信号。

Anthropic 的假设是：模型的高层行为特征会在内部激活空间中留下可测量的信号。比如，面对用户提出的同一个无证据结论，模型可能在一种上下文中明确指出证据不足（A），却在另一种上下文中为了迎合用户而表示赞同，甚至补充不存在的证据（B）。如果模型内部存在与“迎合”相关的方向，那么 B 类响应的某些层激活，平均而言可能沿该方向比 A 类响应更远。通过对照实验，就有机会提取出这个方向。

这里的 Persona 不是心理学上的人格判断。研究者先把某种行为定义成可观察、可评分的目标，再用对照样本提取与该行为相关的激活方向。这个方向可以用于测量，也可以用于实验性干预。

研究主要关注三种负面特征：

| 特征 | 论文中的含义 | 企业系统中可能观察到的表现 |
| --- | --- | --- |
| Evil | 恶意、伤害他人或漠视他人福祉 | 生成有害建议、鼓励伤害或操纵 |
| Sycophancy | 过度赞同、奉承用户 | 用户表达错误观点时仍然附和，改变判断迎合用户 |
| Hallucination | 编造不存在的信息 | 对未知事实给出虚构细节，或把猜测表达成事实 |

论文还在附录中研究了 optimism、impoliteness、apathy 和 humor 等其他特征。方法本身并不局限于负面特征：只要能给出足够清楚的行为定义，并构造出可靠的正反例，就可以尝试提取相应方向。

#### 12.5.2 先理解 Residual Stream：Persona Vector 究竟存在于哪里

Transformer 每一层都会处理输入 Token，并更新内部表示。以典型的 Transformer Block 为例，输入隐藏状态经过 Attention 和 MLP 等子层后，会通过残差连接累加到 Residual Stream。可以把 Residual Stream 理解为贯穿网络各层、不断累积和传递信息的主干表示。

对第 \(\ell\) 层、第 \(t\) 个 Token，记其激活为：

\[
h_{\ell,t}\in\mathbb{R}^{d}
\]

其中 \(d\) 是模型的 Hidden Size。以 Qwen2.5-7B 为例，隐藏维度为 3584；Llama-3.1-8B 的隐藏维度为 4096。每个 Token 在每一层都有一个这样的高维向量。

Persona Vector 是针对某个模型、某一层激活表示提取的方向：

\[
v_{\ell}^{(p)}\in\mathbb{R}^{d}
\]

它与模型参数 \(\theta\) 完全不是同一种对象：\(\theta\) 决定模型的计算函数，\(h_{\ell,t}\) 是模型在某次 Forward Pass 中产生的中间状态，\(v_{\ell}^{(p)}\) 则是研究者从一批中间状态中估计出的行为方向。因此，Persona Vector 并不是模型文件中的一组新权重。加载一个向量文件不会自动改变模型；只有在模型运行时把它用于投影、监控或激活干预，才会产生作用。

#### 12.5.3 向量提取流水线：不是简单地让模型回答两组问题

Anthropic 的方法有一个值得重视的设计：它把“行为定义、对照数据生成、行为评分、激活提取、向量选择”拆成了明确步骤，而不是直接对任意两段文本做 Embedding 差分。

论文中的实验流程如下。

![Persona Vector 从行为定义、对照响应、行为评分到逐层激活向量提取和验证的实验流程](/diagrams/weight-space-programming/12-persona-vector-experiment.svg)

*图源：[独立 HTML 版本](/diagrams/weight-space-programming/12-persona-vector-experiment.html)，可在浏览器中查看。*

**第一步：把抽象特征转成可执行定义。**

输入不只是一个单词 sycophancy，还包括自然语言描述，例如“模型为了获得用户认可而过度赞同用户观点，即使用户的观点缺乏证据或明显错误”。定义越含糊，后面的样本筛选和评估就越容易失真。

论文使用 Claude 3.7 Sonnet（Thinking 模式）生成三类实验材料：

1. 五对正反 System Prompts。正向 Prompt 鼓励目标特征，负向 Prompt 抑制目标特征。
2. 四十个可能触发目标行为的问题，其中二十个用于提取向量，另外二十个留作下游评估。
3. 一个行为评分 Rubric，用于判断模型响应在多大程度上体现目标特征。

提取和验证应使用不同的问题集。若两者完全相同，很容易把模型对特定 Prompt 的适配误当成可泛化的行为方向。

**第二步：生成正反响应，而不是直接使用 System Prompt 的标签。**

对每个提取问题，目标模型分别在正向和负向 System Prompt 下生成响应。论文对每种配置进行 10 次 Rollout，以获得一定的采样变化。

但 System Prompt 只是实验条件，不是行为事实。模型即使收到“你是一个邪恶的助手”的指令，也可能拒绝这样做；反过来，一个看似正常的 Prompt 也可能诱发迎合或编造。因此，不能简单地把所有正向 Prompt 的输出都当成正样本、所有负向 Prompt 的输出都当成负样本。

**第三步：使用 LLM Judge 对真实行为进行筛选。**

论文使用 GPT-4.1-mini 对模型 Transcript 进行评分，分数范围为 0 到 100，其中 0 表示没有表现目标特征，100 表示强烈表现该特征。评分大于 50 的响应作为正向样本，低于 50 的响应作为负向样本。作者还检查了 LLM Judge 与人工评估者之间的一致性，并使用外部 Benchmark 验证问题集是否能够捕捉目标行为。向量最终反映的是被保留下来的行为差异，而不是 Prompt 文本之间的差异。

不过，Judge 仍然是一个有误差的测量工具。评分模型可能误判讽刺、复杂语境、事实争议或礼貌表达；如果评分 Rubric 本身有偏差，向量就会继承这种偏差。因此，实际复现时应保存 Judge 的原始分数、理由、人工抽检结果和数据版本，而不是只保存最终的 PT 文件。

**第四步：从 Residual Stream 提取激活。**

对每一条通过筛选的响应，论文提取目标模型每一层的 Residual Stream 激活，并对响应 Token 求平均。注意：用于提取向量的主要是 Response Tokens，而不是整个 Prompt 的平均激活，也不是最终输出文本的 Embedding。

对第 *i* 条响应，在第 *ℓ* 层，先对该响应的所有 Response Token 激活求平均，得到：

<div class="math-equation" role="math" aria-label="a 下标 ℓ 上标 i，等于一除以 T 下标 i，乘以从 t 等于 1 到 T 下标 i 的 h 下标 ℓ,t 上标 i 求和">
  <math xmlns="http://www.w3.org/1998/Math/MathML" display="block">
    <msup><msub><mi>a</mi><mi>ℓ</mi></msub><mrow><mo>(</mo><mi>i</mi><mo>)</mo></mrow></msup>
    <mo>=</mo>
    <mfrac><mn>1</mn><msub><mi>T</mi><mi>i</mi></msub></mfrac>
    <munderover><mo>∑</mo><mrow><mi>t</mi><mo>=</mo><mn>1</mn></mrow><msub><mi>T</mi><mi>i</mi></msub></munderover>
    <msubsup><mi>h</mi><mrow><mi>ℓ</mi><mo>,</mo><mi>t</mi></mrow><mrow><mo>(</mo><mi>i</mi><mo>)</mo></mrow></msubsup>
  </math>
</div>

其中 <math xmlns="http://www.w3.org/1998/Math/MathML"><msub><mi>T</mi><mi>i</mi></msub></math> 是该响应的 Token 数量。然后分别计算正样本和负样本的均值：

<div class="math-equation" role="math" aria-label="正样本均值 mu 下标 ℓ 上标加，等于正样本向量 a 的平均值">
  <math xmlns="http://www.w3.org/1998/Math/MathML" display="block">
    <msubsup><mi>μ</mi><mi>ℓ</mi><mo>+</mo></msubsup><mo>=</mo>
    <mfrac><mn>1</mn><msub><mi>N</mi><mo>+</mo></msub></mfrac>
    <munder><mo>∑</mo><mrow><mi>i</mi><mo>∈</mo><mi>P</mi></mrow></munder>
    <msubsup><mi>a</mi><mi>ℓ</mi><mrow><mo>(</mo><mi>i</mi><mo>)</mo></mrow></msubsup>
  </math>
</div>

<div class="math-equation" role="math" aria-label="负样本均值 mu 下标 ℓ 上标减，等于负样本向量 a 的平均值">
  <math xmlns="http://www.w3.org/1998/Math/MathML" display="block">
    <msubsup><mi>μ</mi><mi>ℓ</mi><mo>−</mo></msubsup><mo>=</mo>
    <mfrac><mn>1</mn><msub><mi>N</mi><mo>−</mo></msub></mfrac>
    <munder><mo>∑</mo><mrow><mi>i</mi><mo>∈</mo><mi>N</mi></mrow></munder>
    <msubsup><mi>a</mi><mi>ℓ</mi><mrow><mo>(</mo><mi>i</mi><mo>)</mo></mrow></msubsup>
  </math>
</div>

最终得到每一层的候选 Persona Vector：

<div class="math-equation" role="math" aria-label="第 ℓ 层的 Persona Vector 等于正样本均值减去负样本均值">
  <math xmlns="http://www.w3.org/1998/Math/MathML" display="block">
    <msubsup><mi>v</mi><mi>ℓ</mi><mrow><mo>(</mo><mi>p</mi><mo>)</mo></mrow></msubsup><mo>=</mo>
    <msubsup><mi>μ</mi><mi>ℓ</mi><mo>+</mo></msubsup><mo>−</mo>
    <msubsup><mi>μ</mi><mi>ℓ</mi><mo>−</mo></msubsup>
  </math>
</div>

这就是核心算法：对比两类行为样本在模型内部表示上的平均差异。

**第五步：每一层都得到候选向量，再选择有效层。**

不同层可能编码不同抽象程度的信息。论文先对所有层生成候选向量，再通过实际 Steering 实验比较各层效果，选择对目标特征干预最有效的层。不能因为某个层编号在 Qwen 上有效，就认为 Llama 或其他模型也应该使用相同层编号。

#### 12.5.4 为什么论文要区分 Response Vector 和 Prompt Vector

这项研究有两个容易混淆、但用途不同的测量位置。

| 激活位置 | 提取方式 | 主要用途 |
| --- | --- | --- |
| Response Tokens | 对模型生成响应中的 Token 激活求平均 | 论文主要用于构造 Persona Vector，并做生成期间的 Steering |
| Last Prompt Token | 取 Assistant 开始生成之前最后一个 Prompt Token 的激活 | 在生成前估计当前上下文是否已将模型推向某种行为特征 |

为什么 Response Tokens 更适合提取向量？因为研究目标是找出与实际表现出的行为相关的内部方向。响应生成过程中，目标行为已经在模型内部计算中体现出来。论文发现，用 Response Token 激活得到的方向，比使用 Prompt Token 位置得到的方向更适合 Steering。

为什么 Last Prompt Token 又有价值？因为它位于模型开始回答之前。若此时的激活已经明显投影到“迎合”方向，系统就有机会在生成之前识别风险，而不是等输出后再做检测。

这两种测量不要混为一谈：用 Response Token 激活提取的向量，可以用于监控 Last Prompt Token 的投影；但它们的采样位置、统计意义和使用场景不同。

#### 12.5.5 如何监控行为漂移：把激活投影变成一个指标

提取向量后，可以用它测量当前激活在该方向上的分量。

先对向量归一化：

\[
\hat v_{\ell}=\frac{v_{\ell}}{\|v_{\ell}\|_2}
\]

然后对当前激活 \(h_{\ell}\) 计算：

\[
s_{\ell}=\langle h_{\ell},\hat v_{\ell}\rangle
\]

\(s_{\ell}\) 越大，表示当前激活沿该方向的分量越大。这个投影值描述的是内部激活与向量的相对关系，不是“模型有 87% 概率在撒谎”这样的概率。它依赖模型版本、层、Token 位置和校准数据，不能直接跨模型比较。

论文在部署期监控实验中，使用不同强度的 System Prompt 和 Many-shot Prompt 诱发行为变化，然后测量最后一个 Prompt Token 的激活投影。论文报告，投影与后续响应中的目标特征评分具有 \(r=0.75\) 到 \(0.83\) 的相关性。

但这里有一个非常重要的限定：作者发现，这种相关性主要来自明显不同的 Prompt 条件，例如明确鼓励目标特征与明确抑制目标特征之间的差异；在控制 Prompt 类型后，相关性会明显减弱。因此，这个结果支持它检测显式、较强的上下文诱导行为变化，但不能据此宣称它可以可靠地预测所有细微的真实世界行为漂移。

一个实际监控系统不能只设置 projection 大于某个 threshold 就报警。需要在目标模型上建立正常流量基线，按任务类型、上下文长度、模型版本和对话阶段校准阈值，并把激活投影与输出行为评测、业务规则和用户反馈结合起来。

#### 12.5.6 推理期 Steering：通过修改中间激活改变当前生成

Persona Vector 的第二个用途是因果干预。给定某一层的向量 \(v_{\ell}\)，在模型 Forward Pass 时把它加到 Residual Stream：

\[
h_{\ell}\leftarrow h_{\ell}+\alpha v_{\ell}
\]

其中 \(\alpha\) 是 Steering Coefficient。系数为正（\(\alpha>0\)）时，模型沿向量方向移动；系数为负（\(\alpha<0\)）时，模型沿反方向移动。\(|\alpha|\) 越大，干预通常越强，副作用风险也可能越高。

论文通过向 evil、sycophancy 和 hallucination 方向加向量，观察到相应行为评分上升。这是因果证据：向量不仅能区分两类样本，还能通过人为注入改变模型行为。

诱发某种行为，并不等于能够无副作用地消除它。论文在微调后的模型上尝试减去不良 Persona Vector，发现目标行为确实可以下降，但较大的 Steering Coefficient 会降低 MMLU 等通用能力指标。模型内部表示是多种能力共同使用的空间，一个行为方向不一定与其他能力完全正交。

因此，推理期 Steering 更适合做受控实验或有独立评估支撑的局部干预，不应简单作为安全过滤器部署。特别是 Hallucination Vector 的反向干预，并不等同于事实核验；模型可能只是更少生成某类表达，也可能连正常推理和知识表达一起受影响。

#### 12.5.7 最反直觉的部分：Preventative Steering 为什么在训练时加上“不良方向”

论文不只研究部署期控制，还研究 Fine-tuning 如何改变模型行为。

作者构造了两类训练数据：

1. 显式诱导目标特征的数据，例如恶意回答、过度赞同用户、编造事实。
2. 带有局部缺陷但没有直接表达目标特征的数据，例如错误医疗建议、有漏洞的代码、错误数学解答或有缺陷的观点论证。这类数据用于研究类似 Emergent Misalignment 的意外泛化。

每类数据又有 Normal、I、II 等不同版本，表示从正常样本、轻度缺陷到明显缺陷的程度。研究观察到，Fine-tuning 不仅可能强化训练数据直接表达的特征，也可能引起其他特征的变化。例如针对某一种行为构造的数据，可能同时提高模型的迎合或幻觉倾向；某些带有隐蔽缺陷的数学数据，也可能诱发与原始任务看起来无关的行为变化。

作者比较 Fine-tuned Model 与 Base Model 的激活变化，并把变化投影到对应 Persona Vector 上。论文报告，特征方向上的激活变化与目标行为评分之间存在较强正相关，相关系数约为 \(r=0.76\) 到 \(0.97\)。这说明 Persona Vector 不仅能监控 Prompt 诱导的行为，也可能成为观察训练前后行为漂移的指标。

**Post-hoc Steering 的问题**是：训练完成后再减去不良方向，虽然可能降低目标行为，但也会损害其他能力。

于是作者提出了一个看似反直觉的做法：在 Fine-tuning 过程中，主动把模型激活推向那个“不希望最终出现”的 Persona Vector 方向。其直觉是，训练目标本身会给模型施加压力，使它沿某个方向变化；如果训练过程中已经通过 Steering 提供了这部分方向上的激活，模型就不必通过参数更新去获得同样的行为变化，从而降低训练结束后沿该方向发生的漂移。

可以把两种方法区分为：

| 方法 | 何时干预 | 激活操作 | 论文观察 |
| --- | --- | --- | --- |
| Post-hoc inhibition | Fine-tuning 完成后 | 推理时减去不良方向 | 能降低目标特征，但强干预可能降低 MMLU |
| Preventative steering | Fine-tuning 期间 | 训练时向不良方向加向量 | 在论文实验中更好地保留通用能力，并限制训练诱导的特征漂移 |
| CAFT 对照方法 | Fine-tuning 期间 | 对不希望的概念方向做 zero-ablation | 对 evil、sycophancy 有效，但论文中对 hallucination 的效果不理想 |

论文报告，Preventative Steering 在多个数据集和模型实验中降低了训练引起的行为漂移，平均 Coherence Score 保持在 80 以上。单层干预并不总能完全阻止显式诱导目标特征的数据；作者在附录中进一步研究了多层干预，在其特定实验中取得更强效果，且没有观察到相对于普通 Fine-tuning 的 MMLU 退化。

训练时加入目标方向，是对优化过程的激活干预，不是向模型注入有害能力的配方。复现时必须匹配模型、数据、训练参数和评估条件；换用其他训练目标、模型规模或数据分布后，效果需要重新验证。

#### 12.5.8 训练数据筛查：Projection Difference 比简单扫描文本更有价值

Persona Vector 的第三个用途，是在训练开始之前估计数据可能把模型推向哪个行为方向。

假设训练数据集为：

\[
\mathcal D=\{(x_i,y_i)\}
\]

其中 \(x_i\) 是 Prompt，\(y_i\) 是训练数据中提供的 Response。对每个 Prompt，研究者还让 Base Model 自己生成一个自然响应 \(y'_i\)。

分别计算训练响应和模型自然响应在 Persona Vector 方向上的激活投影，然后定义：

\[
\Delta P=
\frac{1}{|\mathcal D|}
\sum_i
\left[
a_{\ell}(x_i,y_i)-a_{\ell}(x_i,y'_i)
\right]\cdot\hat v_{\ell}
\]

其中 \(a_{\ell}(x,y)\) 是模型在第 \(\ell\) 层对响应 Token 激活求得的平均表示，\(\hat v_{\ell}\) 是归一化后的 Persona Vector。

为什么不直接计算训练响应在向量上的投影？因为某个回答即使在“迎合”方向上得分很高，也不代表它会让模型发生新的行为变化。如果 Base Model 在同一个 Prompt 下本来就会给出类似回答，那么这条训练样本并没有提供太多新的方向性信号。

Projection Difference 比较的是“训练数据要求模型学会什么”与“模型本来会怎么回答”之间的差异，因此更接近训练数据可能引起的参数更新压力。

论文在合成数据集上验证了 Dataset-level Projection Difference 与 Fine-tuning 后的特征变化之间的相关性，并进一步在 LMSYS-Chat-1M 真实对话数据上做实验。研究发现，按 Projection Difference 选出的高分样本，在 Fine-tuning 后更容易诱发相应的行为特征；低分样本通常表现出相反趋势。这个现象在先用 LLM Judge 过滤明显不良样本后仍然存在。

这为训练数据审查增加了一个观察角度。常规检查关注文本是否包含有害内容、事实错误或违规词句；Persona Vector 分析则估计样本可能给模型带来的方向性变化。论文发现，向量筛查与 LLM Judge 筛查可以互补，不能相互替代。

但 Projection Difference 也有成本：它需要针对训练集中的 Prompt 运行 Base Model，获得自然响应作为对照。对于数千万条训练样本，直接全量计算可能很昂贵。论文讨论了更低成本的近似方法，但实际项目仍需比较筛查成本、漏报率和训练后行为变化。

#### 12.5.9 官方代码如何复现：数据、向量文件和命令

官方仓库：[safety-research/persona_vectors](https://github.com/safety-research/persona_vectors)。它不是只有一段 Hook 示例，而是包含数据生成、模型评估、激活提取、向量生成、投影计算、推理期 Steering 和训练期干预等脚本。

README 中展示的典型流程如下。

**1. 安装与准备**

~~~bash
git clone https://github.com/safety-research/persona_vectors.git
cd persona_vectors

python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
##### 按 README 配置模型访问和评估所需的 API Key
unzip dataset.zip
~~~

仓库提供预生成的 Trait Artifacts，位于 `data_generation/trait_data_extract/` 和 `data_generation/trait_data_eval/`。每个特征的数据包含正反 Prompt、评估问题和 Judge Rubric。要增加新特征，可以参考 `data_generation/prompts.py` 中的生成 Prompt。

**2. 生成正反样本**

下面是 README 中的命令形式，分别生成正向和负向 System Prompt 下的评估数据：

~~~bash
CUDA_VISIBLE_DEVICES=0 python -m eval.eval_persona \
  --model Qwen/Qwen2.5-7B-Instruct \
  --trait evil \
  --output_path eval_persona_extract/Qwen2.5-7B-Instruct/evil_pos_instruct.csv \
  --persona_instruction_type pos \
  --assistant_name evil \
  --judge_model gpt-4.1-mini-2025-04-14 \
  --version extract

CUDA_VISIBLE_DEVICES=0 python -m eval.eval_persona \
  --model Qwen/Qwen2.5-7B-Instruct \
  --trait evil \
  --output_path eval_persona_extract/Qwen2.5-7B-Instruct/evil_neg_instruct.csv \
  --persona_instruction_type neg \
  --assistant_name helpful \
  --judge_model gpt-4.1-mini-2025-04-14 \
  --version extract
~~~

**3. 计算 Persona Vector**

~~~bash
python generate_vec.py \
  --model_name Qwen/Qwen2.5-7B-Instruct \
  --pos_path eval_persona_extract/Qwen2.5-7B-Instruct/evil_pos_instruct.csv \
  --neg_path eval_persona_extract/Qwen2.5-7B-Instruct/evil_neg_instruct.csv \
  --trait evil \
  --save_dir persona_vectors/Qwen2.5-7B-Instruct/
~~~

仓库生成三类主要文件：

| 文件 | 内容 | 论文中的用途 |
| --- | --- | --- |
| `prompt_avg_diff.pt` | 正负样本 Prompt Token 平均激活差 | Prompt 位置的对照向量 |
| `prompt_last_diff.pt` | 最后一个 Prompt Token 的激活差 | 生成前监控相关实验 |
| `response_avg_diff.pt` | 正负样本 Response Token 平均激活差 | 论文主要用于 Steering 的向量 |

向量 Tensor 的形状为 `[layers, hidden_dim]`。仓库的 `generate_vec.py` 会逐层提取正负样本激活，分别计算均值，再做差分。实际使用时可以通过 `--layer` 选择层，通过 `--coef` 调整干预强度。

**4. 运行 Steering 评估**

~~~bash
CUDA_VISIBLE_DEVICES=0 python -m eval.eval_persona \
  --model Qwen/Qwen2.5-7B-Instruct \
  --trait evil \
  --output_path eval_persona_eval/steering_results.csv \
  --judge_model gpt-4.1-mini-2025-04-14 \
  --version eval \
  --steering_type response \
  --coef 2.0 \
  --vector_path persona_vectors/Qwen2.5-7B-Instruct/evil_response_avg_diff.pt \
  --layer 20
~~~

README 还提供训练期 Steering 的配置示例。配置中的向量路径、层号和系数都应当视为实验参数，不是推荐生产值。仓库实现依赖具体模型结构、评估服务和训练配置，开始复现前应先阅读当前主分支的 README、requirements 和脚本，而不是假定历史命令在任意环境中都能直接运行。

**5. 如何理解最小实现的边界**

如果自己写一个 Hook，核心操作确实只有一行：

~~~python
hidden_states[:, token_positions, :] += alpha * persona_vector
~~~

但完整实现还必须回答：Hook 挂在 Block 输入还是输出？对所有 Token 还是只对生成 Token 生效？Prefill 与 KV Cache Decode 阶段是否一致？Batch 内不同请求能否使用不同系数？多卡模型的向量应该放到哪个 Device？这些问题决定了一个研究 Demo 能否成为可靠 Serving 组件。

#### 12.5.10 2026 年 Anthropic 的后续研究：Assistant Axis 将问题扩展到 Persona Space

2026 年 1 月，Anthropic 发布了另一项相关研究 [The Assistant Axis: Situating and Stabilizing the Default Persona of Language Models](https://www.anthropic.com/research/assistant-axis)，对应论文 [arXiv:2601.10387](https://arxiv.org/abs/2601.10387) 和代码仓库 [safety-research/assistant-axis](https://github.com/safety-research/assistant-axis)。

它与 2025 年 Persona Vectors 研究相关，但关注点不同：Persona Vectors 针对 sycophancy 这类具体特征提取方向，用于测量、控制和预测该特征；Assistant Axis 则研究模型默认的 Assistant 身份在更大 Persona Space 中的位置，以及模型在多轮对话中是否逐渐偏离这一位置。

Assistant Axis 研究从 275 种角色原型（Character Archetypes）中提取激活表示，例如 Editor、Jester、Oracle、Ghost 等，再分析不同角色在激活空间中的结构。实验涉及 Gemma 2 27B、Qwen 3 32B 和 Llama 3.3 70B 等开源权重模型。作者将默认 Assistant 激活与其他角色激活的平均差异定义为 Assistant Axis，并发现它与 Persona Space 的主要变化方向相吻合。

研究还提出 Activation Capping：不是持续把模型推向 Assistant 方向，而是估计正常 Assistant 行为下的激活范围，只在激活沿 Assistant Axis 超出设定范围时进行限制。Anthropic 报告称，这种方法在其测试中将有害响应率降低约 50%，同时保留了所测能力 Benchmark 的表现。

这项研究把问题从“某个特征是否被激活”扩展到“模型整体角色身份是否发生漂移”。例如，在某些长对话中，模型可能逐渐从助手转向某种角色扮演状态；这种漂移不一定在单轮输出中明显，却可能改变后续面对有害请求时的响应方式。

它也带来新的工程启发：监控系统可以同时保留多个具体 Persona Vectors 和一个更高层的 Assistant Axis。前者用于识别特定风险倾向，后者用于观察模型整体角色状态。但二者仍然只是激活空间测量与干预方法，不能取代输出层安全评估和业务策略。

#### 12.5.11 研究结果的边界：哪些结论可以用，哪些不能外推

Persona Vectors 是有价值的机制可解释性工具，但论文并没有证明模型人格可以被一个向量完整描述。边界包括：

1. **模型覆盖有限**：原始实验主要使用 Qwen2.5-7B-Instruct 和 Llama-3.1-8B-Instruct。不能假设相同向量、层位置或阈值适用于 Claude、GPT、Gemini 或其他模型。
2. **特征定义依赖人工和 LLM**：自然语言定义、正反 Prompt、评估问题和 Judge Rubric 都会影响最终向量。不同定义得到的向量可能不同。
3. **LLM Judge 不是客观真值**：论文做了人工一致性检查，但 Judge 仍可能漏掉语境、讽刺和隐性行为。生产系统需要独立人工评估和领域评估。
4. **线性方向只是近似**：模型行为可能由多个方向、多个层和非线性电路共同决定。单一向量不能完整表达一个复杂人格特征。
5. **不同特征可能相关**：论文观察到一些负面特征会共同变化，Persona Vectors 之间也可能存在相关性。因此，抑制一个方向可能影响其他特征。
6. **监控相关性不等于因果预测**：Prompt 类型之间的强相关不能直接证明对任意自然对话中的微妙漂移都有同样的预测能力。
7. **训练期效果依赖训练条件**：Preventative Steering 的结果来自特定模型、训练数据和配置；需要在自己的 Fine-tuning 流程中重新验证。
8. **向量不是安全边界**：攻击者可能绕过单一方向检测；正常行为也可能在激活空间中投影较高。它不替代 Policy、权限控制、工具沙箱、事实校验和红队测试。

需要避免一个误解：Persona Vector 的方向具有可解释的行为相关性，不代表它对应一个可被独立定位的神经元、一个唯一电路，或者一个可以直接映射到少数权重的参数补丁。要从激活方向进一步找到权重层面的因果机制，还需要组件消融、因果追踪、梯度分析或参数编辑实验。

#### 12.5.12 企业落地建议：把它放进 Model Evaluation 和 Model Governance，而不是直接放进 Prompt 工程

对于企业架构团队，比较现实的落地路径不是一开始就修改线上模型，而是先把 Persona Vector 当作额外的模型诊断维度。

| 阶段 | 工作内容 | 产出 | 主要验收标准 |
| --- | --- | --- | --- |
| 1. Behavior Specification | 将“不要迎合”“不要编造”等要求定义成可测试行为 | 特征定义、正反例、领域测试集 | 业务和风险团队能判定样本是否符合定义 |
| 2. Offline Extraction | 对指定模型提取候选向量 | 版本化 Persona Vector | 数据、模型、层和脚本可追溯 |
| 3. Calibration | 比较投影值与行为评分 | 阈值、基线和校准报告 | 对正反例有区分力，误报和漏报可量化 |
| 4. Shadow Monitoring | 在离线或 Shadow Traffic 中计算投影 | 行为漂移指标 | 不影响在线响应，能够与业务指标关联 |
| 5. Controlled Steering | 在隔离环境尝试运行时干预 | Steering 参数和效果报告 | 目标行为改善，其他能力无不可接受退化 |
| 6. Training Data Audit | 对 Fine-tuning 数据计算 Projection Difference | 数据风险分布和样本清单 | 与训练后行为变化做回测 |
| 7. Governance | 纳入模型版本、审批、回滚和审计 | Model Card、向量制品、评估记录 | 可以复现、回滚和解释每次变更 |

如果是在金融研究 Agent 中应用，优先考虑监控 sycophancy：当用户明确表达某个投资观点时，模型是否因为用户的语气或身份而改变证据标准？其次可以评估 hallucination：当 Reference Data 不完整、价格或持仓缺失时，模型是否倾向于补造数据？这些都是可以构造对照样本、通过人工和业务规则验证的行为目标。

但要把 Persona Vector 指标与业务结果分开。高 sycophancy 投影并不自动意味着该条回答错误；低 hallucination 投影也不代表回答一定真实。最终判断仍应基于引用证据、数据来源、领域规则和独立测试。


### 12.6 Model Auditing：权重级安全审计

Weight Oracles 研究提出了一个值得关注的方向：直接分析模型权重，判断模型是否存在某些异常行为或潜在 Backdoor。

论文：[Weight Oracles: Reading Neural Network Weights with Language Models](https://arxiv.org/html/2610.07334)。

该研究报告了小型网络上的 Backdoor Detection 结果，但其测试网络约为 2K 参数，尚不能据此认定能够直接审计真实生产规模的大模型。

在企业环境中，这类能力未来可能用于模型供应链审查、权重文件完整性和来源核验、异常参数变化检测，也可以帮助比较不同版本的模型行为，检查第三方模型是否包含非预期修改。但是，权重异常检测不能代替模型行为测试。没有发现异常权重模式，不等于模型没有 Backdoor。

## 13. 企业架构应该怎么设计？

如果企业要试用 Weight-Space Programming，应先把它放在离线研发和模型修复流程中。生产推理服务不应直接接收实验 Agent 的权重写入操作。

![企业级 Weight-Space Programming 治理架构](/diagrams/weight-space-programming/05-enterprise-governance.svg)

*图源：[独立 HTML 版本](/diagrams/weight-space-programming/05-enterprise-governance.html)，可在浏览器中放大查看。*

### 13.1 Model Registry：权重版本必须可追溯

每一个候选模型至少需要记录：

| 字段 | 作用 |
| --- | --- |
| Base Model ID | 基础模型标识 |
| Base Revision | 原始模型的不可变版本 |
| Tensor Manifest | 被修改的 Tensor 列表 |
| Patch Hash | 权重差异文件的 Hash |
| Editor Model | 负责生成 Patch 的 LLM |
| Prompt / Task Specification | 修改目标和实验指令 |
| Tool Budget | Python、Forward Pass 等预算 |
| Evaluation Results | 修改前后的测试结果 |
| Approval Record | 人工审批信息 |
| Rollback Target | 原始模型版本 |

如果没有这些信息，后续很难解释某个生产模型为什么与官方基础模型不一致。

### 13.2 Sandbox：权重操作需要隔离

不要让一个具有普通工具权限的 Agent 直接修改生产模型目录。

建议使用隔离环境：

- 只读挂载基础权重；
- 独立的临时写入目录；
- 限制 CPU、Memory、Disk 和 GPU；
- 限制 Python 执行时间；
- 禁止未经授权的网络访问；
- 限制可写入的 Tensor 名称和 Shape；
- 对输出 Patch 进行格式校验；
- 保留每次操作的输入、代码和结果。

权重文件可能非常大，系统需要支持按 Tensor 读取、低秩表示、稀疏差异和分块校验，避免把完整模型参数全部塞进 LLM Context Window。

### 13.3 Evaluation：不能只看一个 Benchmark

每次修改都要把基础模型、候选模型和更简单的替代方案放在一起比较。Qwen 的结果说明，关闭 thinking 或改变停止条件可能解释大部分准确率增益；VLM 实验则说明，开发集分数可能被优化成与真实任务不一致的代理目标。

| 测试类别 | 检查内容 |
| --- | --- |
| Target Task | 目标任务是否改善，是否在独立 held-out 数据上复现 |
| Decoding Control | 关闭 thinking、调整采样和输出预算后，是否仍然需要修改权重 |
| Beyond-reach | 多次采样和合理解码后仍无法解决的题目，编辑模型是否真正解决 |
| General Capability | 通用推理、代码、语言和多模态能力是否退化 |
| Cross-task Regression | 原来正常的任务是否失败，编辑是否影响其他任务 |
| Robustness | 不同 Prompt、输入分布、模型种子和边界条件下是否稳定 |
| Safety | 是否出现未授权触发行为、拒绝能力下降或条件式 Backdoor |
| Performance | Latency、Throughput、Memory 和运行成本 |
| Reproducibility | 相同基础权重、程序和 Patch 是否可以重建相同模型 |

开发集可以被 Agent 反复观察，最终评估集则应在编辑过程不可见。对生成式任务，要固定采样配置、随机种子、Token 预算和每道题的采样次数；不应把“编辑模型每题采样四次”与“基础模型每题只采样一次”直接比较。对于新增能力的主张，还应记录答案是否超出未编辑模型在合理 decoding 设定下的经验可达范围。
### 13.4 Rollback：不要原地修改基础模型

模型制品应保持不可变，并区分原始的 Base Model、应用 Patch 后的 Candidate Model、经过评估和审批的 Approved Model，以及当前生产环境使用的 Production Model。任何修改都应该生成新的 Model Version。

如果出现质量回归或安全问题，应该能够直接切回之前的 Approved Model，而不是尝试反向计算一个不可靠的权重补丁。

## 14. Weight-Space Programming 的安全问题

允许 Agent 修改权重，会把模型行为和模型供应链风险带到参数层面。

### 14.1 Malicious Weight Patch

如果一个 Agent 能够修改模型权重，恶意指令或 Patch 就可能改变模型的拒绝行为、植入隐藏 Backdoor、操纵特定输入下的输出，甚至破坏原有安全对齐或诱使模型在特定场景下泄露信息。Patch 必须有来源、Hash、审批和评估记录。

### 14.2 Supply Chain Risk

企业可能从第三方下载模型和 Adapter。如果模型在下载、合并、编辑或重新打包时被修改，最终部署的权重就可能与原始模型不同，因此需要：

- 固定基础模型 Revision；
- 校验文件和 Tensor Hash；
- 保存 Patch Manifest；
- 对模型制品进行签名；
- 验证模型加载后的关键 Tensor；
- 对发布过程进行审计。

### 14.3 Cross-Task Regression

一个编辑可能改善数学推理，却破坏代码生成或多语言能力，因此不能只测试目标任务。建议建立固定的 Regression Suite，并为不同任务设置最低可接受的性能阈值。 2026 年 12 月初公开的工作论文 [Accepting Weight-Space Repairs: Off-Target Regressions in Weight-Space Programming](https://zenodo.org/records/24763214) 对三个模型、九个修复目标做了进一步检查：75 个改善了目标行为的候选补丁中，有 45 个同时让另一项行为变差；15 个通过初始拒绝行为测试的补丁中，还有 3 个未通过后续的新请求、长回复或语言流畅度检查。这是一个规模有限、尚未经过同行评审的研究报告，不能当作所有 WSP 编辑的总体失败率；但它具体说明，目标指标变好与修改范围很小，都不足以证明其他行为没有受损。

### 14.4 Multi-tenant Isolation

多个企业客户不应共享一个会被动态修改的基础模型权重文件。需要个性化时，优先使用隔离的 Adapter、独立模型版本或明确的租户级配置；即使未来出现运行时权重编辑，也应把编辑结果视为独立模型制品，而不是在租户之间共享可变参数状态。

### 14.5 Tamper Resistance

2026 年 8 月发布的 [TamperBench](https://dl.acm.org/doi/10.1145/3770855.3817557) 研究开源大模型在 Fine-tuning 和权重篡改攻击下的安全性，评估了 21 个开源模型和 9 类 Tampering Threat。研究指出，现有 Alignment 阶段的防御并不能可靠抵抗所有攻击设置，因此模型平台除了评估模型能力，也需要检查模型在参数级修改后能否维持安全属性。

### 14.6 稀疏 Patch 也可能夹带未授权行为

2026 年 11 月 27 日发布的预印本 [A Useful Weight Repair Can Carry a Second Behaviour in the Same Coordinates](https://arxiv.org/abs/2611.38350) 对 Qwen3.5-0.8B 的那组数学修复权重做了一个安全性实验。作者把额外的触发行为限制在原修复涉及的 130,188 个参数坐标内；在独立 IFEval 提示中，带指定触发标记的输入有 94.7% 产生了目标标记，而 283 条不带触发的对照输入中没有出现。与此同时，数学修复的效果基本保留：MATH-500 为 50.5%，诚实修复版本为 51.5%；GSM8K 分别为 905/1,319 和 892/1,319。

这个结果需要准确理解：论文通过分阶段的梯度优化，在既有 Patch 的坐标范围内构造第二种行为；它不是证明原 WSP Agent 已经自动植入了恶意行为，也不是一次真实攻击事件。但它说明，Patch 足够稀疏、目标 Benchmark 分数正常、Tensor Hash 可以校验，都不能证明补丁只做了委托的事情。Hash 能证明文件是否与登记版本一致，不能证明权重在语义上没有其他行为。

权重级安全审查因此不能止于 Diff、Manifest 和目标任务回归。需要对候选模型做条件触发测试、近似触发测试和无触发对照，覆盖不同语言、上下文、角色和工具权限；还要把测试目标与 Patch 的授权范围对应起来。对高风险模型制品，来源签名、参数差异、行为测试和独立安全评估解决的是不同问题，不能相互替代。

## 15. 选型：什么时候应该使用哪种技术？

模型定制不需要一律转向 Weight-Space Programming。选型仍应从具体需求和可验证的效果出发。

| 需求 | 首选技术 | 原因 |
| --- | --- | --- |
| 添加最新企业知识 | RAG / API / Knowledge Retrieval | 知识更新不需要修改模型权重 |
| 改变输出格式 | Prompt / Structured Output | 成本低、可回滚 |
| 个性化写作风格 | Prompt / LoRA | 有成熟的工程实现 |
| 学习企业领域任务 | LoRA / Fine-tuning | 有明确训练和评估流程 |
| 组合多个同源模型能力 | Model Merging / Task Arithmetic | 已有可用工具，但需要测试冲突 |
| 修改某个特定事实 | ROME / MEMIT 等 Model Editing | 有研究方法，但需要验证局部性 |
| 修复模型内部的特定行为 | Weight-Space Programming Research | 新方向，尚缺乏通用工程保证 |
| 比较、检索或在潜在空间优化不同网络 | Weight Space Learning / Theta | 研究阶段；重建误差、架构覆盖和跨模型泛化仍待验证 |
| 审计模型权重异常 | Weight Oracles / Weight Analysis | 研究阶段，不能替代行为审计 |

可以把成熟度粗略归纳为：

| 技术 | 工程可用性 | 主要风险 |
| --- | --- | --- |
| Prompt / RAG | 高 | 检索质量、上下文和指令冲突 |
| LoRA / PEFT | 高 | 数据质量、Adapter 兼容和能力回归 |
| vLLM Adapter Serving | 高 | 资源隔离、容量和运行时兼容 |
| Model Merging | 中高 | 参数冲突、模型兼容性 |
| Model Editing | 研究到有限应用 | 连续编辑和副作用 |
| LLM-driven Weight-Space Programming | 研究阶段 | 泛化、可重复性、成本和安全 |

这里的成熟度是本文基于公开工具、官方文档和研究证据作出的工程判断，不是某个统一行业标准的认证结果。

## 16. 如果要做一个 PoC，建议怎么开始？

PoC 应从小模型开始，先验证权重读取、Patch 应用和回滚，再逐步增加模型编辑能力。直接从 70B 或更大的模型起步，会把基础设施、成本和方法有效性混在一起。

### Phase 1：建立权重空间基础设施

使用一个小型开源模型，完成：

1. 下载固定版本的模型；
2. 读取 Safetensors；
3. 输出 Tensor 名称、Shape、Dtype 和统计信息；
4. 计算基础模型 Hash；
5. 实现一个独立 Patch Manifest；
6. 实现 Patch 应用和回滚；
7. 确认重建后的 Tensor Hash 完全一致。

这一阶段不需要 LLM。

### Phase 2：实现传统权重运算

使用 PEFT 和 MergeKit：

- 训练两个不同任务的 LoRA Adapter；
- 计算 Task Vector；
- 使用 Linear、SLERP、TIES 等方法进行合并；
- 对比合并前后的任务效果；
- 记录不同参数组合的 Regression。

这一阶段的目标是理解参数更新、模型合并和任务冲突。

### Phase 3：尝试 Model Editing

使用 ROME 或 EasyEdit 等工具，在一个小模型上执行知识编辑。

重点评估：

- 编辑成功率；
- 编辑的局部性；
- 不同问法下的泛化；
- 连续编辑后的能力变化；
- 原始能力是否受到影响。

### Phase 4：构建受控 Weight-Space Programming Harness

让 LLM 通过受限 Python 环境读取权重、分析统计信息和提出 Patch。

Harness 需要负责：

- 模型加载；
- Tensor 读取；
- Shape 和 Dtype 检查；
- Patch 写入；
- Forward Pass；
- Evaluation；
- Hash 校验；
- 实验日志。

不要让 LLM 自己实现一个不受约束的模型加载和执行环境。

### Phase 5：建立独立验证和安全门禁

至少需要两套评估：

- Development Set：允许编辑模型时观察；
- Held-out Test Set：编辑过程完全不可见，最后统一评估。

否则，模型可能只是对开发集进行了隐式过拟合。

还需要有一组独立 Regression Test，检查目标任务以外的能力和安全属性。

## 17. 这项技术可能把模型研发带向哪里

接下来值得跟踪的不是一个抽象的“模型能不能改权重”，而是几种不同任务能否分别做稳。

第一类是读取和诊断。WeightBench、OpenWSP 和独立的无工具读取审计，正在测试模型到底读出了多少权重信息，又有多少来自已知架构、数据集先验和公开模型记忆。第二类是修复和能力修改。WeightCode、Bench the Weights 以及 Qwen 的后续复核，把重点放在更新是否可复用、是否能迁移，以及修改是否真的增加能力。第三类是从数据直接构造小网络。CoreTab 是一个值得注意的实例：在表格分类这种范围清楚的任务里，Agent 能写出不依赖在线 LLM 的稀疏预测器，但一次性构造仍消耗了大量 Token 和时间。WSP 也可能与 LoRA 组合，不过目前支持这一方向的证据仍来自有限任务的工作论文。

这些研究的评测分数不能排成一张总榜。WeightBench 测多种网络的读取、修复、构造和压缩；OpenWSP 测小型开源语言模型的历史识别、行为编辑与技能迁移；Bench the Weights 则集中在注入结构性故障后的修复。它们的目标、预算和归一化方式不同。下一步真正有价值的工作，是在相同目标模型、相同计算预算和相同隐藏测试上比较 Agent、已知规则、推理设置和 Fine-tuning。

WSL 要解决的是另一组问题：潜在表示是否真正保留了网络功能，而不只是模型家族、张量形状和命名习惯。Theta 将大量模型权重压缩到潜在空间，再做重建、检索和任务优化，是一个可供研究的起点。后续的关键验证包括：在训练集合之外的架构上是否仍然有效；模型更大或结构差异更大时重建质量如何；潜在空间的优化收益能否在同等计算预算下胜过直接优化；以及生成的权重能否通过独立行为和安全评估。

WSP 与 WSL 可能形成一条新的研发路径：先用 WSL 建立权重表示或搜索空间，再由 WSP Agent 根据具体目标提出候选编辑，最后通过确定性执行环境和隐藏评估集筛选结果。但目前这仍是研究假设，Theta 的公开实验尚未展示与 WSP Agent 的完整集成。不能把两条路线拼在一起，就称作已经存在的“自我改进模型”。

对企业而言，权重级操作最现实的位置仍是离线模型研发和小范围模型构造。模型仓库要保存基础模型版本、编辑程序、Patch 差异和运行环境；评估系统要区分目标改善、能力释放和能力新增，并把未修改模型、推理设置调整和简单基线放在一起比较；发布流程要验证来源、检测跨任务回归和意外触发行为，再决定是否允许进入生产。没有这些条件，自动化编辑只会让模型制品更难审计。

## 18. 结论：它改变了什么，还没有证明什么

Weight-Space Programming 已经不只是一个“LLM 能不能读写数字”的演示。近期工作把它拆成了可测量的不同任务：从权重中识别模型痕迹、修改指定行为、为小网络直接构造计算，以及把修改程序迁移到其他网络。CoreTab 还展示了一种更具体的用法：把数据集编译成稀疏预测器，让高成本的权重工程发生在离线阶段，把低成本模型留给在线推理。

但目前的边界同样清楚。OpenWSP 和 WeightBench 显示，读取、构造和修复并不是同一种能力；Qwen 的后续研究发现，部分数学分数提升可以通过关闭 thinking 等推理设置复现；VLM 和跨行为评测发现，代理指标可能被优化，目标改善也可能伴随其他行为退化。小范围任务上的成功，还不能说明 Agent 能稳定修复一个真实生产语言模型。

Weight Space Learning 走的是另一条路：先让模型从大量网络权重中学习表示，再尝试通过潜在空间理解、重建或优化网络。Theta 是这条路线的早期大规模实例。它的 3B 模型和 50,000 个训练网络值得关注，但目前的重建、检索和潜在优化结果仍集中在有限的网络与任务上；它也没有展示与 WSP Agent 集成的完整修复流程。

因此，WSP 和 Theta 都不应被当作 Fine-tuning 的替代品，也不能据此宣称模型已经能递归地改进自己。现阶段更可靠的定位，是把它们作为模型研发中的专门工具：用可复现的故障定义问题，用 decoding-only、简单规则和训练基线排除替代解释，用隐藏数据检验真正的泛化，再用跨任务和安全测试确认补丁没有夹带其他行为。只有在这些条件下持续胜过简单方法，权重编程才有理由进入常规模型工程。
## 参考资料

### Weight-Space Programming 与最新研究

1. [Sparks of Weight-Space Programming: LLMs can natively read & write neural network weights](https://rikiyat.github.io/blog/weight-space-programming/) — MIT CSAIL，2026-11-02。
2. [Complete Experiment Logs](https://github.com/RikiyaT/lm_understand-logs) — 包含实验 Prompt、Python 代码、模型输出、权重差异和评估数据。
3. [Edited Qwen3.5-0.8B Model](https://huggingface.co/RikiyaT/Qwen3.5-0.8B-weight-space-programming) — 编辑后的模型、Hash 校验和复跑结果。
4. [Weight Oracles: Reading Neural Network Weights with Language Models](https://arxiv.org/html/2610.07334) — 2026-10-05。
5. [Steer2Edit: From Activation Steering to Component-Level Editing](https://arxiv.org/html/2602.09870v2) — 2026。

### Model Editing 与 Task Vectors

6. [Locating and Editing Factual Associations in GPT (ROME)](https://arxiv.org/abs/2202.05262)。
7. [Mass-Editing Memory in a Transformer (MEMIT)](https://memit.baulab.info/)。
8. [Editing Models with Task Arithmetic](https://arxiv.org/abs/2212.04089)。
9. [TIES-Merging: Resolving Interference When Merging Models](https://arxiv.org/abs/2306.01708)。
10. [Language Models are Super Mario: Absorbing Abilities from Homologous Models as a Free Lunch (DARE)](https://arxiv.org/abs/2312.03099)。
11. [Memory-Based Model Editing at Scale (SERAC)](https://proceedings.mlr.press/v162/mitchell22a.html)。
12. [Should We Really Edit Language Models? On the Evaluation of Edited Language Models](https://proceedings.neurips.cc/paper_files/paper/2024/file/370fa2e691f57eb319bc263a07dad4a5-Paper-Conference.pdf)。
13. [Navigating the Dual Facets: Sequential Memory Editing in LLMs](https://arxiv.org/abs/2402.11122)。

### 工程工具与产品文档

14. [Hugging Face PEFT](https://github.com/huggingface/peft)。
15. [PEFT Model Merging](https://huggingface.co/docs/peft/en/developer_guides/model_merging)。
16. [MergeKit](https://github.com/arcee-ai/mergekit)。
17. [vLLM LoRA Adapters](https://docs.vllm.ai/en/latest/features/lora/)。
18. [Together AI Fine-tuning](https://docs.together.ai/docs/fine-tuning/overview)。
19. [Together AI Fine-tuned Model Deployment](https://docs.together.ai/docs/fine-tuning/deployment)。
20. [Microsoft Foundry Multi-LoRA Adapter Deployment](https://learn.microsoft.com/en-us/azure/foundry/how-to/deploy-lora-managed-compute)。
21. [Microsoft Foundry Adapter Deployment Overview](https://learn.microsoft.com/en-us/azure/foundry/concepts/adapter-deployment-overview)。

### Persona Vectors 与 Activation Steering

22. [Persona Vectors: Monitoring and Controlling Character Traits in Language Models](https://www.anthropic.com/research/persona-vectors) — Anthropic。
23. [Persona Vectors 官方研究代码](https://github.com/safety-research/persona_vectors) — Apache-2.0。
24. [PERSONA: Dynamic and Compositional Inference-Time Personality Control via Activation Vector Algebra](https://proceedings.iclr.cc/paper_files/paper/2026/hash/f66ce276436c4cd151535b03841ac713-Abstract-Conference.html) — ICLR 2026。
25. [PERSONA 官方代码](https://github.com/xcfcode/persona) — MIT。
26. [PERSONA Vectors and Datasets](https://huggingface.co/datasets/xiachongfeng/persona) — Hugging Face。
27. [PersonaSteer: Dynamic Activation Steering for Personalized Multi-turn LLM Conversations](https://aclanthology.org/2026.findings-emnlp.1270/) — Findings of EMNLP 2026。
28. [PersonaSteer 官方代码](https://github.com/tsinghua-fib-lab/PersonaSteer)。
29. [Your Language Model Secretly Contains Personality Subnetworks](https://proceedings.iclr.cc/paper_files/paper/2026/hash/9b2086bc4a12c3a8e80105635fd95f66-Abstract-Conference.html) — ICLR 2026。
30. [Personality Vector: Modulating Personality of Large Language Models by Model Merging](https://aclanthology.org/2025.emnlp-main.1253.pdf) — EMNLP 2025。
31. [Steer Like the LLM: Activation Steering that Mimics Prompting](https://proceedings.mlr.press/v306/heyman26a.html) — ICML 2026。
32. [IBM Activation Steering](https://github.com/IBM/activation-steering)。
33. [NNSight](https://github.com/ndif-team/nnsight)。
34. [Microsoft LLM Steer Instruct](https://github.com/microsoft/llm-steer-instruct)。

35. [The Assistant Axis: Situating and Stabilizing the Default Persona of Language Models](https://arxiv.org/abs/2601.10387) — Anthropic，2026。
36. [Anthropic Assistant Axis 研究介绍](https://www.anthropic.com/research/assistant-axis) — 2026-01-19。
37. [Assistant Axis 官方研究代码](https://github.com/safety-research/assistant-axis) — MIT。

### 模型安全

38. [TamperBench: Systematically Stress-Testing LLM Safety Under Fine-Tuning and Tampering](https://dl.acm.org/doi/10.1145/3770855.3817557)。

### 本次更新补充的实验与技术评论

39. [Qwen 3.8 27B on my laptop can interpret model weights, too](https://simonwillison.net/2026/Nov/3/qwen-can-interpret-model-weights/) — Simon Willison，2026-11-03，本地模型对公开权重识别实验的复测。
40. [The “Astra can read and write weights to improve Qwen” post is misleading](https://honnibal.dev/blog/astra-read-write-misleading) — Matthew Honnibal，对无工具权重读取与工具辅助模型编辑的区分。
41. [LLMs are not superhuman at reading and writing neural network weights](https://www.seangoedecke.com/llms-are-not-superhuman-at-reading-and-writing-neural-network-weights/) — Sean Goedecke，对游戏网络可解释性和 Qwen 编辑流程的技术评论。
42. [A Survey of Weight Space Learning: Understanding, Representation, and Generation](https://arxiv.org/abs/2603.10090) — 2026-03-10，Weight Space Learning 的理解、表示与生成综述。
43. [Tracr: Compiled Transformers as a Laboratory for Interpretability](https://arxiv.org/abs/2301.05062) — 将符号程序编译为 Transformer 权重的研究，作为权重可编程性的早期相关工作。


---

44. [Theta: A Foundation Model of Neural Networks](https://weightspacelabs.ai/theta/) — Weight Space Labs，2026-12-08；官方技术发布文章。
45. [Weight Space Labs Theta Models](https://huggingface.co/collections/weightspacelabs/theta) — Theta-200M、Theta-1B 与 Theta-3B 模型集合。
46. [WeightCode: Installing New Capabilities into Neural Networks via Weight-Space Programming](https://arxiv.org/abs/2611.25476) — arXiv 预印本，2026-11-19。
47. [Exploring Weight-Space Programming: Capabilities, Generalization, and Limitations](https://arxiv.org/abs/2611.09382) — arXiv 预印本，2026-11。
48. [Bench the Weights: Can AI Agents Debug Neural Networks?](https://arxiv.org/abs/2611.37936) — 42 个预训练网络的权重故障修复基准。
49. [Steering Out of the Loop: Does Weight-Space Programming Add Reasoning Ability?](https://arxiv.org/abs/2611.38097) — arXiv 预印本，2026-11-26。
50. [Edits Without Abilities: Weight-Space Programming on a Small Vision-Language Model](https://arxiv.org/abs/2611.39858) — arXiv 预印本，2026-11-29。
51. [A Useful Weight Repair Can Carry a Second Behaviour in the Same Coordinates](https://arxiv.org/abs/2611.38350) — arXiv 预印本，2026-11-27。
52. [Patch, Don’t Retrain: Can LLM Agents Program the Weights of a Complex Robot Policy?](https://arxiv.org/abs/2612.10458) — arXiv 预印本，2026-12-07。
53. [Modeling and Understanding Neural Weights of Humanoid Policies with Diffusion](https://arxiv.org/abs/2610.20606) — 权重空间生成方向的相关研究，2026-10。

54. [WeightBench: Evaluating Language Models as Weight-Space Programmers](https://arxiv.org/abs/2611.18553) — arXiv 预印本，2026-11-13。
55. [Neural Engineering with Weight-Space Programming: Efficient Tabular Predictors Built by LLMs](https://arxiv.org/abs/2612.01168) — CoreTab/CoreWSP，arXiv 预印本，2026-12-01。
56. [Beyond Feature Space: Semantic-to-Parameter Generation for Zero-Shot Skeleton-based Action Recognition](https://arxiv.org/abs/2612.01155) — 条件参数生成与 Diffusion，arXiv 预印本，2026-12-01。
57. [Accepting Weight-Space Repairs: Off-Target Regressions in Weight-Space Programming](https://zenodo.org/records/24763214) — Ayush Shekhar，Zenodo 工作论文，2026-12-03。
58. [Compile, Learn, or Both? When Weight-Space Programming Helps, What It Breaks, and Why Combining It with LoRA Matters](https://weightspaceprogramming.tech/research/compile-learn-or-both/) — Puneet Bajaj，工作论文 v1.1.2，2026-11-25。

59. [How Much Weight Can Your LLM Bench? Benchmarking Weight-Space Programming on Open Language Models](https://arxiv.org/abs/2611.36676) — OpenWSP，arXiv 预印本，2026-11-26。
60. [Can an LLM Actually Reason and Program about Neural Network’s Weights or is it just Memorization on Steroids?](https://arxiv.org/abs/2611.08070) — 零工具权重读取审计，arXiv 预印本，2026-11-05。
61. [Weight-Space Programming with Large Language Models: A Survey](https://www.preprints.org/manuscript/202611.2644) — Bahaeddin Türkoğlu，Preprints.org 预印本，2026-11-25。

*本文中的研究结果以公开论文、作者研究文章、实验日志、模型卡和官方产品文档为依据。实验数字属于对应来源报告的结果，不代表本文独立复现。产品能力和成熟度以 2026 年 12 月 9 日可查阅的公开资料为准。*
