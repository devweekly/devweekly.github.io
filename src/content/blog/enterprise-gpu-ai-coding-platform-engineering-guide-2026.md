---
author: W
featured: false
draft: false
description: 面向 2000 名开发者的 AI Coding 平台设计。更新至 2026-12-15，覆盖 B300、GB300 NVL72、Rubin、AMD Instinct，开源模型、vLLM/SGLang、Agentic Inference、GPU 租赁价格、容量测算和生产治理。
pubDatetime: 2026-12-15T00:00:00Z
title: 企业级 GPU AI Coding 平台：从 B300 集群部署到推理与 Agent 工程
tags:
  - GPU
  - NVIDIA
  - B300
  - GB300
  - AMD
  - Ascend
  - vLLM
  - SGLang
  - LLM
  - inference
  - coding-agent
  - architecture
---

# 企业级 GPU AI Coding 平台：从 B300 集群部署到推理与 Agent 工程

**资料更新日期：2026 年 12 月 15 日。** 本文讨论的对象是一个约 2000 名开发者使用的企业 AI Coding 平台。它不是单纯的 GPU 集群，也不是把一个开源模型挂成 OpenAI 兼容 API 就算完成。

这类平台至少有三件事要一起做好：模型回答要足以完成真实代码任务；推理服务要能在目标并发和延迟要求下稳定运行；Agent 还要能安全地读仓库、执行命令、修改代码、运行测试并留下可审计的结果。

硬件规格、模型版本和公开租赁报价变化很快。文中的产品数据尽量引用厂商页面，市场价格注明采样日期和地域；模型榜单和厂商 benchmark 不作为采购容量承诺。最终节点数量必须由企业自己的 Agent Trace 和压测结果确定。

## 先把平台边界划清楚

GPU 推理服务和 Coding Agent Runtime 不是同一个系统。推理服务管理模型权重、GPU、KV Cache、批处理和请求调度；Agent Runtime 管理任务状态、上下文、工具调用、代码工作区和任务验证。把两者混成一个“大模型服务”，往往会让 GPU 节点承担不该承担的工作，也让代码执行权限和模型 API 权限纠缠在一起。

典型请求经过以下组件：

![AI Coding Workbench 的 Agent Runtime、Model Gateway 与 GPU 推理数据面](/diagrams/enterprise-gpu-ai-coding-platform/02-agentic-inference-topology.svg)

独立 HTML 图解：[Agentic Inference 拓扑](/diagrams/enterprise-gpu-ai-coding-platform/02-agentic-inference-topology.html)。这张图只展开模型请求路径；工具执行的授权和返回流程见后文时序图。

Workbench 和 Agent Runtime、数据库、队列、Tool Broker、Sandbox、CI Worker 都可以运行在普通 CPU 节点上。GPU 节点只承担模型推理。Agent 等待测试、构建、用户确认或外部工具返回时，不应该占着 GPU 推理槽位；请求结束后，Session 状态保存在持久化存储中，下一轮模型调用再提交新的推理请求。

建议从一开始就分成四个资源池：

| 资源池 | 主要组件 | 主要扩容指标 |
| --- | --- | --- |
| Workbench 控制面 | SSO、项目/仓库授权、Session API、Agent Orchestrator、队列、状态数据库 | 活跃 Session、请求速率、队列长度、状态恢复时间 |
| 推理数据面 | Model Gateway、模型 Router、vLLM/SGLang/Dynamo、GPU Worker | 输入/输出 Token Goodput、TTFT、TPOT、KV Cache、GPU HBM |
| Agent 执行面 | Tool Broker、MCP Gateway、Git Worktree、容器/微 VM Sandbox、测试与构建 Worker | 并发任务、CPU/内存/磁盘、执行时间、测试队列 |
| 可观测与治理 | OpenTelemetry、日志、指标、审计、FinOps、模型评估 | Trace 覆盖率、成本归因完整度、告警和审计保留 |

模型可以自托管，也可以调用 Bedrock、Microsoft Foundry 或其他托管 API。统一 Gateway 的职责是统一鉴权、模型版本、配额、数据分类、流量路由和成本归因，不是把各家模型的能力差异隐藏掉。模型能力、Tool Calling 行为、上下文窗口和数据处理条款都应该在路由策略里明确表达。

## GPU 选型：不要把 GPU、服务器和机架混成一种单位

采购清单里出现“8 张 B300”，并不能说明这 8 张卡所在节点的网络、NVLink、CPU、存储和功耗配置。单卡显存、8-GPU 节点总显存、机架级 NVLink 域和跨机架网络是不同层级。

![GPU 服务器节点、GB300 NVL72 机架和多机架 RDMA 集群的互联层级](/diagrams/enterprise-gpu-ai-coding-platform/01-gpu-hardware-domains.svg)

独立 HTML 图解：[GPU Hardware Domains](/diagrams/enterprise-gpu-ai-coding-platform/01-gpu-hardware-domains.html)。

| 层级 | 代表产品 | 互联边界 | 常见用途 |
| --- | --- | --- | --- |
| 加速器 | B300、B200、H200、MI355X | 单 GPU HBM 和芯片内计算 | 单模型推理、并行切分的基本单元 |
| 8-GPU 节点 | HGX/DGX B300、HGX B200 | 节点内 NVLink/NVSwitch；节点外 RDMA | 大多数单节点推理 POC 和模型副本 |
| Rack-scale | GB300 NVL72 | 72-GPU NVLink scale-up 域 | 超大 MoE、Expert Parallelism、高通信负载 |
| 多节点/多机架集群 | 多台 HGX/DGX 或多个 NVL72 | InfiniBand 或 RoCE scale-out fabric | 多副本扩容、多节点 TP/EP 和高可用 |

### Blackwell：当前可采购和部署的主力代际

