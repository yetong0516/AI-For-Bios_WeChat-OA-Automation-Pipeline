# BioSpark · AI For Bios — WeChat OA Automation Pipeline

> ⚠️ **License 变更公告（2026-08-19）**
> 本项目 License **从 MIT 改为 BSL 1.1**（Business Source License）。
> 简而言之：**可以看、可以学、可以贡献；商业使用需另签授权**。
> 4 年后（2030-08-19）自动转 Apache 2.0。
> 详细规则见 [LICENSE](LICENSE) 与下方"License"章节。

> A [Claude Code Skill](https://code.claude.com/docs/en/skills) that turns a single life-science topic into a review-ready, dual-platform content package — a WeChat Official Account (公众号) long-form illustrated article **and** a Xiaohongshu (小红书) 6-card set — and then **stops at a human-review gate**. It never auto-publishes.

**中文文档 → [README.zh-CN.md](README.zh-CN.md)**

<div align="center">

<img src="assets/biospark-logo.jpg" alt="BioSpark logo" width="108">

### 📣 关注公众号 **AI For Bios** · BioSpark

BioSpark ｜ AI For BioScience 专属平台 —— 全球前沿文献解读、行业动态、算法应用与效率工具，汇聚科研灵感，高效探索新知。

**边缘行者（广州）技术有限公司** 出品

<img src="assets/biospark-wechat-qr.jpg" alt="AI For Bios WeChat QR code" width="150">

<sub>微信扫码关注，或搜索 **「AI For Bios」** · Scan to follow on WeChat</sub>

<sub>本仓库这条产线产出的内容即发布于此公众号 · Content produced by this pipeline is published on the WeChat account **AI For Bios**.</sub>

</div>

---

## What it is

**BioSpark** is a daily content-production line for biology / life-science news, driven by an agent reading [`SKILL.md`](SKILL.md). You give it a topic (or let it discover a fresh one), and it runs a 7-stage pipeline: topic dedup → candidate ranking and editorial gates → multi-source scraping → image filtering → Chinese copywriting and headline workshop → dual-platform rendering → **human review**. On approval, it pushes the article to your WeChat **draft box only** — it never mass-sends.

It is built for the Chinese-language science-communication account **"AI For Bios"** and encodes hard-won rules for producing clean, non-"AI-flavored" Chinese copy and WeChat-paste-surviving inline HTML.

On demand, it also produces a WeChat **newspic** package: three sourced 1080×1440 visual cards (event, evidence, boundary) plus concise plain-text copy. Every card must contain a real, attributable visual; text-only poster fallbacks are rejected.

The **AI4S editorial desk** improves topic and headline decisions without changing the established article voice. It keeps scientific importance separate from WeChat potential, enforces primary-source / validation / China-coverage gates, binds headline claims to evidence, and appends selection, rejection, edit, and outcome feedback for later backtesting.

## Pipeline flow

```mermaid
flowchart TD
    A["阶段 0 · 定日期 + 读去重台账"] --> B["阶段 1 · AI4S 编辑台<br/>候选池 → 双评分 → 事实闸门 → 国内时间差"]
    B --> C["阶段 2 · 多源抓取<br/>site_scraper.py（403 自动回退渲染）"]
    C --> D["阶段 3 · 图片筛选<br/>尺寸 / 比例 / 关键词规则"]
    D --> E["阶段 4 · 中文写稿 + 标题工作台<br/>多公式候选 → 证据绑定 → 标题 QA"]
    E --> F1["阶段 5-GZH · 公众号长图文<br/>内联样式 HTML + 封面 + 套主题"]
    E --> F2["阶段 5-XHS · 小红书<br/>6 张固定卡片"]
    F1 --> G["阶段 6 · 人工审核闸<br/>REVIEW.md · 通过 / 修订 / 跳过"]
    F2 --> G
    G -->|通过| H["仅推进公众号草稿箱<br/>gzh_publish.py --draft-push（绝不群发）"]
    G -->|修订 / 跳过| E
```

## Demo — see the output

Want to see what the pipeline actually produces? **[`demo/`](demo/)** contains one real auto-formatted WeChat article ([HTML](demo/wechat-article-demo.html) + [full-page screenshot](demo/wechat-article-demo.png)), showing the section theming, 6-part academic structure, and paste-surviving inline styles. (Third-party figures are replaced with placeholders.)

![WeChat article formatting demo](demo/wechat-article-demo.png)

## Section themes

Each article is classified into one of four sections, which sets its accent color:

| Section | 中文 | Accent |
| --- | --- | --- |
| Frontier / breakthroughs | 前沿科创 | aqua `#4ecdc4` |
| Top-journal deep read | 顶刊精读 | orange `#ec7a26` |
| People / interviews | 人物专访 | indigo `#6366f1` |
| Tools / how-to | 工具介绍 | blue `#2563eb` |

## Install

This is a Claude Code Skill. Put it where Claude Code discovers skills:

```bash
# Option A — clone into your Claude skills directory
git clone git@github.com:yetong0516/BioSpark_AI-For-Bios_WeChat-OA-Automation-Pipeline.git \
  ~/.claude/skills/ai4s-pipeline

# The editorial desk also requires references/, examples/, and scripts/.
# Do not copy SKILL.md by itself.
```

Restart Claude Code, then trigger it (see below).

## Configure

1. Copy the credential template and fill in your WeChat Official Account keys:

   ```bash
   cp secrets/weixin.example.json secrets/weixin.json
   # edit secrets/weixin.json → appId / appSecret
   ```

   `secrets/weixin.json` is **git-ignored** and must never be committed.
   The article author is **YeYe**, defined by `DEFAULT_AUTHOR` in
   `scripts/gzh_publish.py`. A legacy `author` field in credentials does not override it.

2. Add your machine's **outbound IP** to the WeChat OA IP allowlist
   (设置与开发 → 基本配置 → IP 白名单). Draft-push calls `api.weixin.qq.com` directly.

## Dependencies

- **Python 3.9+** with `requests`, `beautifulsoup4`, `lxml`, `Pillow`
- **Playwright** (Chromium) — for scraping sites behind TLS-fingerprint / 403 walls
- **Chinese fonts** — Microsoft YaHei or SimHei (for card / cover rendering)

```bash
pip install requests beautifulsoup4 lxml Pillow playwright
playwright install chromium
```

## Usage

Trigger keywords (any one activates the skill): `ai4s-xhs`, `生物产线`, `BioSpark`, `公众号`, `小红书产线`, `做一篇`, `产线跑一遍`, `今天的稿子`, `daily draft`.

```
You:  用 BioSpark 给 AlphaFold3 最新进展做今天的稿子
Claude: [activates pipeline]
        Stage 0: dedup against topic_history → drafts/2026-06-19_alphafold3-xxx/
        Stage 1: candidate pool → dual scores → evidence gates → select topic
        Stage 2: parallel scrape Nature / Cell / Broad …
        Stage 3: pick 4 figures → images/figures/fig-1..4
        Stage 4: write article.md + caption + sources.json → headline workshop + QA
        Stage 5: WeChat HTML + cover; 6 Xiaohongshu cards
        Stage 6: write REVIEW.md → STOP, await your review
You:  approve
Claude: log review + push to WeChat draft box (draft only)
```

On-demand WeChat newspic:

```bash
# First create <draft>/newspic.json from examples/newspic.example.json
python3 scripts/newspic.py render <draft>
python3 scripts/gzh_publish.py <draft> --type newspic
python3 scripts/gzh_publish.py <draft> --type newspic --draft-push
```

Newspic reuses the same WeChat AppID/AppSecret configuration as ordinary articles; only the article type and permanent-image payload differ.

### Daily mode

The pipeline ships no built-in scheduler. A daily 08:00 draft can be driven by Claude Code's scheduled-tasks mechanism — see [`scripts/setup_daily_task.md`](scripts/setup_daily_task.md). Scheduled runs **produce a draft and notify you only; they never publish.**

## Safety by design

- **Always stops at the human-review gate.** Publishing is only ever a manual action after you reply `approve`.
- **Draft box only, never mass-send.** Approval pushes to the WeChat draft box; broadcasting is never automated.
- **Original-image and layout contracts.** Every figure records its source page, original asset URL, license, dimensions, and SHA-256. The opening box, 22px section headings, and real-image markup are validated before a draft can be pushed.
- **Editorial lint, not just prompting.** Canned openings, report-like filler, mechanical three-part structure, and oversized paragraphs are checked before handoff.
- **Sensitive-topic caution.** For cancer / clinical / financial topics the output carries a disclaimer — it is science communication, **not medical or investment advice**.

## Repository layout

```
ai4s_pipeline/
├── SKILL.md                    Operating spec (the skill manifest)
├── THIRD_PARTY_NOTICES.md      Open-source attribution and notices
├── scripts/
│   ├── ai4s_topic_editor.py    16-point ranking, evidence gates, headline QA
│   ├── gzh_contract.py          Stable layout, image provenance, and editorial lint
│   ├── newspic.py              Deterministic WeChat newspic renderer and validator
│   ├── site_scraper.py         Multi-source scraper (stage 2)
│   ├── screenshot_cards.py     HTML → PNG card / cover renderer
│   ├── gzh_publish.py          WeChat draft validate + --draft-push
│   ├── gzh_theme.py            Recolor HTML by section theme
│   ├── fetch_openfig.py        Download exact image bytes from open paper pages
│   └── setup_daily_task.md     Daily-cron config doc
├── references/                 AI4S rubric, headline playbook, provenance
├── examples/                   Candidate, headline, and feedback examples
├── tests/                      Editorial-desk unit tests
├── templates/                  WeChat inline-style contract, themes, XHS card CSS
├── state/                      Runtime ledgers (dedup / review) — git-ignored
├── secrets/
│   └── weixin.example.json     Credential template (real weixin.json is git-ignored)
└── drafts/                     Runtime output packages — git-ignored
```

## License

**[Business Source License 1.1 (BSL 1.1)](LICENSE)** — © BioSpark / AI For Bios

| 你想做什么 | 需要授权吗？ |
|----------|------------|
| 读源码 / 改着玩 / 个人学习 | ❌ 不需要 |
| 学术研究 / 教学 | ❌ 不需要 |
| 提 PR / Issue / 翻译 / 文档贡献 | ❌ 不需要 |
| 非商业的开源衍生项目（同 license + 注明出处）| ❌ 不需要 |
| 商业产品 / SaaS 服务 / 内容商业化运营 | ⚠️ **需要单独签商业授权** |
| 微信公众号 / 小红书 / 任何变现账号用本工具生产内容 | ⚠️ **需要单独签商业授权** |

> Change Date：**2030-08-19**（届时自动转 **Apache License 2.0**，彻底开源）。
> 商业授权联系：[open-source@biospark.example](mailto:open-source@biospark.example)（占位地址，发布前请替换为真实邮箱）

---

*Runtime output (`drafts/`), credentials (`secrets/weixin.json`), and internal ledgers (`state/`, `STATUS.md`) are intentionally excluded from this repository.*
