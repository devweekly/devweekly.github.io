---
author: W
featured: true
draft: false
description: 从单个 Token 的路由机制，到 Qwen、DeepSeek、Kimi 等大规模 MoE 的架构参数、训练配方、负载均衡和分布式 GPU 执行。
pubDatetime: 2026-12-13T10:00:00Z
title: MoE 到底是怎么工作的？谁在选择专家，又是怎么执行的
tags:
  - AI
  - LLM
  - Deep Learning
---

# MoE 到底是怎么工作的？谁在选择专家，又是怎么执行的

MoE 层把一套 FFN 扩展成多组 Expert。Router 根据当前 Token 的 hidden state 给候选 Expert 打分，Top-K 决定本层实际执行哪些 Expert，再按路由权重合并它们的输出。总参数量可以随着 Expert 数量增长，但单个 Token 的 FFN 计算量主要取决于 Top-K 和每个 Expert 的宽度，并不需要执行全部 Expert。

## 1. Transformer 一定有 Expert 吗？

Transformer 是网络架构；MoE 是其中 FFN 子层的一种稀疏实现。Transformer 可以使用普通 Dense FFN，也可以在部分层使用多个由 Router 选择的 Expert。

最常见的 Decoder-only Transformer 可以采用 Dense（稠密）结构：每一层只有一套 FFN，所有 Token 都使用同一套 FFN 参数。它没有 Router，也没有多个候选 Expert。

MoE Transformer 则把部分 FFN 替换成多个 Expert，并由 Router 为每个 Token 选择其中一部分执行。模型仍然是 Transformer，只是 FFN 子层采用了稀疏专家结构。

| 模型结构 | FFN 组织方式 | 是否有 MoE Expert |
|---|---|---|
| Dense Transformer | 每层一套共享 FFN | 没有 |
| MoE Transformer | 每个 MoE 层有多套 Expert，由 Router 选择 | 有 |
| Hybrid Transformer | Dense FFN 层与 MoE 层混合 | 只有 MoE 层有 |

是否采用 MoE，要看 FFN 是否包含多组由 Router 选择的 Expert。参数规模本身无法说明这一点：70B 的 Dense Transformer 可以完全没有 Expert。

还要注意，MoE 模型也不一定每一层都使用 Expert。常见设计会让 Attention 保持普通 Transformer 结构，只把部分 FFN 层替换为 MoE；也可能在 Dense FFN 和 MoE FFN 之间交替安排。

本文后面说的 Expert，特指 MoE 层中的 FFN Expert，不是泛指模型中任何一个功能模块，也不是指一个经过独立训练、可以随意调用的完整语言模型。

## 2. Transformer 里的 Token、Attention 和 FFN

在讨论 MoE 之前，先把 Transformer 一层里实际流动的数据说清楚。否则后面看到 hidden state、Router、Expert，很容易把它们误认为几种不同的“模型”。

### 2.1 文本进入模型后，先变成 Token ID 和向量

模型不会直接拿着“今天天气不错”这几个汉字做矩阵运算。Tokenizer 会先把文本切成 Token，再把每个 Token 映射成一个整数 ID。Token 不一定等于一个汉字或一个完整单词：英文单词可能被拆成几个子词，中文也可能按词、字或子词切分，具体取决于模型使用的 Tokenizer。

Embedding 层根据 Token ID 查表，把整数映射成一个长度为 d_model 的向量。以一个批次为例，模型输入通常可以表示为：

\[
H\in\mathbb{R}^{B\times T\times d_{\text{model}}}
\]

其中：

- \(B\)：批次里有多少条序列；
- \(T\)：每条序列包含多少个 Token；
- \(d_{\text{model}}\)：每个 Token 对应向量的长度，也常被称为 hidden size。

例如，\(B=2\)、\(T=128\)、\(d_{\text{model}}=4096\)，输入张量就有 \(2\times128\times4096\) 个数。每个 Token 对应其中一个 4096 维向量。

这个向量在模型内部通常叫 **hidden state（隐藏状态）**。它不是 Token ID 的另一种写法，而是模型在当前层对这个 Token 的表示。经过 Attention、FFN 和后续 Transformer Block 后，向量会不断变化。同一个 Token 出现在不同上下文中，最终得到的 hidden state 也可能不同。

![文本从 Token ID 进入 Transformer，再变成下一 Token 的预测](/diagrams/moe-transformer-overview.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-transformer-overview.html)

图中只画出主要数据路径。位置信息的实现并不统一：有的模型使用位置 Embedding，有的在 Attention 的 Query / Key 上使用 RoPE。它们解决的都是模型如何区分序列中的位置，不应简单理解成所有模型都把一个“位置向量”直接加到 Token Embedding 上。

### 2.2 一个 Transformer Block 做了什么

Decoder-only Transformer 通常由很多 Transformer Block 逐层堆叠。每层接收一组 hidden states，输出形状相同的一组 hidden states，供下一层继续处理。

一个 Block 的核心是两个子层：

- **Self-Attention**：让一个 Token 根据当前上下文，从其他可见 Token 的表示中读取信息。
- **FFN**：对每个 Token 当前的向量单独做一次非线性变换。

Attention 负责在序列位置之间传递信息；FFN 不直接读取其他 Token，但它处理的向量已经包含 Attention 汇集来的上下文信息。二者不是两种可互换的网络，而是在同一个 Block 中分工不同的计算。

![Transformer Block 中 Attention 和 FFN 的残差计算路径](/diagrams/moe-transformer-block.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-transformer-block.html)

这里画的是现代 Decoder-only 模型常见的 Pre-Norm 形式：先做 Norm，再执行子层计算，最后通过残差连接加回输入。不同模型的 Norm 类型和具体排列可能不同，后面会单独解释。

### 2.3 Self-Attention：一个 Token 怎样读取上下文

以序列中的某个 Token 为例。它需要结合前面已经出现的内容来更新自己的表示。Self-Attention 会从输入 hidden states 计算三组向量：

- **Query（Q）**：当前位置要寻找什么信息。
- **Key（K）**：每个位置提供什么匹配信号。
- **Value（V）**：每个位置实际提供给其他位置的信息。

Q、K、V 都是由输入向量经过可训练的线性投影得到的，不是从文本里直接抽取出来的关键词。可以把它们理解为三种不同用途的表示。

对位置 \(i\)，模型用 Query \(q_i\) 与各个 Key \(k_j\) 做点积，得到匹配分数，再经过缩放和 Softmax 得到权重。最后按这些权重对 Value 加权求和：

\[
\operatorname{Attention}(Q,K,V)
=\operatorname{softmax}\left(\frac{QK^\mathsf{T}}{\sqrt{d_k}}+M\right)V
\]

\(M\) 是 Mask。对于自回归 Decoder，当前位置不能读取未来 Token，因此 \(j>i\) 的位置会被屏蔽。Softmax 后，这些位置的权重为零。模型可以并行计算整段序列的矩阵运算，但因果 Mask 仍保证每个位置只使用允许看到的上下文。

![Self-Attention 中 Q、K、V、因果 Mask 和加权汇总的关系](/diagrams/moe-attention-anatomy.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-attention-anatomy.html)

实际模型通常使用 Multi-Head Attention：把投影后的表示分成多个 Head，让它们在不同的表示子空间中计算注意力，再把结果拼接并投影回模型维度。Head 不是 MoE Expert；它们通常都会参与该层计算，而不是由 Router 从中挑选几个执行。

### 2.4 FFN：每个 Token 都要经过的前馈网络

Attention 让不同位置交换信息，FFN 则在每个位置自己的向量上做计算。把一个 Token 的向量记作 \(x\)，经典的两层 FFN 可以写成：

\[
\operatorname{FFN}(x)=W_2\,\phi(W_1x+b_1)+b_2
\]

第一层把向量从 \(d_{\text{model}}\) 投影到更宽的 \(d_{\text{ff}}\)，中间经过非线性激活函数，再由第二层投影回 \(d_{\text{model}}\)。因此 FFN 的输入和输出维度相同，但中间会经过一个更宽的表示空间。

现代 LLM 经常使用 SwiGLU 这类门控 FFN。它不是简单的“线性层—激活—线性层”，而是并行计算 Gate 和 Up 两条投影，再逐元素相乘，最后投影回模型维度：

\[
\operatorname{FFN}_{\text{SwiGLU}}(x)
=W_{\text{down}}\bigl(\operatorname{SiLU}(W_{\text{gate}}x)
\odot W_{\text{up}}x\bigr)
\]

其中 \(\odot\) 表示逐元素相乘。这里省略了不同实现中可能存在的 Bias。经典 FFN 和 SwiGLU 的内部结构不同，但都把每个 Token 的向量映射回原来的 hidden size。

![经典两层 FFN 与现代 SwiGLU FFN 的计算结构](/diagrams/moe-ffn-anatomy.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-ffn-anatomy.html)

Dense Transformer 在同一层中让所有 Token 使用同一套 FFN 权重。实现时可以把 \(B\) 和 \(T\) 两个维度合并成 \(B\times T\) 个向量，一起做矩阵乘法；这不代表 Token 之间发生了信息交换。FFN 的矩阵运算仍然是逐 Token 独立的。

这也是 MoE 最关键的切入点：**MoE 通常替换的是 FFN 子层，而不是整个 Transformer Block。** Attention、Norm 和残差路径仍然存在；变化的是原来所有 Token 共用的一套 FFN，被多套候选 Expert 以及 Router 取代。

### 2.5 Residual 和 Norm：为什么计算结果还要加回输入

现代 Decoder-only 模型常见 Pre-Norm 结构。把进入一个 Block 的 hidden states 记作 \(H\)，Attention 子层和 FFN 子层分别计算后，再通过残差连接加回原表示：

\[
\begin{aligned}
H' &= H+\operatorname{Attention}(\operatorname{Norm}(H))\\
H_{\text{next}} &= H'+\operatorname{FFN}(\operatorname{Norm}(H'))
\end{aligned}
\]

**Residual（残差连接）**保留一条不经过当前子层变换的直通路径。子层计算的是需要添加到原表示上的变化量，而不是每次都从头生成一份完全替代输入的表示。深层网络因此更容易保留已有信息，也更有利于梯度传播。

**Norm（归一化）**则控制送入子层的数值尺度，帮助训练保持稳定。LayerNorm 会对特征做均值和方差归一化；RMSNorm 不减去均值，只按均方根缩放。不同模型会选择其中一种，也可能采用不同的排列方式。

因此，读图时要把两个概念分开：Norm 处理子层输入，Residual 把子层输出加回原输入。它们经常出现在同一个计算路径中，但不是同一件事。

### 2.6 后面提到的 hidden state，具体指哪一个？

一段文本在模型里会经历几个不同阶段：

| 名称 | 含义 |
|---|---|
| Token | Tokenizer 切分文本得到的基本单位 |
| Token ID | Token 在词表中的整数编号 |
| Embedding | 根据 Token ID 查表得到的初始向量 |
| Hidden State | 某个 Transformer 层当前持有的向量表示 |
| Logits | 模型输出头对词表中候选 Token 给出的未归一化分数 |

讨论 MoE Router 时，输入已经不是 Token ID，也不是原始文本，而是 MoE 子层入口处的 hidden state。对于常见 Pre-Norm 结构，这通常是经过对应 Norm 处理的向量；具体位置要以模型实现为准。

所以后面说“Router 根据 Token 的 hidden state 选择 Expert”，完整含义是：模型先把文本转成一组向量，经过前面层的计算形成当前表示，再由这一层的 Router 根据该表示分配 FFN 计算。Router 并不直接判断原始句子属于什么主题。

### 2.7 位置信息：模型怎样知道谁在前、谁在后

Self-Attention 本身通过 Q 和 K 的相似程度计算关联，但向量内容相近，并不等于两个 Token 在序列中的位置相同。模型还需要某种位置信息，才能区分“先发生”和“后发生”，也才能学习相隔一个 Token 与相隔一千个 Token 的差别。

位置编码有多种做法。早期 Transformer 使用正弦位置编码，也有模型直接学习一张位置 Embedding 表；还有相对位置偏置等方案。现代 Decoder-only 模型常见的一种方式是 **RoPE（Rotary Position Embedding，旋转位置编码）**。

RoPE 不像普通位置 Embedding 那样把一个位置向量直接加到 Token Embedding 上。它通常在 Attention 的 Q、K 投影之后，对向量中的二维维度对按 Token 位置做旋转。可以把每两个维度看成一个二维平面：位置不同，旋转角度不同；维度对不同，使用的旋转频率也不同。

\[
\begin{aligned}
q'_m &= R(m\theta)q_m\\
k'_n &= R(n\theta)k_n
\end{aligned}
\]

这样一来，位置 \(m\) 的 Query 与位置 \(n\) 的 Key 做点积时，结果会包含两者的位置差 \(n-m\)，而不只是两个内容向量本身的关系：

