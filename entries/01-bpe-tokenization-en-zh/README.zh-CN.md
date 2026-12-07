# 条目 01 · 干净室复现 Byte-level BPE 与中英双语 Token 开销实测

[![English](https://img.shields.io/badge/English-9e9e9e?style=flat-square)](README.md) [![中文](https://img.shields.io/badge/%E4%B8%AD%E6%96%87-1B5E20?style=flat-square)](README.zh-CN.md)

## 1. 原始出处与许可

- **参考出处**：[`karpathy/minbpe`](https://github.com/karpathy/minbpe)（`MIT` 许可，2026-12-07 核对为 11.1k stars）
- **生产级对照基线**：[`openai/tiktoken`](https://github.com/openai/tiktoken) `0.14.0`（`cl100k_base`、`o200k_base`，`MIT` 许可）
- **复现范围**：在 [`bpe_lab.py`](bpe_lab.py) 中独立从零实现纯 Python 字节级 BPE（`BasicByteBPE` 与带 GPT-4 预分词正则的 `RegexByteBPE`，含特殊 token 注册与 JSON 保存/加载），并在 [`benchmark.py`](benchmark.py) 中完成中英双语/代码保留测试集对比与失败边界实测。
- **本条目许可**：[MIT 许可](../../LICENSE)（本目录所有代码与合成测试语料均以 MIT 发布，保留上游署名与许可说明）。

## 2. 实验目的与范围

- **要验证的问题**：正则预分词、词表训练语料分布以及生产分词器版本（`cl100k_base` vs `o200k_base`）对中英文 token 消耗、压缩率、编码吞吐量与 UTF-8 截断安全性的真实影响有多大？
- **本次包含**：
  - 无正则预分词的 `BasicByteBPE` 与 GPT-4 正则预分词 `RegexByteBPE` 的算法机制对比。
  - 固定词表 `vocab_size = 768`（256 基础字节 + 512 次合并）条件下，纯英文（`5,592 B`）、纯中文（`5,552 B`）、双语混合（`11,145 B`）三种训练分布（[`corpus.py`](corpus.py)）对独立保留测试集的泛化差异。
  - 与 `tiktoken`（`cl100k_base`、`o200k_base`）在纯英文、纯中文、双语 Markdown、代码+JSON 四组保留测试集上的横向对比。
  - 五项失败边界实测：标准库 `re` 报错、`BasicByteBPE` 跨边界污染、跨语种退化、暴力切片 `ids[:k]` 导致 UTF-8 ``（`\ufffd`）乱码、纯 Python 与 Rust 吞吐差距。
- **本次不包含**：
  - 训练 5 万–10 万级大词表或下游 Transformer 训练。
  - 任何私有业务数据集。

## 3. 运行环境、花费与耗时

- **硬件与系统**：Windows 11（`Windows-11-10.0.26300-SP0`，纯 CPU 运行，不依赖 GPU 或 C 编译器）
- **运行时与依赖**：Python `3.12.9`（隔离 `uv` 虚拟环境：`tiktoken==0.14.0`、`regex==2026.12.6`、`pytest==9.2.0`）
- **复现命令**（在 `entries/01-bpe-tokenization-en-zh` 目录下运行）：
  ```powershell
  uv venv ..\..\.venv --python 3.12
  uv pip install --python ..\..\.venv\Scripts\python.exe -r requirements.txt
  ..\..\.venv\Scripts\python.exe -m pytest -v
  ..\..\.venv\Scripts\python.exe benchmark.py
  ```
- **花费**：`$0`（全本地 CPU，无 API 费用）
- **耗时**：
  - `pytest`（7 项单元测试全过）：`8.28s`
  - 4 个 `vocab=768` 分词器训练耗时：`279.6 ms`（`regex_zh_only`）、`310.9 ms`（`regex_en_only`）、`624.7 ms`（`basic_bilingual`）、`707.5 ms`（`regex_bilingual`）
  - 完整 `benchmark.py` 运行耗时：`< 5s`，原始实测 JSON 落盘于 [`results/benchmark_results.json`](results/benchmark_results.json)

## 4. 实测对比结果与失败点

### 保留测试集压缩率与吞吐量对比

| 分词器 | `eval_en` token (`B/tok`) | `eval_zh` token (`B/tok`) | `eval_bilingual` token (`B/tok`) | `eval_code_json` token (`B/tok`) | 中/英 token 倍率 | `eval_bilingual` 吞吐 |
|---|---|---|---|---|---|---|
| `basic_bilingual_768` | 805 (`1.867`) | 886 (`1.778`) | 973 (`1.554`) | 801 (`1.428`) | `1.101x` | `44.5 KB/s` (`33.156 ms`) |
| `regex_en_only_768` | 736 (`2.042`) | **1530** (`1.029`) | 1401 (`1.079`) | 836 (`1.368`) | **`2.079x`** | `1,682.4 KB/s` (`0.878 ms`) |
| `regex_zh_only_768` | 1347 (`1.116`) | 820 (`1.921`) | 970 (`1.559`) | 1032 (`1.109`) | `0.609x` | `400.3 KB/s` (`3.689 ms`) |
| `regex_bilingual_768` | 802 (`1.874`) | 883 (`1.784`) | 952 (`1.588`) | 833 (`1.373`) | `1.101x` | `417.4 KB/s` (`3.537 ms`) |
| `tiktoken_cl100k` | 313 (`4.802`) | **601** (`2.621`) | 574 (`2.634`) | 357 (`3.204`) | **`1.920x`** | `17,843.7 KB/s` (`0.083 ms`) |
| `tiktoken_o200k` | 313 (`4.802`) | **424** (`3.715`) | 454 (`3.330`) | 365 (`3.134`) | **`1.355x`** | `25,231.8 KB/s` (`0.059 ms`) |

*注：`eval_en` = `1,503 B`（`1,503` 字符）、`eval_zh` = `1,575 B`（`603` 字符）、`eval_bilingual` = `1,512 B`（`849` 字符）、`eval_code_json` = `1,144 B`（`1,144` 字符）。*

### 失败点、踩坑与关键发现

1. **Python 标准库 `re` 直接报错（复现必踩坑）**：
   - 使用标准库 `re.compile(GPT4_SPLIT_PATTERN)` 会立即抛出 `re.error: bad escape \p at position 28`，因为标准库 `re` 不支持 `\p{L}` / `\p{N}` Unicode 属性匹配，必须引入第三方 `regex` 库。
2. **`BasicByteBPE` 跨边界词表污染严重（占合并数的 30.3%）**：
   - 不做正则预分词时，512 次合并中有 **155 次（`30.3%`）** 把字母与空格/标点粘连在了一起（如 `'e '`、`'s '`、`'s, '`, `'s.'`, `'ing '`, `' token'`）。
   - 在标点变体探针（`PUNCTUATION_PROBE`）上，`BasicByteBPE` 碎裂出 **17 个独立 token ID**（共 49 tokens），而 `RegexByteBPE` 只需 **12 个**（46 tokens），`tiktoken` 只需 **9 个**（33 tokens）。
   - 同时 `BasicByteBPE` 编码速度慢约 **10 倍**（`eval_bilingual` 上 `33.156 ms` vs `3.537 ms`），因为其 $O(N^2)$ 合并循环被迫作用于整段文本而非短片段。
3. **跨语种退化与中文 token 膨胀**：
   - 仅用英文训练的 `regex_en_only_768` 在中文测试集上压缩率跌到 **`1.029 bytes/token`（`2.537 tokens/字`）**，几乎退化成原始 UTF-8 逐字节输出，中文开销暴涨为英文的 **`2.079` 倍**；加入中文合并规则后（`regex_bilingual_768`），中文 token 数从 `1,530` 降到 `883`（**减少 42.3%**），倍率回落到 `1.101x`。
   - 即便在生产分词器 `tiktoken` 中，`cl100k_base` 跑中文的 token 数仍是英文的 **`1.920` 倍**（`601` vs `313`）；升级到 `o200k_base` 后，中文 token 降至 `424`（**比 `cl100k_base` 省 29.5%**），双语混合测试集也下降 **20.9%**（`574 -> 454`）。
4. **按 token 暴力切片（`ids[:k]`）触发 UTF-8 乱码（`U+FFFD`）**：
   - 在含中文与 Emoji 的探针串（`"中文评测🚀UTF-8边界测试：模型、接口与缓存！\n"`）上枚举所有前缀截断位置 `k` 并用 `errors="replace"` 解码：
     - `regex_en_only_768`：**39 / 62 个切点（`62.9%`）** 解出乱码 `U+FFFD`
     - `regex_bilingual_768`：**16 / 37 个切点（`43.2%`）** 解出乱码 `U+FFFD`
     - `tiktoken_cl100k`：**5 / 26 个切点（`19.2%`）** 解出乱码 `U+FFFD`
     - `tiktoken_o200k`：**1 / 17 个切点（`5.9%`）** 解出乱码 `U+FFFD`（`cut_k = 4` 时输出 `'中文评测\ufffd'`）
   - 实证说明：即使使用 `o200k_base`，在 RAG 分块或流式截断时也不能直接按 `ids[:limit]` 截断解码，必须在截断边界回退对齐完整 UTF-8 字符边界。
5. **纯 Python 与 Rust 的吞吐量鸿沟**：
   - 在 `eval_bilingual` 上，纯 Python `RegexByteBPE` 吞吐为 **`417.4 KB/s`**，而 Rust 实现的 `tiktoken` `o200k_base` 达到 **`25,231.8 KB/s`**（比 `RegexByteBPE` 快约 **60 倍**，比 `BasicByteBPE` 快约 **567 倍**）。纯 Python 复现适合理解原理与离线小规模实验，不能直接放进生产高频路径。

## 5. 对 P / T 项目的可用结论

- **最直接受益项目：`P6`（中英双语内容、学习笔记与多模型编辑流水线）**
  - **成本与分块预算**：不能把英文 `~4 bytes/token` 的经验公式直接套到中文内容上（`cl100k_base` 在中文上仅 `2.62 B/tok`）；对中文/双语编辑任务，优先选用 `o200k_base` 级词表体系或按语种分别校准分块阈值，可减少约 21%–30% 的上下文占用。
  - **RAG 分块防乱码规则**：分块切分时不能只按 token ID 列表硬切（`ids[i : i + max_tokens]`），要配合 `errors="strict"` 边界回退检查，防止双语/Emoji 内容在块边界出现 `\ufffd`。
- **次要受益项目：`P3`、`P9`（智能体上下文预算与 JSON/代码载荷控制）**
  - 结构化代码与 JSON（`eval_code_json`）即使在 `tiktoken` 下也只有 `3.13–3.20 B/tok`，单位字节 token 密度约为纯英文散文（`4.80 B/tok`）的 **1.5 倍**，工具返回大 JSON 时需按该折算系数预留上下文预算。
