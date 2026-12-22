---
author: W
featured: false
draft: false
description: 拆解 Webxtract 的网页文章抽取架构与轻量模型训练流程，并盘点 2026 年下半年出现的超小专用 ML 与小型语言模型。
pubDatetime: 2026-12-22T09:00:00Z
title: 从 Webxtract 看 Tiny Specialist Model：如何训练一个 30 KB 的网页抽取模型
tags:
  - ai
  - machine-learning
  - tinyml
  - small-language-model
  - edge-ai
  - web-extraction
---

# 从 Webxtract 看 Tiny Specialist Model：如何训练一个 30 KB 的网页抽取模型

一个网页抽取任务，需要理解文章标题、作者、发布日期和正文，却未必需要一个能写诗、推理或调用工具的大语言模型。Tae Kim 在 2026 年 12 月发布的 [Webxtract](https://webxtract.taekim.dev/) 展示了另一种思路：先把 HTML 变成结构化候选项，再用几组很小的梯度提升决策树（Gradient-Boosted Decision Trees，GBDT）判断哪些候选项属于文章。整个库连同模型权重不到 100 KB（gzip），在 CPU 上处理一页 HTML 的中位耗时约为 4–5 ms。

这类模型值得关注的地方不在于“把 LLM 缩小”，而是重新审视任务本身：当输入和输出都有明确结构，且正确答案可以通过人工标注获得时，分类器、排序器和少量确定性代码，可能比生成式模型更合适。Webxtract 是一个网页内容抽取案例，2026 年下半年出现的 OCR、语音识别、视觉感知、路由和 TinyML 项目，则说明这种专用模型路线正在多个领域出现。

本文先从 Webxtract 的公开实现解释它如何工作，再给出一份可以自己复现的训练教程，最后整理 2026 年 7 月至 12 月值得关注的专用小模型。需要区分的是：Webxtract 的作者公开了模型推理、特征工程和二进制权重解析代码，但没有公开完整训练脚本、原始标注数据和全部超参数。下面的训练流程是基于公开架构写出的复现方案，不是对作者私有训练流水线的猜测。

## Webxtract 到底是什么模型

Webxtract 输入的是调用方已经取得的 HTML 字符串，输出的对象包含：

- 页面是否属于文章；
- 文章标题；
- 作者列表；
- 发布日期；
- 清理后的正文；
- 各字段对应的模型分数。

它不负责抓取网页，也不执行页面脚本。抓取、JavaScript 渲染和网络重试属于调用方的职责。Webxtract 的运行时则负责轻量解析、候选生成、模型推理和结果重建。

它不是一个 29 KB 的 LLM，也不是一个缩小版 Transformer。核心模型是量化后的 GBDT 森林。GBDT 对结构化特征做一系列阈值判断，累积树叶的分值后输出分类概率。对于“某个 HTML 区块是不是正文”“哪个候选标题最像文章标题”这类问题，这种模型已经有足够的表达能力。

项目的 [GitHub 仓库](https://github.com/taehnkim/webxtract) 和 [npm 包说明](https://www.npmjs.com/package/webxtract) 给出了实现细节：训练数据包含 1,384 个真实 HTML 页面，覆盖 599 个域名，其中 777 篇工程文章经过人工审阅。当前 Python 包说明给出的 Tiny v9 权重文件约为 33.9 KB；项目早期发布信息则使用过 29 KB 权重、约 99 KB gzip 总体积等数字。它们属于不同发布快照，不应拼成一组看似完全一致的指标。

<figure>
  <img src="/diagrams/tiny-model-webxtract-architecture.svg" alt="Webxtract 架构图：HTML 输入经过轻量解析和特征生成，由多组 GBDT 专用头完成判断，再通过选择器重建文章对象" loading="lazy" />
  <figcaption>图 1：Webxtract 将 HTML 解析、模型判断和结构化重建拆成独立阶段。<a href="/diagrams/tiny-model-webxtract-architecture.html">查看完整架构图</a></figcaption>
</figure>

模型之外仍然有大量普通代码。解析器把页面拆为原子文本块，保留 DOM 层级、标签、位置和元数据；特征工程计算文本长度、链接密度、标题相似度和相邻块信息；模型给出各个候选项的分数；最后由确定性代码做阈值判断、去重、排序和字段规范化。模型并不需要自己生成一段 JSON，也不需要为每个页面生成解释文本。

## 从 HTML 到模型输入：先把任务定义正确

训练一个专用模型，首先不是选择网络结构，而是定义输出契约。以网页抽取为例，可以把任务分成四个层次。

**页面级判断**回答当前 HTML 是文章页、目录页还是普通页面。文章页分类器可以减少后续计算，也避免把首页推荐卡片当成文章。

**候选级排序**处理标题、作者和发布日期。一个页面可能同时存在 HTML title、Open Graph 标题、H1、导航链接标题、作者简介和社交分享文本。正确做法是生成候选项，再判断哪个候选项最可信，而不是要求模型直接从整页生成字段。

**区块级分类**决定哪些段落、列表、引用或表格属于正文。单个段落是否属于文章，往往取决于它周围的内容：正文段落通常连续出现，链接密度相对低，位于文章主体附近；推荐卡片和导航则常有重复结构或较高的链接密度。

**缺失值判断**必须作为任务的一部分。没有署名的文章应该返回空作者列表；页面没有可靠发布日期时应该返回 null。没有缺失值标签的训练集，会诱导模型从站点名称、URL 或模板文本中猜一个答案出来。

建议先把标注结构定为以下形式：

| 层次 | 标注对象 | 核心标签 |
| --- | --- | --- |
| 页面 | 一份 HTML 页面 | 是否为文章页 |
| 标题候选 | H1、meta title、OG title 等候选 | 正确标题 / 非标题 |
| 作者候选 | byline、meta author、JSON-LD author 等 | 作者姓名 / 次要署名 / 非作者 |
| 日期候选 | time、meta date、JSON-LD date、正文日期 | 发布日期 / 修改日期 / 非日期 |
| 正文区块 | 段落、标题、列表、引用、表格等 | 正文 / 页面噪声 / 需特殊处理 |

这里有一个实际的标注技巧：不要只记录“正确答案字符串”。最好保留命中的 DOM 节点或区块 ID。这样训练时可以把页面转换成许多正负候选样本，推理时也能把模型选择映射回原始 HTML 内容。

## 特征工程：小模型依靠的是可区分的信号

Webxtract 的公开特征代码比模型本身更值得研究。它并没有把整个网页转换成高维向量后交给一个通用网络，而是显式构造与抽取任务有关的特征。

页面级特征描述整页：总文本量、区块数量、段落比例、链接词比例、最长连续正文长度、H1/H2 数量、article 标签数量、time 标签数量、重复卡片数量，以及 JSON-LD、Open Graph 和 meta 标签是否声明了文章信息。

区块级特征描述单个文本块：HTML 标签类型、字符数和词数、标点比例、数字比例、链接词比例、DOM 深度、页面相对位置、是否处于 article/main/nav/footer/header 等区域，以及是否具有推荐、订阅、版权或评论区等模板特征。

候选级特征描述候选项与页面之间的关系：候选标题和 H1、OG title 的文本相似度，候选日期是否出现在 time 标签，URL slug 是否包含候选标题词，候选项距最佳标题区块的距离，以及候选项在当前页面候选集合中的相对排名。

正文还需要序列上下文。Webxtract 的公开代码会为某个区块附加相邻区块特征，以及前后 5、15、31 个区块范围内的平均特征。这样模型看到的不再只是“这个段落有 80 个词”，还可以知道它前后是否连续出现类似的正文段落。

例如，同样是 100 个词的文本块：

- 位于 article 内、链接密度低、前后均为长段落，通常更像正文；
- 位于 footer 内、链接密度高、附近出现大量相似卡片，通常更像页面噪声；
- 位于 H1 之后、紧接作者和发布日期，可能是文章开头；
- 一段很长的推荐内容即使文本量很大，也不应仅凭长度进入正文。

这就是小型专用模型的优势来源之一：把业务中已经知道的结构性线索变成稳定、可测试的输入，而不是让一个生成模型在每次请求时重新推断整页语义。

## 训练教程：用 GBDT 复现一个网页标题候选排序器

先不要试图一次复现全部 Webxtract。最小可运行的版本应该只做一个任务：从同一页面的多个标题候选项中选出真正的文章标题。候选生成可以使用 Python HTML parser、html5lib 或现有解析器；本教程把重点放在监督学习与评估上。

### 1. 构造训练数据

建议以“一页 HTML → 多个标题候选项”为基础样本。每个候选项一行，至少保留：

| 字段 | 含义 |
| --- | --- |
| page_id | 页面标识 |
| registrable_domain | 可注册域名，用于分组切分 |
| candidate_text | 当前标题候选文本 |
| label | 是否为真实文章标题 |
| tag_h1 / tag_h2 | 候选是否来自 H1/H2 |
| in_article / in_main / in_header | 所在结构区域 |
| relative_position | 候选相对页面的位置 |
| log_words | 候选词数的对数 |
| link_word_fraction | 候选所在区块的链接词比例 |
| has_jsonld_headline | 页面是否有 JSON-LD headline |
| og_title_similarity | 与 OG title 的相似度 |
| url_slug_similarity | 与 URL slug 的相似度 |
| distance_to_best_heading | 与最可能标题区块的距离 |

每篇文章最好有一个正样本和多个困难负样本。负样本不要全部来自无关导航链接；应包含页面 H1、OG title、推荐卡片标题、站点名称、上一篇/下一篇标题和分享文案。这些样本才接近实际部署时会遇到的混淆。

Webxtract 的项目说明提到 599 个域名、1,384 个 HTML 页面。对自己的数据集，不必一开始追求几万页，但要尽可能覆盖不同 CMS、新闻站、个人博客、文档站和静态网站。样本数量不能替代域名多样性。

### 2. 按域名切分，而不是随机切分页面

网页模板具有强烈的站点特征。如果同一域名的页面同时出现在训练集和测试集，模型可能只是记住了某个网站的 DOM 结构、class 名称和发布日期位置。随机按页面切分会让指标看起来很好，却无法回答模型能否处理新网站。

因此，验证集和测试集应按 registrable domain 分组。下面是一个可直接改造的训练骨架。代码中的超参数是用于启动实验的示例值，并非 Webxtract 作者公布的配置。

\`\`\`python
import pandas as pd

from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import GroupShuffleSplit

FEATURES = [
    "tag_h1",
    "tag_h2",
    "in_main",
    "in_article",
    "in_header",
    "relative_position",
    "log_words",
    "link_word_fraction",
    "has_jsonld_headline",
    "og_title_similarity",
    "url_slug_similarity",
    "distance_to_best_heading",
]

rows = pd.read_parquet("title_candidates.parquet")

# 先按域名划分，避免同一站点模板同时进入训练集和验证集。
splitter = GroupShuffleSplit(
    n_splits=1,
    test_size=0.2,
    random_state=42,
)
train_idx, val_idx = next(
    splitter.split(
        rows[FEATURES],
        rows["label"],
        groups=rows["registrable_domain"],
    )
)

model = HistGradientBoostingClassifier(
    learning_rate=0.08,
    max_iter=120,
    max_leaf_nodes=15,
    min_samples_leaf=20,
    l2_regularization=2.0,
    random_state=42,
)

model.fit(
    rows.iloc[train_idx][FEATURES],
    rows.iloc[train_idx]["label"],
)

val = rows.iloc[val_idx]
prob = model.predict_proba(val[FEATURES])[:, 1]

print("average precision:", average_precision_score(val["label"], prob))
print("ROC AUC:", roc_auc_score(val["label"], prob))
\`\`\`

标题任务的训练目标是候选排序，不是独立判断每一行。推理时应按 page_id 分组，选择同一页面里得分最高的候选；如果最高分低于在验证集上选定的阈值，就返回 null。不要把某个候选的 0.8 分数直接当成“80% 可信度”：未经校准的模型分数不能解释成真实概率。

### 3. 把训练目标拆成多个专用头

标题排序跑通之后，再逐步增加其他任务。页面分类器先判断是否值得继续抽取；日期模型从 time、meta、JSON-LD 和正文候选中选出发布日期，并把“没有可信日期”设为一个显式类别；作者模型先预测页面是否真的存在作者，再对候选署名排序，避免把站点名称、编辑、审稿人或作者简介误当成文章作者；正文模型则对每个区块进行二分类，并通过相邻区块特征修正边界。

正文抽取尤其不适合只看区块自身。模型可以先给每个区块打分，再把第一轮分数及邻居分数作为第二轮输入。连续的正文块通常形成一段连续区域；推荐卡片和页脚则更容易表现为分散或重复的块。第二轮模型可降低孤立噪声区块的分数，同时保留正文中合理的标题、列表和引用。

一个实用的开发顺序是：先完成页面分类和正文区块分类，再加入标题和日期排序，最后处理作者缺失及复杂页面。每增加一个任务，就增加一组独立的标注、测试和错误分析，不要把所有输出塞入同一个分类头。

### 4. 评估必须同时看字段质量与整页成功率

单独看标题准确率并不能说明抽取器可用。建议至少报告：

- title exact / normalized match；
- author 集合精确匹配；
- publication date 精确到日；
- 正文区块 precision、recall 和文本重叠；
- 四个字段全部正确的页面比例；
- 非文章页误判率；
- 缺少作者或日期时的错误填充率。

还要建立跨域名测试集：训练集完全没有出现过这些域名。实际部署通常会遇到新网站和新模板，这种评估比从同一站点随机抽几页更能反映泛化能力。

模型阈值应根据业务成本来选。漏掉正文和把导航、广告混进正文的代价通常不同；错误地编造作者或日期也可能比返回空值更糟。对低置信度页面，应允许返回部分字段或要求上游人工复核，而不是强制输出完整文章。

### 5. 从 sklearn 模型到几十 KB 的运行时

训练完成后，部署端不应该为了预测一个标题候选而加载完整 Python ML 环境。Webxtract 的公开实现展示了这一层的做法：把树结构展平为紧凑数组，保存特征索引、分裂阈值、左右子节点跳转和叶节点值；在打包时使用较小的数据类型和量化表示。JavaScript 运行时只需要解析这些数组并执行阈值比较，不需要 scikit-learn。

仓库中的 GBDT 打包代码可参考 [gbdt.py](https://github.com/taehnkim/webxtract/blob/main/eng_universe/extraction/v2/gbdt.py)，推理二进制解析可以参考 [compact-core.js](https://github.com/taehnkim/webxtract/blob/main/packages/dom-extractor/src/compact-core.js)，端到端调用逻辑则在 [engine.js](https://github.com/taehnkim/webxtract/blob/main/packages/dom-extractor/src/engine.js)。这些文件足以研究模型如何进入无依赖的 JavaScript 运行时，但项目没有公开从标注数据训练 Tiny v9 并生成最终权重的完整脚本。要完全复现相同字节的 tiny.bin，还需要自行实现与其二进制格式匹配的导出器，并拥有相应训练数据。

## 2026 年下半年出现的专用小模型

下面按公开发布或论文日期整理 2026 年 7 月至 12 月 22 日出现的项目。它们的“大小”并不是同一个度量：有些报告参数量，有些报告量化下载文件大小，还有一些只公布运行时 SRAM 或推理速度。表中保留原始单位，不把参数量、文件体积和内存占用混为一谈。

### TinyML：模型可以小到几 KB

| 发布日期 | 项目 | 任务 | 公开规模与部署 | 证据与限制 |
| --- | --- | --- | --- | --- |
| 7 月 22 日 | [DrongoNet](https://arxiv.org/abs/2607.19721) | 热带鸟类声音活动检测 | Micro 只有 919 个参数、INT8 文件约 6.26 KB；面向 Cortex-M4 级微控制器 | 学术预印本；模型判断 3 秒音频片段是否有鸟鸣，需按当地声学环境重新训练 |
| 10 月 13 日 | [SEA-Net](https://arxiv.org/abs/2610.17939) | 可解释时间序列分类 | 两个变体约 41K / 62K 参数 | arXiv 预印本；除类别外还输出重要时间区间，结果来自论文实验 |
| 10 月 1 日 | [TinySimpleNet](https://doi.org/10.1109/vlsi-soc70418.2026.11740580) | 工业无监督异常检测 | 在 STM32N6 上约 2.2 MB SRAM、18 FPS | IEEE/IFIP 会议论文；2.2 MB 是 SRAM 占用，不是模型权重文件大小 |
| 12 月 12 日 | [microHAR](https://arxiv.org/html/2612.19694) | 手机和手表人体活动识别 | Lite-2F 约 3.5K 参数、84K MACs | 学术预印本；作者在 UCI HAR 上报告五个随机种子的平均加权 F1 为 0.9469 |
| 12 月 10 日 | [H2-DETR](https://github.com/Intellindust-AI-Lab/H2-DETR) | 实时目标检测与小目标检测 | S 型号约 10M 参数；COCO AP 53.1，T4 上 5.20 ms | 官方仓库给出 TensorRT 10.6、FP16、batch=1 测量条件；使用额外 Objects365 数据的权重受发布限制 |

这里最值得注意的是 DrongoNet 和 microHAR。它们不试图理解任意音频或任意文本，只对预先定义的传感器输入做分类。DrongoNet 的输入是短音频窗口，输出是“是否存在鸟鸣”；microHAR 的输入是手机或手表的传感器序列，输出是活动类别。只要输入和标签稳定，几千参数的模型就可能足以解决问题。

### 端侧语言、文档与视觉模型

| 发布日期 | 项目 | 任务 | 公开规模与部署 | 证据与限制 |
| --- | --- | --- | --- | --- |
| 8 月 2 日 | [Opt.Gear-1M](https://huggingface.co/OptGear/Opt.Gear-1M) | 微控制器上的自然语言命令理解 | 约 1M 参数；STM32 Cortex-M7 上报告 20 tokens/s | 作者称其面向短命令到结构化板级控制意图，不是通用聊天机器人；实际 MCU 测量见[项目说明](https://opt-ai.kr/optgear/blog/introducing-opt-gear-1m.html) |
| 10 月 19 日 | [Indra OCR 1.1](https://huggingface.co/datalab-to/indra-ocr) | OCR 与版面读取 | 核心 OCR 模型约 1M 参数，默认完整流程约 7M 参数；作者报告 CPU 约 44 页/秒 | 作者博客称支持 80 多种语言，手写识别能力仍有限；[发布说明](https://www.datalab.to/blog/indra-ocr-1-1) |
| 11 月 6 日 | [Mirage](https://cactuscompute.com/blog/mirage) | 视觉感知、OCR、检测、分割与结构化决策 | 51.3M 参数，2-bit 量化文件约 22 MB | Cactus 报告 Galaxy S26 NPU 约 74 ms、CPU 约 107 ms；这是厂商测量，OCR 目前只报告 Latin 脚本 |
| 11 月 23 日 | [OCRia-nano-1](https://huggingface.co/llamaindex/OCRia-nano-1) | 文档 OCR、表格重建和页面布局解析 | 8.1M 参数；单 CPU 核心约 426 ms/页 | LlamaIndex 报告 16 CPU workers 下约 27.8 页/秒；属于作者公开的产品 benchmark |
| 11 月 23 日 | [Ivonnet-0.8B](https://huggingface.co/illuin/Ivonnet-0.8B) | 文档理解与选项决策 | 0.8B 参数；同系列另有 IVE-4B | 不是自由文本生成：给定上下文、问题和最多 255 个选项，单次前向计算输出选项概率；[发布文章](https://huggingface.co/blog/QuentinJG/ive-release) |
| 12 月 3 日 | [QVAC VisionPsy2](https://qvac.tether.io/blog/on-device-vision-ai-visionpsy2) | 手机端视觉问答、图表和文档理解 | 490M 与 850M 两种参数规模，支持 GGUF 和端侧运行 | QVAC 报告其 26 个视觉 benchmark 的分数；这些是团队自测，不等于独立复测 |
| 9 月 24 日 | [GLiNER-2.5-Decide](https://fastino.ai/blog/gliner-2-5-decide-open-weight-decision-model) | schema 驱动分类、路由、关系与规则判断 | 340M 参数；可在 CPU 本地运行 | Apache 2.0；厂商公布的 17 个数据集平均分属于内部 benchmark，不应视为独立排行榜结论 |
| 10 月 6 日 | [Vela 2.0](https://vllm-sr.ai/blog/vela-2-0-open-foundation-routing-models/) | 请求路由、安全检查、PII 与文本区间判断 | 最小版本 307M，另有 756M 等规格；支持 CPU / ONNX 部署 | Apache 2.0 权重，但 0.3B tokenizer 带有 Gemma 使用条款；需按模型卡核对完整许可范围 |

这里出现了两条有意思的模型路线。Indra 和 OCRia-nano 将任务限定在文档读取：前者强调极低延迟的 OCR 与行级布局，后者更强调文本、表格和页面结构。Mirage 则将物体、文本、分割掩码和空间关系压缩为结构化视觉结果，让下游应用可以直接处理坐标和对象关系，而不必解析一段自由形式的描述。

GLiNER-2.5-Decide、Vela 和 Ivonnet 则把模型从“生成一段答案”改成“对一个明确问题作出选择”。这类模型适合分类、路由、审核队列选择和有限选项判断。它们的输出可以被业务代码直接消费，但概率是否校准、跨业务域是否稳健，仍需要在目标数据上验证。

### 语音模型：从数百 MB 到个位数 MB

| 发布日期 | 项目 | 任务 | 公开规模与部署 | 证据与限制 |
| --- | --- | --- | --- | --- |
| 10 月 2 日 | [Whistle](https://cactuscompute.com/blog/whistle) | 语音转文字 | 下载文件 16.9 MB；支持 7 种欧洲语言，CPU 推理 | Cactus 公布了多个公开测试集的 WER，但并非每个数据集都优于 Whisper Base |
| 10 月 22 日 | [Phonon-2.5](https://www.fermionresearch.com/research/phonon-2-5/) | 多语言语音识别 | 156 MB 下载文件，支持 25 种语言 | Fermion 报告 FLEURS 平均 WER 11.71%；这是厂商评估 |
| 12 月 10 日 | [QVAC TranscribePsy2](https://huggingface.co/blog/qvac/transcribepsy2) | 手机端多语言语音识别 | 254M 参数支持 8 种语言；627M 参数支持 25 种语言 | 提供 GGUF 等端侧构建；旧 iPhone 飞行模式下的速度来自 QVAC 演示 |
| 12 月 11 日 | [Phonon Nano](https://www.fermionresearch.com/research/phonon-nano/) | 英语语音识别 | 下载文件约 8.4 MB | Fermion 在 7 个公开英语测试集上报告平均 WER 14.59%；需注意这是作者自己的统一评估 |
| 12 月 15 日 | [Gradium Phonon TTS](https://gradium.ai/blog/phonon-gets-smaller-dec-2026) | 文本转语音 | 4.5M 参数、约 11.5 MB 下载；另有 6.8M 和 13M 版本 | 4.5M 提供内置音色，较大版本支持自定义或克隆音色；iPhone 16 Pro 的速度来自厂商测试 |

Phonon Nano 与 Whistle 的文件大小比传统语音模型小很多，但它们的能力边界也更窄：Phonon Nano 针对英语，Whistle 覆盖七种语言。Phonon-2.5 和 TranscribePsy2 则保留更广的语言覆盖，代价是更大的参数量或文件体积。不能只看模型文件大小就判断哪一个更适合产品；语言覆盖、噪声、口音、词汇偏置、标点和时间戳都需要单独评估。

Gradium 的 Phonon TTS 也说明专用模型不只存在于分类任务。一个只有几百万参数的语音合成模型，可以把目标限定在给定文本到语音波形的映射，再针对音色和推理速度做优化。这里的 4.5M 是参数量，11.5 MB 是下载文件大小，两者不是同一个指标。

## 这些项目背后的共同设计模式

把这些发布放在一起看，可以归纳出几种稳定的工程取舍。

**一是把任务定义收窄到一个可验证的输出。** Webxtract 选择标题、日期、作者和正文区块；DrongoNet 只判断音频里有没有鸟鸣；Indra 只做 OCR；Vela 只处理路由、安全与文本区间。目标越清晰，训练标签和评估方法就越容易定义。

**二是让确定性程序承担结构处理。** Webxtract 不让模型负责解析 HTML 树、清除所有页面噪声并生成最终 JSON。解析器先提供候选和结构特征，模型做局部判断，程序负责排序、规范化和缺失值处理。TinyML 项目也常把信号预处理、窗口切分和阈值判断放在模型外部。

**三是让模型规模服从运行环境。** 几 KB 模型面向 MCU；十几 MB 模型面向手机、浏览器或轻量 CPU；数百 MB 的专用模型可以提供更高的识别能力或更多语言。真正影响部署的不只是参数量，还包括激活内存、KV cache、算子支持、量化精度、预处理开销和运行时依赖。

**四是为不确定性设计退出路径。** 缺失作者就输出空列表，日期不可靠就返回 null，分类分数低时进入复核队列，设备无法处理某种输入时再交给更大的模型。让小模型学会“不要猜”，往往比再增加一层网络更重要。

## 如何判断一个任务是否适合训练 Tiny Specialist Model

以下条件越多，越值得先尝试传统机器学习或小型专用模型：

| 判断条件 | 更适合的模型路线 |
| --- | --- |
| 输出是固定类别、有限选项或少量结构化字段 | GBDT、线性模型、轻量 encoder |
| 输入可拆成候选项、区块、窗口或数值特征 | GBDT、排序模型、轻量 CNN |
| 任务有稳定标签，且可以构建覆盖真实边界情况的数据集 | 监督学习或知识蒸馏 |
| 必须在浏览器、手机、CPU 或 MCU 离线运行 | 量化模型、TinyML、专用小模型 |
| 任务要求开放式综合、长文推理或处理未定义的新问题 | 通用 LLM 或更大模型，必要时级联 |

一个常见架构是“小模型优先、复杂情况升级”：本地模型先做分类、过滤、候选排序或结构化抽取；模型分数低、字段冲突或遇到未覆盖语言时，再调用较大的模型或人工复核。对于大量重复、规则明确的请求，这样的分层可能比每次都调用大模型更经济，也更容易控制数据流和隐私边界。

<figure>
  <img src="/diagrams/tiny-model-training-flow.svg" alt="轻量专用模型训练流程图：样本与标注、特征构建、按域名切分、训练多个任务头、质量门禁、量化部署和错误样本回流" loading="lazy" />
  <figcaption>图 2：从任务标注到端侧部署的训练闭环。<a href="/diagrams/tiny-model-training-flow.html">查看完整训练流程图</a></figcaption>
</figure>

## 复现时最容易踩的坑

随机切分网页而不是按域名切分，会产生严重的数据泄漏；只标注有作者和发布日期的文章，会让模型在缺失字段上产生虚假输出；只看平均准确率，会掩盖非文章页误判和低频站点的失败；只测模型前向时间，会忽略 HTML 解析、特征提取和输出重建成本。

还要注意版本数字的一致性。Webxtract 主仓库中的早期说明以 Tiny v8、7 个森林和约 29.5 KB 权重描述模型；当前 Tiny v9 的 Python 推理解析器则读取 10 组森林，Python 包说明使用约 33.9 KB 权重。作者没有公开完整训练流水线和数据集，因此不能从 README 的某一段数字反推整个模型版本的训练配置。部署前应以实际安装的包版本、对应权重文件和测试集为准。

最后，专用模型并不天然比 LLM 更准确。它只是在目标任务、训练数据和部署约束匹配时，更容易实现低延迟、低成本和离线运行。对超出训练分布的页面、语言、设备或视觉场景，模型依然可能失败。上线前需要自己的域外测试、错误样本回流和版本回归，不能把发布方 benchmark 当作生产保证。

## 结语

Webxtract 展示了一条很实用的路线：把网页理解拆成结构解析、候选生成、特征工程、专用排序和确定性重建，再把训练好的树模型压缩到可在普通 CPU 上运行的体积。2026 年下半年出现的 DrongoNet、Indra、OCRia-nano、Mirage、Phonon Nano、VisionPsy2、Vela 等项目，则分别把同一思路带到传感器、文档、视觉、语音和业务决策领域。

值得复制的不是“把模型做得越小越好”，而是先把任务边界定义清楚，再让最简单、能通过真实测试的模型承担它。对很多工程工作流来说，一个可以在本地运行、输出可验证结果并且知道何时弃权的专用模型，已经足够有用。

## 参考资料

- [Webxtract 项目主页](https://webxtract.taekim.dev/)
- [Webxtract GitHub 源码](https://github.com/taehnkim/webxtract)
- [Webxtract npm 包](https://www.npmjs.com/package/webxtract)
- [作者在 Hacker News 的发布说明](https://news.ycombinator.com/item?id=50994974)
- [Tae Kim 在 X 上的发布动态](https://x.com/taehkimmm)
- [DrongoNet 论文](https://arxiv.org/abs/2607.19721)
- [TinySimpleNet 论文](https://doi.org/10.1109/vlsi-soc70418.2026.11740580)
- [microHAR 论文](https://arxiv.org/html/2612.19694)
- [Opt.Gear-1M 技术说明](https://opt-ai.kr/optgear/blog/introducing-opt-gear-1m.html)
- [Indra OCR 1.1](https://www.datalab.to/blog/indra-ocr-1-1)
- [OCRia-nano-1](https://huggingface.co/llamaindex/OCRia-nano-1)
- [Mirage](https://cactuscompute.com/blog/mirage)
- [GLiNER-2.5-Decide](https://fastino.ai/blog/gliner-2-5-decide-open-weight-decision-model)
- [Vela 2.0](https://vllm-sr.ai/blog/vela-2-0-open-foundation-routing-models/)
- [QVAC VisionPsy2](https://qvac.tether.io/blog/on-device-vision-ai-visionpsy2)
- [Phonon Nano](https://www.fermionresearch.com/research/phonon-nano/)
- [Gradium Phonon TTS](https://gradium.ai/blog/phonon-gets-smaller-dec-2026)
