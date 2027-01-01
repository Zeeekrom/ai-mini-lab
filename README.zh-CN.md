# T1 · AI 小实验室

[![English](https://img.shields.io/badge/English-9e9e9e?style=flat-square)](README.md) [![中文](https://img.shields.io/badge/%E4%B8%AD%E6%96%87-1B5E20?style=flat-square)](README.zh-CN.md)

**把好东西缩小了做一遍**。**研究**：一个做完的条目，在笔记本上各跑一次；数字只说明方向，不是正式基准测试。

<p align="center">
  <a href="https://zeeekrom.github.io/ai-mini-lab/film/"><img src="film/preview.jpg" width="720" alt="短片封面：好东西缩小了做一遍，挑一个、缩小、重写、对比"></a><br>
  <b><a href="https://zeeekrom.github.io/ai-mini-lab/film/">▶ 看短片</a></b> · 0:47 · 英文旁白，有字幕
</p>

| | |
|---|---|
| **问题** | 每周都有新的 AI 论文、开源项目和技术冒出来。收藏很容易；要知道它到底有没有用、还是只是看着好看，得自己做一遍。 |
| **我做了什么** | 一个开源（MIT 许可）的小实验室：每次挑一样新东西，缩到几天能做完的大小，自己从头重写最关键的那一块，并保留原作者的许可声明。条目 01 是一个小的字节级分词器（模型读文字之前，先把文字切成「词元」的那一步），照开源的 minbpe 重写，再拿 OpenAI 的 tiktoken 在中英文上对比。做大了的实验已经拆出来，成了五个子项目。 |
| **关键取舍** | 自己重写，不只是跑一遍，因为只有做了才看得到哪里会坏；对比的对象选成熟的生产级工具，不只和自己的版本比。没写许可、或只许非商用的代码一律不复制，只放链接。 |
| **结果** | 做完 1 个条目，花费 $0（7 个单元测试通过；在笔记本 CPU 上各跑一次）。其中：不先按词切分就直接合并时，学到的 512 个合并里有 30.3% 把字母和空格或标点粘在一起；同一段中文，tiktoken 的新词表比旧词表少用 29.5% 的词元（601 → 424）。测试文本很小（每段 1.1 到 1.6 KB），数字只说明方向。 |
| **我做的，AI 做的** | 代码由 AI 编程智能体写（条目 01 是 Antigravity，后来的 README 改动是 Claude Code）；规格、规则、怎么检查，以及每次接受或拒绝，由我定。这个项目里，检查是单元测试、和 tiktoken 的正面对比，以及我故意去找的五个失败点。 |
| **出过的问题和局限** | Python 自带的正则模块连 GPT-4 的切词规则都编译不了；跑一遍就暴露了，得换一个库。局限：目前只有一个条目，每项只在笔记本 CPU 上跑一次，我写的纯 Python 版本比 tiktoken 慢约 60 倍。 |
| **用了什么** | Python · pytest · tiktoken · regex · Antigravity |

<a href="images/poster.zh.jpg"><img src="images/poster.zh.jpg" width="300" alt="一页海报"></a>

**一页海报** · [English](images/poster.en.jpg)

> [!IMPORTANT]
> **想看完整的项目材料？** 设计说明、结构图、数据和关键代码都在里面。如果你有我的简历，点简历里的“Project notes”就能直接查看；也可以留个邮箱，我给你开通。
>
> [![找我要项目材料](https://img.shields.io/badge/%E6%89%BE%E6%88%91%E8%A6%81%E9%A1%B9%E7%9B%AE%E6%9D%90%E6%96%99-f0b44c?style=for-the-badge)](https://invite.evanh.dev/zh/request/) [![已经开通？登录 →](https://img.shields.io/badge/%E5%B7%B2%E7%BB%8F%E5%BC%80%E9%80%9A%EF%BC%9F%E7%99%BB%E5%BD%95%20%E2%86%92-2d5aa0?style=for-the-badge)](https://invite.evanh.dev/zh/t1/)

## 想法

每周都有新论文、新仓库、新玩法，收藏很容易，弄懂要自己做。每次挑一个，缩到几天能做完的大小，复现最关键的那一块：

- AI 论文里的一个结果；
- 一个开源应用，或者官方仓库里的一项新功能；
- 官方公开的 CI/CD 流程、智能体流程；
- 用 AI 做的界面、美术、交互、网站和小游戏。

**目的**：花小代价判断一样东西是真有用还是只是好看，把真有用的零件交给其他项目。每次留一个能跑的例子和一页记录，失败的也写。

## 已孵化出的五个专项

从 T1 的日常孵化范围里，目前已衍生出五个独立专题实验室：

- **T1.1 · AI 代码安全指纹与脆弱性 Lab**：防止 AI 编程智能体生成趋同代码风格与架构导致批量利用（[展示草稿](https://github.com/Zeeekrom/ai-code-security-showcase/blob/main/README.zh-CN.md)）。
- **T1.2 · P-Teardown（跨语言系统反拆）**：跨语言积木式系统反拆（[展示草稿](https://github.com/Zeeekrom/p-teardown-showcase/blob/main/README.zh-CN.md)）。
- **T1.3 · 硬件 AI 逆向**：自己写一个手机 App，管好几样每天用的设备：AR 眼镜上出字幕、译文和提示，耳机里听翻译、问 AI，智能手环上看记录、收提醒（[原型展示](https://github.com/Zeeekrom/ar-glasses-ai-reverse-showcase/blob/main/README.zh-CN.md)）。
- **T1.4 · 本地模型部署**：在 8 GB 显存 + 32 GB 内存笔记本上实测本地模型部署对实际生产生活到底有没有真帮助，还是只是硬件折腾（[展示草稿](https://github.com/Zeeekrom/local-model-deployment-showcase/blob/main/README.zh-CN.md)）。
- **T1.5 · AI Infrastructure Research**：研究智能体底下那一层；已立项，还没开工；展示页：[ai-infrastructure-research-showcase](https://github.com/Zeeekrom/ai-infrastructure-research-showcase/blob/main/README.zh-CN.md)。

## 实验条目

| # | 条目 | 出处与许可 | 关键实测结论 | 受益项目 |
|---|---|---|---|---|
| 01 | [干净室复现 Byte-level BPE 与中英双语 Token 开销实测](entries/01-bpe-tokenization-en-zh/README.zh-CN.md) | [`karpathy/minbpe`](https://github.com/karpathy/minbpe)（`MIT`）对照 [`openai/tiktoken`](https://github.com/openai/tiktoken)（`MIT`） | 从零实现 `BasicByteBPE` 与 `RegexByteBPE`（7 项单测全过）；实证无正则合并导致 `30.3%` 跨边界污染、纯英文 BPE 跑中文开销暴涨 `2.079x`、`o200k_base` 比 `cl100k_base` 省 `29.5%` 中文 token，以及 `ids[:k]` 暴力切片带来 `5.9%–62.9%` 的 UTF-8 `U+FFFD` 乱码率 | `P6`、`P3`、`P9` |

条目固定模板：[entries/TEMPLATE.zh-CN.md](entries/TEMPLATE.zh-CN.md)。

## 状态

第 1 个条目已完成，包含可运行代码、单元测试与实测对比数据（`$0` 纯 CPU 复现）。属于 T 系列：[T0 · 技术实验室](https://github.com/Zeeekrom/t0-tech-lab/blob/main/README.zh-CN.md)。

你要是碰到过同样的问题，我很想听听你当时卡在哪：[领英私信我](https://www.linkedin.com/in/evan-h-165976301/)，或发邮件到 [yuxianghuang2026@gmail.com](mailto:yuxianghuang2026@gmail.com)。

最后更新于 2026 年 12 月 31 日。这是个人的独立研究，和文中提到的厂商没有关系，也没有得到它们的认可。

© 2026 AI Mini Lab，以 [MIT 许可](LICENSE)发布；[`film/`](film/LICENSE) 里的短片除外，保留所有权利。这里复现的别人的项目和论文保留各自的许可，每个条目里注明出处。