NVIDIA 官方 HGX 规格把 B300 和 B200 都列为 8-GPU SXM 平台。B300 节点总 GPU Memory 为 2.1 TB，B200 为 1.4 TB；两者均采用第五代 NVLink，单 GPU-to-GPU 带宽标称 1.8 TB/s，8-GPU 节点聚合 NVLink 带宽为 14.4 TB/s。这里的聚合数字不是单卡带宽，也不是外部网络吞吐。厂商规格页注明 B300/B200 系统已经出货。  
资料：[NVIDIA HGX Platform](https://www.nvidia.com/en-us/data-center/hgx/)、[NVIDIA DGX B300](https://www.nvidia.com/en-us/data-center/dgx-b300/)。

DGX B300 是一个具体的整机实现：8 张 Blackwell Ultra SXM GPU、总计 2.1 TB GPU Memory、14.4 TB/s 聚合 NVLink 带宽、8 个 ConnectX-8 网络端口，网络端口最高可达 800 Gb/s，整机功耗约 14 kW，机箱为 10U。DGX 的配置不等于所有 OEM 的 HGX B300 BOM；采购时仍要核对 CPU、NIC、DPU、NVMe、固件、功耗和散热配置。  
资料：[NVIDIA DGX B300 技术规格](https://www.nvidia.com/en-us/data-center/dgx-b300/)。

AWS 的 P6-B300.48xlarge 则提供了一个可租用的云端 8-GPU 规格：8 张 B300、2,144 GB GPU Memory、192 vCPU、4 TiB 系统内存、6.4 Tbps 网络和 8 块本地 3.84 TB NVMe。P6-B200.48xlarge 是 8 张 B200、1,432 GB GPU Memory、3.2 Tbps 网络。注意这是 EC2 实例 SKU 的规格，不应和 GB300 NVL72 机架直接比较。  
资料：[AWS Accelerated Computing Instances](https://aws.amazon.com/ec2/instance-types/accelerated-computing/)。

### GB300 NVL72：不是 72 张普通 GPU 拼在一起

GB300 NVL72 将 72 张 Blackwell Ultra GPU 和 36 颗 Grace CPU 集成在一个机架级系统内。NVIDIA 公布的规格包括 130 TB/s NVLink 带宽、20 TB GPU Memory、17 TB CPU Memory，总计 37 TB fast memory。机架内部的 72 张 GPU 构成 scale-up 域；多个 NVL72 之间仍然需要外部网络。  
资料：[NVIDIA GB300 NVL72](https://www.nvidia.com/en-us/data-center/gb300-nvl72/)。

NVL72 适合模型本身需要大量 GPU 间通信的场景，例如大型 MoE 的 Expert Parallelism。若模型已经能在一台 8-GPU 节点上提供满足 SLO 的吞吐，NVL72 的机架互联不一定能转换成更低的单位任务成本。它还有液冷、CDU、供配电、管路、泄漏检测、机房承重和现场维护要求。没有相应设施能力，不应只因为 72-GPU NVLink 域很吸引人就直接采购。

### 下一代：Vera Rubin 和 AMD Instinct

NVIDIA HGX Rubin NVL8 已进入厂商所说的量产爬坡和系统出货阶段。当前 HGX 页面列出的 Rubin GPU 单卡规格为 288 GB HBM4、22 TB/s HBM 带宽、3.6 TB/s 第六代 NVLink；8-GPU HGX Vera Rubin NVL8 配置为 2.3 TB HBM4 和 176 TB/s HBM 带宽，NVLink Switch 带宽 28.8 TB/s。页面中的代际性能比较是 NVIDIA 指定模型、上下文和 SLO 下的厂商数据，不能直接外推为企业实际 Coding 吞吐。  
资料：[NVIDIA HGX Platform / Rubin](https://www.nvidia.com/en-us/data-center/hgx/)、[Inside NVIDIA Rubin Architecture](https://developer.nvidia.com/blog/inside-nvidia-rubin-gpu-architecture-powering-the-era-of-agentic-ai/)。

AMD Instinct MI355X 提供 288 GB HBM3E、8 TB/s 内存带宽，典型板卡功耗 1,400 W，支持 MXFP4/MXFP6 等数据格式。AMD MI455X 于 2026 年 7 月发布，采用 CDNA 5，定位于 Helios rack-scale 平台。它们值得进入候选池，但选型不能只比较显存和峰值 PFLOPS：还要核实目标模型、ROCm 版本、算子覆盖、vLLM/SGLang 后端、通信库、OEM 供货和运维团队经验。  
资料：[AMD Instinct MI355X](https://www.amd.com/en/products/accelerators/instinct/mi350/mi355x.html)、[AMD Instinct MI455X](https://www.amd.com/en/products/accelerators/instinct/mi400/mi455x.html)。

因此，当前采购可以先比较 HGX/DGX B300、B200 和 H200；有足够大规模 MoE 负载与液冷设施时再评估 GB300 NVL72。Rubin、MI455X 应作为下一轮硬件路线评估，不要把厂商宣布的出货等同于目标云 Region 已经有连续多节点容量。

## 集群工程：互联、存储和调度比“有多少张卡”更重要

### 计算网络

GPU 集群至少要把网络分成三类：

- **Compute Fabric**：承载 NCCL 集合通信、Tensor Parallel、Expert Parallel 和 KV Cache 传输。常见选择是 InfiniBand，或经过完整调优的 RoCE。
- **Storage Fabric**：读取模型权重、数据集和检查点，避免模型启动或权重分发干扰 GPU 计算网络。
- **Management / OOB**：BMC、交换机管理、节点 provisioning、故障诊断和带外维护。

RoCE 并不是“网卡支持就可以用”。PFC、ECN、队列、交换机缓冲、路由、NIC 固件和主机驱动要按同一拓扑验收。InfiniBand 也要检查 Subnet Manager、端口健康、路由和链路错误。节点内 NVLink 和节点间 RDMA 是两条不同的通信路径；不能用单节点 NCCL 结果代替多节点测试。

一个常见采购陷阱是只看 NIC 标称速率，却没有确认 NIC 与 GPU 的 PCIe/NUMA 亲和关系、是否支持 GPUDirect RDMA、交换机 oversubscription、实际可用 rail 数和布线方案。交付时应拿到 GPU/NIC/NVMe 拓扑图，并跑单 GPU、8-GPU P2P、单节点 NCCL、多节点 NCCL 和故障链路测试。

### 拓扑感知调度

Kubernetes 能分配 GPU 资源，但普通的 GPU 资源请求不等于拓扑感知调度。一个 8 卡 TP 组应该尽量放在同一 NVLink 域；跨节点 EP 组则要知道哪些 GPU/NIC/交换机路径更近。调度器如果把工作负载拆散，GPU 可能在等待网络而不是计算。

NVIDIA Topograph 的做法是持续发现集群中的 GPU 和 Fabric 拓扑，并把拓扑信息提供给 Kubernetes 或 Slurm 调度。无论是否使用 Topograph，都应把拓扑、Gang Scheduling、节点池标签和故障域纳入调度设计。  
资料：[NVIDIA Topograph：Topology-Aware Workload Scheduling](https://developer.nvidia.com/blog/topology-aware-workload-scheduling-with-nvidia-topograph/)。

### 模型制品和冷启动

模型文件从数百 GB 到 TB 级并不罕见。扩容时如果所有节点同时从对象存储下载模型，启动时间可能比 Pod 调度时间长得多。建议采用分层缓存：

| 层 | 存放内容 | 要解决的问题 |
| --- | --- | --- |
| 对象存储 | 原始权重、Tokenizer、配置、评估结果 | 版本、权限、校验和、长期保存 |
| 共享高性能文件系统 | 节点启动时的权重读取、分发缓存 | 并行读和多节点启动风暴 |
| 本地 NVMe | 热模型、编译缓存、临时权重分片 | 减少重复下载和冷启动 |
| 元数据数据库 | 模型版本、来源、许可、镜像、运行参数 | 可追溯、回滚和审计 |

生产模型制品应固定版本和 SHA-256，记录模型来源、许可证、Tokenizer、量化方法、运行引擎版本和评估结果。不要让生产 Deployment 直接追随 Hugging Face 的可变 main 分支。

## 开源模型：2026 年 12 月值得实际验证的候选

下面列的是近期对 Coding/Agent 平台有代表性的开放权重候选，不是排行榜。模型发布时的 Benchmark 通常使用指定 Harness、Prompt、工具和参数；企业实际结果可能不同。尤其要分清楚：**开放权重不等于 OSI 意义上的开源，也不代表许可证都能按 Apache-2.0 或 MIT 使用。**

| 模型 | 公开规格/特点 | 当前适合的评估方向 | 自托管注意事项 |
| --- | --- | --- | --- |
| Kimi K3.1 Pro | MoE；2.8T 总参数、104B 激活参数；1M Context；896 个 Experts；MXFP4 权重、MXFP8 激活；文本和图像输入 | 大型代码仓库、长任务、多步 Agent、复杂重构 | 资源需求很高；不能只按 104B 激活参数估算显存。模型使用自定义许可证；商业部署和 MaaS 相关条款要先做法律审查 |
| Amazon Ergo-1.0 | MoE；1.1T 总参数、55B 激活参数；1M Context；面向 Agentic Coding 和专业工作 | 长时间运行的代码与专业工作流；与 Bedrock 托管服务做同任务比较 | 权重已开放下载，但使用 Amazon Ergo Open-Weights License 和 Acceptable Use Policy，不是 Apache/MIT。Bedrock 托管价为每百万输入 Token $1、输出 Token $3，属于托管 API 价格，不是自托管成本 |
| DeepSeek-V4.1-Flash-1214 | 12 月 14 日更新；Hugging Face 模型卡显示 763B 参数；1M Context；MIT License；支持图像输入 | 轻量化部署方案是否能完成真实 Coding Agent 任务、长上下文与 KV Cache 压缩 | 官方更新报告 Terminal-Bench 4.1 为 61.1，使用 Claude Code Harness；这是厂商报告的结果，不应和其他 Harness 的数字直接排排名 |
| Qwen4-35B-A3B | 多模态 MoE；约 35B 主干参数、约 3.8B 激活参数，另有约 20.5B PLE 参数；1M Context；Apache-2.0 | 代码解释、分类、摘要、子 Agent、低成本任务池 | 参数规模较易试验，但是否适合独立完成复杂改码任务，需要用仓库级任务集验证 |
| GLM-5.4 | 官方公布 Coding 能力和产品/API 计划 | 可作为托管模型质量对照 | 截至本文日期，官方页面仍表示权重待完成安全处理后开放；目前不应把它列入可下载自托管模型清单 |

模型来源：[Kimi K3.1 Pro Model Card](https://huggingface.co/moonshotai/Kimi-K3.1-Pro)、[Kimi K3.1 Pro License](https://huggingface.co/moonshotai/Kimi-K3.1-Pro/blob/main/LICENSE)、[Amazon Ergo-1.0 Model Card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html)、[Amazon Ergo License FAQ](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0-license.html)、[DeepSeek-V4.1-Flash-1214](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214)、[DeepSeek 12 月 14 日更新记录](https://api-docs.deepseek.com/updates/)、[Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)、[Qwen4 发布说明](https://huggingface.co/blog/qwen4)、[GLM-5.4 官方说明](https://z.ai/blog/glm-5.4)。

### 怎么组合模型

对于 2000 人平台，不需要所有请求都跑同一个最大模型。更合理的起点是按任务质量和成本设几个池：

| 池 | 典型任务 | 候选模型方向 |
| --- | --- | --- |
| 主力 Coding | 多文件修改、Bug 修复、测试驱动改码、跨模块理解 | Kimi K3.1 Pro、Amazon Ergo、DeepSeek V4.1 Flash 等，通过真实任务集筛选 |
| 快速/低成本 | 代码解释、摘要、简单转换、分类和子 Agent | Qwen4-35B-A3B 等较小模型 |
| 托管质量基线 | 最难任务、质量兜底、对比自托管模型 | 当前企业可用的前沿托管模型 |
| 专项任务 | Embedding、Reranker、Guard、代码补全 | 单独评估专用模型，不与 Agent 主模型混为一谈 |

模型池的数量不宜过多。每多一个模型就多一套权重、镜像、引擎参数、质量评估、容量池和故障处理。先选一个自托管主力和一个托管基线，再按测量结果决定是否增加轻量模型。选择标准是成功任务率、测试通过率、人工修正量、Tool Call 正确率、延迟和成本，而不是单一榜单分数。

![模型请求先经过数据分类、区域和许可证策略，再选择自托管、轻量或高能力模型池](/diagrams/enterprise-gpu-ai-coding-platform/05-model-routing-policy.svg)

独立 HTML 图解：[Model Routing Policy](/diagrams/enterprise-gpu-ai-coding-platform/05-model-routing-policy.html)。容量不足时的托管回退也必须重新通过数据策略检查，不能把路由兜底当成绕过数据边界的通道。

## 推理栈：先把一个引擎跑稳，再考虑拆分服务

截至 2026 年 12 月 15 日，可作为当前版本基线的开源推理引擎包括：

| 项目 | 最新可核实版本 | 适用方向 | 选择建议 |
| --- | --- | --- | --- |
| vLLM | v0.35.0（2026-12-08） | 通用 LLM Serving、连续批处理、Paged KV Cache、多模型支持 | 适合作为第一个通用基线；版本升级要看目标模型与 GPU 后端 |
| SGLang | v1.0.0（2026-12-04） | RadixAttention、Prefix Cache、结构化输出和高性能 Serving | 如果模型的官方部署配方、缓存和 MoE 路径更成熟，可作为主引擎 |
| TensorRT-LLM | 持续更新 | NVIDIA GPU 专项优化、低层 Kernel 与量化路径 | 只有在目标模型上测出明确收益，且团队能承担构建和升级成本时再引入 |
| NVIDIA Dynamo | 分布式推理编排与路由层 | KV-aware routing、Prefill/Decode 分离、跨引擎的推理编排 | 不必在单节点 POC 阶段就上；当多池调度和 KV Cache 复用成为瓶颈时再评估 |

版本来源：[vLLM Releases](https://github.com/vllm-project/vllm/releases)、[SGLang Releases](https://github.com/sgl-project/sglang/releases)、[NVIDIA Dynamo Documentation](https://docs.nvidia.com/dynamo/latest/)。

### KV Cache 和 Agent 上下文复用

Coding Agent 与普通聊天有一个明显区别：一次任务可能连续调用模型很多次，每次都带上 System Prompt、工具定义、历史对话、代码片段和上一次工具结果。上下文不断增长，重复前缀也很多。Agent 的吞吐问题不只是模型每秒能生成多少 Token，还包括 KV Cache 能不能复用、请求有没有被路由到持有缓存的 Worker。

![Model Gateway、请求路由、Prefill/Decode Worker 与 KV Cache 的推理拓扑](/diagrams/enterprise-gpu-ai-coding-platform/02-agentic-inference-topology.svg)

独立 HTML 图解：[Agentic Inference Topology](/diagrams/enterprise-gpu-ai-coding-platform/02-agentic-inference-topology.html)。

NVIDIA Dynamo 的 Agentic Inference 优化包括 KV-aware routing、Prefix/Context Cache 管理，以及 GPU、CPU、NVMe、远端存储之间的缓存层级。对平台而言，先保证 Session 路由稳定和 Prefix Cache 可观测，再测试更复杂的缓存层级。缓存命中必须与质量、租户隔离和数据保留策略一起验证，不能为了命中率共享不该跨租户共享的上下文。  
资料：[Full-Stack Optimizations for Agentic Inference with NVIDIA Dynamo](https://developer.nvidia.com/blog/full-stack-optimizations-for-agentic-inference-with-nvidia-dynamo)。

### Prefill/Decode 分离不是默认架构

Prefill 处理整个输入上下文，通常更偏计算；Decode 逐 Token 生成，通常更受显存带宽和 KV Cache 影响。流量中长 Prompt 与短输出很多，或长输出与短 Prompt 很多时，把 Prefill 和 Decode 分配到不同 GPU 池，可能提高资源利用率。

但分离后要把 KV Cache 从 Prefill Worker 传给 Decode Worker，通常依赖高速网络和 NIXL/RDMA。它增加了调度、网络、故障恢复和容量规划复杂度。短上下文、小模型、低并发或 KV 传输成本较高时，单一 Worker 池可能更好。应先测出 Prefill/Decode 的资源不平衡，再决定是否做 disaggregation。  
资料：[NVIDIA Dynamo Disaggregation](https://docs.nvidia.com/dynamo/dev/knowledge-base/modular-components/backends/disaggregation)、[NVIDIA Inference Transfer Library](https://developer.nvidia.com/blog/enhancing-distributed-inference-performance-with-the-nvidia-inference-transfer-library/)。

多模态 Coding 场景还会增加图像编码阶段。NVIDIA Dynamo 的 Encode-Prefill-Decode 分离可以把视觉编码独立出来，但公开性能提升来自特定的图像负载、模型和输出长度，不能直接当作所有多模态请求的固定收益。  
资料：[When to Use Encode-Prefill-Decode Disaggregation](https://developer.nvidia.com/blog/when-to-use-encode-prefill-decode-disaggregation-to-accelerate-multimodal-model-serving/)。

### 量化和并行怎么选

- **BF16**：保留为质量基线，先确认模型能否在目标 GPU 规模运行。
- **FP8**：通常是较容易进入生产评估的压缩路径，但要检查模型是否提供对应权重、算子和校准方案。
- **FP4/NVFP4/MXFP4**：可以显著降低权重占用并提升特定硬件上的吞吐，但不同模型的量化训练、激活精度、Kernel 和质量损失差异很大。不能只看“4 bit”就推断性能。
- **TP/EP/PP**：分别涉及张量、专家和流水线切分。MoE 的激活参数少不代表通信量小；Expert Dispatch/Combine 可能成为瓶颈。
- **Prefix Cache、Chunked Prefill、Speculative Decoding**：都应该在目标上下文长度和 Agent Trace 下分别测，避免把优化叠加后却不知道哪项真正有用。

vLLM 0.35.0 的发布说明已加入 Kimi K3.1 Pro 在 NVIDIA Blackwell 与 AMD MI355X 上的服务支持，并提到专用 Decode、DCP 和 Prefill/Decode 分离路径。这是一个重要信号：模型部署能力越来越依赖“模型 × 引擎版本 × GPU 后端 × 量化格式”的组合矩阵，而不是只看模型卡写了能不能运行。  
来源：[vLLM v0.35.0 Release](https://github.com/vllm-project/vllm/releases)。

## 已公开的企业实践：真正被优化的是整条工作流

公开案例的数字不能直接搬到另一家企业，但可以看到几种正在形成的模式。

### Revolut：主力模型自托管，困难请求仍然升级

Revolut 在公开分享中介绍了面向约 2,000 名工程师的 Coding 模型部署。公开整理资料显示，其默认文本请求由 GLM-5.3 处理，GPU 资源为 56 张 B200，并通过 Model Gateway 做限流和请求路由；图像请求和高难度任务会转交给前沿模型或视觉模型。分享中还提到编码时间和交付周期的改善。

这不是“一个开源模型替代所有模型”。它采用的是默认低成本模型 + 难题升级 + 网关限流的方式。要注意，56×B200 和生产指标来自公开演讲及第三方整理，不是独立审计结果；部署资源也涉及 Together 的推理服务，不应写成 Revolut 自购了 56 张 B200。  
资料：[Revolut 自托管 GLM 案例整理](https://case-studies.ai/case-studies/engineering-and-research/ER-160-self-hosted-coding-model-revolut/)、[AgentsPulse 对公开演讲的整理](https://agentspulse.github.io/tutorials/glm-for-coding/)。

### Shopify：前沿模型做规划，开放模型接手高 Token 专项工作

Shopify 对 Sidekick 的做法是让前沿模型负责面向商家的交互和任务规划，再把上下文很重、边界清楚的工作交给内部 post-train 并自行 Serving 的开放模型子 Agent。Shopify 举出的 GraphQL 子 Agent 会阅读 API Schema 和文档、编写并执行查询；其输入 Token 与输出 Token 比例约为 40:1。

这说明模型路由可以按任务结构而不只是按“简单/困难”分类。上下文读取量大、输出短、任务可验证的工作，可能更适合专门模型；需要规划和跨任务决策的环节则保留更强的模型。  
资料：[Shopify：How Shopify turns open models into task experts](https://shopify.engineering/open-model-task-experts)。

### Cognition / Devin：机架级加速器开始按 Agent 工作负载验收

Cognition 在 CoreWeave 上运行 Devin 的训练、强化学习和生产推理，并将集群扩展到数千张 GPU。2026 年 9 月，CoreWeave 宣布 Cognition 成为首批在 Vera Rubin NVL72 上运行生产负载的客户。Cognition 对 SWE-2 工作负载的公开测试称，相比 GB200 NVL72，Token Throughput 最高提升约 4.8 倍。

这里的 4.8 倍是指定 SWE-2 工作负载和 GB200 基线下的客户测试结果，不是所有模型都能获得的提升。更重要的实践是：采购下一代机架之前，先把真实 Agent 工作负载和验收基线准备好；系统交付后马上运行客户侧 Benchmark，而不是只验收 GPU 能否点亮。  
资料：[CoreWeave：Cognition runs production workloads on Vera Rubin NVL72](https://www.coreweave.com/news/coreweave-delivers-nvidia-vera-rubin-nvl72-performance-at-production-scale-starting-with-cognition)、[NVIDIA：From Training to Production](https://blogs.nvidia.com/blog/coreweave-agentic-ai-vera-rubin/)。

### IBM Research / Red Hat / llm-d：开放模型也需要面向 Agent 的分布式推理

IBM Research 披露了与 Red Hat、llm-d 社区合作的推理实验：在 H100 GPU 上部署 753B 级开放模型，为数千个并发 Coding Agent 提供服务。其公开材料称，相比商业 API，特定工作负载下成本可低 5–10 倍。这个结果是该团队的实验/部署披露，并非适用于任意模型和企业的 TCO 结论。

llm-d 1.0 的设计方向包括 Kubernetes 原生部署、KV Cache 感知路由、分层 KV Cache、多租户流量控制和高可用。它解决的问题是 Agent 请求反复携带长上下文，导致相同前缀被重复 Prefill，而不只是如何把一个模型副本扩成更多 Pod。  
资料：[IBM Research：How llm-d makes the most of the hardware you already have](https://research.ibm.com/blog/running-open-models-on-h100-gpus-with-llmd)、[Google Cloud：Announcing llm-d 1.0](https://cloud.google.com/blog/topics/ai-infrastructure/llm-d-1-0-an-open-source-stack-for-distributed-inference)。

这些案例不能用于反推本企业的 GPU 数量。它们给出的共同启发是：主模型和专项模型可以分工；Model Gateway 负责路由和限流；Agent 负载要保留 KV Cache 和工具调用特征；高端 GPU 应按真实任务的 Goodput 与成本验收。

## 2000 名开发者需要多少 GPU：先测负载，再做容量规划

**不能从 2000 个席位直接推导 64、96 或其他固定 GPU 数量。** 开发者人数不等于同时运行的 Agent 数；Agent Session 也不等于 GPU 并发请求。一个 Session 大部分时间可能在读文件、运行测试或等待人工确认，只有模型调用阶段才消耗推理资源。

首先采集真实工作负载：

| 维度 | 必须记录的分布 |
| --- | --- |
| 使用行为 | DAU、活跃时段、每人每天任务数、任务类型 |
| Session 行为 | 每用户并行 Agent 数、任务时长、子 Agent 数、用户等待时间 |
| 模型请求 | 每任务模型调用数、输入/输出 Token、重试、取消、到达间隔 |
| 上下文 | System Prompt、工具定义、仓库上下文、历史消息和工具输出长度 |
| 路由 | 模型版本、任务池比例、数据分类、托管/自托管比例 |
| 质量 | 任务成功率、测试通过率、人工介入率、回滚率 |
| 服务质量 | TTFT、TPOT、端到端耗时、队列时间、错误率 |

容量计算分两步。

第一步，算出模型池在峰值时段需要提供的输入和输出 Token 速率。不要把输入 Token 和输出 Token 混成一个数，因为 Prefill 和 Decode 的瓶颈不同。

第二步，在目标硬件、模型版本、量化、上下文分布和 SLO 下压测一个副本，得到实际 Goodput。Goodput 是满足 TTFT、TPOT、错误率和质量要求的有效吞吐，不是压测工具报告的最高 Tokens/s。

副本数可用下面的方式估算：

- 输入副本需求 = 峰值输入 Token/s ÷ 单副本实测输入 Goodput
- 输出副本需求 = 峰值输出 Token/s ÷ 单副本实测输出 Goodput
- 目标副本数 = 两者中较大的值，再加上故障、升级和流量突发预留

显存还必须满足：

**模型权重 + KV Cache + Runtime/Workspace + 临时 Buffer + 预留空间 ≤ 可用 GPU Memory**

参数量只决定权重成本的一部分。长上下文、高并发、Prefix Cache、MoE Expert 布局和量化格式都会改变单个副本的显存需求。模型能加载成功不代表它能以目标并发运行。

![从 Agent Trace、峰值输入输出需求到 Goodput 和 GPU 副本数的容量测算流程](/diagrams/enterprise-gpu-ai-coding-platform/04-capacity-sizing-flow.svg)

独立 HTML 图解：[Capacity Sizing Flow](/diagrams/enterprise-gpu-ai-coding-platform/04-capacity-sizing-flow.html)。

### 为什么要用真实 Agent Trace

2026 年 11 月发布的论文《Validation-driven Deployment of LLM Inference Platforms for Agentic Workloads》专门研究 Agent 工作负载的推理平台验证。论文报告：回放捕获的真实 Trace，在 P95 Session 输入 Token 负载上与原会话相差不超过 1.18 倍；重新运行 Agent 的 Token 负载则可能达到原来的 4.98 倍。研究中的四个大型 MoE 模型案例还显示，使用公开 Trace 推导的并发和吞吐，可能明显偏离真实捕获工作负载。

对企业容量规划的启示很直接：把试点用户的请求、模型响应长度、工具调用和重试模式记录下来，脱敏后做可重复 Trace Replay。不要只用随机生成的固定长度 Prompt 来决定采购 GPU 数量。  
论文：[Validation-driven Deployment of LLM Inference Platforms for Agentic Workloads](https://arxiv.org/abs/2611.25905)。

另一个 2026 年的实证研究《LLM Serving in the Wild》分析开源项目中推理框架和技术的使用情况，发现 vLLM 的可见度和采用最广，常见优化集中在并行计算、内存管理和网络相关技术；多框架组合并不是主流做法。这并不证明 vLLM 在每个模型上最快，但说明企业没必要在 POC 一开始就同时运营多套 Serving Framework。  
论文：[LLM Serving in the Wild: An Empirical Study of Frameworks, Methods, and System Designs](https://arxiv.org/abs/2608.03036)。

### POC 的压测矩阵

| 项目 | 至少覆盖的场景 |
| --- | --- |
| GPU | 单卡、8-GPU 节点；确认有必要后再测多节点 |
| 并发 | 稳态、突发、交互请求和后台任务混合 |
| Prompt | 8K、32K、64K、128K，并增加生产 Trace 中实际出现的长尾档位 |
| 输出 | 短答、代码生成、长输出、Tool Call 参数 |
| Cache | 冷缓存、热 Prefix Cache、缓存过期和节点切换 |
| 精度 | BF16 基线、FP8 候选、FP4 候选 |
| 故障 | OOM、Worker 退出、GPU XID、NIC 故障、模型重启 |
| 端到端任务 | 真正修改仓库、运行测试、查看 Diff、提交结果 |

必须同时报告 TTFT p50/p95/p99、TPOT p50/p95/p99、Queue Time、Input/Output Goodput、KV Cache 使用率和命中率、OOM/重试/取消、GPU/HBM/NVLink/NIC 指标，以及 Agent 任务成功率、测试通过率和人工修正量。

不要只拿吞吐结果做验收。模型如果每秒生成更多 Token，却要开发者花更多时间改错，平台并没有变快。

## Agent 工程：代码执行和模型推理必须隔离

一个可用于企业的 Coding Agent 平台需要管理任务状态，而不是只提供一个会话接口。任务最少要记录：

- 用户、团队、仓库和数据分类；
- 当前模型、模型版本、Prompt 版本和预算；
- Agent Session、父子任务、Checkpoint 和重试记录；
- Tool Call 参数、授权结果、执行环境和输出；
- Git Worktree、Patch、测试结果和最终交付状态；
- 人工确认、取消、超时、失败原因和审计事件。

### Agent Runtime 与 Tool Execution

Agent Runtime 负责计划和状态流转，Tool Broker 负责把模型要求的动作映射为具体工具权限，Sandbox 才是真正执行命令的地方。不要让模型容器本身拥有开发者的 SSH Key、云凭证或生产数据库权限。

![Coding Agent 从模型请求到 Tool Broker 授权、Sandbox 执行和测试结果回传的时序](/diagrams/enterprise-gpu-ai-coding-platform/03-agent-tool-execution-sequence.svg)

独立 HTML 图解：[Agent Tool Execution Sequence](/diagrams/enterprise-gpu-ai-coding-platform/03-agent-tool-execution-sequence.html)。

建议每个任务使用独立 Git Worktree 或短生命周期 Workspace，执行环境以容器或微 VM 隔离。默认关闭未授权的网络出口；访问 Git、包仓库、数据库或内部 API 通过代理和最小权限身份完成。凭证由 Broker 按任务注入，任务结束后撤销，不放在 Prompt、日志或共享环境变量里。

MCP Server 也要当作受控 API：注册和版本由平台管理，Tool 调用单独鉴权；校验参数 Schema、资源范围、超时和并发；写操作需要幂等键和结果确认。Agent 不能因为 Tool 返回了某段内容，就把它当可信指令。Shell、仓库内容、网页和依赖输出都可能携带 Prompt Injection。

生产发布、删除资源、读取敏感凭证、修改权限和向外部系统写入等操作，应由策略层决定是否需要人工确认。不能只在 System Prompt 里写“执行危险操作前请询问用户”。

### 长任务恢复和成本归因

Agent 任务可能运行数十分钟甚至更久。服务进程退出、模型池切换或用户关闭 IDE，不应该让所有工作从头开始。Runtime 要把状态、工具结果、Checkpoint、生成的 Patch 和任务预算持久化；重启后恢复的是任务状态，而不是盲目重放所有 Tool Call。对有副作用的工具，必须依靠幂等键、执行记录和结果检查避免重复操作。

Agent 成本远不止模型 Token。每个任务还会消耗 Sandbox CPU/内存、测试运行时间、仓库扫描、网络带宽、对象存储、子 Agent、重试和模型评估。建议按 Task ID 汇总模型调用、工具调用、测试/构建、Sandbox 和基础设施成本，最终用“每个验收通过的任务成本”作为业务指标。

## 可观测性：GPU、推理和 Agent 要能串成一条 Trace

每个用户任务分配稳定的 Task ID 和 Trace ID。一次 Agent 任务可能有多个模型请求、Tool Call、Sandbox 执行、测试和子 Agent；它们必须能在一条 Trace 下关联。

| 层 | 重点指标 |
| --- | --- |
| GPU/节点 | GPU 温度、功耗、HBM、XID、ECC、NVLink、PCIe、NIC/RDMA、NVMe |
| 推理服务 | Queue Time、TTFT、TPOT、Batch Size、KV Cache、Prefill/Decode Token/s、OOM、错误码 |
| Agent | Session 时长、模型调用数、Tool Call 成功率、重试、取消、子 Agent 数、测试结果 |
| 业务/FinOps | 成功任务率、人工介入率、每个成功任务成本、用户/团队用量、托管模型回退成本 |

DCGM/DCGM Exporter 可以采集 GPU 指标；Prometheus/Grafana 用于指标和告警；OpenTelemetry 负责 Trace、Metric 和 Log 关联。日志不应默认保存完整源代码、Secret 和全部 Prompt。需要留存的内容应先做数据分类、脱敏和保留期策略。

## GPU 租赁价格：把市场报价和云厂商实例价分开

### 市场 GPU-hour 参考

CCIR 于 2026 年 12 月 14 日发布的 12 月 13 日价格快照，覆盖美国和欧洲的 Guaranteed On-Demand GPU 租赁，单位为 USD/GPU-hour。其报告的 Neocloud 与 Marketplace 中位数如下：

| GPU | Neocloud | Marketplace |
| --- | ---: | ---: |
| B300 | $9.95 | $8.45 |
| B200 | $8.58 | $7.99 |
| H200 | $5.40 | $4.39 |
| H100 | $3.39 | $2.46 |

![B300、B200、H200 和 H100 的 Neocloud 与 Marketplace GPU-hour 中位价格](/diagrams/enterprise-gpu-ai-coding-platform/06-gpu-hour-price-comparison.svg)

独立 HTML 图解：[GPU-hour Price Comparison](/diagrams/enterprise-gpu-ai-coding-platform/06-gpu-hour-price-comparison.html)。

来源：[CCIR Daily GPU Rental Rates](https://ccir.io/rates)。价格是指定地区和产品类别的市场中位数，不是所有云厂商的统一报价；同一型号在不同区域、供给量、网络配置、SLA 和合同期下会有很大差异。

以 B300 的 Neocloud $9.95/GPU-hour 计算，连续使用 730 小时约为 $7,264/GPU/月；Marketplace $8.45/GPU-hour 则约为 $6,169/GPU/月。64 张 B300 的 GPU 小时费用约为 $465k 或 $395k/月。这个 64-GPU 例子只是价格换算，不代表 2000 名开发者需要 64 张 B300，也不包含网络、存储、控制面、运维、税费、备份容量和模型质量差异。

### AWS P6-B300 官方 Capacity Blocks 价格

AWS Capacity Blocks 价格页面列出的 P6-B300.48xlarge 为 8×B300，实例费率 $129.168/小时，折算为 $16.146/GPU-hour；页面也列出了 Asia Pacific (Tokyo) 价格。按 730 小时换算，一台 8-GPU 实例约为 $94,293/月；8 台共 64 张 GPU，约为 $754,341/月。

这是 **Capacity Blocks** 价格，不应当成任意时段都能按此价格启动的普通 On-Demand 报价，也不能与 Marketplace 价格不加说明地比较。预订容量、可用 Region、租期和实际配额需要在采购时确认。  
来源：[AWS EC2 Capacity Blocks Pricing](https://aws.amazon.com/ec2/capacityblocks/pricing/)。

### 和托管模型 API 怎么比

不要把 Copilot 席位费直接当作推理成本，也不要拿一个未经验证的“平均每人每月 200 美元”作为 GPU 采购依据。席位、AI Credits、超额 Token、缓存、工具调用和企业计划可能分开计价，应以账单导出为准。

例如，Amazon 在 Bedrock 上公布的 Ergo-1.0 托管价为每百万输入 Token $1、每百万输出 Token $3。这是该模型在 Bedrock 上的托管 API 定价，不等于开源权重自部署的成本，也不意味着任意 Agent 工作流都能达到相同的任务成功率。  
来源：[Amazon Ergo-1.0 Model Card](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html)。

自托管和托管 API 应按同一任务集比较：

**GPU 自托管 TCO** = GPU/实例 + 网络 + 存储 + 推理平台 + 运行团队 + 闲置/故障预留 + Agent 执行与评估成本。

**托管 API TCO** = 输入/输出 Token + 缓存 + 服务层级 + Agent 执行与工具成本 + 数据治理/网络成本。

最终比较指标：

**Cost per Successful Task = 任务总成本 ÷ 验收通过的任务数**

若托管 API 更便宜、数据策略允许且质量更高，就没有必要为了“拥有 GPU”而自建推理服务。自托管的理由可能是数据驻留、容量保障、模型控制、供应商风险或长期边际成本，但这些收益要明确写进架构决策记录。

## 上线顺序：先单节点验证，再决定要不要多机架

| 阶段 | 交付内容 | 退出条件 |
| --- | --- | --- |
| 0. Workload Discovery | 真实 Agent Trace、日活和并发、任务类型、模型调用量、数据分类 | 得到可重复回放的工作负载和质量基线 |
| 1. Single-node POC | 一台 8-GPU 节点；选定一个推理引擎和一个主力候选模型 | 模型加载、质量、API、KV Cache、TTFT/TPOT 和 Goodput 达标 |
| 2. Agent Integration | IDE/CLI、Agent Runtime、Git Worktree、MCP/Tool Broker、Sandbox、测试流程 | 真实任务能完成，权限和审计策略有效 |
| 3. Load & Failure Test | Trace Replay、并发阶梯、冷启动、节点/GPU/NIC 故障 | 达到约定 SLO，故障时能限流、恢复和回滚 |
| 4. Pilot | 50–100 人试点或按团队逐步开放 | 用户质量反馈、任务成功率和成本达到门槛 |
| 5. Production | 按模型池和团队逐批扩容，保留托管模型兜底 | 容量、SLO、FinOps、安全和运维值班均已落实 |

![企业 GPU AI Coding 平台从 Workload Discovery 到生产放量的跨团队交付泳道](/diagrams/enterprise-gpu-ai-coding-platform/07-production-rollout-swimlane.svg)

独立 HTML 图解：[Production Rollout Swimlane](/diagrams/enterprise-gpu-ai-coding-platform/07-production-rollout-swimlane.html)。

采购前要取得供应商书面报价和容量承诺，覆盖目标 Region、GPU SKU、节点网络、存储吞吐、私网访问、数据驻留、支持等级、容量预留、故障更换时间和扩容周期。对 B300、GB300 和 Rubin，尤其要确认实际交付的是 8-GPU 节点还是机架级系统，网络是否独占，以及是否有完整的 RDMA 和拓扑信息。

## 上线前的检查表

| 领域 | 必须通过的检查 |
| --- | --- |
| Hardware | GPU、HBM、NVLink、NIC、NVMe、BMC、功耗和散热规格与交付 BOM 一致 |
| Fabric | GPU/NIC 拓扑已确认；单节点和多节点 NCCL 达标；RDMA 故障可定位 |
| Serving | 模型、权重、Tokenizer、量化、引擎版本锁定；API/Streaming/Tool Call 兼容性通过 |
| Performance | 指定 Trace、并发、Context 和 SLO 下 Goodput 达标，KV Cache 无持续 OOM |
| Quality | 真实仓库任务集、测试通过率和人工修正量达到门槛 |
| Agent | 任务持久化、恢复、重试、取消、工具权限和结果审计有效 |
| Security | 越权访问、Prompt Injection、凭证泄露、网络逃逸和跨租户访问测试通过 |
| Reliability | GPU/NIC/节点故障、模型升级、流量切换和回滚演练通过 |
| FinOps | GPU、模型、用户、团队、工具执行和成功任务成本能够归因 |

## 结论

对 2000 名开发者而言，先决定 GPU 数量是错误的起点。应先采集真实 Coding Agent Trace，选定候选模型和推理引擎，测出目标 SLO 下的 Goodput，再推算模型副本和 GPU 节点数量。

截至 2026 年 12 月，B300/B200 已进入正式系统交付和云实例部署阶段，GB300 NVL72 提供更大的机架级 NVLink 域；Rubin 与 AMD 新一代产品也已进入系统路线图。开源模型和 Serving Engine 更新速度很快，Kimi K3.1 Pro、Amazon Ergo、DeepSeek V4.1 Flash-1214 和 Qwen4 都值得纳入验证，但它们的许可证、显存、引擎支持和实际 Coding 能力并不相同。

生产架构应把 Workbench、Agent Runtime、工具执行和 GPU Serving 分开；推理侧先跑稳一个引擎，再按 KV Cache、网络和 Prefill/Decode 的真实瓶颈增加复杂度。最终采购依据不是峰值 PFLOPS，也不是每秒输出 Token，而是能否在既定安全边界和 SLO 下，稳定完成开发者交付的代码任务，并把每个成功任务的成本控制在可接受范围。

## 参考资料

### GPU / 集群硬件
- [NVIDIA HGX Platform](https://www.nvidia.com/en-us/data-center/hgx/)
- [NVIDIA DGX B300](https://www.nvidia.com/en-us/data-center/dgx-b300/)
- [NVIDIA GB300 NVL72](https://www.nvidia.com/en-us/data-center/gb300-nvl72/)
- [AWS EC2 Accelerated Computing Instances](https://aws.amazon.com/ec2/instance-types/accelerated-computing/)
- [AWS EC2 Capacity Blocks Pricing](https://aws.amazon.com/ec2/capacityblocks/pricing/)
- [AMD Instinct MI355X](https://www.amd.com/en/products/accelerators/instinct/mi350/mi355x.html)
- [AMD Instinct MI455X](https://www.amd.com/en/products/accelerators/instinct/mi400/mi455x.html)

### 模型与许可证
- [Kimi K3.1 Pro](https://huggingface.co/moonshotai/Kimi-K3.1-Pro)
- [Amazon Ergo-1.0](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0.html)
- [Amazon Ergo Open-Weights License FAQ](https://docs.aws.amazon.com/bedrock/latest/userguide/model-card-amazon-ergo-1-0-license.html)
- [DeepSeek-V4.1-Flash-1214](https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash-1214)
- [Qwen4-35B-A3B](https://huggingface.co/Qwen/Qwen4-35B-A3B)
- [GLM-5.4](https://z.ai/blog/glm-5.4)

### 推理与 Agent 工程
- [vLLM Releases](https://github.com/vllm-project/vllm/releases)
- [SGLang Releases](https://github.com/sgl-project/sglang/releases)
- [NVIDIA Dynamo](https://docs.nvidia.com/dynamo/latest/)
- [NVIDIA Topograph](https://developer.nvidia.com/blog/topology-aware-workload-scheduling-with-nvidia-topograph/)
- [NVIDIA Inference Transfer Library](https://developer.nvidia.com/blog/enhancing-distributed-inference-performance-with-the-nvidia-inference-transfer-library/)
- [NVIDIA Encode-Prefill-Decode Disaggregation](https://developer.nvidia.com/blog/when-to-use-encode-prefill-decode-disaggregation-to-accelerate-multimodal-model-serving/)
- [NVIDIA GPU Operator](https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/latest/)
- [NCCL Documentation](https://docs.nvidia.com/deeplearning/nccl/user-guide/docs/overview.html)
- [OpenTelemetry Documentation](https://opentelemetry.io/docs/)

### 论文与实证研究
- [Validation-driven Deployment of LLM Inference Platforms for Agentic Workloads, 2026](https://arxiv.org/abs/2611.25905)
- [LLM Serving in the Wild: An Empirical Study of Frameworks, Methods, and System Designs, 2026](https://arxiv.org/abs/2608.03036)
- [Full-Stack Optimizations for Agentic Inference with NVIDIA Dynamo](https://developer.nvidia.com/blog/full-stack-optimizations-for-agentic-inference-with-nvidia-dynamo)

### GPU 租赁价格
- [CCIR Daily GPU Rental Rates](https://ccir.io/rates)（本文采用 2026-12-13 价格快照，2026-12-14 发布）
