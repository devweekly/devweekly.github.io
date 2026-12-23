---
author: W
featured: false
draft: false
description: 2026 年底重新审视 JAX、PyTorch、Keras、TensorFlow、scikit-learn 与 Transformer：它们在 Foundation Model、传统 ML 和新算法研究中的真实位置。
pubDatetime: 2026-12-23T04:00:00Z
title: 2026 年底，机器学习框架还有价值吗？从 JAX、PyTorch 到 Transformer 与新算法
tags:
  - machine-learning
  - deep-learning
  - jax
  - pytorch
  - keras
  - transformer
  - research
---

# 2026 年底，机器学习框架还有价值吗？从 JAX、PyTorch 到 Transformer 与新算法

现在开发 AI 应用，很多团队已经不再自己训练模型。直接调用 OpenAI、Anthropic 或其他模型服务，接入 RAG、Agent、工具调用，就能交付相当复杂的产品。开源模型也越来越容易部署，微调通常可以交给现成的训练工具。

这容易产生一个疑问：JAX、PyTorch、Keras、TensorFlow 这些传统机器学习库，还有必要学习和使用吗？Transformer 已经成为大模型的主流架构，是否意味着传统机器学习算法和框架正在退出舞台？

答案取决于讨论的是哪一层。**Transformer 是模型架构，PyTorch 和 JAX 是数值计算、自动微分与训练框架，Keras 是模型开发 API，scikit-learn 是传统机器学习工具箱。它们不是同一类东西，也不存在谁取代谁的简单关系。**

截至 2026 年 12 月，主流 Foundation Model 的研发和训练仍然高度依赖这些框架。变化在于：框架不再独自承担全部工作，编译器、分布式训练系统、专用 Kernel、数据管道和推理 Runtime 已经成为同等重要的组成部分。同时，传统机器学习仍然在结构化数据、预测、推荐、风控和科学计算中发挥作用；研究界也在持续提出新的优化器、网络结构和学习算法。

## 1. 先把几个容易混淆的层次分开

讨论技术是否过时，首先要避免把模型、算法、框架和运行时混为一谈。

| 层次 | 代表技术 | 负责什么 |
|---|---|---|
| 学习算法与优化方法 | SGD、AdamW、Muon、NorMuon、XGBoost、PPO、GRPO | 如何从数据中学习、更新参数或选择动作 |
| 模型架构 | Transformer、CNN、RNN、Mamba、MoE、Diffusion、Neural Operator | 如何组织计算、表示信息和建立输入输出关系 |
| 模型开发与训练框架 | PyTorch、JAX、TensorFlow、Keras | 张量计算、自动微分、模型定义、训练循环 |
| 编译与 Kernel | XLA、TorchInductor、Triton、Pallas、CUDA Kernel | 将模型计算转成硬件高效执行的程序 |
| 分布式训练 | FSDP、Megatron-LM、TorchTitan、Pathways | 将训练任务分配到多 GPU、多节点或 TPU |
| 推理与服务 | vLLM、SGLang、TensorRT-LLM、JAX Serving | 批处理、KV Cache、调度、模型服务 |

Transformer 并没有替代反向传播、自动微分或优化器。一个 Transformer 模型仍然需要计算 Loss、求梯度、更新权重；这些工作通常由 PyTorch 或 JAX 完成。训练规模扩大以后，FSDP、Megatron、TorchTitan 等系统再负责切分参数、梯度、优化器状态和计算任务。

同样，vLLM 和 SGLang 主要解决模型推理与服务问题，并不意味着它们可以代替训练框架。它们与 PyTorch、模型格式、Kernel 和硬件 Runtime 之间存在明确的分工。

## 2. PyTorch：Foundation Model 研发和训练的主力工具之一

PyTorch 的价值没有因为 LLM 出现而下降。它的动态执行方式、自动微分、算子生态、分布式训练能力和大量模型实现，使它成为许多研究团队与开源模型项目的基础。

这里有两个比市场份额统计更有意义的公开实践。

### Meta TorchTitan：围绕 PyTorch 构建大模型训练系统

Meta 的 TorchTitan 是 PyTorch 原生的大规模生成式 AI 训练参考平台，目标是把大模型预训练和后训练需要的并行策略、训练配方和系统优化整理成可复用实现。公开材料列出了 Llama、Qwen、MoE 和 Diffusion Transformer 等训练场景。

