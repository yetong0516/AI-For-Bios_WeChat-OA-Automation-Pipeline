# AI For Bios · 公众号内容产线

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/ai-for-bios/logo-horizontal-dark.png">
  <img src="assets/ai-for-bios/logo-horizontal-light.png" alt="AI For Bios" width="380">
</picture>

AI × 生命科学 · 前沿研究、产业动态与科研工具

[使用规范](SKILL.md) · [微信贴图设计](references/newspic_design.md) · [品牌规范](references/brand_identity.md) · [English](README.md)

<img src="assets/ai-for-bios/wechat-qr.png" alt="AI For Bios 公众号二维码" width="132"><br>
<sub>微信扫码关注 AI For Bios</sub>
</div>

## 项目简介

一条由 Agent 驱动的 AI4S 内容产线，覆盖选题、事实核查、真实图源筛选、中文编辑、移动端排版与微信草稿交付。根据任务制作公众号长文或多页微信贴图，作者统一为 **YeYe**。小红书卡片保留为按需输出。

## 近期进展（2026 年 9–12 月）

| 模块 | 当前版本 |
| --- | --- |
| 品牌 | 11 月 17 日统一定名 AI For Bios；采用蓝色双核、浅紫胞质标志，配套头像、横竖版 Logo、贴图页眉与关注图。 |
| 选题 | AI4S 科学重要性 `/10`、微信传播势能 `/16`；核一手来源、发布时间、验证层级和中文媒体覆盖，标题绑定证据。 |
| 公众号长文 | 固定「往期精选」首行、板块胶囊与观点框紧贴、22px 分节标题、真图与短图注；新增原图字节/截图/PDF 裁图溯源与文风校验。 |
| 微信贴图 | 从三页扩展为 3–20 页（1080×1440），同一品牌页眉、满版真实原图封面、多图证据组合、结论及科学边界；支持图序、裁切与永久素材回读。 |
| 线下活动 | 12 月新增活动栏目，速览逐场附通知二维码，专题页介绍不同圆桌、分会和实操。 |
| 草稿交付 | 已授权任务完成本地核验后自动入箱；全量查重、原 ID 更新、保留后台编辑、写后回读，用户在后台审核与发布。 |

近期实践涵盖 Claude Conjectures、Broad SCOUT、Arc Devo、Google DeepMind Science Skills、CELLxGENE Census 等研究/工具，以及国内 AI4S 线下活动合集。稿件、研究记录及后台回读证据保存在本机。

## 两种微信内容模式

### 公众号长文

`article.md` + `gongzhonghao.html` + `cover_gzh.png`（1800×766）+ `sources.json`。按栏目主题色排版，使用公众号可保留的内联样式。查看[历史排版演示](demo/README.md)和[当前文章模板](templates/gongzhonghao_shell.html)。

### 微信贴图（newspic）

`newspic.json` + 按顺序编号的 3–20 张图片 + 80–180 汉字配文。封面、证据页及结尾按题材组合。每张图均有来源记录，长文与贴图各自独立交付。

主标题、封面和内页标题直接陈述有依据的事实、观点或限制。校验、渲染和草稿预检默认运行[标题检查](scripts/newspic_titles.py)，发现常见问句或悬念式标题时指出具体位置。访谈直接写观点，姓名和职务另列。事实、归属和适用范围仍须对照原始来源核实。

<div align="center">
<table><tr>
<td align="center"><img src="demo/newspic/showcase-cover.png" alt="满版封面布局" width="220"><br>满版封面</td>
<td align="center"><img src="demo/newspic/showcase-evidence.png" alt="证据页布局" width="220"><br>证据页</td>
<td align="center"><img src="demo/newspic/showcase-ending.png" alt="结尾页布局" width="220"><br>结论与边界</td>
</tr></table>
</div>

