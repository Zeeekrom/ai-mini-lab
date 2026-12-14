# T1 · AI Mini Lab

[![English](https://img.shields.io/badge/English-1B5E20?style=flat-square)](README.md) [![中文](https://img.shields.io/badge/%E4%B8%AD%E6%96%87-9e9e9e?style=flat-square)](README.zh-CN.md)

**Rebuild good things at a small size**

<a href="images/poster.en.jpg"><img src="images/poster.en.jpg" width="300" alt="One-page poster of the lab"></a>

**One-page poster**

> [!IMPORTANT]
> **Invite-only reading room: the full write-up of this project.** Design notes, diagrams, data and selected code that this page leaves out. First time here? Request access first: sign-in codes go only to approved emails.
>
> [![Request access](https://img.shields.io/badge/Request%20access-f0b44c?style=for-the-badge)](https://invite.evanh.dev/request/) [![Already approved? Sign in →](https://img.shields.io/badge/Already%20approved%3F%20Sign%20in%20%E2%86%92-2d5aa0?style=for-the-badge)](https://invite.evanh.dev/t1/)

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
- **T1.3 · AR Glasses AI Reverse** — mapping Bluetooth protocols on everyday AR glasses to DIY new features and custom tools ([showcase draft](https://github.com/Zeeekrom/ar-glasses-ai-reverse-showcase)).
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

Last updated 13 December 2026. An independent personal study, not affiliated with or endorsed by any vendor named here.

© 2026 AI Mini Lab. Released under the [MIT License](LICENSE). Other people's projects and papers that are reproduced here keep their own licences and are credited in each entry.
