# T1 · AI 小实验室

[![English](https://img.shields.io/badge/English-9e9e9e?style=flat-square)](README.md) [![中文](https://img.shields.io/badge/%E4%B8%AD%E6%96%87-1B5E20?style=flat-square)](README.zh-CN.md)

**把好东西缩小了做一遍**

<a href="images/poster.en.jpg"><img src="images/poster.en.jpg" width="300" alt="一页海报（英文）"></a>

**一页海报（英文）**

> [!IMPORTANT]
> **受邀资料室：这个项目的完整介绍。** 有本页没放的设计说明、结构图、数据和关键代码。第一次来请先申请，获批的邮箱才收得到登录验证码。
>
> [![申请查看](https://img.shields.io/badge/%E7%94%B3%E8%AF%B7%E6%9F%A5%E7%9C%8B-f0b44c?style=for-the-badge)](https://invite.evanh.dev/zh/request/) [![已获批准？登录 →](https://img.shields.io/badge/%E5%B7%B2%E8%8E%B7%E6%89%B9%E5%87%86%EF%BC%9F%E7%99%BB%E5%BD%95%20%E2%86%92-2d5aa0?style=for-the-badge)](https://invite.evanh.dev/zh/t1/)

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
- **T1.3 · AR 眼镜 AI 逆向**：折腾个人日常 AR 眼镜蓝牙协议，DIY 加新功能与自定义扩展（[展示草稿](https://github.com/Zeeekrom/ar-glasses-ai-reverse-showcase/blob/main/README.zh-CN.md)）。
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

最后更新于 2026 年 12 月 13 日。这是个人的独立研究，和文中提到的厂商没有关系，也没有得到它们的认可。

© 2026 AI Mini Lab，以 [MIT 许可](LICENSE)发布。这里复现的别人的项目和论文保留各自的许可，每个条目里注明出处。
