"""Self-contained synthetic bilingual & technical corpus for BPE experiments.

All text here is written specifically for this public MIT benchmark so no external
proprietary or private project data is included.
"""

TRAIN_EN = """
Byte Pair Encoding (BPE) starts with raw UTF-8 bytes as its base vocabulary of 256 symbols.
During training, the algorithm repeatedly scans adjacent token pairs, identifies the most
frequent pair, and merges it into a new token ID starting at 256. Because modern language
models process diverse text—from technical documentation, lecture notes, API payloads, and
source code to multilingual discussion—the choice of pre-tokenization boundaries strongly
shapes vocabulary efficiency.

Without regex pre-tokenization, a greedy byte merger will glue common trailing punctuation
and spaces directly onto root words. For example, "model", "model.", "model,", and "model "
can split into incompatible merge trees, wasting vocabulary slots on punctuation variants.
By contrast, GPT-4 style regex splitting separates contractions, letters, 1-to-3 digit numbers,
punctuation runs, and whitespace newlines before any merge occurs.

Consider a student notes platform publishing study guides on algorithms, cloud architecture,
database indexing, and weekly engineering digests. Every prompt sent to an LLM API incurs cost
and context-window consumption proportional to token count rather than character count. Understanding
how vocabulary size, merge training domain, and pre-tokenization interact lets engineers predict
latency, control chunk sizes for retrieval, and avoid subtle UTF-8 truncation bugs.
""" * 4

TRAIN_ZH = """
字节对编码（Byte Pair Encoding，简称 BPE）以 256 个原始 UTF-8 字节作为基础词表。
在训练阶段，算法不断统计相邻 token 对的出现频次，把出现次数最多的一对合并为新的 token 编号。
对于中文技术笔记、学习资料、产品需求文档以及多语言社区讨论而言，分词效率直接决定了上下文窗口的
利用率和 API 调用成本。

与英文不同，一个常见汉字在 UTF-8 编码下通常占 3 个字节，而英文常见字母只占 1 个字节。
如果分词器只在纯英文语料上训练，它学不到汉字内部以及常用中文双字词（例如“模型”、“系统”、“算法”、
“笔记”、“评测”、“接口”、“缓存”、“部署”）的字节合并规则，遇到中文时只能退化为逐字节切分，
导致单个汉字拆成 3 个 token。相反，如果词表过小或者在生成后直接按固定 token 数量暴力截断，
还可能把一个 3 字节汉字的 UTF-8 序列从中间劈开，解码时产生乱码替换符。

在一个双语学生笔记与技术社区项目中，同一篇文章往往同时包含英文术语、中文讲解、Markdown 标题、
代码块与 JSON 配置。把中英文混合语料纳入对比评测，就能量化不同词表规模、训练语料分布与正则预分词
对压缩率和吞吐量的真实影响。
""" * 4

TRAIN_BILINGUAL = TRAIN_EN + "\n" + TRAIN_ZH

# Strictly held-out evaluation splits (never seen during BPE training).
EVAL_EN = """
## Retrieval & Context Budgeting Notes

When building an editorial pipeline for study summaries, chunk size is usually measured in tokens
rather than characters. A 1,200-token context budget behaves predictably on English prose:
roughly 4 bytes per token in modern 100k+ vocabularies. However, punctuation, URLs, JSON keys,
and inline code snippets alter the ratio. Testing tokenizers on held-out text reveals where
greedy byte merges generalize and where unseen terms fall back to individual bytes.
""" * 3

EVAL_ZH = """
## 检索分块与上下文预算笔记

在搭建面向学习摘要的编辑流水线时，分块长度通常按 token 数而非字符数来控制。在现代十万级词表中，
英文正文大约每 4 个字节对应 1 个 token；但一到中文技术笔记，由于单字占 3 字节、常见词组覆盖率差异，
以及中英文标点混合，同样语义的内容往往消耗明显不同的 token 数量。通过独立测试集实测压缩比与延迟，
才能准确估算多语言内容处理的真实开销。
""" * 3

EVAL_BILINGUAL = """
# TAS Study Notes · 双语技术周报 (Week 12)

本周重点整理了 **Tokenization**、*Context Window* 与 RAG 分块策略：
1. 为什么 `cl100k_base` 与 `o200k_base` 对中文长句的压缩率差异明显？
2. 当 Python 脚本调用 `tiktoken` 或自写 BPE 时，如果按 `ids[:limit]` 截断响应，
   遇到 3 字节汉字（如“评测”、“模型”）会发生什么？
3. 在 Markdown + 代码混合场景下，预分词正则对缩进空格与标点的处理非常关键。
""" * 3

EVAL_CODE_JSON = """
```python
def chunk_by_tokens(text: str, encode_fn, max_tokens: int = 256) -> list[str]:
    ids = encode_fn(text)
    return [ids[i : i + max_tokens] for i in range(0, len(ids), max_tokens)]
```

{"project": "tas-notes", "lang": ["en", "zh-CN"], "budget_tokens": 1024, "retry": true}
""" * 4

PUNCTUATION_PROBE = (
    "token token. token, token! token? token: "
    "model model. model, model! model? model: "
    "notes notes. notes, notes! notes? notes:"
)

UTF8_EDGE_PROBE = "中文评测🚀UTF-8边界测试：模型、接口与缓存！\n"
