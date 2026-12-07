# Entry 01 · Bilingual Byte-Level BPE Reproduction & EN/ZH Token Cost Benchmark

[![English](https://img.shields.io/badge/English-1B5E20?style=flat-square)](README.md) [![中文](https://img.shields.io/badge/%E4%B8%AD%E6%96%87-9e9e9e?style=flat-square)](README.zh-CN.md)

## 1. Source & License

- **Upstream reference / inspiration**: [`karpathy/minbpe`](https://github.com/karpathy/minbpe) (`MIT` License, 11.1k stars checked 2026-12-07)
- **Production baseline compared against**: [`openai/tiktoken`](https://github.com/openai/tiktoken) `0.14.0` (`cl100k_base`, `o200k_base`, `MIT` License)
- **What was reproduced**: Independent clean-room pure-Python implementation of `BasicByteBPE` and `RegexByteBPE` (GPT-4 pre-tokenization pattern + special tokens + JSON save/load) in [`bpe_lab.py`](bpe_lab.py), paired with a held-out bilingual EN/ZH/code benchmark and failure-mode suite in [`benchmark.py`](benchmark.py).
- **Entry license**: [MIT License](../../LICENSE) (original implementation and synthetic corpus in this directory; upstream credit and licenses preserved).

## 2. Goal & Scope

- **Question to answer**: How much do regex pre-tokenization, vocabulary training distribution, and tokenizer generation (`cl100k_base` vs `o200k_base`) affect English vs Chinese token counts, compression ratio, throughput, and UTF-8 truncation safety?
- **In scope**:
  - Byte-level BPE training and encoding without regex splitting (`BasicByteBPE`) vs with GPT-4 regex splitting (`RegexByteBPE`).
  - Training-domain contrast at fixed `vocab_size = 768` (256 base bytes + 512 merges) on synthetic English-only (`5,592 B`), Chinese-only (`5,552 B`), and Bilingual (`11,145 B`) corpora (`corpus.py`).
  - Held-out evaluation against `tiktoken` (`cl100k_base`, `o200k_base`) across English prose (`1,503 B`), Chinese prose (`1,575 B`), Bilingual Markdown (`1,512 B`), and Code+JSON (`1,144 B`).
  - Explicit failure probes: Python stdlib `re` incompatibility, cross-boundary merge pollution, unseen-script byte fallback, mid-character UTF-8 `\ufffd` corruption on naive token slicing, and Python vs Rust throughput gap.
- **Out of scope**:
  - Scaling custom training to 50k–100k vocabularies or training a downstream Transformer model.
  - Testing private production datasets.

## 3. Environment, Cost & Duration

- **Hardware / OS**: Windows 11 (`Windows-11-10.0.26300-SP0`, CPU-only run; no C compiler or GPU required)
- **Runtime / Dependencies**: Python `3.12.9` in isolated `uv` venv (`tiktoken==0.14.0`, `regex==2026.12.6`, `pytest==9.2.0`)
- **Commands to reproduce** (run from `entries/01-bpe-tokenization-en-zh`):
  ```powershell
  uv venv ..\..\.venv --python 3.12
  uv pip install --python ..\..\.venv\Scripts\python.exe -r requirements.txt
  ..\..\.venv\Scripts\python.exe -m pytest -v
  ..\..\.venv\Scripts\python.exe benchmark.py
  ```
- **API / compute cost**: `$0` (100% offline CPU execution)
- **Wall-clock duration**:
  - `pytest` (7 unit tests): `8.28s`
  - Training 4 custom `vocab=768` tokenizers: `279.6 ms` (`regex_zh_only`), `310.9 ms` (`regex_en_only`), `624.7 ms` (`basic_bilingual`), `707.5 ms` (`regex_bilingual`)
  - Full `benchmark.py` run: `< 5s`, raw output saved in [`results/benchmark_results.json`](results/benchmark_results.json)

## 4. Measured Results & Failure Modes

### Held-out compression & throughput (selected splits)

| Tokenizer | `eval_en` tokens (`B/tok`) | `eval_zh` tokens (`B/tok`) | `eval_bilingual` tokens (`B/tok`) | `eval_code_json` tokens (`B/tok`) | ZH / EN token ratio | `eval_bilingual` throughput |
|---|---|---|---|---|---|---|
| `basic_bilingual_768` | 805 (`1.867`) | 886 (`1.778`) | 973 (`1.554`) | 801 (`1.428`) | `1.101x` | `44.5 KB/s` (`33.156 ms`) |
| `regex_en_only_768` | 736 (`2.042`) | **1530** (`1.029`) | 1401 (`1.079`) | 836 (`1.368`) | **`2.079x`** | `1,682.4 KB/s` (`0.878 ms`) |
| `regex_zh_only_768` | 1347 (`1.116`) | 820 (`1.921`) | 970 (`1.559`) | 1032 (`1.109`) | `0.609x` | `400.3 KB/s` (`3.689 ms`) |
| `regex_bilingual_768` | 802 (`1.874`) | 883 (`1.784`) | 952 (`1.588`) | 833 (`1.373`) | `1.101x` | `417.4 KB/s` (`3.537 ms`) |
| `tiktoken_cl100k` | 313 (`4.802`) | **601** (`2.621`) | 574 (`2.634`) | 357 (`3.204`) | **`1.920x`** | `17,843.7 KB/s` (`0.083 ms`) |
| `tiktoken_o200k` | 313 (`4.802`) | **424** (`3.715`) | 454 (`3.330`) | 365 (`3.134`) | **`1.355x`** | `25,231.8 KB/s` (`0.059 ms`) |

*Note: `eval_en` = `1,503 B` (`1,503` chars), `eval_zh` = `1,575 B` (`603` chars), `eval_bilingual` = `1,512 B` (`849` chars), `eval_code_json` = `1,144 B` (`1,144` chars).*

### Key findings & failures observed

1. **Stdlib `re` fails on GPT-4 pre-tokenization (`re.error`)**:
   - Compiling `GPT4_SPLIT_PATTERN` with Python's built-in `re` fails immediately (`error: bad escape \p at position 28`) because stdlib `re` lacks `\p{L}` / `\p{N}` Unicode character properties. The third-party `regex` library is mandatory.
2. **Cross-boundary merge pollution in `BasicByteBPE` (30.3% of merges)**:
   - Without regex pre-tokenization, **155 out of 512 learned merges (`30.3%`)** glue letters to whitespace or punctuation (e.g., `'e '`, `'s '`, `'s, '`, `'s.'`, `'ing '`, `' token'`).
   - On `PUNCTUATION_PROBE` (`token token. token, ...`), `BasicByteBPE` produces **17 unique token IDs** (`49` tokens) vs **12 unique IDs** (`46` tokens) in `RegexByteBPE` and **9** (`33` tokens) in `tiktoken`.
   - `BasicByteBPE` is also ~**10x slower** at encoding (`33.156 ms` vs `3.537 ms` on `eval_bilingual`) because its $O(N^2)$ merge loop scans the entire unsplit byte buffer instead of short regex fragments.
3. **Unseen-script byte fallback & Chinese token inflation**:
   - `regex_en_only_768` collapses on `eval_zh` to **`1.029 bytes/token` (`2.537 tokens/char`)** — virtually raw UTF-8 byte fallback, inflating Chinese token count to **`2.079x`** English. Adding Chinese merges (`regex_bilingual_768`) cuts `eval_zh` tokens by **42.3%** (`1,530 -> 883`).
   - Even in production `tiktoken`, `cl100k_base` requires **`1.920x`** more tokens for `eval_zh` than `eval_en` (`601` vs `313`), whereas `o200k_base` cuts `eval_zh` by **29.5%** (`601 -> 424`, ratio `1.355x`) and `eval_bilingual` by **20.9%** (`574 -> 454`).
4. **Mid-character UTF-8 corruption (`\ufffd`) on naive `ids[:k]` slicing**:
   - Slicing `UTF8_EDGE_PROBE` (`"中文评测🚀UTF-8边界测试：模型、接口与缓存！\n"`) at every prefix cut point `k` and decoding with `errors="replace"` yields `U+FFFD` replacement characters:
     - `regex_en_only_768`: **39 / 62 cuts (`62.9%`)** corrupted
     - `regex_bilingual_768`: **16 / 37 cuts (`43.2%`)** corrupted
     - `tiktoken_cl100k`: **5 / 26 cuts (`19.2%`)** corrupted
     - `tiktoken_o200k`: **1 / 17 cuts (`5.9%`)** corrupted (`cut_k = 4` -> `'中文评测\ufffd'`)
   - Even `o200k_base` still has single-byte/partial-UTF-8 boundaries for rare CJK characters or emojis, so naive token-ID slicing for RAG chunking or streaming previews can silently corrupt output unless aligned to valid UTF-8 boundaries.
5. **Pure-Python vs Rust throughput gap**:
   - On `eval_bilingual`, `RegexByteBPE` runs at **`417.4 KB/s`** vs `tiktoken` `o200k_base` at **`25,231.8 KB/s`** (~**60x** faster than `RegexByteBPE`, ~**567x** faster than `BasicByteBPE`). Pure-Python BPE is great for understanding and small offline experiments, not production hot paths.

## 5. Downstream Utility (P / T Projects)

- **Primary beneficiary — `P6` (bilingual English/Chinese content & editorial pipelines)**:
  - **Model/tokenizer cost rule**: Budget Chinese/bilingual chunks separately rather than applying English `~4 bytes/token` heuristics (`cl100k_base` hits `2.62 B/tok` on ZH vs `4.80 B/tok` on EN; `o200k_base` recovers ~30% tokens on ZH).
  - **Chunking safety rule**: Never slice bilingual text or RAG chunks purely by `ids[i : i + max_tokens]` without checking/snapping UTF-8 boundaries (`decode(..., errors="strict")` catch + boundary step-back), preventing `\ufffd` artifacts inside CJK/emoji text.
- **Secondary beneficiaries — `P3`, `P9` (agent context budgeting & structured JSON/code payloads)**:
  - `eval_code_json` achieves lower compression (`3.13–3.20 B/tok` even in `tiktoken`) than English prose (`4.80 B/tok`), meaning JSON-heavy tool outputs consume ~1.5x more tokens per byte than prose.