它的意义不在于又出现了一个训练脚本，而在于大规模模型训练仍然需要框架提供的 Tensor、Autograd、算子和分布式原语。模型越大，越需要把模型代码与并行策略、通信、Checkpoint、Kernel 优化配合起来。

- 项目：[TorchTitan](https://github.com/pytorch/torchtitan)
- 相关工程说明：[Integrating TorchTPU into TorchTitan](https://developers.googleblog.com/en/integrating-torchtpu-into-torchtitan-and-optimizing-models-for-tpu/)

### TorchTPU：PyTorch 不再只能与 NVIDIA GPU 绑定

2026 年 10 月，Google 与 Meta 公布了 TorchTPU。它为 PyTorch 提供原生 TPU Backend，目标是让已有 PyTorch 工作负载能够在 Google TPU 上运行，而不是要求团队把模型整体重写成 JAX。

公开介绍提到，TorchTPU 支持 eager 与编译执行、torch.compile、DTensor 分片，并验证了 Hugging Face Transformers、Diffusers、TorchTitan、vLLM、SGLang 等生态的部分工作负载。Google 还公开了基于 TorchTitan 的 TPU 训练适配工作。

这件事说明了两个问题：PyTorch 的生态影响力足以推动硬件厂商主动适配；框架与硬件之间的边界也正在变得更开放。它并不表示所有 TPU 工作负载都已经与 CUDA 完全等价，TorchTPU 仍在持续开发，具体算子覆盖、性能和分布式能力必须按模型与版本验证。

- 官方发布：[Introducing TorchTPU](https://pytorch.org/blog/introducing-torchtpu/)
- Google 工程说明：[Integrating TorchTPU into TorchTitan](https://developers.googleblog.com/en/integrating-torchtpu-into-torchtitan-and-optimizing-models-for-tpu/)

PyTorch 目前最适合的场景仍然包括模型研究、开源模型复现、预训练与微调、分布式训练，以及需要大量第三方模型和算子支持的项目。它并不是所有任务的唯一选择，但显然不是一个等待被淘汰的旧框架。

## 3. JAX：Google 的大规模模型和 TPU 技术栈仍然在持续投入

JAX 与 PyTorch 的设计重点不同。它的核心不是提供一套更高层的神经网络 API，而是把 Python/NumPy 风格的数值程序变成可以组合变换的计算：自动微分、JIT 编译、向量化和跨设备执行。

例如：

- `jax.grad`：自动求导；
- `jax.jit`：将函数编译为优化后的执行程序；
- `jax.vmap`：自动向量化；
- `jax.pmap` / 新一代 Sharding API：表达多设备计算与数据分片。

JAX 的核心价值来自函数变换与 XLA 编译器的组合。对于形状和计算图相对明确、希望充分利用 TPU 或 GPU 的训练任务，这种设计很有吸引力。

### JAX AI Stack 已经不是单独一个 JAX 包

Google Cloud 在 2026 年发布的 JAX AI Stack 文档，列出了围绕大规模模型训练和部署形成的工具链：

| 组件 | 作用 |
|---|---|
| JAX | 数值计算、自动微分和程序变换 |
| XLA | 跨硬件的编译与计算优化 |
| Flax | 神经网络模型定义 |
| Optax | 优化器与梯度变换 |
| Grain | 可复现的数据输入管道 |
| Orbax | Checkpoint 保存与恢复 |
| MaxText | 大规模 Transformer 训练参考实现 |
| Tunix | 强化学习、对齐和后训练 |
| Pallas / Tokamax | 自定义 Kernel 与硬件优化 |
| XProf | 性能分析 |
| vLLM-JAX / JAX Serving | 推理和服务 |

这已经是一条覆盖模型定义、数据、优化器、训练、Checkpoint、Profiling 和推理的工程链路。Google 的 ML Pathways 则负责更大规模的分布式计算协调。

参考：[Building production AI on Cloud TPUs with JAX](https://docs.cloud.google.com/tpu/docs/jax-ai-stack)。

JAX 并不是 PyTorch 的简单替代品。它的函数式编程模型、编译边界和生态习惯会带来学习成本；某些依赖 PyTorch 动态执行或特定第三方算子的项目，迁移成本并不低。反过来，如果团队已经围绕 TPU、XLA 和 JAX 工具链构建训练系统，改用 PyTorch 也未必更简单。

**JAX 的存在说明，大规模 AI 研发并没有收敛成一种框架。硬件、编译器和模型工作负载的组合，仍然会影响框架选择。**

## 4. Keras：定位发生了变化，不等于失去价值

Keras 早期主要与 TensorFlow 紧密绑定。Keras 3 的重要变化是多 Backend：同一套 Keras API 可以运行在 JAX、TensorFlow 和 PyTorch 等后端之上，另外也有 MLX、OpenVINO 等可插拔 Backend。

这使 Keras 的定位更清晰：它提供模型定义、训练和高层 API，底层数值执行交给不同框架。

例如，团队可以用相对统一的 Keras API 编写模型，再根据环境选择后端。研究者可以用 JAX 后端尝试编译和向量化，已有 PyTorch 环境可以使用 Torch 后端，TensorFlow 生态则继续使用 TensorFlow Backend。

官方文档：[Keras 3 Getting Started](https://keras.io/getting_started/)。

需要注意，多 Backend 不代表所有模型和自定义算子都能无条件跨后端运行。只要代码使用了特定后端的底层 API、特殊 Kernel 或分布式能力，就可能失去可移植性。Keras 也不会自动解决不同后端的性能差异。

Keras 适合快速构建标准模型、教学与实验、需要高层 API 的团队，以及希望在多个后端之间保持一定模型代码复用的项目。对于需要精细控制大模型分布式训练、通信和 Kernel 的场景，通常还要直接使用 PyTorch 或 JAX 的底层能力。

## 5. TensorFlow：不再是所有新模型研究的默认入口，但仍有明确的存量价值

TensorFlow 曾经是深度学习领域最重要的框架之一。近年来，很多开源模型和新论文实现更多采用 PyTorch；这改变了 TensorFlow 在研究社区中的位置，但不能据此推断 TensorFlow 已经没有实际用途。

TensorFlow 的价值更多体现在既有生产系统、成熟的数据处理和部署链路，以及移动端和边缘设备等场景。已经运行多年的 TensorFlow Serving、TensorFlow Lite、TensorFlow.js 或企业内部训练流水线，不会因为新模型采用 PyTorch 就自动失去价值。

对新项目而言，应该比较团队已有资产、模型依赖、部署环境、硬件支持和维护成本。没有必要为了追逐框架热度，把稳定的 TensorFlow 生产系统整体重写；也没有必要因为历史系统使用 TensorFlow，就强制所有新研究都沿用它。

## 6. 传统机器学习没有被 LLM 消灭

讨论机器学习框架时，另一个经常被忽略的问题是：现实业务并不都是文本生成。

金融风险、欺诈检测、信用评分、需求预测、设备故障预测、推荐排序、客户流失预测等任务，通常面对的是结构化数据、时间序列、事件记录和明确的业务标签。很多时候，数据规模并不需要一个数百亿参数的语言模型。

### scikit-learn 仍然是传统机器学习工作流的重要基础

scikit-learn 提供分类、回归、聚类、降维、特征预处理、模型选择和评估等工具。它的价值不仅是算法实现，也在于把数据转换、训练、交叉验证和评估组织成一致的工作流。

对于中小规模结构化数据，逻辑回归、随机森林、梯度提升树、SVM、聚类和异常检测等方法依然有大量适用场景。它们通常更容易解释、训练成本更低，也更容易进行特征级诊断。

### XGBoost、LightGBM 和 CatBoost 仍然值得认真对待

表格数据并不会因为 LLM 能理解自然语言就自动变成语言建模问题。对于大量结构化业务数据，梯度提升树仍然是重要的强基线。

它们的优势来自对非线性关系、特征交互、缺失值和不同量纲数据的处理能力。训练和推理成本相对可控，模型输出也可以结合 SHAP 等方法做解释分析。

在金融服务中，完全可以出现这样的组合：逻辑回归用于基准和可解释性要求较高的评分卡，XGBoost 用于复杂非线性风险预测，时序模型用于行为序列，LLM 用于处理非结构化文档、抽取事件和生成调查摘要。不同模型处理不同类型的信息，最终由业务决策层组合结果。

这并不是一种过渡架构。只要数据形态和业务目标没有改变，传统模型就仍然可能是成本、准确性、延迟和可解释性之间更合适的选择。


### PageCleave：用小型 GBDT 完成多语言文档切分

[PageCleave](https://github.com/arbazsiddiqui/pagecleave) 是一个开源 PDF 文档切分项目。输入是一叠连续扫描的页面，输出是按信件、表格、合同等边界拆分后的多个 PDF。它的分类模型不是 LLM，也没有使用 Transformer、CNN 或视觉编码器；核心是 scikit-learn 的 `HistGradientBoostingClassifier`，由 300 棵梯度提升树组成，发布后的模型文件约 1.3 MB。

它要判断的不是“这两页在语义上是否相似”，而是“当前页是否开始了一份新文档”。系统先读取 PDF 文本层；页面没有足够文本时再调用 Tesseract OCR，同时把每页转换成 224 × 224 的灰度缩略图。随后，模型比较相邻页面，并结合整叠文件的统计信息，为每个页面边界输出一个新文档起始概率。默认概率阈值是 0.48。

模型输入是 401 个数值特征。它们不是由预训练模型自动抽取，而是围绕文档分页规律手工设计：

| 特征组 | 数量 | 主要信息 |
|---|---:|---|
| 前后页面的文本统计 | 204 | 字符、单词、行数、数字、脚本分布及页面位置提示 |
| OCR 质量 | 28 | 空文本、异常字符、文本长度和识别质量信号 |
| 页面边界及相邻边界比较 | 45 | 单词和字符片段重叠、页码连续性、前后边界的相似度 |
| 页面图像统计 | 58 | 16 个横向区域、8 个纵向区域的墨迹密度，以及页眉、页脚和整体墨迹分布 |
| 模板特征 | 34 | 重复页眉剔除、与前页及更早页面的相似度、页码重置和页眉数字变化 |
| 表单特征 | 10 | Form、Schedule、OMB 编号、修订版本、年份和 Page 1 标记 |
| 整叠文档上下文 | 22 | 页面数量、相似度分布、当前边界在整叠文件中的排名、空白页比例和布局变化 |
| **合计** | **401** | |

这里最有价值的是上下文特征。普通的二分类器只看 Page A 和 Page B；PageCleave 还会计算当前页面对的相似度在整叠文件中的分位数和排名。例如，一叠由许多单页信件组成的文件，本来就会有大量低相似度边界；一份带重复页眉的长报告，则会呈现另一种全局分布。模型因此能根据当前文件自身的特征调整判断，而不只依赖一个固定的相似度阈值。模板处理也很重要：重复出现的公司抬头或报告标题会先被识别为堆栈级 boilerplate，避免它们掩盖真正的文档边界。

训练数据以完整的页面堆栈为单位。每份包含 (n) 页的文件产生 (n-1) 条边界样本，标注记录哪些页是新文档的起始页。项目 README 报告发布模型使用了 383,683 条页面对、401 个特征。数据包含 OpenPSS、TABME++ 办公室扫描件、EUR-Lex、美国政府法案和 IRS 表格，以及多个国家和地区的政府公报；另外还构造了连续重复表单、连续单页文件和带重复页眉的长文档，专门覆盖容易混淆的情况。

扫描质量变化也被纳入训练集。增强过程模拟灰纸、光照不均、噪点、污点、扫描黑边、页面倾斜和 JPEG 压缩，再通过项目实际使用的图像处理与 OCR 路径重新读取页面。对于部分训练堆栈，训练数据还会生成一份 OCR 文本被清空、但页面图像保留的副本，迫使分类器在 OCR 信息不足时仍能利用布局和墨迹特征。另一个步骤是 Hard Negative Mining：用 Out-of-Fold 模型找出被误判为新文档起点的真实连续页边界，将其中 1,270 条困难样本提高到普通样本三倍的训练权重。

发布模型使用 scikit-learn 1.8.0 的 `HistGradientBoostingClassifier`。主要配置是 `max_iter=300`、`learning_rate=0.05`、`max_leaf_nodes=63`、`l2_regularization=1.0`，关闭 early stopping，随机种子为 17。它以二分类 Logistic Loss 训练，300 棵回归树按顺序累加叶节点分数，再通过 sigmoid 转换为概率。这个过程是 GBDT 自身的统一训练，不涉及神经网络反向传播，也不存在 LLM 与树模型的联合优化。

训练和推理被刻意分开。训练完成后，作者把树节点的特征索引、比较阈值、左右子节点、缺失值方向和叶节点分数导出到约 1.3 MB 的 JSON 文件。Python 运行时用 NumPy 执行树遍历，浏览器 Demo 则用 JavaScript 读取同一份模型；生产推理不需要安装 scikit-learn，也不需要 GPU。这个项目的依赖中仍然包含 OCR、PDF 和图像处理组件，因此“模型不需要深度学习运行时”不等于整套程序没有其他运行依赖。

作者报告的评估结果是 15 种语言平均 F1 0.929，测试覆盖 699 个未参与训练的文档堆栈、26,915 页。CPU 性能数据来自 AMD EPYC Zen 3 单核、150 dpi 英文页面：页面图像准备、特征计算和树模型推理合计约 10.6 ms/页，即约 95 页/秒；这个数字不包括扫描页所需的 Tesseract OCR，后者在 README 的英文测试中约为 1 秒/页。跨语言结果也不完全均匀，例如荷兰语 F1 为 0.698，简体中文为 0.828，日语为 0.836。作者同时注明，部分语言的测试堆栈少于 25 个，因此 0.929 的平均分不能直接当作每种语言都达到相同可靠性。结果和基线比较来自项目作者公开的测试，不应当作独立复现结论。

PageCleave 的工程价值在于它把任务边界定义得很窄，然后把文档分页中稳定、可测量的信号转成特征。对于页码、模板、编号、布局和相邻页关系已经包含足够信息的任务，GBDT 能以很小的模型和较低的推理成本完成判断。它并不能证明 GBDT 普遍优于 LLM；更准确的结论是，模型选择应从任务所需的信息和决策形式出发，而不是默认所有文档问题都需要语义模型。

复现方面也要区分训练入口和完整训练流水线。仓库公开了 [`train/train.py`](https://github.com/arbazsiddiqui/pagecleave/blob/main/train/train.py)、[特征实现](https://github.com/arbazsiddiqui/pagecleave/tree/main/pagecleave)和[模型导出代码](https://github.com/arbazsiddiqui/pagecleave/blob/main/tools/export_model.py)，但训练脚本接收的是预先整理好的 `piles.jsonl`；当前仓库没有包含生成这份完整训练输入的全部原始数据与数据构建脚本。因此可以按公开配方用自己的标注堆栈训练同类模型，但仅凭仓库内容还不能完整重建作者发布的那一份权重。项目说明、模型格式和结果见 [README](https://github.com/arbazsiddiqui/pagecleave)、[`model/FORMAT.md`](https://github.com/arbazsiddiqui/pagecleave/blob/main/pagecleave/model/FORMAT.md)及 [Hugging Face 模型页](https://huggingface.co/arbazsiddiqui/pagecleave)。

## 7. Transformer 仍然重要，但它不再是唯一值得研究的架构

Transformer 的 Self-Attention 让模型能够根据当前输入动态建立 Token 之间的关系。它在语言、视觉、多模态和生成式任务中取得了很大成功，因此仍然是 Foundation Model 的主流架构之一。

但 Attention 的计算与内存开销会随序列长度增长。长上下文、流式处理、低延迟推理和资源受限环境，都在推动研究者探索其他结构，或者把它们与 Attention 组合。

### MoE：扩大参数容量，同时控制每个 Token 的激活计算

Mixture of Experts（MoE）把部分网络层替换为多个 Expert，并由 Router 为每个 Token 选择少量 Expert 执行计算。模型总参数可以很大，但单个 Token 不需要激活所有参数。

MoE 已经进入多个公开的大模型架构和训练系统。它并不是简单地把一个大模型拆成多个小模型：路由负载、Expert Parallelism、All-to-All 通信、Grouped GEMM 和负载均衡都会影响实际训练效率。

MoE 也说明传统框架仍然重要。Router、Expert、梯度和优化器状态仍然需要框架完成计算和训练，分布式系统负责把它们放到合适的设备上。

### State Space Models：Mamba 及其后续研究

State Space Model（SSM）来自动态系统建模。它通过状态递推压缩历史信息，避免在每个位置都显式计算完整的 Token 两两 Attention。Mamba 的 Selective SSM 让状态更新能够依赖当前输入，使模型可以选择保留或遗忘哪些信息。

2026 年发表的 SSM 综述覆盖了文本、视觉、图、时间序列、音频和多模态等研究方向。综述同时指出，SSM 在一些下游任务中可以取得与 Transformer 接近的结果并降低内存使用，但整体表现并没有在所有任务上超越当前最先进模型。它仍然是一个活跃研究方向，而不是已经全面替代 Transformer 的成熟结论。

- [State space model for new generation network alternative to transformers: a survey (2026)](https://link.springer.com/article/10.1007/s44267-026-00133-1)
- [State-space models are accurate and efficient neural operators for dynamical systems (2026)](https://www.sciencedirect.com/science/article/pii/S0893608025013772)

### Titans：让模型在推理过程中更新神经记忆

Google Research 的 Titans 提出 Neural Long-term Memory 模块，让模型在处理输入时持续学习和更新历史信息。它把 Attention 视为短期、精确的上下文记忆，把神经记忆视为长期记忆，再探索二者如何组合。

这类研究与传统 RNN、SSM 和 Transformer 都有关联，但它提出了新的记忆机制：模型不只是从固定上下文中检索，还可以在测试阶段通过学习规则更新内部记忆。

论文发表于 NeurIPS 2025，Google Research 在 2025 年 12 月公开介绍 Titans 与 MIRAS。论文报告了长上下文和 Needle-in-a-Haystack 任务上的实验结果；这些结果说明了研究潜力，并不等于 Titans 已经成为主流生产模型架构。

- [Titans: Learning to Memorize at Test Time (NeurIPS 2025)](https://proceedings.neurips.cc/paper_files/paper/2025/hash/a4ca07aa108036f80cbb5b82285fd4b1-Abstract-Conference.html)
- [Google Research: Titans + MIRAS](https://research.google/blog/titans-miras-helping-ai-have-long-term-memory/)

### Diffusion Transformer：生成模型也在使用 Transformer

Transformer 并不只用于语言模型。Diffusion Transformer（DiT）把 Transformer 用在扩散生成模型中，图像和视频生成领域已经出现大量相关架构。

这也是一个容易混淆的地方：Diffusion 是生成建模方法，Transformer 是网络架构。二者可以结合，并不是互斥的算法路线。实际项目还需要考虑噪声调度、采样步数、条件控制、模型结构和推理成本。

## 8. 新算法还在出现：变化不只发生在模型架构

机器学习研究并没有停留在 Transformer。2026 年的 ICML、ICLR 等会议中，优化器、强化学习架构和神经网络结构仍然有新的研究成果。下面几个例子值得关注。

### NorMuon：优化器本身也在变化

AdamW 长期是深度学习训练中的常见选择。Muon 则通过对矩阵参数的梯度更新进行正交化，改变参数更新的几何性质。它不是新的模型架构，而是新的优化方法。

ICML 2026 论文 NorMuon 在 Muon 的基础上加入 Neuron-wise Normalization：先做正交化，再对每个神经元的更新进行归一化，以缓解不同神经元更新幅度不均的问题。论文报告在 1.1B 预训练实验中，相比 AdamW 减少了 21.74% 的训练步数。

这个数字是论文给定模型和实验设置下的结果，不能直接推导出所有大模型都应该从 AdamW 切换到 NorMuon。优化器还涉及学习率敏感性、数值稳定性、优化器状态内存、分布式实现和训练配方。

- [NorMuon: Making Muon more efficient and scalable (ICML 2026)](https://proceedings.mlr.press/v306/li26dh.html)
- [An Exploration of Non-Euclidean Gradient Descent: Muon and its Many Variants (ICML 2026)](https://proceedings.mlr.press/v306/crawshaw26a.html)
- [SOAP, Muon, and Beyond: Pushing LLM Pretraining Scales (2026)](https://arxiv.org/abs/2607.20548)

### ScaleMoE：MoE 也开始进入强化学习的 Actor-Critic 网络

强化学习中的 Actor 负责选择动作，Critic 负责评估状态或动作的价值。传统做法通常使用一个相对统一的网络，模型规模扩大后，训练可能变得不稳定，收益也可能逐渐饱和。

ICML 2026 的 ScaleMoE 将 MoE 引入 Actor 和 Critic，研究不同 Expert 的输出如何聚合，以及如何融合 Expert 的中间特征。论文在 DeepMind Control Suite、MetaWorld 和 HumanoidBench 等环境中进行了实验，并报告相比参数量相近甚至更大的单体网络取得更高回报。

这项研究的价值在于，MoE 不再只是语言模型扩容技术，也可以成为强化学习模型的扩展方式。它仍然需要更多任务和独立实现验证，不能据此认为所有 RL 网络都应该采用 MoE。

- [ScaleMoE: Mixture-of-Experts for Scalable Continuous Control in Actor-Critic Reinforcement Learning (ICML 2026)](https://proceedings.mlr.press/v306/ma26an.html)

### Neural Operators 与 Physics-informed ML

科学机器学习也在产生新的模型和算法。Neural Operator 的目标是学习函数到函数的映射，例如给定物理系统的初始条件、边界条件和参数，预测系统随时间或空间演化的结果。

这与普通分类、回归不同：模型要学习的是一个算子，而不是简单的固定维度输入到标签输出。Fourier Neural Operator、DeepONet、Physics-Informed Neural Networks，以及近年来的 SSM Neural Operator，都在探索如何把物理约束、数值计算和深度学习结合起来。

2026 年一项关于 Mamba 状态空间模型用于动力系统算子学习的研究，将其与 GRU、LSTM、DeepONet、FNO 和多种 Transformer 变体进行比较，报告了在部分外推任务中的效果和计算效率优势。这类研究说明新算法并不局限于生成式 AI，科学计算仍然是机器学习算法的重要来源。

- [State-space models are accurate and efficient neural operators for dynamical systems (2026)](https://www.sciencedirect.com/science/article/pii/S0893608025013772)

## 9. 传统 ML 与 LLM 正在融合，但不是所有融合都需要把它们塞进同一个网络

实际业务中，传统机器学习与 LLM 的结合至少有三种不同方式。

第一种是系统层组合：LLM 负责理解自然语言、文档抽取和交互，XGBoost 或其他预测模型负责结构化数据预测，规则引擎负责明确的业务约束，最终由决策服务合并结果。这种方式工程边界清晰，适合已有模型资产和高可审计性要求的企业系统。

第二种是训练层融合：将不同类型的目标、特征或模型模块放入同一个训练过程。例如多任务学习、共享表示、辅助 Loss、MoE、可微分规则约束等。它们允许模型在一个联合优化目标下学习，而不是简单地在推理阶段串接两个独立模型。

第三种是架构层融合：将传统算法的结构先验嵌入神经网络，例如将状态空间模型、控制理论、物理约束、图算法或优化方法融入网络结构。Neural Operator、Physics-informed ML 和可微分优化都属于这类方向。

要特别注意：**把一个 XGBoost 预测结果作为 LLM 的额外 Prompt，并不等于两个模型被联合训练；把传统模型的输出拼接到神经网络输入，也不自动构成端到端融合。** 是否一体化，取决于训练目标、梯度是否贯通、参数是否联合优化，以及模块之间是否存在不可微的边界。

对于金融风险、欺诈和信用决策，系统层组合往往更容易审计和治理；对于需要共享表示、联合优化或从数据中学习模块交互的任务，才值得评估更紧密的训练融合。

PageCleave 应归入独立传统 ML 模型的案例，而不是 LLM 与传统 ML 的联合架构。它的 OCR、手工特征计算和 GBDT 分类器在同一条处理链中协作，但这些组件没有共同的可微训练目标，Tesseract 也没有与 GBDT 联合优化。这个区别很重要：把多个组件连成 Pipeline 可以解决实际业务问题，却不能据此宣称它们已经成为一个联合训练的模型。
## 10. 工程上应该如何选择？

不要从框架的流行程度开始选型，而应该先看数据形态、模型规模、训练方式和部署目标。

| 任务 | 可以优先评估的技术 | 原因 |
|---|---|---|
| 表格数据分类、回归、风险评分 | scikit-learn、XGBoost、LightGBM、CatBoost | 训练成本低，结构化数据基线强，易于解释与评估 |
| 时间序列与事件预测 | 统计模型、GBDT、PyTorch/JAX 时序模型、Transformer、SSM | 根据序列长度、数据量和动态依赖选择 |
| 大模型微调与开源模型复现 | PyTorch、Transformers、PEFT、TRL | 模型与训练生态成熟，便于复用开源实现 |
| 大规模 GPU 分布式训练 | PyTorch、FSDP、Megatron、TorchTitan | 并行训练、通信和算子生态 |
| TPU 大规模训练 | JAX、XLA、Flax、MaxText；或 PyTorch + TorchTPU | 结合硬件、团队经验和现有训练代码 |
| 高层模型实验与多后端开发 | Keras 3 | API 抽象较高，支持多个后端 |
| 生产推理与服务 | vLLM、SGLang、TensorRT-LLM、JAX Serving | 推理调度、批处理、缓存和硬件优化 |

对于已经有大量 PyTorch 模型和训练代码的团队，继续使用 PyTorch 通常比为了框架统一而迁移更合理。团队如果主要使用 Google TPU，并且训练流程与 JAX AI Stack 深度集成，JAX 会更自然。Keras 适合高层模型开发，但不能因为它支持多个 Backend，就认为它能替代底层训练和分布式系统。

如果任务只是预测一个结构化业务指标，先用 Logistic Regression、XGBoost 或 LightGBM 建立基线，再决定是否值得引入 Transformer 或 LLM。模型复杂度应该由数据和业务问题决定，而不是由技术趋势决定。

## 11. 值得继续跟踪的论文与项目

下面按研究方向整理一组原始资料。它们分别代表框架、架构、优化器和学习算法的不同进展，阅读时要区分论文实验结果与生产成熟度。

| 方向 | 论文 / 项目 | 值得关注的内容 |
|---|---|---|
| 大规模训练框架 | [TorchTitan](https://github.com/pytorch/torchtitan) | PyTorch 原生的大模型预训练与后训练 |
| TPU 与 PyTorch | [TorchTPU](https://pytorch.org/blog/introducing-torchtpu/) | PyTorch 与 TPU 的原生 Backend |
| JAX 生产栈 | [JAX AI Stack](https://docs.cloud.google.com/tpu/docs/jax-ai-stack) | XLA、Pathways、Flax、Optax 与 MaxText |
| SSM | [SSM Survey (2026)](https://link.springer.com/article/10.1007/s44267-026-00133-1) | Mamba 与其他状态空间模型的研究版图 |
| 长期神经记忆 | [Titans (NeurIPS 2025)](https://proceedings.neurips.cc/paper_files/paper/2025/hash/a4ca07aa108036f80cbb5b82285fd4b1-Abstract-Conference.html) | Test-time memory 与 Attention 结合 |
| 优化器 | [NorMuon (ICML 2026)](https://proceedings.mlr.press/v306/li26dh.html) | Muon 与神经元级归一化 |
| 优化器分析 | [MuonMax / Non-Euclidean Gradient Descent (ICML 2026)](https://proceedings.mlr.press/v306/crawshaw26a.html) | Muon 的几何解释、变体和稳定性 |
| 强化学习架构 | [ScaleMoE (ICML 2026)](https://proceedings.mlr.press/v306/ma26an.html) | MoE 在 Actor-Critic 连续控制中的应用 |
| 科学机器学习 | [Mamba Neural Operator (2026)](https://www.sciencedirect.com/science/article/pii/S0893608025013772) | SSM 与动力系统算子学习 |

## 结论：框架没有消失，机器学习也没有变成只有 LLM

JAX、PyTorch、Keras、TensorFlow 仍然有价值，但它们的角色已经更加分化。PyTorch 连接了大量开源模型、研究实现和分布式训练系统；JAX 在 Google 的 TPU 与大规模编译执行技术栈中持续发展；Keras 通过多 Backend 提供更高层的模型开发 API；TensorFlow 仍然支撑大量已有生产系统。传统机器学习工具则继续解决 LLM 不擅长或不经济的结构化预测问题。

Transformer 是当前重要的模型架构，但 SSM、MoE、Diffusion、神经记忆和 Neural Operator 等方向仍在发展。优化器也没有停留在 SGD 和 AdamW：Muon、NorMuon 以及其他预条件梯度方法正在研究如何改善大模型训练效率。

真正值得关注的变化，是机器学习工程正在从单一框架转向一套协同系统：模型架构决定计算形态，训练框架负责数值计算和梯度，编译器与 Kernel 决定硬件效率，分布式系统负责规模化，传统模型与 Foundation Model 则按数据和业务目标分工。

对工程团队而言，仍然需要理解机器学习框架和算法。即使不从头训练一个大模型，也需要知道模型是怎样训练出来的、优化器在改变什么、架构会产生什么计算负担，以及什么时候一个简单的传统模型比 LLM 更合适。否则，模型服务虽然可以调用，模型本身却仍然是一只无法诊断的黑盒。
