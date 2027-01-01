# T1 · AI Mini Lab

[![English](https://img.shields.io/badge/English-1B5E20?style=flat-square)](README.md) [![中文](https://img.shields.io/badge/%E4%B8%AD%E6%96%87-9e9e9e?style=flat-square)](README.zh-CN.md)

**Rebuild good things at a small size**. **Research**: one finished entry, run once on a laptop; the numbers show a direction, not a benchmark.

<p align="center">
  <a href="https://zeeekrom.github.io/ai-mini-lab/film/"><img src="film/preview.jpg" width="720" alt="Film cover: good things, rebuilt small. Pick one, shrink it, rebuild it, compare it"></a><br>
  <b><a href="https://zeeekrom.github.io/ai-mini-lab/film/">▶ Watch the film</a></b> · 0:47 · narrated, with captions
</p>

| | |
|---|---|
| **Problem** | New AI papers, repositories and techniques appear every week. Bookmarking one is easy; knowing whether it is really useful, or only looks good, takes building it once. |
| **What I built** | An open-source (MIT) lab where each entry takes one new thing, shrinks it to a few days' work and rebuilds the key part from scratch, keeping the original's licence notices. Entry 01 is a small byte-level tokenizer (the step that cuts text into tokens before a language model reads it), rebuilt after the open-source minbpe and compared with OpenAI's tiktoken on English and Chinese text. Five larger experiments have since been split out as sub-projects. |
| **Key choice** | Rebuild it myself rather than only run it, because building shows where it breaks, and compare it with a production-grade tool rather than only with my own version. Code with no licence, or a non-commercial one, is never copied: only linked. |
| **Results** | One entry finished, at a cost of $0 (7 unit tests pass; one run on a laptop CPU). In it, 30.3% of the 512 merges learned without splitting text into words first glue a letter to a space or punctuation, and tiktoken's newer vocabulary needs 29.5% fewer tokens than its older one for the same Chinese text (601 → 424). The test texts are small (1.1 to 1.6 KB each), so the numbers show a direction only. |
| **My part, AI's part** | AI coding agents wrote the code (Antigravity for entry 01, Claude Code for the later README work). I set the spec and the rules, decided how each result is checked, and accepted or rejected every change. Here, the checks are unit tests, a head-to-head run against tiktoken, and five failure points I went looking for on purpose. |
| **What went wrong, and limits** | Python's built-in pattern-matching module could not even compile GPT-4's word-splitting pattern; the run exposed it, and a different library was needed. Limits: one entry so far, one run per measurement on a laptop CPU, and my pure-Python version is about 60 times slower than tiktoken. |
| **Tools** | Python · pytest · tiktoken · regex · Antigravity |

<a href="images/poster.en.jpg"><img src="images/poster.en.jpg" width="300" alt="One-page poster"></a>

**One-page poster** · [中文](images/poster.zh.jpg)

> [!IMPORTANT]
> **Want the full project materials?** Design notes, diagrams, data and selected code. If you have my résumé, click “Project notes” in it to read them; or leave your email and I'll open them for you.
>
> [![Ask for the materials](https://img.shields.io/badge/Ask%20for%20the%20materials-f0b44c?style=for-the-badge)](https://invite.evanh.dev/request/) [![Already have access? Sign in →](https://img.shields.io/badge/Already%20have%20access%3F%20Sign%20in%20%E2%86%92-2d5aa0?style=for-the-badge)](https://invite.evanh.dev/t1/)

## The idea

New papers, repositories and techniques appear every week. Saving them is easy; understanding one takes doing it. Each time I pick one, shrink it to a few days' work and reproduce the part that matters:

- one result from an AI paper;
- an open-source application, or a new feature in an official repository;
- a published CI/CD pipeline or agent workflow;
- interfaces, art, interaction, websites and small games made with AI.

**Purpose:** find out cheaply whether something is useful or only looks good, and pass the useful parts to other projects. Each entry leaves a working example and a one-page record, failures included.

## Incubated tracks

Five focused research tracks have grown out of T1's incubation scope into their own labs:

- **T1.1 · AI Code Security Lab** — preventing homogeneous AI code styles and project architectures from enabling batch exploits ([showcase draft](https://github.com/Zeeekrom/ai-code-security-showcase)).
- **T1.2 · P-Teardown** — cross-language system teardown ([showcase draft](https://github.com/Zeeekrom/p-teardown-showcase)).
- **T1.3 · Hardware AI Reverse** — one phone app of my own for several devices I use every day: captions, translation and hints on AR glasses, translation and the AI in earphones, records and reminders on a smart band ([prototype showcase](https://github.com/Zeeekrom/ar-glasses-ai-reverse-showcase)).
- **T1.4 · Local Model Deployment** — testing on an 8 GB VRAM laptop whether local LLMs genuinely help real work and daily life or are just hardware flexing ([showcase draft](https://github.com/Zeeekrom/local-model-deployment-showcase)).
- **T1.5 · AI Infrastructure Research** — studying the layer underneath agents; launched, not started yet; showcase: [ai-infrastructure-research-showcase](https://github.com/Zeeekrom/ai-infrastructure-research-showcase).

## Entries

| # | Entry | Upstream & License | Key Result | Downstream |
|---|---|---|---|---|
| 01 | [Bilingual Byte-Level BPE Reproduction & EN/ZH Token Cost Benchmark](entries/01-bpe-tokenization-en-zh/README.md) | [`karpathy/minbpe`](https://github.com/karpathy/minbpe) (`MIT`) vs [`openai/tiktoken`](https://github.com/openai/tiktoken) (`MIT`) | Clean-room `BasicByteBPE` vs `RegexByteBPE` (`7` tests passing); shows `30.3%` cross-boundary merge pollution without regex, `2.079x` ZH cost spike on EN-only BPE, `29.5%` ZH token savings in `o200k_base` vs `cl100k_base`, and `5.9%–62.9%` UTF-8 `U+FFFD` corruption on naive `ids[:k]` slicing | `P6`, `P3`, `P9` |

Entry format template: [entries/TEMPLATE.md](entries/TEMPLATE.md).

## Status

Entry 01 is complete with runnable code, unit tests, and measured benchmarks (`$0` CPU-only). Part of the T series: [T0 · Technology Lab](https://github.com/Zeeekrom/t0-tech-lab).

If you have run into the same problem, I would like to hear where you got stuck: [message me on LinkedIn](https://www.linkedin.com/in/evan-h-165976301/) or email [yuxianghuang2026@gmail.com](mailto:yuxianghuang2026@gmail.com).

Last updated 31 December 2026. An independent personal study, not affiliated with or endorsed by any vendor named here.

© 2026 AI Mini Lab. Released under the [MIT License](LICENSE), except the film in [`film/`](film/LICENSE), which is all rights reserved. Other people's projects and papers that are reproduced here keep their own licences and are credited in each entry.