<sub>排版演示取自已公开的 [wechat-newspic-skill](https://github.com/yetong0516/wechat-newspic-skill)，示意数据仅用于演示布局。正式内容使用有溯源的真实素材。</sub>

## 产线流程

```mermaid
flowchart TD
    A[选题去重] --> B[候选双评分与事实核验]
    B --> C[真实素材与授权记录]
    C --> D[中文编辑与标题 QA]
    D --> E[公众号长文]
    D --> F[微信贴图]
    D --> I[小红书卡片（按需）]
    E --> G[本地事实与排版核验]
    F --> G
    I --> G
    G -->|微信制作任务已授权| H[草稿查重 · 创建或原 ID 更新]
    H --> J[回读正文、封面、图序与唯一性]
    J --> K[用户后台审核]
```

只找选题时停在候选单。涉及微信时，完整查重、后台内容快照保护及写后回读由交付流程编排；`gzh_publish.py` 提供底层校验与草稿 API。真实发布始终由用户在微信后台完成。

| 栏目 | 主题色 |
| --- | --- |
| 前沿科创 | `#4ecdc4` |
| 顶刊精读 | `#ec7a26` |
| 人物专访 | `#6366f1` |
| 工具介绍 | `#2563eb` |
| 线下活动 | [活动日历版式](references/newspic_events.md) |

## 安装与使用

从 GitHub 克隆完整目录，作为 Agent 的项目级技能或放进其技能目录。

```bash
git clone https://github.com/yetong0516/AI-For-Bios_WeChat-OA-Automation-Pipeline.git
cd AI-For-Bios_WeChat-OA-Automation-Pipeline
python3 -m pip install requests beautifulsoup4 lxml Pillow playwright 'qrcode[pil]' PyMuPDF
python3 -m playwright install chromium
```

需要 Python 3.9+ 与可用的中文字体。本地出图无需微信凭证。让 Agent 阅读 [SKILL.md](SKILL.md)，例如“找最近 48 小时 AI4S 候选”或“把这篇论文做七页微信贴图”。

```bash
# 长文校验
python3 scripts/gzh_publish.py <draft>
# 贴图渲染与校验
python3 scripts/newspic.py render <draft>
python3 scripts/newspic.py validate <draft>
# 离线回归测试
python3 -m unittest discover -s tests -v
```

若要写入微信草稿箱，先复制 `secrets/weixin.example.json` 为本地 `secrets/weixin.json`，配置账号及调用方 IP 白名单。根据 [交付流程](SKILL.md#阶段-6本地审核草稿交付与远端验收) 全量查重和保护后台稿件后，使用 `--draft-push` 或 `--draft-update <media_id>`，贴图加 `--type newspic`。新旧稿均须回读。定时配置见 [setup_daily_task.md](scripts/setup_daily_task.md)。

## 主要目录

| 路径 | 用途 |
| --- | --- |
| [`scripts/ai4s_topic_editor.py`](scripts/ai4s_topic_editor.py) | 双评分、标题 QA、编辑反馈 |
| [`scripts/gzh_contract.py`](scripts/gzh_contract.py) | 长文内联样式、图片溯源、文风校验 |
| [`scripts/newspic.py`](scripts/newspic.py) | 多页贴图渲染、校验、预览载荷 |
| [`scripts/newspic_events.py`](scripts/newspic_events.py) | 活动日历与二维码 |
| [`scripts/gzh_publish.py`](scripts/gzh_publish.py) | 微信草稿校验、上传、创建与更新 |
| [`references/`](references/) · [`templates/`](templates/) | 编辑规范、品牌、版式与来源合同 |
| [`examples/`](examples/) · [`tests/`](tests/) | 结构示例与离线回归测试 |

## 许可与联系

代码依据 [Business Source License 1.1](LICENSE)，Change Date 为 2030-08-19，Change License 为 Apache 2.0。商业使用授权请联系 [yetong0516@gmail.com](mailto:yetong0516@gmail.com)。内容版权、转载及素材权利见 [COPYRIGHT.md](COPYRIGHT.md)、[NOTICE.md](NOTICE.md)、[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。运营主体为边缘行者（广州）技术有限公司。

运行稿件、内部台账、账号凭证与回读数据保存在本机并由 Git 忽略。历史合同标识兼容既有稿件。

© 2026 AI For Bios · Based on AI For Bios WeChat OA Automation Pipeline · Licensed under BSL 1.1。[仓库地址](https://github.com/yetong0516/AI-For-Bios_WeChat-OA-Automation-Pipeline)。