\[
(q'_m)^\mathsf{T}k'_n
=q_m^\mathsf{T}R((n-m)\theta)k_n
\]

这就是 RoPE 的关键：位置影响 Attention 的匹配分数，而且相对距离会自然进入计算。上面的二维旋转公式是帮助理解的简化形式；真实模型会对多组维度使用不同频率，并可能只在部分维度上应用 RoPE。

![RoPE 对 Query 和 Key 的位置旋转示意图](/diagrams/moe-rope-position.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-rope-position.html)

因此，看到某个模型配置里的 rope_theta、rope_scaling 或 partial_rotary_factor，它们讨论的是位置旋转的频率、扩展策略或应用维度，不是 MoE Router 的参数，也不会直接决定 Expert 数量。

### 2.8 Multi-Head、Multi-Query 和 Grouped-Query Attention 有什么区别

前面提到的 Multi-Head Attention（MHA），不是把一个 Attention 计算简单重复几次。模型会把同一个输入向量投影成多组 Query、Key、Value，每个 Head 在自己的表示子空间里计算注意力，最后拼接结果并经过输出投影。

假设 hidden size 为 4096，有 32 个 Query Heads，每个 Head Dimension 为 128，那么 Query 的总维度仍是 \(32\times128=4096\)。把输入形状简化写出来：

\[
Q:[B,T,H_q,d_h],\quad
K,V:[B,T,H_{kv},d_h]
\]

这里 \(H_q\) 是 Query Head 数，\(H_{kv}\) 是 Key / Value Head 数，\(d_h\) 是每个 Head 的维度。三种常见注意力结构的区别主要在 \(H_{kv}\)：

| 结构 | Query Heads | KV Heads | 关系 |
|---|---:|---:|---|
| MHA | 32 | 32 | 每个 Query Head 有自己的 K/V |
| GQA | 32 | 8 | 每 4 个 Query Heads 共享一组 K/V |
| MQA | 32 | 1 | 所有 Query Heads 共享一组 K/V |

**MHA（Multi-Head Attention）**为每个 Query Head 分别计算 K 和 V；**MQA（Multi-Query Attention）**让所有 Query Heads 共用一组 K/V；**GQA（Grouped-Query Attention）**则介于两者之间，把 Query Heads 分组，每组共享一组 K/V。

![MHA、GQA 和 MQA 的 Query 与 KV Head 对应关系](/diagrams/moe-attention-heads.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-attention-heads.html)

GQA 的主要工程收益在推理阶段：每个 Token、每一层需要保存的 K/V Head 更少，因此 KV Cache 更小，读取历史 K/V 的数据量也会下降。它还会减少 K/V 投影部分的参数和计算，但 Query Heads 并没有因此减少。GQA 不是把 32 个 Query Head 变成 8 个，也不是把 Attention 变成只计算 8 次。

这也解释了为什么现代模型常常同时使用多个 Query Heads 和较少的 KV Heads。它保留了多组 Query 的表达能力，又减少了长上下文推理时需要保存和搬运的 K/V 数据。具体质量与速度之间的取舍，仍然取决于模型训练、Head 数量和推理 Kernel，不能只凭 GQA 这个名称判断。

### 2.9 自回归语言模型到底在训练什么

Decoder-only LLM 最常见的训练目标，是根据前面的 Token 预测下一个 Token。假设训练文本被切成：

\[
[x_0,x_1,x_2,x_3,x_4]
\]

模型在位置 0 的输出要预测 \(x_1\)，位置 1 的输出预测 \(x_2\)，以此类推。训练时可以把输入和标签错开一位：

| 输入位置 | 模型看到的 Token | 该位置要预测的目标 |
|---:|---|---|
| 0 | \(x_0\) | \(x_1\) |
| 1 | \(x_0,x_1\) | \(x_2\) |
| 2 | \(x_0,x_1,x_2\) | \(x_3\) |
| 3 | \(x_0,x_1,x_2,x_3\) | \(x_4\) |

模型输出头会为词表中的候选 Token 计算一组 logits。训练目标是让正确的下一个 Token 获得更高的概率，通常使用交叉熵损失。

这里有个很容易混淆的地方：**训练时不是把整段文本拆成五次调用模型。** 因果 Mask 限制每个位置只能看到自己和前面的 Token，因此所有位置的预测可以在一次前向计算中并行完成。输入中的历史 Token 是训练数据里的真实 Token，这种训练方式通常称为 Teacher Forcing。

推理时则不同：模型先根据已有上下文预测一个 Token，再把选中的 Token 接到上下文末尾，继续预测下一个。训练和推理使用相同的因果预测目标，但执行节奏不同。

![Decoder-only 语言模型的训练标签移位与自回归生成过程](/diagrams/moe-causal-lm.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-causal-lm.html)

不要把模型输出头的 logits 和 MoE Router 的 logits 混为一谈。前者的维度通常对应整个词表，用来预测下一个 Token；后者的维度对应当前 MoE 层的候选 Expert，用来决定 FFN 计算分配到哪里。

### 2.10 Prefill、Decode 和 KV Cache：为什么推理要分成两个阶段

输入 Prompt 后，模型首先要处理整段上下文。这个阶段叫 **Prefill**。Prompt 中的多个 Token 可以并行经过 Transformer；因果 Mask 保证每个位置只能读取允许看到的历史。各层 Attention 会为这些 Token 计算 K 和 V，并把它们保存到 KV Cache。

当模型开始逐个生成新 Token，就进入 **Decode**。这时每轮通常只需要处理新产生的 Token：它计算当前 Token 的 Query、Key 和 Value；Query 可以读取 KV Cache 里已有的历史 Key 和 Value；新产生的 K/V 再追加到 Cache 中，供后续 Token 使用。

![Prefill 和 Decode 阶段如何读写 KV Cache](/diagrams/moe-prefill-decode-kv-cache.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-prefill-decode-kv-cache.html)

KV Cache 保存的是各层历史 Token 的 Key / Value 表示，不是完整的历史 hidden states，也不是模型参数。没有 KV Cache 时，生成每个新 Token 都可能重复计算此前 Token 在各层产生的 K/V；有了 Cache，旧 Token 的 K/V 可以直接复用。

对标准全注意力 Transformer，KV Cache 的主要规模可以粗略估算为：

\[
M_{\text{KV}}
=2\times L\times B\times T\times H_{kv}
\times d_h\times s
\]

其中 \(L\) 是层数，\(B\) 是并发序列数，\(T\) 是缓存 Token 数，\(H_{kv}\) 是 KV Head 数，\(d_h\) 是 Head Dimension，\(s\) 是每个元素占用的字节数；公式开头的 2 对应 Key 和 Value 两份缓存。这里先不考虑分页对齐、滑动窗口、量化、共享前缀和特殊注意力结构。

举个量级例子：32 层、Batch 1、缓存 8192 个 Token、8 个 KV Heads、Head Dimension 128，使用 BF16（每个元素 2 字节），KV Cache 大约需要 1 GiB。同样条件下，如果使用 32 个 KV Heads，大约需要 4 GiB。

这就是 GQA / MQA 与 KV Cache 之间的直接联系：减少 KV Heads，就减少每个 Token 在每层需要保存的 K/V 数量。长上下文和高并发时，这个差异会累积得很明显。

### 2.11 FlashAttention 优化了什么？它没有改变什么？

标准 Attention 的计算会形成一个注意力分数矩阵：

\[
S=\frac{QK^\mathsf{T}}{\sqrt{d_h}}
\]

对于一个 Head，序列长度为 \(T\) 时，矩阵的形状是 \(T\times T\)。Batch 和多个 Heads 会进一步放大这个中间结果。即使使用因果 Mask，下三角区域的有效计算与存储规模仍然随序列长度呈平方增长。

直接实现时，GPU 可能需要把 Score、Softmax 后的权重等中间结果在显存和片上存储之间反复读写。长上下文下，内存搬运成本会非常明显。

FlashAttention 改的是这段计算的执行方式：把 Q、K、V 切成小块（Tile），分块计算分数，并使用在线 Softmax 累积结果，避免把完整的 \(T\times T\) 注意力矩阵写回 GPU 高带宽显存。它仍然计算精确 Attention，并没有把标准全注意力的平方级交互变成线性复杂度，也没有改变 Transformer 的 Q/K/V 关系。

![标准 Attention 与 FlashAttention 的分块执行方式对比](/diagrams/moe-flashattention-tiles.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-flashattention-tiles.html)

这几个概念需要分开理解：

| 名称 | 改变的是什么 |
|---|---|
| MHA / GQA / MQA | Attention 中 Query 与 KV Heads 的组织方式 |
| RoPE | 位置信息如何进入 Q/K 的匹配计算 |
| KV Cache | Decode 时如何复用历史 Token 的 K/V |
| FlashAttention | GPU 上怎样分块执行 Attention，减少中间数据搬运 |
| MoE | FFN 子层怎样从多组 Expert 中选择部分执行 |

它们可以组合使用，并不是互相替代的技术。比如一个 MoE 模型可以同时使用 RoPE、GQA、KV Cache 和 FlashAttention；其中 MoE 只改变 FFN 的执行结构，另外几项主要作用于 Attention 和推理执行。

## 3. Expert 到底是什么？

在典型的 Transformer MoE 层中，Expert 通常就是一个独立的 FFN。

假设有 8 个 Expert：

![MoE Layer 中 Router 与 Expert 的关系图](/diagrams/moe-layer-anatomy.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-layer-anatomy.html)

每个 Expert 有自己独立的参数。例如 E0 和 E1 的网络结构可以完全相同，但它们的权重值不同。它们不是同一个 FFN 的八个别名，也不是八个通过 API 调用的外部模型。

如果把 FFN 写成函数：

[
f_e(x)=W_{2,e}\,\sigma(W_{1,e}x+b_{1,e})+b_{2,e}
]

那么每个 Expert 的区别主要在于自己的权重矩阵 (W_{1,e})、(W_{2,e}) 和偏置。实际模型可能使用 SwiGLU 等结构，公式会更复杂，但不影响理解：**Expert 是一组可训练的神经网络参数，以及使用这些参数执行的计算。**

注意，Expert 并不天然等于某个明确的人类学科专家。我们不能仅凭 E3 的编号就说它负责数学，E5 负责编程。训练过程中，不同 Expert 可能逐渐形成不同的使用倾向，但这种分工通常是隐式的、分布式的，也可能重叠。

## 4. 谁来选择 Expert？Router 本身也是神经网络

Router 接收上一层传来的 hidden state，并为当前 Token 的每个候选 Expert 计算一个分数。

假设模型的 hidden size 是 4096，这个 MoE 层有 8 个 Routed Expert。把当前 Token 的隐藏向量记作行向量 \(x\in\mathbb{R}^{4096}\)，Router 的线性权重记作 \(W_r\in\mathbb{R}^{4096\times8}\)。这里先忽略可选的 bias 项。一次投影就是：

\[
z=xW_r\in\mathbb{R}^{8}
\]

输出 \(z\) 有 8 个分量，分别对应 8 个候选 Expert。对某个 Token，Router 可能得到这样的 logits：

\[
z=[1.2,\ 0.3,\ 2.8,\ -0.4,\ 1.7,\ 0.1,\ 0.9,\ 0.5]
\]

这些数称为 routing logits，是 Router 对各 Expert 的原始打分。它们还不是 Softmax 概率，也不是最终用于合并 Expert 输出的 gate 权重；模型会按所采用的 score function 转换分数，再执行 Top-K 选择。

Router 使用的是前一层计算得到的 hidden state，不会直接读取原始文本。Attention 已经把上下文信息编码进这个向量，所以同一个 Token 出现在不同上下文时，路由分数可能不同；同一句话里的不同 Token 也会分别计算自己的路由结果。

## 5. Router 如何从分数中选出 Expert？

Router 得到 logits 后，会先按模型配置的 score function 转成路由分数，再从中选出 Top-K 个 Expert。

### 5.1 Softmax：把分数变成可比较的权重

Softmax 将 logits 转成归一化权重，所有 Expert 的权重之和为 1：

[
p_i=\frac{e^{z_i}}{\sum_j e^{z_j}}
]

例如，Router 输出的 logits 经过 Softmax 后，可能得到：

| Expert | Softmax 权重（约） |
|---|---:|
| E0 | 0.102 |
| E1 | 0.042 |
| E2 | 0.506 |
| E3 | 0.021 |
| E4 | 0.169 |
| E5 | 0.034 |
| E6 | 0.076 |
| E7 | 0.051 |

E2 的分数最高，E4 排在第二位。这里的 0.506 不表示 E2 有 50.6% 的概率“理解”当前 Token；它只是 Softmax 在这组候选 Expert 之间给出的归一化权重，后续用于路由选择和输出合并。

### 5.2 Top-K：只保留分数最高的 K 个

如果模型设置 Top-2，Router 就选择分数最高的两个 Expert：这里是 E2 和 E4。

其余六个 Expert 对这个 Token 不执行本次 FFN 计算。

[
S(x)=operatorname{TopK}(p(x),2)
]

如果是 Top-1，就只选 E2；如果是 Top-4，就选前四个。K 是模型架构和配置决定的，不是模型临时根据问题难度随意决定的。

对当前 Token 来说，本层只执行 E2 和 E4 的 FFN；其余 Expert 不参与这个 Token 的本次 FFN 计算。

### 5.3 为什么还要有路由权重？

选出 Expert 之后，还要决定每个 Expert 的输出对最终结果贡献多少。

一种常见形式是：

[
y=\sum_{e\in S(x)}g_e(x)\,f_e(x)
]

其中：

- (f_e(x))：Expert e 对输入向量执行 FFN 后的输出；
- (g_e(x))：Router 给这个 Expert 的路由权重；
- (S(x))：被选中的 Expert 集合；
- (y)：MoE 层最终输出。

以 Top-2 为例，假设两个被选中的 Expert 的权重分别为 0.7 和 0.3，那么最终输出就是：

[
y=0.7f_2(x)+0.3f_4(x)
]

两个 Expert 的输出维度与 hidden state 相同，Router 按权重逐元素相加，得到该 MoE 层的输出向量。

不同 MoE 架构在 Softmax 的位置、是否对 Top-K 权重重新归一化、使用 Softmax 还是 Sigmoid 等细节上会有差别。上面的公式是理解典型 Top-K 路由的基本模型，不代表所有架构都使用完全相同的实现。

## 6. 把一次 MoE 前向计算串起来

以一个包含 4 个 Token 的批次为例：每层有 8 个 Expert，每个 Token 选择 Top-2。

![Token-choice Top-2 路由与 Expert 分发图](/diagrams/moe-token-routing.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-token-routing.html)

假设一个批次经 Router 分配后，路由结果如下：

| Token | 被选中的 Expert |
|---|---|
| T0 | E2、E4 |
| T1 | E1、E2 |
| T2 | E4、E7 |
| T3 | E2、E7 |

此时 E2 收到 T0、T1、T3；E4 收到 T0、T2；E7 收到 T2、T3；E1 收到 T1。E0、E3、E5、E6 没有收到 Token。

执行时，系统会把发往同一个 Expert 的 Token 整理到一起，然后批量执行 Expert 的 FFN。执行完毕，再把输出放回对应 Token 的位置，按各自的 Router 权重合并。

因此，MoE 并不是“先挑两个 Expert，再把整句话交给它们”。**路由粒度通常是 Token，而不是句子或请求。** 一个请求包含几十或几百个 Token，它们可能经过同一 MoE 层时被分配到不同 Expert。

而且，下一层 MoE 的 Router 会重新计算路由。一个 Token 在第 3 层去了 E2，不代表它在第 7 层还会去 E2。不同 MoE 层通常有各自的 Router 和 Expert 参数。

## 7. 用接近代码的方式理解 Router

下面的 PyTorch 伪代码只展示 Router、Top-K 和输出合并。真实实现还要处理 Token 重排、容量、分布式通信和反向传播；逐 Token 的 Python 循环只用于说明数据关系，不适合大规模执行：

```python
import torch
import torch.nn.functional as F

def moe_forward(x, router, experts, top_k=2):
    # x: [num_tokens, hidden_size]
    # router: Linear(hidden_size, num_experts)
    # experts: list of FFN modules

    # 1. 对每个 Token 计算每个 Expert 的路由分数
    logits = router(x)                       # [tokens, experts]
    scores = F.softmax(logits, dim=-1)

    # 2. 每个 Token 选择分数最高的 K 个 Expert
    weights, indices = torch.topk(
        scores, k=top_k, dim=-1
    )                                         # [tokens, top_k]

    # 3. Top-K > 1 时，常见做法是对选中权重重新归一化。
    #    Top-1 路由不能把唯一权重再除以自身变成 1：
    #    Switch Transformer 会保留被选中 Expert 原来的 gate 概率，
    #    让主任务 Loss 仍能通过这条权重路径更新 Router。
    if top_k > 1:
        weights = weights / weights.sum(dim=-1, keepdim=True)

    # 4. 计算 Expert 输出并按权重累加
    output = torch.zeros_like(x)

    for token_idx in range(x.shape[0]):
        for slot in range(top_k):
            expert_idx = indices[token_idx, slot]
            gate = weights[token_idx, slot]

            expert_output = experts[expert_idx](
                x[token_idx:token_idx + 1]
            )

            output[token_idx:token_idx + 1] += (
                gate * expert_output
            )

    return output
```

代码中的数据关系是：

- Router 输入是每个 Token 的隐藏向量；
- Router 输出是每个 Token 对所有 Expert 的分数；
- Top-K 返回的是 Expert 的索引和对应权重；
- Expert 接收的是原始隐藏向量，不是 Router 的分数；
- 最后把 Expert 输出按权重合并。

实际 GPU 实现不会像这段教学代码一样逐 Token、逐 Expert 地 Python 循环。那样会产生大量小算子调用，GPU 利用率很差。真实实现会先按 Expert 把 Token 分组，再用 grouped GEMM 等方式批量执行矩阵乘法。

## 8. Expert 为什么会形成不同分工？

Expert 的分工不是工程师在训练前指定的。训练数据经过模型时，Router 按当前参数分配 Token；被选中的 Expert 处理这些 Token；模型再根据语言建模目标计算 Loss 并更新参数。Router 和 Expert 因此一起变化：Expert 学到它实际接收的数据，Router 则逐渐改变哪些输入会被送到它那里。

这里的“分工”通常是隐式形成的。某个 Expert 可能更常处理某些语法、上下文或表示模式，但不代表它一定是人类能命名的“数学专家”或“代码专家”；不同 Expert 的职责也可能重叠。具体梯度如何到达 Router，后面的训练部分会展开。

## 9. Router 负载失衡会让部分 Expert 闲置

Router 如果一开始就偏向少数 Expert，会形成一个容易自我强化的循环：被选中的 Expert 得到更多训练样本和梯度，其他 Expert 得不到足够更新；下一轮路由又可能继续偏向前者。结果是少数 Expert 过载，其他 Expert 长期闲置，严重时会出现 routing collapse（路由塌缩）。

训练时还要约束 Router 的负载分布，避免少数 Expert 过载、其他 Expert 长期收不到 Token。

### 9.1 Auxiliary Load Balancing Loss

一种经典方法是在训练目标里增加辅助负载均衡损失。它会同时观察：

- 每个 Expert 实际接收了多少 Token；
- Router 给每个 Expert 分配的平均分数。

Switch Transformer 的 Top-1 路由使用下面这个辅助损失：

\[
L_{aux}=\alpha E\sum_{i=1}^{E}f_iP_i
\]

其中，\(E\) 是 Expert 数量；\(f_i\) 是本批次实际分到 Expert \(i\) 的 Token 比例；\(P_i\) 是 Router 分给它的平均概率；\(\alpha\) 控制这项损失的权重。Top-K 大于 1 时，\(f_i\) 的归一化口径需要按路由槽位数处理，不应把 Top-1 的定义不加区分地照搬过去。

当某个 Expert 的实际 Token 占比和 Router 分配给它的平均概率都偏高时，辅助损失会惩罚这种集中趋势。

训练目标通常写成：

\[
L=L_{task}+L_{aux}
\]

Top-K 返回的 Expert 编号是离散结果，不能把“这次选了 E2、没选 E3”当成普通连续函数直接求导。反向传播走的是可微的分数和权重路径；负载均衡损失也会通过 Router 的概率输出提供额外梯度。下一节会把这两条路径分开说明。

### 9.2 Capacity：每个 Expert 不能无限接收 Token

即使加了辅助损失，也不能保证每个批次的 Token 都均匀分布。系统通常还需要为每个 Expert 设置处理容量（capacity）。

比如一个批次理论上应该给每个 Expert 分配 100 个 Token，但某个 Expert 实际收到 180 个。容量限制决定超出的 Token 怎么处理。

不同实现可能采用丢弃溢出路由、备用路由或其他处理策略。某些经典实现中，超出容量的分配会被丢弃，该 Token 在这一 MoE 子层中就没有对应的 Expert 输出，后续仍可通过 Transformer 的残差路径继续传播。

容量因子（capacity factor）控制缓冲区预留空间。设得太小，溢出多；设得太大，可能浪费显存和计算资源。

### 9.3 不一定非要靠辅助 Loss

DeepSeek-V3 采用了另一种做法：为每个 Expert 维护一个只影响 Top-K 选择的 bias。某个 Expert 过载，就下调它的 bias；负载不足，就上调。这个 bias 不是通过主任务 Loss 做梯度下降得到的，也不参与最终输出的加权，而是根据上一步的负载反馈调整。

路由质量和负载均衡不是一回事。前者关心当前 Token 是否被送到有帮助的 Expert，后者关心计算有没有过度集中。强行让每个 Expert 在每个批次都完全平均，并不一定有利于模型效果。

## 10. “激活”不等于只把参数从磁盘加载进来

“激活 Expert”描述的是本次前向计算会执行哪些 FFN，不表示运行时只把这些 Expert 的权重加载进内存。常规部署会让全部 Expert 权重驻留在一张或多张 GPU 的显存中；Router 选中哪些 Expert，运行时就计算哪些 FFN。MoE 降低的是每个 Token 需要执行的 FFN 计算量（FLOPs），权重存储需求不会按激活比例同比下降。

当然，显存不够时，也可以采用 CPU offload、Expert streaming、Paged Experts 等方案，把暂时不在 GPU 上的 Expert 权重按需搬运。但这是额外的内存管理和推理优化策略，不是 MoE 路由机制本身。

把几个概念分开：

| 概念 | 实际含义 |
|---|---|
| Total Parameters | 所有 Expert、Attention、Embedding 等参数总量 |
| Active Parameters | 某个 Token 的一次前向计算实际使用的参数规模 |
| FLOPs | 执行计算所需要的浮点运算量 |
| GPU Memory | 权重、激活值、KV Cache、临时缓冲区等占用的显存 |
| Expert Activation | 当前 Token 被路由到某个 Expert，并执行该 Expert 的计算 |

例如，一个模型有 8 个 FFN Expert，每个 Token 只选择其中 2 个，那么这部分 FFN 的计算只涉及 2 个 Expert。但 Attention、Router、Embedding、Norm 等其他计算仍然存在，不能把整个模型的计算量简单地说成总参数的四分之一。

## 11. 多张 GPU 怎么执行？为什么会有 All-to-All？

当 Expert 数量很多、单张 GPU 放不下全部 Expert 时，可以把不同 Expert 分布到不同 GPU。这种做法叫 Expert Parallelism（专家并行）。

假设有 4 张 GPU：

| GPU | 放置的 Expert |
|---|---|
| GPU 0 | E0、E1 |
| GPU 1 | E2、E3 |
| GPU 2 | E4、E5 |
| GPU 3 | E6、E7 |

Router 可能位于某个 GPU 或按实现分布在多个 GPU 上。它为 Token 选出 Expert 后，系统要把 Token 的隐藏向量发送到 Expert 所在 GPU。

例如 T0 选中 E2 和 E4：

- E2 在 GPU 1；
- E4 在 GPU 2；
- T0 的隐藏向量需要被分发到这两张 GPU；
- 两个 Expert 各自计算；
- 计算结果再返回 Token 所在的计算流程中合并。

这就涉及 All-to-All 通信：各 GPU 把属于其他 GPU 上 Expert 的 Token 数据发送过去，同时接收发给本地 Expert 的数据。执行完成后，再通过对应的通信和重排过程把结果送回。

![Expert Parallelism 与 All-to-All 通信图](/diagrams/moe-expert-parallel.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-expert-parallel.html)

实际执行还会考虑通信与计算重叠、Token 分组、批量矩阵乘法、GPU 拓扑、网络带宽等因素。MoE 的计算虽然稀疏，但通信可能很重：如果 Token 被分发到很多不同 GPU，All-to-All 就可能成为推理瓶颈。

MoE 减少了每个 Token 的 FFN 计算量，但路由、Token Dispatch 和 All-to-All 会增加执行成本。端到端速度还取决于 GPU 互联、Batch Size 和 Expert 分布。

## 12. 不同 MoE 模型的路由方式可能不一样

前面介绍的是 Token-choice Top-K：每个 Token 自己选择 K 个 Expert。其他架构也会改变选择方向或候选范围：

- **Top-1 Routing**：每个 Token 只选择一个 Expert。Switch Transformer 是典型代表。
- **Top-2 Routing**：每个 Token 选择两个 Expert，再合并输出。GShard 等工作使用过这种思路。
- **Grouped Top-K**：先选择 Expert Group，再从选中的组里选择具体 Expert，可以减少跨设备通信范围。
- **Expert Choice**：反过来，让每个 Expert 从 Token 中选择自己要处理的部分。这样每个 Expert 的容量更容易控制，但每个 Token 最终可能被不同数量的 Expert 处理。
- **Shared Expert**：除了路由 Expert，还保留一部分所有 Token 都会经过的共享 FFN，用于处理通用模式。

因此，看到一个模型写着“256 Experts，Top-8”，至少还应该继续问：它是 Token-choice 还是 Expert-choice？Top-8 是全局选择还是分组后选择？是否有 Shared Expert？路由分数用什么函数？如何做负载平衡？

这些设计会影响模型的计算、质量和部署成本。

## 13. MoE 和 Dense 模型到底差在哪里？

Dense FFN 与 MoE FFN 的主要差异如下：

| 对比项 | Dense FFN | MoE FFN |
|---|---|---|
| FFN 数量 | 一套 | 多套 Expert |
| 每个 Token 使用 | 同一套 FFN | Router 选出的少数 Expert |
| 参数容量 | 受单套 FFN 限制 | 可增加大量 Expert 参数 |
| 每 Token 计算量 | 执行整套 FFN | 执行选中的 Expert |
| 路由成本 | 没有 | 有 Router、Dispatch、Combine |
| 运行复杂度 | 相对简单 | 需要考虑负载和通信 |
| 权重存储 | 一套 FFN 权重 | 需要存储或管理全部 Expert 权重 |

MoE 的关键价值是把**模型总参数容量**和**每个 Token 实际执行的 FFN 计算量**部分解耦。

这让模型可以容纳更多参数，而不必让每个 Token 都经过全部参数。但它并不是免费的扩容：更多参数意味着权重存储压力，稀疏路由意味着数据分发和负载均衡问题。

所以不能只看模型名称里的总参数。例如一个模型标称 100B 参数，并不意味着每个 Token 都执行了 100B 参数对应的计算；也不能只看 Active Parameters 就判断部署显存需求。

## 14. 一次 MoE 层执行了什么？

一个 MoE 层依次完成 Router 打分、Top-K 选择、Token Dispatch、Expert FFN 和输出 Combine。这个过程会在每个 MoE 层独立发生；不同层通常有各自的 Router 和 Expert。

## 15. Expert 能不能像 DLL 一样，提供给其他模型使用？

这是一个很自然的想法：既然 Expert 本质上是一组 FFN 权重，能不能把模型 A 的某个 Expert 导出成一个独立文件，像 DLL 一样让模型 B 加载？

**可以把 Expert 单独导出、加载和复用；但不能把它理解成一个与宿主模型无关的通用 DLL。** 更准确的类比是：一个依赖特定 ABI、数据结构和运行时版本的原生插件。文件能加载，只说明张量形状和算子接口可能对得上，不代表它在新模型里仍然有用。

### 15.1 为什么 Expert 不是完全独立的模型插件？

一个 Expert 接收的不是原始文本，而是 Transformer 某一层产生的 hidden state。这个向量是宿主模型经过 Embedding、Attention、Norm 和前面若干层计算后的结果。

所以 Expert 不只依赖输入维度，还依赖输入向量的含义和分布。可以把它理解为一个函数：

`Expert: H_{model,layer} \rightarrow H_{model,layer}`

这里的 `H` 不只是一个长度为 hidden_size 的数组，还隐含了模型训练出来的表示空间。

假设模型 A 和模型 B 都是 4096 维 hidden size，两个 Expert 的权重矩阵形状也完全一致。这只能说明它们在数学接口上可能兼容，不能说明模型 B 的第 12 层会产生与模型 A 第 12 层相同分布、相同语义的向量。

类比 DLL：
- **函数签名兼容**：输入输出都是 4096 维浮点向量，张量形状能对上。
- **ABI 兼容**：权重布局、算子类型、激活函数、门控结构、归一化约定和量化格式一致。
- **语义兼容**：宿主模型传入的 hidden state 与 Expert 训练时见过的表示空间足够接近。

前两项解决“能不能调用”，第三项决定“调用后有没有正确效果”。

### 15.2 复用 Expert 需要满足哪些条件？

| 兼容条件 | 为什么重要 | 不匹配时可能发生什么 |
|---|---|---|
| Hidden size | Expert 的输入、输出维度通常固定 | 矩阵维度不匹配，无法直接加载 |
| FFN 结构 | SwiGLU、GeLU、激活函数和投影顺序会影响计算 | 即使形状相同，计算语义也可能不同 |
| Expert intermediate size | 决定中间层矩阵的形状 | 权重无法直接映射或需要转换 |
| Layer 位置 | 不同层的 hidden state 表示不同 | 同一 Expert 放到其他层可能失效 |
| Norm / residual 约定 | 决定 Expert 实际收到的向量 | 输入分布发生偏移 |
| 模型表示空间 | 由 Attention、Embedding 和训练过程共同形成 | 输出可能偏离宿主模型需要的方向 |
| 权重格式与精度 | FP16、BF16、FP8、INT4 等格式及量化方案不同 | 需要反量化、转换或重新量化 |

因此，**相同架构是必要的便利条件，但不是能力可迁移的充分条件**。同一模型、同一层、同一 FFN 结构里的 Expert，通常是最容易复用的；不同模型之间则需要做实验和适配。

### 15.3 哪些复用场景比较现实？

可以按兼容程度分成几类：

| 场景 | 可行性 | 说明 |
|---|---|---|
| 同一个模型、同一层的 Expert 单独导出再加载 | 高 | 本质上是权重拆分和重新装配 |
| 同一模型的 Expert 在多个部署实例间共享 | 高 | 前提是模型版本、权重版本和运行时接口一致 |
| 同架构、同版本模型之间交换 Expert | 中 | 张量接口可能一致，但仍要验证输入表示分布 |
| 同系列不同规模模型之间迁移 | 不确定 | hidden size、FFN 维度、层结构可能变化 |
| 不同厂商、不同架构的 MoE 模型之间迁移 | 低 | 通常需要结构转换、投影适配或重新训练 |
| 把一个 Expert 当成独立 HTTP / MCP 服务供其他模型调用 | 可以实现，但不是原生 Expert 复用 | 需要定义输入表示、版本、路由和输出契约；隐藏向量空间不兼容仍然存在 |

把 Expert 包装成服务只改变了调用方式。模型 B 发来的 hidden state 仍处于 B 自己的表示空间；通过 HTTP 或 RPC 传输，不会让它自动兼容模型 A 的 Expert。

### 15.4 如果真想做成“Expert 插件”，应该怎么设计？

如果目标是让一个模型的 Expert 能被多个兼容模型复用，可以把它做成一个明确版本化的组件，而不是只发布一个权重文件。

建议每个 Expert 包至少包含：

- **Weights**：Expert 的权重文件，保留原始精度或明确量化格式。
- **Architecture manifest**：FFN 类型、hidden size、intermediate size、激活函数、投影布局、bias 等结构信息。
- **Compatibility manifest**：来源模型、模型版本、层编号、Norm / residual 约定、训练数据或适用领域说明。
- **Runtime contract**：输入输出 tensor 的 shape、dtype、设备要求，以及是否需要额外的输入变换。
- **Validation set**：一组来源模型和目标模型上的输入输出测试，记录加载前后的质量变化。

运行时可以提供类似这样的接口：

```python
expert = ExpertPackage.load("medical-expert")
expert.validate(host_model.layer[12].config)

hidden = host_model.layer[12].pre_moe(hidden)
expert_output = expert(hidden)
```

这只是接口示意。真正的校验不能只比较 tensor shape，还要用目标模型实际产生的 hidden states 做分布和任务效果测试。

另外，Router 也需要一起考虑。即使 Expert 本身可以执行，模型 B 原有的 Router 也未必知道何时应该选择这个新 Expert。至少有三种做法：

1. **保留宿主 Router，增加新 Expert 后训练或微调 Router**：让它学会何时把 Token 交给新 Expert。
2. **增加 Router Bias 或规则约束**：在不完全重训的情况下调整选择倾向，但要验证是否损害原有路由。
3. **联合微调 Router 和 Expert**：适配能力最强，也需要训练数据和计算资源。

只复制 Expert 权重而不处理 Router，通常相当于把一个新函数放进候选池，却没有教会模型何时使用它。

### 15.5 从已有 Dense 模型创建 Expert，也有一条路

不一定非要从另一个 MoE 模型里提取 Expert。也可以从一个已有 Dense 模型出发，把它的 FFN 权重复制成多个 Expert，再继续训练，让它们逐渐形成分工。这类过程常称为 **MoE upcycling**。

例如 NVIDIA Megatron Core 支持从 Dense checkpoint 转换成 MoE：默认策略可以把原来的 MLP 复制到多个 Expert，再继续训练；也支持 granular upcycling，让每个 Expert 使用更小的中间层。

这和 DLL 插件思路有一点不同：它不是把现成的独立能力模块插入另一个模型，而是先复制一个兼容的 FFN，再通过训练让多个副本逐渐专业化。

### 15.6 结论：可以做 Expert Package，但要把兼容性当成核心问题

如果要把 Expert 做成可共享资产，比较现实的产品形态是：

- 同一模型家族内，提供可独立加载的 Expert Package；
- 通过 manifest 明确架构、层位置、来源模型和运行时契约；
- 由宿主模型的 Router 决定是否调用，必要时对 Router 做微调；
- 用目标模型真实 hidden states 做兼容性验证，而不只检查权重形状；
- 对跨模型迁移，预留 projection adapter、expert fine-tuning 或 router fine-tuning 的适配步骤。

因此答案不是“Expert 不能共享”，而是：**Expert 可以像插件一样打包和分发，但它不是通用二进制插件，而是绑定特定模型表示空间的神经网络模块。** 同模型、同层复用比较直接；跨模型复用则更像把一个 DLL 移植到不同 ABI 和运行时环境，需要适配和测试。

相关资料：
- [Hugging Face Transformers：Mixtral 模型结构与配置](https://huggingface.co/docs/transformers/model_doc/mixtral) —— 可以看到 hidden size、intermediate size、每个 Token 的 Expert 数等架构约束。
- [Hugging Face Transformers：Dynamic Weight Loading / Weight Conversion](https://huggingface.co/docs/transformers/main/en/weightconverter) —— 展示 Mixtral Expert 权重如何从 checkpoint 中拆分、合并和映射；权重格式转换不等于跨模型语义兼容。
- [NVIDIA Megatron Core：MoE Upcycling](https://docs.nvidia.com/megatron/moe) —— Dense MLP 如何转换为多个 Expert 并继续训练。
- [Rearchitecting LLMs：Reusing a fine-tuned model as an expert](https://livebook.manning.com/learn/rearchitecting-llms/chapter-9) —— 讨论把已微调模型中的 MLP 移植成 Expert，以及为什么只训练 Router 可能不够，还需要适配 Expert。
- [On the Benefits of Learning to Route in Mixture-of-Experts Models](https://aclanthology.org/2023.emnlp-main.583.pdf) —— 讨论学习式 Router 为什么重要。
 
## 16. 现成的 Expert 共享方案和产品生态到什么程度了？

前面讨论的是把 Expert 做成类似 DLL 的可复用组件。这个方向已经有研究和工程实践，但要区分几种看起来相似、实际解决的问题不同的方案。

### 16.1 最接近“独立训练、组合发布”的案例：TNG Bring Your Own Expert

2026 年 11 月，TNG Technology Consulting 发布了 [Bring Your Own Expert! Extending MoE Models with New Domain Expertise](https://huggingface.co/blog/tngtech/bring-your-own-expert-extending-moe-models-with-ne)。

它以 Qwen3.5-35B-A3B-Base 为基础模型，冻结原有基础权重，分别训练 Rust 和 Haskell 领域的新 Expert，并增加相应的 Router 权重。新 Expert 可以独立训练，之后组合到同一个基础模型中；组合时不需要重新训练整个基础模型。

这项工作的关键不是“把任意模型的 Expert 插进任意模型”，而是**针对一个确定的 MoE 基础模型，训练符合它架构和表示空间的新 Expert，再把新增 Expert 和 Router 参数并入模型**。论文/项目展示了领域基准上的提升，也讨论了新 Expert 的冷启动问题：如果 Router 一开始就认为新 Expert 不可靠，可能很快停止把 Token 分配给它，因此需要合适的初始化和训练安排。

它是目前很接近可组合 Expert 插件思路的公开工程案例，但还不是一个跨厂商、跨架构的通用 Expert 商店。

### 16.2 Ai2 EMO：让专家模块化能力在预训练时形成

[Allen Institute for AI 的 EMO](https://allenai.org/blog/emo) 研究的是另一个重要问题：普通 MoE 虽然有很多 Expert，但这些 Expert 不一定自然形成可独立使用的领域模块。某些 Expert 可能只对标点、词形或局部语法模式形成偏好；即使观察到某个 Expert 经常被代码 Token 使用，也不代表只保留它就能独立完成代码任务。

EMO 在预训练目标中加入文档级专家池约束，让同一文档中的 Token 倾向于从共享的 Expert 子集中选择，从而鼓励形成更连贯的模块。研究报告显示，在其模型和实验设置下，只使用一部分 Expert 仍能保持接近完整模型的性能。

仅观察 Router 的选择分布，无法保证 Expert 能独立复用。若希望它成为可拆分、可组合的模块，训练目标就需要约束 Expert 的模块化行为。

### 16.3 MoErging：共享的是独立模型专家，不一定是原生 MoE FFN

[Model MoErging 综述](https://www.microsoft.com/en-us/research/publication/a-survey-on-model-moerging-recycling-and-routing-among-specialized-experts-for-collaborative-learning/) 研究如何把不同贡献者独立训练的领域模型组合起来，再通过 Router 或其他机制按输入选择和聚合。

它与本文讨论的原生 MoE Expert 有联系，但不是同一个概念：

- 原生 MoE Expert 通常是 Transformer 某一层里的 FFN 子网络，输入输出是 hidden state。
- MoErging 中的 Expert 可以是独立微调的模型、模型分支或参数模块，具体接口取决于方法。
- 一些方法会在模型内部路由和融合；另一些则在模型或任务层面选择专家模型。

因此，MoErging 更接近“多个独立训练者贡献专业模型，再由系统组合使用”；TNG 的方案则更接近“向同一个 MoE 基础模型增加可组合的 FFN Expert”。

### 16.4 现有工具和产品分别解决什么？

| 项目或方向 | 已经能做什么 | 与 DLL 式 Expert 共享的差距 |
|---|---|---|
| TNG Bring Your Own Expert | 为指定 MoE 基础模型独立训练并组合新增 Expert | 尚未提供跨模型通用的注册、发现和兼容标准 |
| Ai2 EMO | 通过训练目标形成更容易拆分使用的 Expert 子集 | 是模型与训练方法，不是通用 Expert Registry |
| Model MoErging | 组合独立训练的领域模型或模块，并学习路由 | Expert 不一定是原生 MoE FFN，接口和运行时各异 |
| Hugging Face Hub | 发布、版本管理和分发模型权重、配置及代码 | 能托管 Expert 文件，但不自动解决架构与表示空间兼容 |
| PEFT / Adapter 生态 | 分发和加载 LoRA 等参数增量 | Adapter 不是 MoE FFN Expert，注入和路由机制不同 |
| vLLM、Megatron 等 MoE Runtime | 执行 MoE 路由、Expert 并行和分布式推理 | 主要解决模型执行，不是跨模型 Expert 市场 |

所以目前已经有可用的权重托管平台、Adapter 生态、MoE Runtime 和若干可组合 Expert 的研究/工程案例，但还没有一个成熟的通用产品，能让任意模型发布 Expert、其他模型自动发现并安全地加载调用。

### 16.5 如果要建立共享生态，缺的不是一个文件下载接口

真正的 Expert Registry 至少需要定义以下内容：

1. **Package 格式**：权重、结构描述、来源模型、训练信息、许可证和版本。
2. **Compatibility 声明**：hidden size、FFN 类型、层位置、Norm 约定、权重布局、量化格式，以及经过验证的宿主模型版本。
3. **Router 接入协议**：新增 Expert 后如何扩展 Router，如何训练或调整路由权重。
4. **验证机制**：不只检查张量形状，还要使用目标模型真实产生的 hidden states 验证输出分布和下游任务表现。
5. **运行时管理**：加载、卸载、版本锁定、显存预算、并发、分布式放置和故障隔离。
6. **信任与许可**：权重来源、训练数据声明、许可证、恶意权重风险和供应链校验。

这也意味着 Expert 共享可能有两种产品路线：

- **同一基础模型家族的 Expert Marketplace**：限定基础模型和兼容层，先把独立训练、组合、路由和评测做可靠。这是更现实的起点。
- **跨模型 Expert Exchange**：通过 Adapter、投影层或蒸馏适配不同 hidden state 空间，允许更多模型接入。这更开放，但技术难度明显更高。

现阶段更值得验证的不是“能不能把权重文件下载下来”，而是“一个独立贡献者训练的 Expert，能否被另一个部署者稳定地加入指定基础模型，并在不破坏原有能力的情况下带来可测量的提升”。

相关资料：
- [TNG: Bring Your Own Expert!](https://huggingface.co/blog/tngtech/bring-your-own-expert-extending-moe-models-with-ne) —— 指定 MoE 基础模型上独立训练、组合新领域 Expert 的工程案例。
- [Ai2: EMO – Pretraining Mixture of Experts for Emergent Modularity](https://allenai.org/blog/emo) —— 从预训练阶段培养 Expert 的模块化能力。
- [A Survey on Model MoErging](https://www.microsoft.com/en-us/research/publication/a-survey-on-model-moerging-recycling-and-routing-among-specialized-experts-for-collaborative-learning/) —— 独立训练的专家模型如何组合和路由。
- [Hugging Face Hub](https://huggingface.co/docs/hub/index) —— 模型和权重分发基础设施。
- [Hugging Face PEFT](https://huggingface.co/docs/peft/index) —— Adapter 参数模块的分发与加载生态。


### 16.6 研究已经走到哪一步：从同一模型扩展到不同模型

前面几种方案解决的不是同一个问题。把 Expert 从 checkpoint 中拆出来、让同一个 Base Model 接纳新 Expert、组合不同组织独立训练的模块，以及把不同预训练模型的 FFN 对齐后放进同一个 MoE，技术难度逐级增加。把它们都叫作“跨模型 Expert 复用”，容易掩盖关键差异。

![从单模型 MoE 到可组合 Expert Library](/diagrams/moe-expert-reuse-landscape.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-expert-reuse-landscape.html)

#### Symphony-MoE：先解决不同模型之间的表示错位

论文 [Symphony-MoE: Harmonizing Disparate Pre-trained Models into a Coherent Mixture-of-Experts](https://arxiv.org/abs/2509.18542) 研究如何把架构相同、但独立预训练的模型组合成一个 MoE。

直接把来源模型的 FFN 拼接起来，可能产生严重干扰。原因不只是权重数值不同，而是不同训练历史会让模型内部的神经元排列和表示空间出现错位。相同的张量形状并不能保证两个 FFN 处理的是同一种表示。

Symphony-MoE 分两步处理：

1. **Functional Alignment**：用相同校准输入运行来源模型，收集对应层的激活；根据神经元激活相似度建立匹配关系，再通过 Linear Assignment Problem（论文使用 Hungarian Algorithm 求解）重排神经元。对 FFN 做一致的输入/输出权重排列，可以在保持其函数不变的前提下，把不同来源的 Expert 对齐到共同坐标系。
2. **Router Training**：对齐后冻结 Backbone 和 Expert，只训练新的 Router，让它在混合数据上学习如何分配 Token，并用负载均衡约束避免路由塌缩。

![Symphony-MoE 的 Functional Alignment 流程](/diagrams/moe-functional-alignment.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-functional-alignment.html)

这项工作把“来源模型必须来自同一个 checkpoint”放宽到“来源模型可以独立训练，但需要解决功能对齐”。不过，它仍然依赖相同或高度一致的模型架构，并不是把 Qwen、Llama、Gemma 等任意模型的 FFN 直接混在一起。免训练对齐也不等于整个系统不需要训练：全局 Router 仍然需要训练和评估。

#### FLEXOLMO：不同数据拥有者可以异步贡献 Expert

[FlexOlmo: Open Language Models for Flexible Data Use](https://arxiv.org/abs/2507.07024)（Ai2，NeurIPS 2025）关注数据不能集中共享的情况。

它让每个数据拥有者在相同的冻结公共模型上独立训练 Expert。公共模型充当 Shared Anchor，使各方训练出的模块学会与同一套 Backbone 协作；每个贡献者还会训练与自己领域对应的 Router Embedding。最终把独立训练的 Expert 和 Router Embedding 组合起来，不要求各方交换原始训练数据，也不要求进行一次同步的联合训练。

论文在 FlexMix 上使用公共数据和七个模拟封闭领域数据集进行实验，并在 31 个下游任务上评估。作者报告，组合多个 Expert 的结果优于原始公共模型，也优于若干模型合并基线；目标是接近能够集中使用全部数据训练的理想模型。这里的性能数字来自论文定义的聚合评测，不应理解成每个任务都获得相同幅度的提升。

![企业独立训练并组合 Expert 的架构](/diagrams/moe-expert-library.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-expert-library.html)

不共享原始数据不等于 Expert 没有隐私风险。Expert 仍可能记住训练样本，数据提取、成员推断、许可证和用途限制都需要单独评估。移除一个 Expert 也只代表不再调用该模块，不代表已经从其他模型或输出中消除了它曾经产生的影响。

#### TNG：在固定 MoE 基础模型上增加可组合的领域 Expert

[TNG 的 Bring Your Own Expert](https://huggingface.co/blog/tngtech/bring-your-own-expert-extending-moe-models-with-ne)（2026 年 11 月）是目前比较清晰的工程案例。它以 Qwen3.5-35B-A3B-Base 为基础，冻结原有模型，分别训练 Rust 和 Haskell Expert，并增加对应的 Router 参数。

新 Expert 的冷启动是一个实际问题：如果 Router 从一开始就不愿意选择新 Expert，它就收不到足够训练信号。TNG 从已有活跃 Expert 初始化新增 Expert 和 Router Row，并在训练初期短暂冻结 Router，让新 Expert 先学到有用行为，再开放路由调整。

项目报告的领域代码生成结果如下：

| 配置 | Rust pass@1 | Haskell pass@1 |
|---|---:|---:|
| Base Model | 0.62 | 0.32 |
| 加入 Rust Expert | 0.73 | — |
| 加入 Haskell Expert | — | 0.51 |
| 独立训练后合并两个 Expert | 0.70 | 0.50 |

两个 Expert 合并后，两项领域能力都明显高于原始模型。之后再用 Rust/Haskell 混合数据短暂训练新增 Router Row，可以进一步恢复组合模型的能力；没有必要重新训练新增 Expert 本身。

TNG 还比较了 LoRA：单独训练的 LoRA Adapter 表现不错，但简单平均或相加两个 Adapter，无法同时保留两个领域的收益。MoE Expert 位于独立的参数槽位，因而可以通过追加 Expert Tensor 组合，不需要把两个领域的权重增量硬合并到同一组参数里。

这里的结论要说准确：TNG 证明了**多个独立训练的 Expert 可以组合进同一个指定 Base Model**，并没有证明这些 Expert 能直接迁移到另一个模型家族。新增 Expert 的训练、Router 初始化和合并过程都依赖基础模型的结构与表示空间。

#### 组件迁移和知识迁移：不一定要搬运原始 Expert 权重

还有两类研究值得区分：

- [Component Transfer Can Exceed Full Model Performance](https://aclanthology.org/2026.gem-main.7.pdf) 研究同一模型家族不同训练版本之间的组件替换。它分别考察 Router、Attention 和 Expert 的迁移效果，发现某些任务中单独迁移 Expert 就能超过完整来源模型的表现。这说明模型的不同组件可以有不同的能力优势，但证据范围仍然是特定模型家族和训练版本。
- [XPERT: Expert Knowledge Transfer for Effective Training of Language Models](https://proceedings.mlr.press/v306/liu26dr.html) 关注从 MoE Expert 中提取可迁移的知识，再将其用于下游模型训练。这里迁移的重点是 Expert Knowledge，不应误读为原始 FFN 权重可以不经适配地插入任意模型。

这两类工作拓宽了“复用”的含义：有时复用的是原始模块，有时复用的是经过对齐的模块，有时真正被迁移的是模块所包含的知识。讨论方案时要明确自己指的是哪一种。

### 16.7 这些方法什么时候有实际价值？

可以把可行性按复用边界来判断：

| 复用范围 | 代表做法 | 工程判断 |
|---|---|---|
| 同一 Base Model、同一层 | TNG：新增 Expert，扩展 Router | 最现实，已有公开工程结果 |
| 同一模型家族、不同训练版本 | Component Transfer | 有实验依据，需要逐层、逐任务验证 |
| 同架构、独立预训练的模型 | Symphony-MoE：激活对齐后组合 | 有研究方案，仍需要校准和 Router 训练 |
| 多个数据拥有者共享同一 Anchor | FLEXOLMO：独立训练后组合 | 企业数据协作有价值，但治理和隐私不能省略 |
| 不同架构、不同 Hidden Space | Adapter / Projection / Knowledge Transfer | 仍是开放问题，不能承诺通用即插即用 |

对实际工程来说，Expert Library 有三个比较明确的价值：

1. **领域能力可以独立迭代**：增加一个领域能力时，不必重新训练完整模型；在固定 Base Model 上训练新增 Expert，并通过回归测试确认原有能力没有明显退化。
2. **多个领域模块可以组合**：不同团队可以分别训练和评估 Expert，再按目标场景组装。与直接合并多个 LoRA 相比，独立 Expert 参数槽位更容易保留不同领域的增量。
3. **数据和能力贡献可以分开治理**：数据拥有者可以控制 Expert 的发布、许可范围和撤回条件。但 Expert 权重本身仍然是训练产物，需要做隐私、许可证和供应链审查；不能把“未共享原始数据”当作无泄露保证。

这不一定会让推理更便宜。新增 Expert 会增加总参数和显存占用；Expert 数量变多还可能造成负载失衡、跨 GPU 通信增加和 Expert Parallelism 布局变差。需要结合 Expert Pruning、量化、路由策略和实际吞吐评估，而不是只看领域 Benchmark 的分数。

### 16.8 如果要落地，先做一个可验证的 Expert Package

第一版不需要追求跨所有模型的通用格式。先限定一个基础模型和明确的兼容范围，每个 Expert Package 至少包含：

| 内容 | 作用 |
|---|---|
| Weights | Expert 参数、精度和量化信息 |
| Architecture Manifest | FFN 类型、hidden/intermediate size、激活函数、投影布局 |
| Provenance | 来源模型、checkpoint、训练方法、数据来源声明和许可证 |
| Compatibility Manifest | 已验证的模型版本、层位置、Norm / residual 约定 |
| Router Metadata | Router 初始化方式、训练状态和推荐路由配置 |
| Validation | 目标模型真实 hidden states 上的分布测试、领域 Benchmark 和通用能力回归 |

落地时按这个顺序验证：

1. 在同一个 Base Model 上独立训练一个领域 Expert，先复现 TNG 式的追加流程。
2. 让两个领域 Expert 独立训练，再组合，检查领域能力是否同时保留。
3. 比较不训练 Router、只训练新增 Router Row、联合微调 Router 三种策略。
4. 加入第二个同架构训练版本，测量直接迁移与 Functional Alignment 的差别。
5. 最后才尝试 Adapter / Projection，把 Expert 接到不同模型的表示空间。

评测不能只检查能否加载。至少要比较来源模型和目标模型的 hidden-state 分布、Expert 输出偏差、Router 使用率、领域任务得分、通用能力回归、吞吐、显存和跨 GPU 通信。只有在目标模型上确实带来收益、又没有明显破坏原有能力，才算完成一次有效复用。

**结论：Expert 可以从单个 checkpoint 中解耦出来，但“可打包”不等于“可移植”。** 同一个 Base Model 上的 Expert Library 已经有相对清晰的工程路径；独立预训练模型之间可以借助 Functional Alignment 组合；跨架构共享仍需要表示适配或知识迁移。短期最有实用价值的是受控模型家族内的 Expert Marketplace，而不是一个声称兼容所有 LLM 的通用 Expert 插件格式。

相关论文和工程资料：
- [Branch-Train-MiX: Mixing Expert LLMs into a Mixture-of-Experts](https://arxiv.org/abs/2403.07816) —— 先训练专业化分支，再组合为 MoE 的代表性路线。
- [Symphony-MoE](https://arxiv.org/abs/2509.18542) —— 通过功能对齐组合独立预训练模型。
- [FlexOlmo](https://arxiv.org/abs/2507.07024) —— 不同数据拥有者在共享 Anchor 下独立训练并组合 Expert。
- [TNG: Bring Your Own Expert](https://huggingface.co/blog/tngtech/bring-your-own-expert-extending-moe-models-with-ne) —— 指定 MoE 基础模型上的独立 Expert 训练和合并实践。
- [Component Transfer Can Exceed Full Model Performance](https://aclanthology.org/2026.gem-main.7.pdf) —— 同一模型家族不同训练版本之间的组件迁移。
- [XPERT](https://proceedings.mlr.press/v306/liu26dr.html) —— Expert 知识提取和迁移。
- [A Survey on Model MoErging](https://arxiv.org/abs/2408.07057) —— 专业模型组合、回收与路由的综述。


## 参考资料

以下资料分别从架构、训练和 GPU 执行三个角度展开，建议按顺序阅读：

1. [Hugging Face: Mixture of Experts Explained](https://huggingface.co/blog/moe) —— 从基本路由、负载均衡到 Expert Capacity 的入门解释。
2. [Dive into Deep Learning: Mixture of Experts](https://d2l.ai/chapter_transformers/moe.html) —— 有公式、有实现思路，适合进一步理解 Top-K 和辅助损失。
3. [NVIDIA Transformer Engine: Mixture of Experts](https://docs.nvidia.com/deeplearning/transformer-engine/features/mixture_of_experts/mixture_of_experts.html) —— Router、Token Dispatch、Grouped GEMM、Combine 和 Expert Parallelism 的工程实现。
4. [PyTorch: Training MoEs at Scale](https://pytorch.org/blog/training-moes/) —— 从分布式训练角度解释 MoE 为什么需要负载均衡和高效 Token 分发。
5. [Switch Transformers](https://arxiv.org/abs/2101.03961) —— Top-1 路由和稀疏专家模型的经典论文。
6. [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer](https://arxiv.org/abs/1701.06538) —— 现代稀疏 MoE 的早期代表性工作。
7. [Mixture of Experts with Expert Choice Routing](https://arxiv.org/abs/2202.09368) —— 从 Expert 的角度选择 Token，而不是每个 Token 自己选择 Expert。
8. [GShard](https://arxiv.org/abs/2006.16668) —— Top-2 gating、容量限制和大规模自动分片。
9. [ST-MoE](https://arxiv.org/abs/2202.08906) —— Router z-loss 与稀疏模型训练稳定性。
10. [DeepSeekMoE](https://arxiv.org/abs/2401.06066) —— 细粒度 Expert 和 Shared Expert。
11. [Auxiliary-Loss-Free Load Balancing Strategy for MoE](https://arxiv.org/abs/2408.15664) —— 通过 Expert bias 反馈调节负载。
12. [DeepSeek-V3 Technical Report](https://arxiv.org/abs/2412.19437) —— 看现代大规模 MoE 如何结合路由打分与负载均衡。


## 17. Router 是怎么训练出来的？

Router 不是训练完模型后再加上的调度器。它和 Attention、FFN 一样，是模型结构的一部分。训练开始前，研究者先决定哪些层使用 MoE、每层有多少个 Expert、采用 Top-1 还是 Top-K，以及 Router 用什么形式打分；Router 的具体权重通常和模型其他参数一起初始化。

真正需要解释的是：**训练目标是“预测下一个 Token”，为什么这个目标能教会 Router 选择 Expert？**

### 17.1 任务损失怎样更新 Router？

以线性 Router 为例，当前 Token 的隐藏向量为 \(h\)，Router 的权重矩阵为 \(W_g\)，则：

\[
z=hW_g,\qquad p=\operatorname{softmax}(z)
\]

\(z\) 是每个 Expert 的 logit，\(p\) 是路由概率。Router 根据 Top-K 选出专家集合 \(S(h)\)，对应的输出是：

\[
y=\sum_{i\in S(h)}g_i(h)E_i(h)
\]

这里的 \(E_i(h)\) 是 Expert 的输出，\(g_i(h)\) 是它的 gate 权重。这个结果继续经过 Transformer 后续层，最终参与下一个 Token 的预测。

训练时，模型计算语言建模损失，例如交叉熵：

\[
L_{LM}=-\log P(\text{正确的下一个 Token})
\]

反向传播时，梯度沿着计算图返回：

- **Expert 参数**：被选中的 Expert 参与了前向计算，因此会收到这批 Token 的任务梯度；没被选中的 Expert 不会从这个 Token 获得任务梯度。
- **gate 权重**：多个 Expert 的输出如何加权，会影响最终预测。只要 gate 权重保留了对 Router 分数的可微依赖，任务损失就能沿这条路径更新 Router。
- **Router 参数**：梯度继续回到 \(W_g\)，优化器据此调整它。下一批 Token 再经过 Router 时，分数和 Top-K 结果可能已经改变。

把其中一段梯度写出来，会更容易看清它在学什么：

\[
\frac{\partial L}{\partial g_i}
=
\left\langle
\frac{\partial L}{\partial y},
E_i(h)
\right\rangle
\]

它比较的是 Expert 输出方向与“当前输出应该怎样改变”之间的关系。若某个 Expert 的输出有助于降低预测误差，优化过程就可能提高它在类似输入上的相对贡献；反过来则可能降低。Router 并没有拿到“这个 Token 应该去 Expert 3”的人工标签，它是通过最终预测结果间接学会分配。

### 17.2 Top-K 不可导，为什么还可以训练？

这里有个容易被忽略的细节：Top-K 选出的 Expert 编号是离散索引。常规反向传播不会对“E2 被选中、E3 没被选中”这个索引本身求导。一次反向传播通常把当前选中的集合视为固定路径，再对可微的分数和 gate 权重求梯度。

所以 Router 并不是通过一个神奇的梯度，直接学会跨过 Top-K 的选择边界。它调整连续的 logits 和概率；当参数经过多次更新后，某些 Expert 的排序发生变化，下一次前向计算的 Top-K 集合也就随之改变。

不同架构的 gate 权重处理方式会影响梯度。比如 Switch Transformer 的 Top-1 路由会保留被选中 Expert 原本的概率作为 gate 值。如果把 Top-1 唯一的权重重新归一化为 1，它就不再随 Router 概率变化，任务损失也就无法通过这条 gate 权重路径给 Router 提供梯度。Top-K 大于 1 时，许多实现会把选中权重重新归一化；具体行为要看模型实现，不能把所有 MoE 的公式当成完全相同。

### 17.3 负载均衡损失提供另一条梯度路径

只靠语言建模损失，Router 可能很快偏向少数 Expert。常见做法是在主损失之外增加辅助负载均衡损失。对 Switch Transformer 的 Top-1 路由：

\[
L_{balance}=\alpha E\sum_{i=1}^{E}f_iP_i
\]

其中 \(f_i\) 是本批次实际分到 Expert \(i\) 的 Token 比例，\(P_i\) 是 Router 分给它的平均概率，\(E\) 是 Expert 数量。训练时，\(f_i\) 来自离散的路由计数，通常作为统计量使用；梯度主要通过连续的 \(P_i\) 回到 Router。

于是总目标变成：

\[
L=L_{LM}+L_{balance}
\]

主任务损失让 Router 选择对预测有帮助的路径；负载均衡损失则防止它把绝大多数 Token 都塞给少数 Expert。两者之间需要调节权重：太弱可能发生路由塌缩，太强又可能为了均匀而干扰任务目标。

### 17.4 现代 MoE 还会处理 Router 的训练稳定性

负载均衡不是唯一问题。Router logits 如果数值过大，Softmax 可能变得极端，训练也容易不稳定。ST-MoE 研究了 Router 的稳定性，并引入 router z-loss，约束 logits 的 log-sum-exp：

\[
L_z=\lambda_z\left(\log\sum_i e^{z_i}\right)^2
\]

实际实现通常会对 Token 和层做平均。它约束的是 Router logits 的数值尺度，不等同于负载均衡损失。

DeepSeek-V3 则主要使用 **auxiliary-loss-free load balancing**：每个 routed Expert 有一个 bias，只在 Top-K 选择时加入分数；统计上一步的 Expert 负载后，过载 Expert 的 bias 下调，负载不足的上调。这个 bias 不通过语言建模损失做梯度更新，也不直接乘到 Expert 输出上。DeepSeek-V3 仍保留了用于控制单条序列内部极端失衡的辅助损失，因此“loss-free”不应理解成整个训练过程绝对没有任何辅助损失。

### 17.5 Expert 的分工是怎样形成的？

训练数据没有“代码 Token 归 Expert 1、数学 Token 归 Expert 2”这样的标注。某些隐藏状态在当前 Router 下经常被分给同一个 Expert，该 Expert 就会反复收到这类输入的梯度；Router 也会在任务损失和负载约束下继续调整选择。

因此，Expert 的分工是数据、Router 和 Expert 参数共同作用的结果。它可能对应人类能识别的模式，也可能只是隐藏空间里的统计结构。看 Expert 的使用频率，可以知道它接收了多少 Token；但仅凭频率高低，不能断言它“懂什么”。

### 17.6 值得读的论文

如果只读三篇，建议按这个顺序：

1. [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer（2017）](https://arxiv.org/abs/1701.06538)：最早一批现代稀疏 MoE 工作之一，直接解释 gating network、Noisy Top-K、反向传播和负载均衡。
2. [Switch Transformers（2021）](https://arxiv.org/abs/2101.03961)：把路由简化为 Top-1，并系统说明辅助负载均衡损失和 Expert Capacity。
3. [ST-MoE: Designing Stable and Transferable Sparse Expert Models（2022）](https://arxiv.org/abs/2202.08906)：重点看 Router z-loss 和大规模稀疏模型的训练稳定性。

继续深入可以看：

- [GShard（2020）](https://arxiv.org/abs/2006.16668)：Top-2 gating、自动分片和大规模 MoE 训练。
- [Mixture-of-Experts with Expert Choice Routing（2022）](https://arxiv.org/abs/2202.09368)：换一个方向，由 Expert 选择 Token，而不是 Token 选择 Expert。
- [DeepSeekMoE（2024）](https://arxiv.org/abs/2401.06066)：细粒度 Expert 和 Shared Expert 的设计。
- [Auxiliary-Loss-Free Load Balancing Strategy for Mixture-of-Experts（2024）](https://arxiv.org/abs/2408.15664)：理解 Expert bias 如何根据负载反馈调整。
- [DeepSeek-V3 Technical Report（2024）](https://arxiv.org/abs/2412.19437)：看辅助损失之外的实际负载均衡方案。
- [Routers Learn the Geometry of Their Experts（2026）](https://arxiv.org/abs/2605.12476)：一篇较新的预印本，从 Router 与 Expert 梯度方向的耦合解释路由分工如何形成；适合读完基础论文后再看，结论仍应视作研究结果而非定论。

## 18. 在本地从零训练一个小型 MoE

有现成的实现可以跑，不必先自己搭一个完整训练框架。这里要先区分两个目标：

- **验证 MoE 训练机制**：自己初始化一个小模型，让 Router、Expert 和负载均衡损失都参与训练。这可以在个人电脑上完成。
- **训练一个有实际对话能力的大语言模型**：需要远大得多的数据量、算力和训练预算。笔记本上跑通一个小模型，不等于已经训练出可用的 Chat LLM。

### 18.1 一份完整的 PyTorch from-scratch 项目

[Sheiphan/training-my-moe](https://github.com/Sheiphan/training-my-moe) 是一份从零实现的 PyTorch MoE Decoder-only Transformer。它没有把预训练模型包一层当作 MoE；Router、Expert、Attention、Tokenizer、数据准备、训练循环、checkpoint 和生成代码都在项目中实现。

项目提供 SMOKE_TEST 配置：2 层 Transformer、4 个 routed experts、Top-2 路由，并带有 shared expert。这个配置专门用来快速跑完整条数据准备、训练、保存 checkpoint 和生成文本的流程。仓库还提供可运行 Notebook 和工程笔记，适合边运行边读实现。

### 18.2 在 Mac 或 Linux 上跑通训练

项目要求 Python 3.12 或更新版本，以及 [uv](https://docs.astral.sh/uv/)。在终端执行：

~~~bash
git clone https://github.com/Sheiphan/training-my-moe.git
cd training-my-moe

# 安装依赖
uv sync

# 先跑测试，确认环境和代码正常
uv run pytest -q

# 下载 Tiny Shakespeare，训练字符级 tokenizer 并准备 token 数据
uv run python scripts/prepare_data.py \
  --corpus tiny_shakespeare \
  --tokenizer-type char

# 从随机初始化开始训练小型 MoE
uv run python scripts/train.py \
  --preset SMOKE_TEST \
  --corpus tiny_shakespeare \
  --tokenizer-type char \
  --device mps \
  --total-tokens 200000 \
  --output-dir runs/smoke_test

# 加载训练出的 checkpoint，生成文本
uv run python scripts/generate.py \
  --checkpoint runs/smoke_test/checkpoints/step_1000.pt \
  --prompt "ROMEO:" \
  --max-new-tokens 120 \
  --top-p 0.9
~~~

在 Apple Silicon 上，--device mps 使用 PyTorch 的 MPS 后端；项目的训练脚本也接受 cpu 和 cuda。可先用下面的命令确认 PyTorch 是否检测到 MPS：

~~~bash
uv run python -c "import torch; print(torch.backends.mps.is_available())"
~~~

如果 MPS 不可用，先去掉 --device mps，或改用 --device cpu 跑通最小流程。MPS 的算子支持和性能会随 PyTorch/macOS 版本变化，具体以 [PyTorch MPS 文档](https://docs.pytorch.org/docs/stable/notes/mps.html) 为准。

### 18.3 跑完之后重点看什么？

不要只看生成出来的莎士比亚风格文本。这个小语料和训练预算只用于验证代码链路，不是高质量语言模型的基准。更有价值的是检查训练过程中 Router 是否真的在更新：

1. 比较训练前后的 Router 权重，确认参数发生变化。
2. 记录每个 MoE 层各 Expert 接收的 Token 数，观察是否有 Expert 长期为零或被少数 Expert 垄断。
3. 同时观察语言建模 Loss 和 auxiliary loss。只看总 Loss，无法判断负载是否健康。
4. 改变 top_k 或负载均衡策略后，重新训练并比较验证集 Loss、Expert 利用率和训练速度。

项目里的 qwenmoe/model/moe.py 实现了 Router、Top-K 选择、负载均衡器和 Expert dispatch；[模型结构 Notebook](https://github.com/Sheiphan/training-my-moe/blob/main/notebooks/04_model.ipynb) 和 [训练过程 Notebook](https://github.com/Sheiphan/training-my-moe/blob/main/notebooks/05_train.ipynb) 分别适合跟读模型结构和训练过程。先读 SMOKE_TEST，不要一开始就把模型规模调大。

### 18.4 如果更希望自己一步步实现

[LLM 101：MoE 实现挑战](https://boots-coder.github.io/LLM-101-CN/exercises/moe-build.html) 是中文练习路线。它把工作拆成 Top-K Router、Load Balance Loss、MoE Layer、Transformer Block、训练循环和测试验证；代码中留有 TODO，需要自己补全。

两者用途不同：training-my-moe 更接近拿来就能跑的完整工程；LLM 101 更像一份带验收条件的实现练习。前者适合先获得一次完整训练经验，后者适合再自己重写一遍核心模块。

Tiny Shakespeare 的 Smoke Test 只能验证 Router 和 Expert 进入了训练循环，不能证明模型学到了通用语言能力。确认前向计算、梯度和负载统计都正常后，再扩大数据集、上下文长度和模型参数。

## 19. 能不能像 GDB 一样调试大模型？

可以观察和干预大模型的内部计算，但它和传统 GDB 调试普通程序并不完全相同。

GDB 面向传统程序的控制流，可以查看变量、调用栈、内存和执行位置。神经网络的计算主要由 Tensor 运算组成，许多算子还会融合并在 GPU 上并行执行。因此，LLM 调试器更需要观察计算图中的节点、Tensor、路由决策和设备执行时间线。

对一个 Transformer 或 MoE 模型，常见的调试对象包括：

| 调试对象 | 可以观察什么 | 能帮助排查什么 |
|---|---|---|
| Layer 输入/输出 | Hidden State 的 shape、dtype、数值统计 | 哪一层开始出现异常 |
| Attention | Attention 输出、可选的注意力权重 | 上下文信息如何参与计算 |
| FFN / Expert | Expert 输入、输出、激活值统计 | 某个计算模块是否产生异常结果 |
| Router | Routing logits、分数、Top-K Expert ID | Token 为什么被分配到这些 Expert |
| MoE Dispatch / Combine | Token 分组、Expert 负载、结果回填 | 路由分发和合并是否正确 |
| Logits | 下一 Token 的分数或概率分布 | 某次中间干预如何影响预测 |
| GPU 执行 | Kernel、通信、显存和耗时 | 性能瓶颈在哪里 |

这里有一个重要区别：观察到某层的激活与错误输出同时出现，并不自动证明这一层就是错误原因。要研究因果关系，还需要做可控干预和对照实验。

### 19.1 用 PyTorch Hook 观察模块

对于基于 PyTorch、以 eager mode 执行的模型，可以使用 `register_forward_hook` 在模块执行后读取输入和输出，而不必先修改模型源码：

```python
import torch

def make_debug_hook(name):
    def hook(module, inputs, output):
        value = output[0] if isinstance(output, tuple) else output
        if not isinstance(value, torch.Tensor):
            return

        # 统计计算转到 CPU；调试时可用，生产热路径不要每次都这样做
        x = value.detach().float()
        print({
            "module": name,
            "shape": tuple(x.shape),
            "mean": x.mean().item(),
            "std": x.std().item(),
            "min": x.min().item(),
            "max": x.max().item(),
            "has_nan": torch.isnan(x).any().item(),
            "has_inf": torch.isinf(x).any().item(),
        })

    return hook

handles = []

for name, module in model.named_modules():
    if "router" in name.lower():
        handles.append(
            module.register_forward_hook(make_debug_hook(name))
        )

# 执行一次模型推理或训练步骤后，移除 Hook
# for handle in handles:
#     handle.remove()
```

实际使用时，首先要通过 `model.named_modules()` 检查模型的真实模块名称。不同模型的 Router 命名和封装方式不同；有的 Router 只返回 logits，有的 MoE 层会在内部直接完成 Top-K 和 Dispatch。因此，观察 Router 模块输出不一定就能拿到最终 Expert ID，需要根据具体模型实现继续向下检查。

此外，`item()`、`cpu()` 和打印操作可能触发 GPU 同步，显著拖慢推理。Hook 适合定位问题，不应该不加控制地长期挂在生产推理路径上。

### 19.2 读取模型暴露的 Hidden States 和 Attention

Hugging Face Transformers 的部分模型支持在前向调用时返回中间状态：

```python
outputs = model(
    **inputs,
    output_hidden_states=True,
    output_attentions=True,
    return_dict=True,
)

for layer_index, hidden in enumerate(outputs.hidden_states):
    print(layer_index, tuple(hidden.shape))

if outputs.attentions is not None:
    for layer_index, attention in enumerate(outputs.attentions):
        print(layer_index, tuple(attention.shape))

print("logits:", tuple(outputs.logits.shape))
```

这适合先观察每层输出和 Attention 权重的整体情况。不过，打开这些选项会增加显存占用和运行开销；不同模型、版本和推理后端也不一定支持返回所有中间结果。某些高性能推理路径会使用融合算子，无法直接通过标准输出拿到每个内部节点。

### 19.3 TransformerLens：缓存和干预中间激活

[TransformerLens](https://github.com/TransformerLensOrg/TransformerLens) 是用于 Transformer 可解释性研究的工具。它提供 Hook 和 Activation Cache，可以在模型运行时缓存指定位置的激活值，也可以在受支持的模型和 Hook 点上修改激活，再观察输出变化。

概念示例：

```python
logits, cache = model.run_with_cache("Hello, world")

activation = cache["blocks.5.hook_resid_post"]
print(activation.shape)
```

它适合研究某一层的表示、比较不同运行的激活，以及通过干预分析某个组件对输出的影响。它并不是通用生产推理调试器：模型架构和权重加载方式必须受支持，不能假设任意 MoE 模型都能直接接入。

## 20. 如何给大模型打 Log？

不建议把每层的完整 Tensor 都打印到文本日志。一个中等规模模型，一次请求就可能产生大量中间数据；逐 Token、逐层输出完整路由分数和激活值，很快会让日志量、I/O 和 GPU 同步成本失控。

更实用的做法是分层记录：

| 日志层次 | 建议记录 | 主要目的 |
|---|---|---|
| Request | request ID、模型版本、输入/输出 Token 数、生成参数、总耗时 | 请求级复现和排查 |
| Layer | 层编号、Tensor shape/dtype、均值、标准差、范数、NaN/Inf | 定位异常层 |
| Attention | 输出统计；必要时对少量请求保存权重 | 分析上下文计算 |
| MoE Router | 层编号、Top-K、Expert ID、路由分数、负载计数 | 分析路由行为 |
| Expert | 输入/输出统计、执行次数、耗时 | 分析 Expert 是否异常或过载 |
| Runtime | Kernel 耗时、显存、通信量、队列等待 | 性能和资源排查 |

一条 MoE Trace 可以设计成这样的结构：

```json
{
  "request_id": "req-001",
  "model": "model-version",
  "layer": 12,
  "token_position": 37,
  "token_id": 12345,
  "top_k": 2,
  "selected_experts": [3, 7],
  "selected_scores": [0.72, 0.19],
  "expert_output_norms": {
    "3": 12.34,
    "7": 8.91
  }
}
```

这只是说明字段关系的示例，不是某个模型的真实日志格式。生产环境还要考虑 Token 内容可能包含用户敏感信息，默认不要把完整 Prompt 或原始 Token 内容写入普通日志。

建议采用三档采集策略：

1. **常规指标**：每个请求记录耗时、Token 数、显存和每层 Expert 负载等聚合指标。
2. **采样 Trace**：抽取少量请求，记录 Token 级 Router 选择和关键 Tensor 统计。
3. **定向 Debug Session**：用户指定 request ID、层或 Expert 后，短时间捕获详细 Tensor；原始 Tensor 保存为独立二进制工件，日志只保存引用、shape、dtype 和校验信息。

这样既能定位问题，也不会让正常推理被调试日志拖垮。

## 21. 设计一个类似 GDB 的 LLM Debugger

如果要把这些能力整合成一个工具，建议将它定位为模型计算图的调试器，而不是简单的日志面板。

核心能力可以分成几组：

- **Breakpoint**：在指定 Layer、Attention、FFN、Router 或 Expert 处触发采集或暂停。
- **Watchpoint**：监视 Tensor 或统计指标，在出现 NaN/Inf、范数异常、Expert 过载等条件时捕获现场。
- **Step**：按逻辑计算节点逐步执行，例如观察某层 Attention、MoE Router、Expert 和 Combine 的输入输出。
- **Tensor Inspector**：查看 Tensor 的 shape、dtype、统计信息和抽样数值。
- **MoE Inspector**：按层和 Token 查看 Router 分数、Top-K 结果、Expert 负载及输出统计。
- **Timeline / Profiler**：显示算子耗时、GPU Kernel、通信和显存变化。
- **Run Comparison**：对比两次运行的 Hidden State、Router 选择、Expert 输出和最终 Logits。
- **Intervention**：在明确标记的实验模式下替换、置零或修改中间激活，观察输出变化。

例如，调试命令可以设计成：

```text
break layer.12.router
break layer.12.expert.3
watch layer.*.hidden_state if has_nan()
watch layer.*.router if expert_load(3) > threshold
trace request=req-001 layers=10..14
compare run-a run-b
```

这里的命令是产品交互设计示例，并非现成工具已经支持的命令语法。

### 21.1 一个可实现的分层架构

```mermaid
flowchart TB
    A["Model / Inference Runtime"] --> B["Instrumentation Adapter"]
    B --> C["Hook Manager"]
    C --> D["Breakpoint / Watchpoint"]
    C --> E["Tensor Capture"]
    C --> F["Router / Expert Trace"]
    C --> G["Profiler Integration"]
    D --> H["Debug Session"]
    E --> H
    F --> H
    G --> H
    H --> I["Tensor Inspector"]
    H --> J["Execution Timeline"]
    H --> K["Run Comparison"]
    H --> L["Trace Export"]
```

架构上，Instrumentation Adapter 应该与具体模型和推理引擎隔离。先支持 PyTorch eager execution，验证 Hook、Tensor Capture、MoE Trace 和 Run Comparison，再逐步适配 Transformers、vLLM 等执行后端。

一个最小接口可以是：

```typescript
interface ModelDebugger {
  attach(model: unknown): Promise<void>;

  addBreakpoint(
    target: string,
    condition?: string
  ): void;

  watch(
    tensorPath: string,
    options?: WatchOptions
  ): void;

  startTrace(options?: TraceOptions): Promise<Trace>;

  inspect(tensorPath: string): Promise<TensorInfo>;

  compare(runA: string, runB: string): Promise<Comparison>;
}
```

这只是接口草案。真正实现时，Breakpoint 不一定意味着暂停 GPU 上正在执行的 Kernel。对于 eager mode，可以在模块边界做同步和采集；对于 `torch.compile`、CUDA Graph、融合 Kernel 或分布式执行，Python 级 Hook 可能无法在预期位置生效，需要切换到可调试执行模式，或使用运行时专用的 Instrumentation。

### 21.2 现有工具分别能做什么？

| 工具 | 主要能力 | 适合解决的问题 |
|---|---|---|
| PyTorch Hooks | 模块输入输出拦截、Tensor 观察 | 模型计算逻辑调试 |
| TransformerLens | 激活缓存和干预 | Transformer 内部机制研究 |
| Hugging Face Transformers | 返回 Hidden States、Attention 等 | 模型结构和中间状态检查 |
| PyTorch Profiler | CPU/GPU 算子、耗时、内存分析 | 训练和推理性能分析 |
| NVIDIA Nsight Systems | CUDA、Kernel、通信和 GPU 时间线 | GPU 执行路径和系统瓶颈 |
| NVIDIA Nsight Compute | CUDA Kernel 级指标 | 算子性能调优 |

这些工具并不互相替代。TransformerLens 关注模型内部表示，PyTorch Hooks 观察模块 Tensor，Profiler 和 Nsight 主要关注执行性能。要做一个完整的 LLM Debugger，需要把它们的能力通过统一 Trace 和模型适配层组合起来。

### 21.3 从一个可控的小实验开始

第一版不需要支持所有模型。选一个能在单机运行、代码结构清楚的开源 MoE 模型，固定一段 Prompt，先实现以下实验：

1. 输出每层 Hidden State 的 shape、范数和 NaN/Inf 检查结果。
2. 捕获每层 Router 的 Top-K Expert ID 和对应分数。
3. 统计每层每个 Expert 接收的 Token 数量。
4. 选择一个 Token，追踪它经过多个 MoE 层时的路由变化。
5. 在实验模式下替换某个 Expert 的输出，与正常运行比较最终 Logits。
6. 保存两次运行的 Trace，生成逐层差异报告。

这能验证最关键的调试闭环：**定位一个计算节点、捕获它的输入输出、做一次受控干预，再观察模型最终结果是否变化。**

传统 Debugger 帮助开发者理解程序执行了什么；LLM Debugger 还要帮助研究者理解模型内部发生了什么，以及某个计算节点对结果产生了多大影响。后者需要激活值观察、对照实验和干预分析，不能只靠断点和文本日志。

相关资料：

- [PyTorch：Module Hooks](https://pytorch.org/docs/stable/nn.html#torch.nn.Module.register_forward_hook) —— 模块级前向 Hook。
- [Hugging Face Transformers：Model Outputs](https://huggingface.co/docs/transformers/main_classes/output) —— Hidden States、Attention 和 Logits 等输出。
- [TransformerLens](https://github.com/TransformerLensOrg/TransformerLens) —— Transformer 激活缓存和干预研究。
- [PyTorch Profiler](https://pytorch.org/docs/stable/profiler.html) —— CPU/GPU 算子和内存分析。
- [NVIDIA Nsight Systems](https://docs.nvidia.com/nsight-systems/) —— GPU 系统级性能时间线。
- [NVIDIA Nsight Compute](https://docs.nvidia.com/nsight-compute/) —— CUDA Kernel 性能分析。


## 22. 不打断推理，能不能只看 Log 分析模型？

可以，而且对日常使用来说，这通常比断点调试更合适。很多开源推理框架已经提供了日志、指标和 Trace 能力。不过要先明确：**推理服务日志不等于模型思考过程日志**。默认日志通常告诉你请求何时进入、用了多少 Token、生成多快、是否发生错误；它通常不会自动记录每一层的 Hidden State，也不会解释模型为什么选择某个词。

可以把不打断推理的观测分成三个层次。

### 22.1 第一层：运行时自带的日志和指标

这层不需要改模型结构，也不需要在计算节点暂停，通常可以在服务运行时打开。

| 推理运行时 | 可用的本地观测 | 能回答的问题 | 看不到什么 |
|---|---|---|---|
| vLLM | 请求日志、运行/等待请求数、Token 吞吐、KV Cache 使用率、请求延迟、Prometheus 指标、OpenTelemetry Trace | 服务是否拥塞、首 Token 为什么慢、生成速度是否下降、KV Cache 是否紧张 | 默认不会给出每层激活值或完整 Router 决策 |
| llama.cpp server | 服务日志、请求与 Token 计时、slot 状态、Prometheus 指标、可选 Token 概率 | 请求处理速度、上下文处理与生成耗时、并发 slot 状态 | 默认不记录 Transformer 每层的中间 Tensor |
| Hugging Face Transformers | Python logging；生成结果可选择返回 scores、hidden states、attentions | 生成时各步输出分数，以及模型内部选定的中间状态 | 默认日志不会自动保存这些数据，需要在调用时显式开启 |
| MLX / MLX-LM | 命令行输出和运行时性能信息；可在 Python 调用层自行记录生成结果 | 本地生成耗时、Token 数和应用层请求信息 | 不能把应用日志当成逐层激活追踪；具体能力取决于使用的 MLX-LM 版本和调用方式 |

例如，vLLM 的指标包含请求延迟、首 Token 时间、每输出 Token 耗时、Prompt Token 数、KV Cache 等；也支持把指标输出到日志、Prometheus，并通过 OpenTelemetry 发送请求 Trace。它还提供迭代级详细日志选项。需要注意，详细 Trace 会增加开销，不能把所有高开销采集选项长期全开。

llama.cpp server 可以通过 `--metrics` 暴露 Prometheus 兼容指标；请求响应还可以选择返回 Token ID、Top-N 概率和逐 Token 计时。它的 `/slots` 接口可观察当前 slot 的处理状态。这些数据适合离线分析请求行为和性能变化。

### 22.2 第二层：应用层生成日志——最容易落地

即使推理引擎没有提供你想要的字段，也可以在调用模型的应用层统一记录。建议每次生成保存一条 JSONL 记录，每个请求一行，至少包含：

- request_id、时间、模型名称和权重版本；
- Prompt 的 Token 数、输出 Token 数；
- temperature、top_p、top_k、max_new_tokens、seed 等生成参数；
- 首 Token 延迟、总耗时、平均生成速度；
- 最终输出、结束原因（EOS、长度限制或其他停止条件）；
- 可选的逐 Token 结果：Token ID、Token 文本、选中 Token 的 log probability、Top-N 候选。

例如：

```json
{
  "request_id": "req-20261213-001",
  "model": "Qwen3.5-4B",
  "runtime": "transformers",
  "prompt_tokens": 128,
  "generated_tokens": 42,
  "temperature": 0.7,
  "top_p": 0.9,
  "ttft_ms": 420,
  "generation_ms": 1860,
  "tokens_per_second": 22.58,
  "finish_reason": "stop"
}
```

这是建议采用的日志 Schema，不是 Qwen 或某个推理框架的内置格式。把日志写成 JSONL 后，可以直接用 Python、DuckDB 或 SQLite 分析，例如比较不同 Prompt 模板的输出长度、拒答率、首 Token 延迟和生成速度。

如果要分析模型为什么在某一步选了某个 Token，可以进一步保存每一步的候选分数。Hugging Face Transformers 的生成接口支持通过 `output_scores=True` 和 `return_dict_in_generate=True` 返回逐步分数；再结合 tokenizer，可以把 Token ID 和文本对应起来。但这会增加内存占用，且分数不等同于模型完整的内部推理过程。

### 22.3 第三层：采样式内部 Trace——不暂停，但记录模型内部状态

如果问题是“为什么第 18 层之后输出开始偏离”，只看请求日志不够。可以在模型模块边界注册 Hook，让模型继续正常前向执行，同时对指定请求采集少量统计信息：

- 每层输出的 shape、dtype、均值、标准差、范数；
- NaN/Inf 是否出现；
- 指定层的 Hidden State；
- MoE 模型的 Router Top-K 和 Expert 负载；
- 需要时保存少数指定层的 Tensor 快照。

这不是断点：它不等待开发者输入命令，记录完就继续执行。之后再用离线脚本分析日志，按 request_id 对齐层、Token 和生成步骤。

但“不打断点”不代表“零开销”。例如在 Hook 中调用 `tensor.cpu()`、`tensor.item()` 或把 GPU Tensor 转成 NumPy，可能触发 GPU 同步；每层保存完整激活也会占用大量内存和磁盘。因此建议：

1. 默认只记录轻量统计，不在每个 Hook 里打印日志。
2. 只对抽样请求或指定层采集详细数据。
3. 将 Tensor 快照写入独立二进制文件，JSONL 只保存路径、shape、dtype、采样位置和校验值。
4. 采集线程与推理线程分离；队列满时优先丢弃低优先级采样数据，不要阻塞正常生成。
5. 记录模型版本、Tokenizer 版本、运行时版本和生成参数，否则不同运行之间的对比可能没有意义。

### 22.4 事后分析能做到什么，不能做到什么？

| 事后分析目标 | 只靠应用日志 | 需要内部 Trace |
|---|---:|---:|
| 比较两次生成的文本和 Token 数 | 可以 | 不需要 |
| 分析首 Token 延迟、吞吐、请求排队 | 可以，前提是记录了指标 | 不需要 |
| 比较不同采样参数对输出的影响 | 可以，最好同时记录 Token 分数 | 通常不需要 |
| 找出哪个 Layer 首先出现 NaN/异常激活 | 不可以 | 需要 |
| 查看某个 Token 在某层的 Hidden State | 不可以 | 需要 |
| 分析 MoE Router 选择了哪些 Expert | 通常不可以 | 需要 Router Trace |
| 判断某个 Expert 是否导致输出变化 | 不可以 | 需要内部 Trace，最好再做对照干预 |

这里还有一个重要区别：日志能提供证据，不能自动给出因果结论。例如某层激活范数突然增大，只能说明它与异常输出同时出现；要判断它是否导致了异常，还需要控制其他条件做对照实验，甚至做 Activation Patching 或模块输出替换。

### 22.5 给本地 Qwen3.5-4B 的建议

如果目标是在个人电脑上学习和分析模型，而不是部署高并发服务，我建议先做一套轻量的本地观测流水线：

- **第一步：应用层 JSONL。** 每次生成记录模型版本、Prompt Token 数、生成参数、输出 Token、耗时和结束原因。
- **第二步：Token 分数。** 选择少量测试 Prompt，保存每一步的 Top-N 候选 Token 和分数，分析模型在什么位置改变了输出方向。
- **第三步：Layer Summary。** 用 Transformers 的 Hidden State 输出或 PyTorch Hook，按层保存统计值，而不是保存所有 Tensor。
- **第四步：离线报告。** 按 request_id 生成报告，展示 Token 生成过程、逐层激活统计和异常标记。
- **第五步：定向快照。** 发现异常后，再针对少数层保存完整 Tensor，交给 Notebook 分析或做 Activation Patching。

Qwen3.5-4B 的标准 HF 权重可以走 Transformers/PyTorch 这条路径；如果实际使用的是 GGUF/llama.cpp 或 MLX 量化权重，则应该先使用对应运行时的日志接口。不要假设能把 PyTorch Hook 直接挂到一个已经启动的 Ollama、llama.cpp 或 MLX 服务上。若要观察模型内部层状态，通常需要加载可访问模块结构的 HF 权重，或为相应推理引擎编写专用适配器。

这套流程也可以作为前面 LLM Debugger 设计的一个独立模式：**Continuous Recording（持续记录）**。它不暂停推理，按策略采集运行数据；用户之后通过 request_id、Layer、Token Position 和异常条件检索、筛选、比较。Breakpoint 是交互式定位问题，Continuous Recording 是事后分析，两者应当并存，而不是互相替代。

相关资料：

- [vLLM：Metrics](https://docs.vllm.ai/en/latest/design/metrics/) —— 日志、Prometheus 指标和 OpenTelemetry Trace。
- [vLLM：Engine Arguments](https://docs.vllm.ai/en/stable/configuration/engine_args/) —— 请求日志、详细迭代日志和观测参数。
- [vLLM：Observability](https://docs.vllm.ai/en/stable/api/vllm/config/observability/) —— 详细 Trace、KV Cache 和执行时间采集选项。
- [llama.cpp：HTTP Server](https://github.com/ggml-org/llama.cpp/tree/master/tools/server) —— Metrics、Slots、Token 概率和计时参数。
- [Hugging Face：Generation Outputs](https://huggingface.co/docs/transformers/main/en/internal/generation_utils) —— 生成结果中的 scores、hidden_states 和 attentions。
- [Hugging Face：Tracing Model Intermediate Outputs](https://huggingface.co/docs/transformers/main/model_output_tracing) —— 选择性捕获模型中间输出。


## 23. 内部计算追踪是开源模型的标配吗？

不是。更准确地说：**开源模型通常具备被追踪的条件，但模型本身不一定提供追踪功能，推理程序也通常不会默认记录内部计算过程。**

这里需要区分模型权重、模型框架和推理运行时。它们是不同层次，不能把其中一层的能力当成另一层的默认能力。

### 23.1 模型权重不等于可观测系统

一个开源模型仓库通常包含权重文件、模型配置、Tokenizer 文件，有时还包括模型代码和处理器配置。比如 Safetensors 保存张量参数，GGUF 保存量化后的模型张量及运行所需元数据。

这些文件本身不会自动记录一次推理经过了哪些 Layer、每层产生了什么激活值，也不会保存 Router 的选择过程。模型架构定义了计算过程，但运行时是否暴露这些计算结果，是另外一个问题。

因此，不能仅凭模型是开源的，就认为它自带内部日志或 Debugger。

### 23.2 真正决定能否追踪的是框架和运行时

| 层次 | 典型组件 | 通常能提供什么 | 是否默认提供完整内部追踪 |
|---|---|---|---|
| 模型权重与配置 | Safetensors、GGUF、config.json | 参数、架构配置、Tokenizer 等 | 否 |
| 模型执行框架 | PyTorch、Hugging Face Transformers | 模块结构、Hook、中间状态输出接口 | 通常需要显式启用或自行编写 |
| 高层推理运行时 | vLLM、llama.cpp、MLX-LM | 请求日志、Token 计时、吞吐、内存和运行指标 | 通常不提供逐层激活追踪 |
| 专用分析工具 | NNsight、TransformerLens、PyTorch Profiler | 激活捕获、干预、计算图或算子性能分析 | 需要接入并配置，且受模型架构支持范围限制 |

开源意味着可以检查代码、修改执行路径，或者自行增加 Instrumentation；它不意味着作者已经替使用者把所有中间数据采集好了。

### 23.3 以 Transformers 为例：接口存在，但默认不采集

Hugging Face Transformers 的模型输出通常包含最终输出，例如 Logits 或 Last Hidden State。是否返回更多中间状态，取决于模型实现和调用参数。

例如：

- `output_hidden_states=True`：请求返回 Embedding 输出和各层 Hidden States。
- `output_attentions=True`：请求返回各层 Attention 权重；具体模型和注意力实现必须支持。
- PyTorch `register_forward_hook`：在指定模块执行后读取它的输出。
- 自定义 Hook：可以记录 FFN、Attention、Router 或其他子模块的输入输出。

这些是可选的观测能力，不是模型每次推理都会自动写出的日志。完整捕获所有层的状态还可能明显增加内存占用。Transformers 新版也支持选择性捕获部分层的 Hidden States，避免无必要地保留全部中间结果。

### 23.4 为什么推理引擎通常不默认记录这些数据？

主要是成本和用途不同：

1. **性能成本**：保存激活值会增加内存占用和数据搬运；从 GPU 取回数据还可能触发同步。
2. **数据量**：一个请求有多个 Token，每个 Token 又经过多层计算。保存完整 Tensor 很快就会产生大量数据。
3. **隐私风险**：中间状态和 Token 记录可能暴露用户输入、输出或业务数据。
4. **运行时实现差异**：量化、算子融合、CUDA Graph、Paged Attention 等优化会改变可观察的模块边界。Python 层的 Hook 不一定能覆盖底层每个 Kernel。
5. **用户目标不同**：线上服务通常更关心延迟、吞吐、错误率和显存；模型研究者才经常需要逐层激活、Attention 或 Router Trace。

因此，推理引擎默认提供的通常是低成本运行指标，而不是研究级内部计算追踪。

### 23.5 选模型时，应该检查什么？

如果目的是学习和调试模型，不要只看模型是否开源，还应该检查：

- 是否有可用的 Transformers / PyTorch 实现，而不只是一个量化文件；
- 模型代码是否能被正常加载，模块结构是否可检查；
- 是否支持返回 Hidden States；
- Attention 权重是否能够返回，使用的 Attention Backend 是否支持；
- 是否能通过模块 Hook 捕获目标计算节点；
- 如果是 MoE，Router logits、Top-K Expert 选择和 Expert 输出是否有可访问的模块边界；
- 是否有对应的 NNsight、TransformerLens 或其他分析工具适配。

对于某个具体模型，最好先写一个小测试：列出 `named_modules()`，执行一次短输入，检查 `output_hidden_states`，再对目标模块注册 Hook。不要根据模型家族名称或 README 的概括，就推断某个具体 checkpoint 已经支持所有追踪能力。

### 23.6 对本地模型的实际选择

如果目标是研究内部计算，优先选择能够通过 Transformers + PyTorch 加载的原始模型实现。这样通常更容易访问模块结构和中间 Tensor。

如果当前使用的是 Ollama、llama.cpp 或 MLX 量化模型，可以先利用它们已有的日志和指标分析请求行为；但如果要检查每一层的激活值，可能需要重新加载 HF 权重，或者为对应推理引擎开发专用追踪接口。

这并不意味着量化模型不能调试，而是要区分两种工作：

- **运行时观测**：分析当前推理服务的请求、速度、内存和错误。
- **内部机制分析**：分析 Layer、Attention、FFN、Router、Expert 和中间激活。

前者很多推理引擎已经提供基础能力；后者通常需要主动开启、编写 Hook 或接入专门工具。

相关资料：

- [Hugging Face：Model Outputs](https://huggingface.co/docs/transformers/en/main_classes/output) —— Hidden States 和 Attention 是可选模型输出。
- [Hugging Face：Tracing Model Intermediate Outputs](https://huggingface.co/docs/transformers/model_output_tracing) —— 通过输出捕获机制和 Hook 选择性记录模型中间状态。
- [PyTorch：Module Hooks](https://pytorch.org/docs/stable/nn.html#torch.nn.Module.register_forward_hook) —— 在模块前向执行时观察输入和输出。


## 24. 提到 Transformers / PyTorch，是不是说明 Qwen3.5 就是用 PyTorch 训练的？

不是。这里必须区分**模型训练框架**和**模型加载、推理及调试框架**。前面建议使用 Transformers + PyTorch，是因为它们提供了比较方便的模型模块访问和中间 Tensor 观测能力，并不是在断言 Qwen3.5 的训练过程使用了 PyTorch。

### 24.1 模型、权重格式、模型实现和执行框架不是一回事

| 概念 | 具体含义 | Qwen3.5-4B 的例子 |
|---|---|---|
| 模型架构 | 定义模型由哪些层、模块和计算组成 | Gated DeltaNet、Gated Attention、FFN 等 |
| 模型权重 | 训练后得到的参数 | Qwen 团队发布的权重文件 |
| 权重/模型发布格式 | 让工具能够识别和加载模型的文件组织方式 | Hugging Face Transformers 格式的权重和配置 |
| 模型实现 | 用代码表达架构中的前向计算 | Transformers 中的 Qwen3.5 模型类 |
| 执行框架 | 实际执行张量计算、提供设备和算子支持 | PyTorch 等 |
| 推理引擎 | 面向推理优化调度、缓存、算子和并发 | vLLM、SGLang、llama.cpp 等 |

同一组模型权重可以由不同的推理引擎加载。只要实现正确、数值精度和算子行为满足要求，模型并不要求只能运行在训练时使用的那个框架上。

### 24.2 Qwen3.5 的训练是不是使用 PyTorch？

模型卡和权重格式不能说明训练框架。仓库列出 Transformers、vLLM、SGLang、KTransformers 等兼容工具，只能证明发布的权重和配置可以由这些工具加载，不能据此判断预训练使用了哪个框架。

如果要回答 Qwen3.5 预训练、后训练分别使用了什么训练基础设施，需要查阅 Qwen 团队公开的训练技术报告或官方说明；没有明确证据时，不应该把 PyTorch 写成已确认事实。

### 24.3 为什么调试时仍然推荐 PyTorch？

因为 PyTorch 暴露了比较直接的运行时观察接口：

- `named_modules()`：检查模型模块层次。
- `register_forward_hook()`：读取模块前向计算的输入和输出。
- `output_hidden_states=True`：请求模型返回逐层 Hidden States（前提是模型实现支持）。
- Autograd：在需要时分析梯度。
- Profiler：记录算子执行、耗时和内存活动。

这些接口允许在 Python 中检查模型的计算过程；模型最初是否使用 PyTorch 训练，与能否通过当前方式调试它没有必然关系。

也要注意，PyTorch Hook 只能观察它实际加载并执行的 PyTorch 模块。它不能自动附着到一个独立运行的 vLLM、llama.cpp 或 MLX 服务内部；这些运行时需要各自的观测接口或专用 Instrumentation Adapter。

### 24.4 一个类比

可以把模型权重看作一份已经确定的计算参数，把模型实现看作计算规则的程序表达，把执行框架看作运行这些程序的环境。

同一个算法可以用 C++、Rust 或 Python 实现；程序也可以在不同运行时执行。使用 PyTorch 加载 Qwen3.5 做调试，只能说明当前这次实验由 PyTorch 执行，不能反推出模型训练时也使用了 PyTorch。

因此，本文中出现“Transformers / PyTorch”时，指的是一种便于观察内部计算的**模型加载与调试路径**，不是对 Qwen3.5 训练技术栈的判断。

相关资料：

- [Qwen3.5-4B 官方模型卡](https://huggingface.co/Qwen/Qwen3.5-4B) —— 说明发布格式及 Transformers、vLLM、SGLang、KTransformers 等兼容性。
- [PyTorch：Module Hooks](https://pytorch.org/docs/stable/nn.html#torch.nn.Module.register_forward_hook) —— PyTorch 模块运行时的观察接口。
- [Hugging Face Transformers](https://github.com/huggingface/transformers) —— 模型实现和加载框架。


## 25. 从学习角度看，vLLM 能不能替代 PyTorch？

不能简单替代。它们解决的问题不同，而且 vLLM 本身也大量使用 PyTorch。更准确的关系是：**PyTorch 提供张量计算和模型执行基础；vLLM 在模型执行之上构建了面向高吞吐推理的运行时。**

### 25.1 两者的学习目标不同

| 学习目标 | Transformers + PyTorch | vLLM |
|---|---|---|
| 理解模型由哪些 Layer 组成 | 直接检查模块结构 | 可以检查，但要理解 vLLM 的模型适配层 |
| 观察 Embedding 和 Hidden States | 接口直接，适合逐层实验 | 不是主要使用场景 |
| 学习 Attention、FFN 的计算 | 适合阅读和修改前向实现 | 更多关注优化后的执行路径 |
| 研究 Router 和 Expert | 可用 Hook 观察模块和 Tensor | 可以追踪，但可能经过融合 Kernel 和专用实现 |
| 修改中间激活、做 Activation Patching | 相对直接 | 不适合初学阶段，通常需要修改模型执行路径 |
| 学习 Autograd 和梯度 | 适合 | 推理服务通常不以梯度分析为目标 |
| 学习 KV Cache | 可以从基础实现开始 | 非常适合学习生产级 KV Cache 管理 |
| 学习 Continuous Batching | 需要自己实现调度 | 核心能力 |
| 学习 Paged Attention 和内存管理 | 可以研究算子原理 | 核心能力 |
| 学习 CUDA Graph、Kernel Fusion 和推理优化 | 可以逐步深入 | 非常适合 |
| 学习高并发推理服务 | 不是主要目标 | 核心目标 |

### 25.2 vLLM 不是脱离 PyTorch 的另一套模型框架

在常见的 CUDA 执行路径中，vLLM 使用 PyTorch 及其编译体系，同时引入专门的算子、Kernel、调度和缓存管理。

例如，vLLM 可以选择两种不同的执行方式：

- **Eager Mode**：执行标准 PyTorch 前向计算，便于隔离某些编译或 CUDA Graph 问题。
- **优化执行路径**：使用 `torch.compile`、CUDA Graph，以及 vLLM 的优化 Kernel，减少调度开销并提高吞吐。

因此，vLLM 运行时也有 PyTorch，但不能把它理解成一个方便观察每个 Tensor 的 PyTorch 教学环境。它的很多优化恰恰会让计算边界不再像普通 Python 模块调用那样直观。

例如，可以使用 `--enforce-eager` 禁用 torch.compile 和 CUDA Graph，回到 eager 执行路径。但这只是帮助排查执行问题，不会自动提供完整的逐层激活日志或 GDB 式调试功能。

### 25.3 学习 vLLM，重点应该放在哪里？

如果已经理解 Transformer 的前向计算，再学习 vLLM，建议沿着一条清晰的路径：

1. **Request 生命周期**：请求进入、Tokenization、调度、Prefill、Decode、完成。
2. **Prefill 与 Decode**：为什么 Prefill 是批量处理 Prompt，而 Decode 通常每轮生成一个 Token。
3. **KV Cache**：缓存什么、为什么需要缓存、显存如何增长。
4. **PagedAttention**：为什么不直接为每个请求分配连续的大块 KV Cache。
5. **Continuous Batching**：请求随时进入和退出时，调度器如何组织每轮执行。
6. **Scheduler**：如何决定本轮运行哪些请求、多少 Token，以及如何处理抢占。
7. **Kernel 与 CUDA Graph**：如何减少 Python 调度开销、Kernel Launch 和数据搬运。
8. **性能分析**：区分 TTFT、TPOT、吞吐、排队时间、显存占用和 GPU 利用率。

这些知识解决的是“怎样把一个模型高效地服务起来”，而不是“模型内部为什么形成了某个表示”。

### 25.4 如果要同时学习模型内部和推理引擎，怎么安排？

建议分成两条实验线，使用同一份模型和固定的测试 Prompt，避免把模型差异误认为运行时差异。

**实验 A：模型内部机制**

使用 Transformers + PyTorch：

- 检查模型模块树；
- 捕获 Embedding、各层 Hidden States；
- 分析 Attention、FFN 和 Gated DeltaNet；
- 观察 Logits 与 Token 选择；
- 做指定层激活干预，并比较输出。

**实验 B：推理运行时**

使用 vLLM：

- 观察 Prefill 和 Decode；
- 观察 KV Cache 分配与回收；
- 调整并发请求和批次大小；
- 比较不同调度参数对 TTFT、TPOT 和吞吐的影响；
- 使用 Profiler 分析算子和 GPU 执行时间。

两条实验线回答不同问题。先通过实验 A 理解模型在计算什么，再通过实验 B 理解 vLLM 如何更高效地执行这些计算。

### 25.5 Apple Silicon 上还需要注意 vLLM 的后端差异

在 Apple Silicon 上，vLLM 目前有不同于常规 CUDA Linux 环境的路径。官方文档列出了 Apple Silicon 支持；GPU 加速路径使用社区维护的 vLLM-Metal 插件，而该插件以 MLX 作为计算后端，并要求使用相应的 MLX 优化模型。macOS CPU 路径则仍属于实验性支持，需要从源码构建。

所以，不能把 Linux + NVIDIA CUDA 上的 vLLM 教程直接照搬到 Mac，也不能假设 Mac 上的 vLLM-Metal 仍然使用标准 PyTorch 作为底层计算后端。

### 25.6 结论

如果只能选一个开始学习模型内部计算，选 **Transformers + PyTorch**。

如果已经理解模型前向过程，想进一步学习推理系统、KV Cache、批处理调度和 GPU 优化，再学 **vLLM**。

它们不是二选一的关系。一个帮助理解模型计算，一个帮助理解模型如何被高效地运行和服务。

相关资料：

- [vLLM：Anatomy of a High-Throughput LLM Inference System](https://vllm.ai/blog/2025-09-05-anatomy-of-vllm) —— 从请求调度到模型执行的整体流程。
- [vLLM：Debugging torch.compile Integration](https://docs.vllm.ai/en/stable/design/debug_vllm_compile/) —— Eager、torch.compile 和 CUDA Graph 的执行差异及调试方式。
- [vLLM：Profiling](https://docs.vllm.ai/en/latest/contributing/profiling/) —— 使用 PyTorch Profiler 和 Nsight 分析 vLLM 执行。
- [vLLM：Installation](https://docs.vllm.ai/en/stable/getting_started/installation/) —— 各硬件平台的支持情况。


## 26. PyTorch + Transformers 是怎么执行模型推理的？

是的，**PyTorch + Transformers 可以用来加载已经训练好的模型，并执行完整的推理过程**。它们并不只用于训练。要理解它们各自做什么，需要把模型加载、张量计算和文本生成这几件事分开看。

### 26.1 Transformers 负责把模型组织起来

Transformers 提供模型架构的代码实现，以及加载模型所需的配置、Tokenizer 或 Processor。

加载模型时，框架会根据模型配置选择对应的模型类，再读取权重文件，把权重放进模型的参数中。对于 Qwen 这样的模型，模型类中定义了 Embedding、Attention、FFN 等模块，以及这些模块在一次前向计算中如何连接。

因此，Transformers 不是模型权重本身，而是理解模型配置、构建模型结构并提供加载和生成接口的软件框架。

### 26.2 PyTorch 负责执行张量计算

模型结构建立并加载权重之后，真正执行计算的是底层张量框架。在使用 PyTorch 后端时，矩阵乘法、归一化、Attention、FFN 等操作由 PyTorch 调用相应的 CPU 或 GPU 算子完成。

可以把两者的分工理解为：

| 组件 | 主要职责 |
|---|---|
| 模型权重（如 Safetensors） | 保存训练得到的参数数值 |
| Transformers | 提供模型结构实现、加载逻辑、Tokenizer/Processor 和生成接口 |
| PyTorch | 执行张量运算，管理计算设备，并提供 Autograd 等能力 |
| Generation | 控制自回归生成过程，例如重复前向计算、选择下一个 Token、判断何时结束 |

这里说“PyTorch 执行推理”，指的是使用 PyTorch 作为模型计算后端；并不是说模型本身是 PyTorch，也不能据此推断模型训练时一定使用了 PyTorch。

### 26.3 一次推理实际发生了什么？

以纯文本自回归模型为例，推理过程可以概括为：

1. Tokenizer 把输入文本转换成 Token ID。
2. 模型接收 Token ID，执行一次前向计算，得到最后位置的 Logits。
3. Generation 根据 Logits 和采样参数选择下一个 Token。
4. 把新 Token 加入序列，再进行下一轮计算；后续通常会使用 KV Cache，避免重复计算此前 Token 的 Key 和 Value。
5. 遇到结束 Token 或达到生成长度限制后停止，再由 Tokenizer 把 Token ID 解码成文本。

注意：模型的前向计算负责给出分数（Logits），而“选哪个 Token、是否继续生成”属于生成策略。两者相关，但不是同一件事。

### 26.4 推理和训练有什么区别？

训练和推理都会执行模型的前向计算，但目的和计算流程不同。

| 环节 | 推理（Inference） | 训练（Training） |
|---|---|---|
| 前向计算 | 输入数据，计算输出 | 输入训练样本，计算预测结果 |
| Loss | 通常不需要计算训练损失 | 根据预测结果和标签计算 Loss |
| 反向传播 | 不需要 | 需要计算梯度 |
| Optimizer | 不需要 | 根据梯度更新权重 |
| 权重 | 只读取，不更新 | 在训练过程中不断更新 |

推理代码通常会调用 `model.eval()`，并在 `torch.inference_mode()` 上下文中执行，避免构建训练所需的梯度图。训练则需要启用梯度计算，并执行反向传播和优化器更新。

所以，**用 PyTorch 加载 Qwen3.5 并生成文本，不代表你正在训练 Qwen3.5；这只是用 PyTorch 执行已经训练好的模型。**

### 26.5 Qwen3.5-4B 不能直接套用所有纯文本示例

Qwen3.5-4B 的模型配置包含视觉相关结构，属于带视觉编码器的多模态模型。只做文本推理时，也应使用该模型版本和当前 Transformers 实现所要求的模型加载接口；涉及图像输入时则需要相应的 Processor。

因此，网上常见的 `AutoModelForCausalLM` 纯文本示例只能用于解释基本概念，不能不经核对就当作 Qwen3.5-4B 的完整加载代码。实际代码应以该模型官方模型卡和当前 Transformers 版本的支持说明为准。

### 26.6 为什么这种方式适合学习模型内部计算？

因为模型在 Python/PyTorch 中以模块和 Tensor 的形式执行。你可以检查模块树、给模块注册 Forward Hook、捕获中间 Hidden States，甚至在受控实验中修改某一层的激活值，再观察最终输出的变化。

这正是前面讨论的 LLM Debugger 所需要的基础：先让模型在一个可以观察和控制的执行环境中运行，再逐步增加断点、Tensor 检查、激活记录和干预能力。

如果换成独立运行的 vLLM、llama.cpp 或 MLX 服务，内部计算仍然存在，但执行路径和模块边界可能已经不同，不能指望 PyTorch Hook 自动跨进这些运行时。

相关资料：

- [Qwen3.5-4B 官方模型卡](https://huggingface.co/Qwen/Qwen3.5-4B) —— 查看该 checkpoint 的模型类型、加载方式和多模态输入要求。
- [Hugging Face Transformers 文档](https://huggingface.co/docs/transformers/index) —— 模型加载、前向计算和生成接口。
- [PyTorch：Inference Mode](https://pytorch.org/docs/stable/generated/torch.autograd.grad_mode.inference_mode.html) —— 推理时关闭 Autograd 相关开销。
- [PyTorch：Module Hooks](https://pytorch.org/docs/stable/nn.html#torch.nn.Module.register_forward_hook) —— 观察模块前向计算的输入和输出。

## 27. 从架构参数到训练配方：大规模 MoE 是怎么设计出来的？

大规模 MoE 的架构参数彼此牵连：Expert 数量和宽度决定总参数容量，Top-K 决定每个 Token 执行多少 Expert，路由分布又会影响负载均衡和 GPU 间通信。训练配置需要同时考虑模型质量、计算预算和硬件拓扑。以下数字取自公开模型卡、技术报告和配置文件；来源没有披露的训练细节不作推断。

### 27.1 先定义预算，再决定 Expert 数量

一个 MoE FFN 层的关键参数可以整理成下面这张表：

| 参数 | 含义 | 主要影响 |
|---|---|---|
| \(N\) | Routed Expert 总数 | 总参数容量、权重存储量、Expert 并行度 |
| \(K\) | 每个 Token 选择的 Routed Expert 数 | 每 Token 的 FFN 计算量、路由稀疏度 |
| \(d_{\text{model}}\) | 模型隐藏维度 | Router 输入宽度和每个 Expert 的输入/输出宽度 |
| \(d_{\text{ff}}\) | 每个 Expert 的中间维度 | 单个 Expert 容量、矩阵乘法规模 |
| \(S\) | Shared Expert 数量 | 每个 Token 都执行的公共 FFN 计算量 |
| \(L_{\text{MoE}}\) | 使用 MoE 的层数 | MoE 参数总量和重复计算次数 |
| Router 类型 | Softmax、Sigmoid、分组路由等 | Expert 选择和权重组合行为 |
| Balance 策略 | 辅助损失、Expert Bias、Quantile 等 | 负载分布与 Expert specialization |

以标准 SwiGLU FFN 为例，一个 Expert 通常有 Gate、Up、Down 三个主要矩阵。忽略 Bias、Norm 和实现差异，单个 Expert 的参数量近似为：

\[
P_{\text{expert}}\approx 3d_{\text{model}}d_{\text{ff}}
\]

因此，整个模型中 Routed Expert 的参数量可以粗略估算为：

\[
P_{\text{routed}}\approx
L_{\text{MoE}}\cdot N\cdot 3d_{\text{model}}d_{\text{ff}}
\]

每个 Token 实际执行的 Routed Expert 参数量则近似为：

\[
P_{\text{active-routed}}\approx
L_{\text{MoE}}\cdot K\cdot 3d_{\text{model}}d_{\text{ff}}
\]

如果每层还有一个与 Routed Expert 同宽的 Shared Expert，还要分别加上它的总参数量和每 Token 必须执行的参数量。这里的公式只估算 FFN Expert，不包含 Attention、Embedding、Router、Norm、MTP 和视觉模块。

因此，Expert 数量需要与每个 Expert 的中间维度、Top-K 和 MoE 层数一起确定。只增加 Expert 数量会扩大权重容量；提高 Top-K 或 Expert 宽度则会增加每个 Token 的 FFN 计算量。

### 27.2 为什么 256 个宽 Expert 和 512 个窄 Expert 可能是同一档预算？

固定隐藏维度和 MoE 层数时，如果使用相同的 FFN 结构：

- 256 个 Expert × 中间维度 2048；
- 512 个 Expert × 中间维度 1024；
- 1024 个 Expert × 中间维度 512。

三种设计的 Routed Expert 总中间维度都是 524,288，因此 Routed Expert 总参数量近似相同。

再看每个 Token 的激活计算：

- Top-5 × 中间维度 2048；
- Top-10 × 中间维度 1024；
- Top-20 × 中间维度 512。

三者的激活中间维度都是 10,240。也就是说，在相同隐藏维度和 SwiGLU 假设下，它们可以做到近似相同的总 Routed FFN 参数预算和每 Token Routed FFN 计算预算。

| 设计 | Routed Expert 数 | Top-K | 每 Expert 中间维度 | 总中间维度预算 | 每 Token 激活宽度 |
|---|---:|---:|---:|---:|---:|
| A | 256 | 5 | 2048 | 524,288 | 10,240 |
| B | 512 | 10 | 1024 | 524,288 | 10,240 |
| C | 1024 | 20 | 512 | 524,288 | 10,240 |

这并不意味着三种模型实际效果、训练速度和推理延迟完全相同。Expert 越细，Router 输出维度和调度对象越多，权重分布、Grouped GEMM、通信、Padding 和负载均衡也会随之改变。它们只是一个有用的起点：在比较 Expert 粒度时，先把总参数和每 Token 激活计算控制在相近范围内，避免同时改变太多变量。

研究论文 [Towards Greater Leverage: Scaling Laws for Efficient Mixture-of-Experts Language Models](https://arxiv.org/abs/2507.17702) 对 300 多个模型、最大约 28B 参数规模做了实验，发现 Expert Granularity 对效率的影响不是简单的线性关系，而是存在一个非线性最佳区间。论文同时指出，激活比例和总计算预算对效率影响更直接。这个结果支持“先做受控预算比较”，但不能被解释成所有模型都应该使用某个固定 Expert 宽度。

### 27.3 用 Qwen3.5-397B-A17B 拆解一份真实配置

Qwen3.5-397B-A17B 的模型卡披露了足够多的结构参数，可以据此估算 Expert 参数量和每 Token 的激活规模。

| 配置项 | 公开值 |
|---|---:|
| 总参数 / 激活参数 | 397B / 17B |
| Hidden Dimension | 4096 |
| Transformer Layers | 60 |
| Padded Vocabulary | 248,320 |
| Routed Experts | 512 |
| 每 Token Routed Top-K | 10 |
| Shared Experts | 1 |
| 每个 Expert Intermediate Dimension | 1024 |
| MTP | 训练时使用多步预测 |

它的层结构不是 60 层标准 Attention，而是：

\[
15\times
\left(
3\times(\text{Gated DeltaNet}\rightarrow\text{MoE})
+
1\times(\text{Gated Attention}\rightarrow\text{MoE})
\right)
\]

按这个布局计算，60 层中有 45 个 Gated DeltaNet 层和 15 个 Gated Attention 层；每个 Block 后面都有 MoE FFN。Gated DeltaNet 使用 64 个 V Heads、16 个 QK Heads，Head Dimension 为 128。Gated Attention 使用 32 个 Query Heads、2 个 KV Heads，Head Dimension 为 256，其中 RoPE Dimension 为 64。

Attention Head 与 Expert 属于不同子系统。Gated DeltaNet 和 Gated Attention 负责处理上下文并生成 hidden state；Router 再根据这个 hidden state 选择 FFN Expert。64 个 V Heads 和 32 个 Query Heads 都不是 Expert 数量。

#### 先估算 Expert 参数量

取 \(d_{\text{model}}=4096\)、\(d_{\text{ff}}=1024\)，假设每个 Expert 是标准三矩阵 SwiGLU：

\[
P_{\text{expert}}
\approx 3\times4096\times1024
=12,582,912
\]

即每个 Expert 约 12.58M 参数。

一个 MoE 层的 512 个 Routed Expert：

\[
512\times12.58M\approx6.44B
\]

如果 60 层都采用这套 MoE 配置：

\[
60\times6.44B\approx386.55B
\]

每层一个、宽度相同的 Shared Expert：

\[
60\times12.58M\approx0.755B
\]

每个 Token 每层执行 10 个 Routed Expert 和 1 个 Shared Expert，因此 60 层的 Expert FFN 激活参数近似为：

\[
60\times11\times12.58M\approx8.30B
\]

Routed Expert 占据了模型总参数的大部分，但每个 Token 只执行其中 Top-10 个以及 Shared Expert。8.30B 只是 Expert FFN 的激活参数估算；17B 还包括 Attention、Embedding、Router 等模块。

#### 配置中几个容易误读的数字

- **512 个 Expert、Top-10**：每个 Token 只从 512 个 Routed Expert 中选择 10 个，选择比例约为 1.95%；Shared Expert 另行执行。
- **1024 的 Expert Intermediate Dimension**：这是每个 Expert 的中间宽度，不是模型 Hidden Dimension。模型 Hidden Dimension 是 4096。
- **248,320 Padded Vocabulary**：这是词表输入/输出维度的配置，不是 248,320 个 Expert，也不是 Router 的候选数量。
- **MTP multi-steps**：它表示训练中使用多步未来 Token 预测目标，与每个 Token 选择多少 Expert 没有直接关系。
- **397B / 17B**：17/397 约为 4.28%，是总参数与激活参数的比例，不代表 GPU 显存只需要存储 4.28% 的权重。

Qwen3.5 的模型卡和 Google 的系统工程报告披露了 512 个 Expert、Top-10 Softmax 路由及 Shared Expert 等结构信息。公开资料没有给出完整预训练配方，因此无法据此确认全局 Batch Size、Router Loss 系数、优化器、Capacity Factor 或总训练 Token 数。

### 27.4 看真实模型：行业并没有收敛到唯一的 Expert 配置

表中只比较公开资料能确认的架构配置，不据此给模型排性能名次。各模型的 Dense 层、Attention、词表、训练数据和后训练流程并不相同，Expert 数量本身不足以判断优劣。

| 模型 | 总参数 / 激活参数 | Routed Experts / Top-K | Shared Expert | 公开的训练或路由特点 |
|---|---|---|---|---|
| Qwen3.5-397B-A17B | 397B / 17B | 512 / 10 | 1 | Softmax Top-10；Gated DeltaNet 与 Gated Attention 混合；MTP 多步训练 |
| DeepSeek-V3 | 671B / 37B | 256 / 8 | 1 | Sigmoid 路由；Expert Bias 做 Auxiliary-Loss-Free Balance，同时保留弱序列级辅助平衡；MTP；14.8T 预训练 Token |
| DeepSeek-V4-Pro | 约 1.6T / 49B | 384 / 6 | 1 | Sqrt(Softplus) 路由；前几层可用 Hash Routing；延续无辅助损失的 Expert Bias 平衡；MTP |
| DeepSeek-V4-Flash | 约 284B / 13B | 256 / 6 | 1 | 与 Pro 采用不同规模配置，路由机制同属 V4 设计 |
| Kimi K2 | 约 1.04T / 32.6B | 384 / 8 | 1 | 15.5T 预训练 Token；MuonClip；报告分析了固定激活计算预算下的 Sparsity Scaling |
| MiMo-V2-Flash | 309B / 15B | 256 / 8 | 0 | 27T 预训练 Token；MTP；SWA 与 Global Attention 混合 |
| Gemma 4 26B A4B | 约 25.2B / 3.8B | 128 / 8 | 1 | 官方微调指南建议小数据集 SFT 时冻结 Router，避免路由集中 |
| Ling-flash-2.0 | 100B / 6.1B | 256 / 8 | 1 | Sigmoid；8 个 Expert Group 中选 4 组，再做组内选择；Expert Bias；20T+ Token |

这些配置反映出几种不同的设计取舍：

1. **更高的 Expert Granularity**：Kimi K2、Qwen3.5 等都选择了较多、较细的 Expert，而不是简单扩大单个 FFN。
2. **Shared Expert 并非强制项**：DeepSeek、Kimi、Qwen、Gemma、Ling 使用了 Shared Expert；MiMo-V2-Flash 的公开配置则没有 Shared Expert。
3. **Top-K 不存在统一答案**：公开模型里既有 Top-6、Top-8，也有 Top-10。它们与 Expert 数、Expert 宽度、模型规模和计算预算共同设计。
4. **训练方法和模型结构需要一起看**：DeepSeek V3/V4 的 Expert Bias、Kimi 的 MuonClip、MiMo 的 MTP，以及 Gemma 对小数据 SFT Router 的处理，解决的是不同阶段、不同层面的训练问题。

Gemma 4 文档中的“冻结 Router”建议适用于小数据集 LoRA/SFT，不能外推到预训练。预训练时，Router 和 Expert 需要共同学习路由关系。

### 27.5 Router 应该选 Softmax、Sigmoid，还是 Sqrt(Softplus)？

Router 的核心计算通常从隐藏向量得到一组 logits，再把它们转换成用于选择 Expert 的分数。不同模型对这组分数的定义并不相同。

| 方法 | 分数变换 | 直观性质 | 公开模型或实现 |
|---|---|---|---|
| Softmax | \(p_i=e^{z_i}/\sum_j e^{z_j}\) | 所有 Expert 之间存在归一化竞争，分数总和为 1 | Qwen3.5 Top-10；Switch Transformer 等 |
| Sigmoid | \(p_i=\sigma(z_i)\) | 每个 Expert 分数独立变换，不要求所有 Expert 分数之和为 1 | DeepSeek-V3、Ling-flash-2.0 |
| Sqrt(Softplus) | \(p_i=\sqrt{\log(1+e^{z_i})}\) | 平滑、非负的 affinity 变换，不做 Softmax 式全局归一化 | DeepSeek-V4 |

Softmax 的优点是权重归一化明确，但某个 Expert 的分数会上受到其他 Expert logits 的相对影响。Sigmoid 让每个 Expert 的分数可以独立变化，适合采用独立 affinity 的路由实现，但最终还需要定义 Top-K 权重是否归一化、是否乘路由缩放系数等细节。Sqrt(Softplus) 是 DeepSeek V4 使用的另一种 affinity 形式，不能简单理解成 Softmax 或 Sigmoid 的等价写法。

Score Function 和 Top-K 是两个独立的路由决策：

- **Score Function** 决定如何把 Router logits 变成 Expert affinity。
- **Top-K / Top-K Method** 决定怎样从这些分数中选出 Expert，例如普通 Top-K、Group-limited Top-K 或 Hash Routing。

同一个 Score Function 可以配合不同的 Top-K 选择方式。只比较 Softmax 与 Sigmoid，而忽略 Top-K、归一化和负载均衡，实验结论是不完整的。

#### Token-choice 与 Expert-choice

前面介绍的常见实现属于 Token-choice：每个 Token 自己选出 K 个 Expert。这种形式符合自回归模型逐 Token 处理的计算结构，也是多数大型生产 MoE 的主流实现。

Expert-choice 则反过来：每个 Expert 从 Token 集合中选出自己要处理的 Token。它可以更直接地控制每个 Expert 的输入容量，但每个 Token 最终被多少 Expert 处理，不再由一个固定的 Top-K 保证。对自回归在线生成来说，批次中的 Token 集合会随请求和时间变化，因此它的调度与因果执行语义更复杂。

#### Group-limited Routing

Group-limited Routing 先把 Expert 划分为多个 Group，Router 先选 Group，再在选中的 Group 内选择具体 Expert。它的主要价值不只是改变模型的数学分数，还可以限制 Expert 分布范围，减少跨设备通信和调度复杂度。

Ling-flash-2.0 的配置就是一个具体例子：256 个 Expert 被划分为 8 个 Group，先选择 4 个 Group，再执行组内 Expert 选择。DeepSeek V3 也使用 Group-limited 的路由设计。DeepSeek V4 的相关配置和实现则移除了 V3 中的 Group 约束，改用其新的路由设计。

#### Hash Routing

Hash Routing 不完全依赖当前 Router 对所有 Expert 做动态排序，而是通过 Token ID 与 Expert 的映射关系确定候选 Expert。DeepSeek V4 在前几层使用 Hash MoE 作为一种初始化/路由方式；其余层仍然可以使用正常的 learned Top-K MoE。它不等于整张模型都使用固定 Hash 路由。

#### 动态 K 仍属于研究方向

2026 年的预印本 [Smoothing the Top-k Exposure Boundary for Sparse Mixture-of-Experts](https://arxiv.org/abs/2610.11575) 提出了 Elastic Expert Routing：训练时在固定 K 附近随机采样一个局部 Expert 预算，让 Top-K 边界附近的 Expert 也能获得训练机会；推理时仍可以使用固定 K。论文报告了小规模预训练和 SFT 实验收益，但它目前应被视为研究方向，而不是已经得到大规模生产验证的通用默认配置。

### 27.6 负载均衡：均匀不等于最优

负载均衡（Load Balancing）是大型 MoE 的核心训练问题之一，但“每个 Batch 中每个 Expert 收到完全相同数量的 Token”并不是唯一目标。某些数据域确实可能更适合特定 Expert。如果强迫每条短序列、每个 Micro-batch 都严格均匀分布，反而可能破坏有价值的 Expert specialization。

目前主要有几种方法：

| 方法 | 怎么做 | 优点 | 代价或风险 |
|---|---|---|---|
| Auxiliary Load Balancing Loss | 在主任务 Loss 之外惩罚 Expert 使用分布失衡 | 机制清楚、易于集成 | 系数太大时会为了均匀而牺牲路由质量 |
| Sequence-level Aux Loss | 在序列范围内计算平衡信号 | 控制单条序列上的极端失衡 | 可能限制领域相关的路由集中 |
| Global-batch Aux Loss | 聚合多个 Micro-batch 的统计量，再计算平衡损失 | 让全局语料平衡，而不是要求每条序列均匀 | 需要额外跨设备统计/通信 |
| Auxiliary-Loss-Free Expert Bias | 根据 Expert 实际负载调节仅影响选择的 Bias | 不必把强制均匀目标直接加到主 Loss | Bias 更新率和反馈延迟需要调节 |
| Quantile / Histogram Balancing | 根据全局或 Micro-batch 的 Expert 负载分位数更新偏置 | 可直接控制实际分配分布 | 需要全局统计，约束和实现更复杂 |
| Sinkhorn | 将路由分配转成近似最优传输问题 | 可以把容量约束显式纳入分配 | 计算和通信成本更高，适用性取决于实现 |

DeepSeek-V3 的做法需要准确描述：Expert Bias 只参与 Top-K 选择，不直接参与最终 Expert 输出的加权；它根据前一轮的负载反馈更新。DeepSeek-V3 仍保留弱序列级辅助平衡项，所以“Auxiliary-Loss-Free”指它的主要全局平衡机制不依赖传统辅助损失，不意味着整个训练目标里完全没有任何辅助项。

Global-batch Loss 则是另一条路线。论文 [Demons in the Detail: On Implementing Load Balancing Loss for Training Specialized Mixture-of-Expert Models](https://arxiv.org/abs/2501.11873) 指出，Micro-batch 可能只包含很少的序列，按 Micro-batch 做强制均衡，实际效果接近要求每条序列都均匀地使用 Expert。作者提出跨 Micro-batch 汇总统计量，在 Global-batch 范围内计算平衡损失；在其最高约 42.8B 参数、400B Token 的实验中，报告了更好的困惑度和下游结果，并观察到更强的领域 Expert specialization。

NVIDIA Megatron Core 的 MoE 文档已经把这些方案暴露为可配置选项，包括 `aux_loss`、`seq_aux_loss`、`global_aux_loss`、`sinkhorn`、`quantile_balancing` 和 `none`，也支持基于 Expert Bias 的 Auxiliary-Loss-Free 负载平衡。这些实现的统计口径和执行成本不同，不能脱离模型规模、Router 类型与分布式拓扑直接互换。

**工程上应该优化的是“没有过载和大量闲置的可用路由”，而不是把每个 Micro-batch 的负载强行做成完全平均。** 负载是否健康，要结合训练吞吐、Expert 利用率、模型 Loss、下游效果和领域分工一起判断。

### 27.7 MTP 是训练目标，不是另一种 MoE 路由

Multi-Token Prediction（MTP）容易和 MoE 的 Top-K 混在一起，但两者解决的问题完全不同：

- MoE Top-K：当前 Token 在当前 MoE 层应该经过哪些 Expert。
- MTP：训练时除了预测紧接着的下一个 Token，还让模型对多个未来位置承担预测目标。

标准自回归语言模型主要用下一个 Token 的交叉熵训练。MTP 在这个目标之外增加一个或多个未来 Token 的预测任务，使一个位置的表示接受更丰富的监督信号。不同模型的 MTP Head 结构、预测步数和 Loss 权重并不相同。

DeepSeek-V3、Qwen3.5 和 MiMo-V2-Flash 都公开使用了 MTP 相关训练目标。MiMo-V2-Flash 报告还描述了 MTP Loss 权重随训练阶段调整的做法。MTP 不是免费的：预测头会增加训练计算和实现复杂度；是否保留其推理能力、是否用于投机解码，也要看具体模型实现。

### 27.8 分布式训练：MoE 为什么离不开 Expert Parallelism？

当 Expert 总参数达到数百亿或更多时，单卡无法容纳所有 Expert，训练系统必须把模型分布到多张 GPU。常见的并行维度包括：

| 并行方式 | 主要切分对象 | 解决的问题 |
|---|---|---|
| Data Parallelism（DP） | 训练数据和模型副本 | 扩展数据吞吐和梯度计算 |
| Tensor Parallelism（TP） | 单层矩阵维度 | 让大矩阵计算跨 GPU 执行 |
| Pipeline Parallelism（PP） | Transformer 层 | 把不同层放到不同 GPU/设备组 |
| Expert Parallelism（EP） | Routed Expert | 把 Expert 权重分布到不同 GPU |
| Context / Sequence Parallelism | 序列或上下文维度 | 降低长上下文训练的内存和计算压力 |

一个实际的大规模 MoE 往往需要组合多种并行方式，而不是只开启 EP。不同并行维度之间需要协调 Token 布局、梯度归约、参数副本和通信组。

![分布式 MoE 的 Dispatch、Grouped GEMM 和 Combine 流程图](/diagrams/moe-distributed-execution.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-distributed-execution.html)

关键路径可以拆成五步：

1. Router 根据当前 Token 的隐藏向量做 Top-K 选择。
2. Runtime 按目标 Expert 对 Token 做 Pack、Sort 和索引重排。
3. All-to-All Dispatch 把 Token Hidden States 发送到持有目标 Expert 的 GPU。
4. 各 GPU 使用 Grouped GEMM 批量执行本地 Expert 的 FFN。
5. All-to-All Combine 把 Expert 输出送回原计算位置，再按 Router 权重合并。

#### 为什么 All-to-All 可能成为瓶颈？

当 Token 被分配到远程 GPU 时，通信数据量取决于 Token 数、Top-K、Hidden Dimension、数据类型和 Expert 分布。Expert 越分散，跨设备通信可能越频繁；如果 GPU 之间的互联带宽和拓扑不合适，计算资源即使很强，也可能在等待 Token 数据。

因此，EP 规模、Expert 放置和硬件拓扑应该一起设计。通常要尽量让高频 Expert 的通信路径与高速互联对齐，并通过计算/通信重叠降低等待时间。单纯提高 EP 数量，并不会自动提高训练吞吐。

#### 为什么需要 Grouped GEMM？

教学代码里逐个 Expert 调用 FFN 很容易理解，但真正训练时不能依赖数百次 Python 循环。Runtime 会把属于不同 Expert 的矩阵乘法组织成 Grouped GEMM，让 GPU 在一个或少量 Kernel Launch 中处理多个 Expert 的计算，减少小算子和调度开销。

细粒度 Expert 会降低单个矩阵规模，但也增加 Expert 数量、调度对象、激活缓存和 Padding 的复杂度。论文 [SonicMoE: Accelerating MoE with IO and Tile-aware Optimizations](https://arxiv.org/abs/2512.14080) 针对细粒度 MoE 的 IO 和 Tile 利用率做了专门优化，在其报告的 H100 实验中，相对 ScatterMoE BF16 Kernel 将激活内存降低 45%，并报告最高约 1.86× 的计算吞吐提升。这个数字属于特定模型、Kernel 和硬件测试，不应当作所有 MoE 训练的普遍加速比例。

另外，Dropless MoE 试图避免因 Expert Capacity 不足而丢弃 Token，但要为动态负载付出调度、Padding 或内存管理成本。选择 Dropless 并不意味着没有容量和负载问题，只是用另一种方式处理不均匀的 Token 数。

### 27.9 Batch Size 与每个 Expert 实际能处理多少 Token

Expert 是否能被充分训练，与一个 MoE 层在一个训练 Step 中看到多少 Token 直接相关。

假设一个 MoE 层在全局 Batch 中收到 \(B\) 个 Token；每个 Token 选择 \(K\) 个 Routed Expert；共有 \(N\) 个 Routed Expert。忽略路由偏斜时，平均每个 Expert 收到的 Token 数约为：

\[
T_{\text{expert}}\approx\frac{B\cdot K}{N}
\]

以 Qwen3.5 的 512 个 Routed Expert、Top-10 为例：

| 全局 Batch Token 数 \(B\) | 总路由分配数 \(B\times10\) | 平均每个 Expert 收到的 Token |
|---:|---:|---:|
| 100,000 | 1,000,000 | 1,953 |
| 500,000 | 5,000,000 | 9,766 |
| 1,000,000 | 10,000,000 | 19,531 |
| 4,000,000 | 40,000,000 | 78,125 |

这里的 \(B\) 指经过同一个 MoE 层的全局 Token 数，不是单卡 Micro-batch 大小。实际分布还会受到 Router 偏好、序列内容和数据域影响，因此这个公式只给出均值，不代表每个 Expert 都会收到相同数量的 Token。

如果 Batch 太小、Expert 太多、Top-K 又很低，某些 Expert 在单个训练 Step 中可能只有很少样本，Grouped GEMM 也不容易形成足够大的矩阵计算。反过来，增大 Batch 或 Top-K 又会增加激活计算和通信量。

Capacity Factor 也要结合 \(B\times K/N\) 计算。Capacity 过小会造成 Token Overflow；过大则需要预留更多缓冲区。Dropless 实现可以避免传统的容量丢弃，但无法消除 Expert 负载偏斜对 Kernel 效率和通信的影响。

### 27.10 大规模 MoE 训练到底应该监控什么？

只看总 Loss 不够。即使语言建模 Loss 持续下降，也可能有少量 Expert 长期过载、部分 Expert 几乎不工作，或 All-to-All 已经占据 Step Time 的大部分。

建议至少记录以下指标：

| 类别 | 指标 | 能发现的问题 |
|---|---|---|
| Router | 每层 Router logits 分布、熵、Top-K score 分布 | Router 过度自信、分数饱和或异常变化 |
| Expert 使用 | 每个 Expert 的 Token Count、最大值/平均值、CV、Gini | 过载、长尾和负载塌缩 |
| Expert 使用 | Dead / Under-utilized Expert 比例 | 长期没有得到有效训练的 Expert |
| 数据分布 | 按序列、语言、领域统计的路由分布 | 领域路由是否被不必要地打散 |
| Capacity | Token Overflow、Dropped Token、Padding Ratio | Capacity 不足或执行空间浪费 |
| 通信 | All-to-All 字节数、等待时间、跨节点流量 | EP 拓扑不匹配、通信成为瓶颈 |
| Kernel | Grouped GEMM 时间、有效矩阵尺寸、Kernel Launch 数 | Expert 太细、Padding 太多或小矩阵效率低 |
| 训练 | Step Time、MFU、吞吐、显存峰值、Loss Spike | 系统效率和数值稳定性问题 |
| 质量 | Validation Loss、不同领域评测、下游任务 | 负载均衡是否以模型质量为代价 |

其中 CV（变异系数）可以用来观察负载离散程度：

\[
CV=\frac{\operatorname{std}(T_1,\ldots,T_N)}
{\operatorname{mean}(T_1,\ldots,T_N)}
\]

CV 越大，Expert 负载差异通常越大。但不能把 CV 越低简单等同于模型越好：过度均匀化可能损害领域分工。应该同时观察最大/平均负载、闲置 Expert 比例、领域评测和训练吞吐。

### 27.11 如何设计一组真正有意义的 MoE Ablation？

Ablation 时若同时改变 Expert 数、Top-K、Expert 宽度、Router 函数和负载均衡方式，即使最终效果发生变化，也无法判断是哪项改动造成的。

第一轮可以先比较三组近似等预算配置：

| 试验 | Experts | Top-K | Expert Intermediate Dimension | 目的 |
|---|---:|---:|---:|---|
| A | 256 | 5 | 2048 | 较宽 Expert、较低路由稀疏度 |
| B | 512 | 10 | 1024 | 中等粒度 |
| C | 1024 | 20 | 512 | 更细粒度、更多路由目标 |

这三组在前面给出的 SwiGLU 参数估算下，可以把总 Routed FFN 参数量和每 Token 激活宽度控制在相近范围。实际实验仍要确认具体实现的投影矩阵、Router 和通信成本。

接下来逐项测试，不要一次性全排列：

1. **Score Function**：Softmax 与 Sigmoid；如果研究目标是复现 DeepSeek V4，再单独加入 Sqrt(Softplus)。
2. **Top-K / Routing**：普通 Token-choice、Group-limited Top-K；Expert-choice 或 Elastic Routing 可以作为研究性实验。
3. **Load Balancing**：Aux Loss、Global-batch Aux Loss、Expert Bias、Quantile Balancing。
4. **Shared Expert**：无 Shared、1 个 Shared；观察公共模式是否从 Routed Expert 中分离出来。
5. **MTP**：开启和关闭 MTP，区分额外预测目标带来的质量变化与 MoE 路由变化。
6. **System**：固定模型和数据，比较 EP/TP 组合、Grouped GEMM、All-to-All 算法和通信重叠策略。

实验必须固定训练 Token 总量、数据采样、Tokenizer、上下文长度策略、Optimizer、学习率计划、Batch 口径和评测集。除架构变量外，尽量保持训练条件一致。对于昂贵的完整训练，可以先用较小模型和短周期排除明显不合适的设置，再对少数候选进行更长训练。

最终结果不要只汇报 Validation Loss。至少要同时比较 Active Parameters、训练吞吐、All-to-All 时间、Expert 负载分布、显存占用和下游评测。一个参数表上很漂亮的 MoE，如果 Grouped GEMM 利用率很差或跨节点通信成本过高，实际训练成本可能反而更高。

### 27.12 架构设计顺序

一个大规模 MoE 项目的设计可以按以下顺序推进：

![MoE 架构设计与训练决策流程图](/diagrams/moe-design-workflow.svg)

[打开 diagram-design HTML 版本](/diagrams/moe-design-workflow.html)

设计时先固定总参数容量和每 Token 计算预算，再比较 Expert 粒度；Router 与负载均衡策略要结合 Batch 和数据分布评估；EP 拓扑、All-to-All 和 Grouped GEMM 也应在训练前纳入设计。MTP 是独立的预测训练目标，不属于 MoE 路由本身。

最终配置应由同一训练条件下的模型质量、训练吞吐、通信时间和 Expert 利用率共同决定。只看参数规模或激活参数，无法判断一个 MoE 配置是否适合目标硬件。

## 28. 现代 MoE 训练与路由的延伸阅读

参考资料分为模型配置与训练报告、路由和负载均衡研究、分布式训练与 GPU Kernel 三组。2026 年部分论文仍是预印本，相关实验结果应视为研究证据，不能直接当作生产实践共识。

### Transformer 基础结构

1. [Attention Is All You Need](https://arxiv.org/abs/1706.03762) —— Transformer、Self-Attention、Multi-Head Attention 和 Position-wise Feed-Forward Network 的基础论文。

2. [RoFormer: Enhanced Transformer with Rotary Position Embedding](https://arxiv.org/abs/2104.09864) —— RoPE 的位置旋转机制，以及相对位置如何影响 Q/K 点积。
3. [GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints](https://arxiv.org/abs/2305.13245) —— MHA、MQA 和 GQA 的结构关系，以及 GQA 对推理速度和 KV Cache 的影响。
4. [FlashAttention: Fast and Memory-Efficient Exact Attention with IO-Awareness](https://arxiv.org/abs/2205.14135) —— 通过分块和 IO-aware 执行减少显存访问，保持精确 Attention 计算。
5. [Hugging Face Transformers：KV Cache](https://huggingface.co/docs/transformers/kv_cache) —— KV Cache 的用途、实现类型和推理时的缓存管理。

### 模型配置与技术报告

1. [Qwen3.5-397B-A17B Model Card](https://huggingface.co/Qwen/Qwen3.5-397B-A17B) —— 397B/17B、60 层布局、512 Experts、Top-10、1024 Intermediate Dimension 和 MTP。
2. [Google: Systems Engineering Playbook — Optimizing Qwen3.5-397B MoE on Ironwood](https://developers.googleblog.com/systems-engineering-playbook-optimizing-qwen-35-397b-moe-on-ironwood-tpu7x/) —— Qwen3.5 的 Softmax Top-10、Grouped GEMM、Gated DeltaNet 和真实系统优化过程。
3. [DeepSeek-V3 Technical Report](https://arxiv.org/abs/2412.19437) 与 [官方项目说明](https://github.com/deepseek-ai/DeepSeek-V3) —— 256 Routed Experts、Top-8、Expert Bias、MTP 和 14.8T Token 预训练。
4. [DeepSeek-V4 Technical Report](https://arxiv.org/abs/2606.19348) 与 [Transformers DeepSeek-V4 文档](https://huggingface.co/docs/transformers/main/en/model_doc/deepseek_v4) —— Sqrt(Softplus)、Hash Routing、Expert Bias 和新的模型规模。
5. [Kimi K2 Technical Report](https://github.com/MoonshotAI/Kimi-K2) —— 384 Experts、Top-8、MuonClip 和 Sparsity Scaling。
6. [MiMo-V2-Flash Technical Report](https://arxiv.org/abs/2601.02780) —— 309B/15B、256 Experts、Top-8、27T Token 和 MTP。
7. [Gemma 4 26B A4B Model Card](https://huggingface.co/google/gemma-4-26B-A4B-it) 与 [MoE Fine-tuning Guide](https://gemma.ai/tuning/moe-finetune/) —— Shared/Routed Expert 结构、冻结 Router 和 Grouped GEMM。
8. [Ling-flash-2.0 Model Card](https://huggingface.co/inclusionAI/Ling-flash-2.0) 与 [Config](https://huggingface.co/inclusionAI/Ling-flash-2.0/blob/main/config.json) —— 256 Expert、Top-8、Sigmoid、Group-limited Routing 和 Expert Bias。

### 路由、负载均衡与模型缩放

9. [Outrageously Large Neural Networks: The Sparsely-Gated Mixture-of-Experts Layer](https://arxiv.org/abs/1701.06538) —— 现代稀疏 MoE 的基础工作。
10. [Switch Transformers](https://arxiv.org/abs/2101.03961) —— Top-1 Routing、Auxiliary Loss 和 Expert Capacity。
11. [GShard](https://arxiv.org/abs/2006.16668) —— Top-2 Gating、自动分片和大规模 MoE 训练。
12. [ST-MoE: Designing Stable and Transferable Sparse Expert Models](https://arxiv.org/abs/2202.08906) —— Router z-loss 与训练稳定性。
13. [Mixture-of-Experts with Expert Choice Routing](https://arxiv.org/abs/2202.09368) —— Expert-choice 路由。
14. [DeepSeekMoE](https://arxiv.org/abs/2401.06066) —— 细粒度 Expert 和 Shared Expert。
15. [Auxiliary-Loss-Free Load Balancing Strategy for Mixture-of-Experts](https://arxiv.org/abs/2408.15664) —— 通过动态 Expert Bias 反馈调节负载。
16. [Demons in the Detail: On Implementing Load Balancing Loss for Training Specialized MoE Models](https://arxiv.org/abs/2501.11873) —— Micro-batch 与 Global-batch Loss 的区别，以及领域 Expert specialization。
17. [Towards Greater Leverage: Scaling Laws for Efficient MoE Language Models](https://arxiv.org/abs/2507.17702) —— Expert Granularity 与 MoE 效率缩放。
18. [Routers Learn the Geometry of Their Experts](https://arxiv.org/abs/2605.12476) —— 2026 年关于 Router/Expert 梯度几何耦合的研究预印本。
19. [Smoothing the Top-k Exposure Boundary for Sparse MoE](https://arxiv.org/abs/2610.11575) —— Elastic Expert Routing，探索训练期动态 Expert 预算。

### 分布式训练与 GPU Kernel

20. [NVIDIA Megatron Core: Mixture of Experts](https://docs.nvidia.com/megatron/moe) —— Router、Expert Parallelism、负载均衡策略、Quantile Balancing 和参数配置。
21. [PyTorch: Training MoEs at Scale](https://pytorch.org/blog/training-moes/) —— 大规模 MoE 训练、Dropless Routing 与系统实现。
22. [SonicMoE](https://arxiv.org/abs/2512.14080) —— 面向细粒度 Expert 的 IO、Grouped GEMM 和 GPU Kernel 优化。
23. [DeepSeek-V3 官方仓库](https://github.com/deepseek-ai/DeepSeek-V3) —— 训练与推理实现、配置和工程资料。
24. [Megatron-LM](https://github.com/NVIDIA/Megatron-LM) —— DP、TP、PP、EP 等并行训练实践。

