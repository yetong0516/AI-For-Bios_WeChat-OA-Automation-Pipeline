# 开源参考与整合边界

本文件说明 AI For Bios 选题/标题层参考了哪些公开项目，以及实际复用了什么。

## bigpeng-hot-gzh

- 项目：<https://github.com/BigPengSays/bigpeng-hot-gzh>
- 许可证：MIT，Copyright (c) 2026 BigPeng
- 用法：改写并迁移其“多公式生成、标题承诺、事实数字检查、避免同义改写”的方法到 AI4S 场景。
- 边界：没有复制真实标题语料或作者宣传素材；AI4S 专属评分、母题和事实闸门由 AI For Bios 原创。

MIT notice 见仓库根目录 `THIRD_PARTY_NOTICES.md`。

## Science-Newsworthy

- 项目：<https://github.com/PiLab-ZJU/Science-Newsworthy>
- 许可证：MIT，Copyright (c) 2026 PiLab-ZJU
- 用法：参考其“预测科研论文是否获得主流媒体报道”以及将新闻价值拆成可解释信号的研究设计。
- 边界：本次未复制其训练、抓取、基线或分析代码；AI For Bios v1 是轻量的人机协作评分层，不需要 LoRA 或其数据集。

## arxiv-digest

- 项目：<https://github.com/Yilgrimage/arxiv-digest>
- 仓库 README 标注 MIT，但当前快照没有独立 LICENSE 文件。
- 用法：参考“候选池 → LLM 分维度评估 → 程序重排 → 保存历史”的架构。
- 边界：未复制其代码；AI For Bios 使用自己的 16 分 AI4S 传播指标与状态文件。

## SciTechNews

- 项目：<https://github.com/ronaldahmed/scitechnews>
- 当前仓库快照未发现 LICENSE 文件。
- 用法：只参考其“科研论文与 science journalism/press release 对齐、先做内容计划再生成摘要”的研究思路。
- 边界：未复制代码、模型或数据。若未来要使用其数据集或模型，先单独确认许可与数据来源条款。

## 微信贴图模式

- Poster Studio：<https://github.com/joeseesun/poster-studio>，MIT。参考多比例画布、参数化内容和版本化导出。
- puppeteer-social-image：<https://github.com/chrisvxd/puppeteer-social-image>，MIT。参考 HTML/CSS 参数化渲染和图片裁切锚点。
- 边界：本次只学习产品与架构思路，没有复制两个项目的源码，不引入其 Node/Next.js/Fabric.js 依赖。
