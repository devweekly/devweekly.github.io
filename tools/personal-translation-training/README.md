# 个人文学翻译偏好训练

使用 **Qwen3.5-4B + Unsloth + BF16 LoRA**，把人工确认过的文学译文和 A/B 偏好用于训练个人翻译模型。Notebook 面向 Google Colab 与 Kaggle，文档和代码注释均为中文。

> 这是小样本个人偏好实验工具，不承诺十几条偏好就能训练出稳定、可迁移的个人风格。请把模型训练结果与“偏好档案 + 翻译上下文”基线做盲测比较。

## 目录

- `notebooks/qwen35_4b_unsloth_preference_training.ipynb`：完整训练 Notebook，按顺序运行。
- `docs/训练指南.md`：Colab/Kaggle 环境、数据准备、SFT、DPO、导出和故障排查。
- `docs/数据格式.md`：偏好数据字段、粒度、标注规范与 JSONL 示例。
- `docs/评估方法.md`：防止过拟合的盲测设计和评估指标。
- `docs/开放表达与误拒修正.md`：社区 uncensored 模型的常见制作方法，以及本项目的文学误拒修正方案。
- `examples/preferences.jsonl`：个人翻译偏好数据格式样例。
- `examples/open_expression_preferences.jsonl`：文学文本误拒修正的独立 DPO 样例。
- `scripts/validate_dataset.py`：本地数据校验脚本。
- `requirements.txt`：Notebook 外的依赖参考。

## 快速开始

1. 打开 [Notebook](notebooks/qwen35_4b_unsloth_preference_training.ipynb)，在 Colab 或 Kaggle 中运行。
2. 选择 GPU 运行时。Qwen3.5-4B 官方 Unsloth 文档给出的 BF16 LoRA 显存参考约为 10GB；T4 16GB 可尝试，但实际余量取决于序列长度、batch、运行时占用和内核编译。
3. 上传自己的 JSONL 数据，或先运行 Notebook 内置的格式示例。
4. 先运行基线推理并检查数据，再训练 LoRA SFT；有足够可靠的 A/B 偏好对时，再启用 DPO。
5. 用未参与训练的原文做盲测。只有在修改成本、忠实度和风格偏好均有改善时，才保留 Adapter。

## 重要训练原则

- **优先 BF16 LoRA，不使用 4-bit QLoRA。** Unsloth 的 [Qwen3.5 微调指南](https://unsloth.ai/docs/models/qwen3.5/fine-tune)明确指出：目前不建议对 Qwen3.5（包括 dense 和 MoE 变体）使用 4-bit QLoRA，因为该系列的量化差异高于通常水平。详细说明见 [训练指南](docs/训练指南.md#为什么不使用-4-bit-qlora)。
- **训练量化与推理量化不是一回事。** 不推荐 4-bit QLoRA，不代表训练后的模型不能做 4-bit 推理量化。
- SFT 学习人工确认的最终译文；DPO 学习同一输入下 chosen 应优于 rejected。
- A/B 选择数据不等于最终译文。没有人工确认的高质量目标译文时，不要把任意 chosen 自动当作 SFT 标签。
- 训练/测试按作品或章节隔离，不要随机拆分同一作品中的句子。
- **开放表达单独训练。** 文学误拒样本使用独立数据集和 Adapter，不与个人文风偏好数据混合。目标是减少文学翻译中的误拒和擅自净化，不是让模型对所有任务无条件服从。见 [开放表达与误拒修正](docs/开放表达与误拒修正.md)。

## 官方资料

- [Unsloth：Qwen3.5 微调指南](https://unsloth.ai/docs/models/qwen3.5/fine-tune)
- [Unsloth 官方 Notebook 仓库](https://github.com/unslothai/notebooks)
- [Qwen3.5-4B 模型卡](https://huggingface.co/Qwen/Qwen3.5-4B)
- [TRL 文档](https://huggingface.co/docs/trl/index)

## 许可与模型条款

本目录代码和示例数据的许可应遵循仓库许可证；基础模型及其训练数据、输出的使用应另行遵循 Qwen 模型许可证及数据来源许可。不要上传未获授权的小说原文、译文或出版内容到第三方训练环境。
