# AI For Bios · WeChat OA Content Pipeline

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/ai-for-bios/logo-horizontal-dark.png">
  <img src="assets/ai-for-bios/logo-horizontal-light.png" alt="AI For Bios" width="380">
</picture>

AI × Life Sciences · Research, industry and scientific tools

[Workflow](SKILL.md) · [Newspic design](references/newspic_design.md) · [Brand guide](references/brand_identity.md) · [中文文档](README.zh-CN.md)

<img src="assets/ai-for-bios/wechat-qr.png" alt="AI For Bios WeChat QR code" width="132"><br>
<sub>Scan to follow AI For Bios on WeChat</sub>
</div>

## Overview

An agent-driven AI4S editorial pipeline for Chinese-language science communication. It discovers and verifies research, selects attributable visuals, edits and renders the requested format, and delivers verified WeChat drafts. The author is **YeYe**. Long-form articles and multi-image posts are independent formats; Xiaohongshu cards are optional.

## Recent progress (September–December 2026)

| Area | Current workflow |
| --- | --- |
| Brand | AI For Bios name confirmed on November 17; blue two-nucleus cell mark, lavender cytoplasm, avatar, wordmarks and page headers. |
| Editorial selection | Scientific importance `/10`, WeChat potential `/16`, primary-source and validation checks, China coverage, evidence-linked headline QA. |
| Long-form | Stable inline HTML, previous-articles line, adjoining section pill and opening box, 22px headings, original images and concise captions; provenance and editorial lint. |
| WeChat newspic | 3–20 pages at 1080×1440 with branded headers, full-bleed sourced covers, multi-image evidence layouts and closing pages. Ordered image payloads and readback. |
| Events | Domestic AI4S events roundup, QR-code schedule rows and separate forum/event pages. |
| Draft delivery | Authorized production runs save after local checks, with full duplicate checks, existing draft protection and post-write readback. Editors review and publish manually in WeChat. |

Recent production includes Claude Conjectures, Broad SCOUT, Arc Devo, Google DeepMind Science Skills, CELLxGENE Census and Chinese AI4S event roundups. Operational drafts and verification records are kept locally.

## Output formats

**Long-form article.** `article.md`, `gongzhonghao.html`, `cover_gzh.png` (1800×766), and `sources.json`. See the [historical formatting demo](demo/README.md) and [current article shell](templates/gongzhonghao_shell.html).

**WeChat newspic.** `newspic.json`, 3–20 ordered 1080×1440 PNGs, and concise plain-text copy. Pages follow the subject and evidence.

Use declarative headlines for the post, cover, and every page. The [headline checks](scripts/newspic_titles.py) run during validation, rendering, and draft preparation. They flag common questions, teaser phrases, and formulaic speaker introductions. Put names and roles in the guest line and lead with the point. Editors still check the underlying evidence, attribution, and uncertainty.

<div align="center">
<table><tr>
<td align="center"><img src="demo/newspic/showcase-cover.png" alt="Full-bleed cover layout" width="220"><br>Cover</td>
<td align="center"><img src="demo/newspic/showcase-evidence.png" alt="Evidence page layout" width="220"><br>Evidence</td>
<td align="center"><img src="demo/newspic/showcase-ending.png" alt="Conclusion page layout" width="220"><br>Conclusion and limits</td>
</tr></table>
</div>

<sub>Layout illustrations from the published [wechat-newspic-skill](https://github.com/yetong0516/wechat-newspic-skill). Demo visuals are illustrative. Production posts use sourced visuals.</sub>

## Workflow

```mermaid
flowchart TD
    A[Topic deduplication] --> B[Candidate scoring and fact checks]
    B --> C[Source and image provenance]
    C --> D[Chinese editing and headline QA]
    D --> E[Long-form article]
    D --> F[Newspic]
    D --> I[Optional Xiaohongshu cards]
    E --> G[Local validation]
    F --> G
    I --> G
    G -->|Authorized WeChat task| H[Deduplicate and create or update draft]
    H --> J[Read back content and verify uniqueness]
    J --> K[Human review in WeChat]
```

Workflow-level verification includes full draft-list lookup, protecting editor changes and comparing the saved result. `gzh_publish.py` supplies the lower-level validation, upload and draft API operations. Publication is a manual action in WeChat.

Article themes include 前沿科创 (aqua `#4ecdc4`), 顶刊精读 (orange `#ec7a26`), 人物专访 (indigo `#6366f1`) and 工具介绍 (blue `#2563eb`). The 线下活动 section uses the [event calendar layout](references/newspic_events.md).

## Installation and usage

Clone the complete working tree from GitHub. Point your agent at [SKILL.md](SKILL.md) or install it in the agent's skills directory.

```bash
git clone https://github.com/yetong0516/AI-For-Bios_WeChat-OA-Automation-Pipeline.git
cd AI-For-Bios_WeChat-OA-Automation-Pipeline
python3 -m pip install requests beautifulsoup4 lxml Pillow playwright 'qrcode[pil]' PyMuPDF
python3 -m playwright install chromium
```

Requires Python 3.9+ and Chinese fonts. Rendering and offline checks do not require WeChat credentials.

```bash
python3 scripts/gzh_publish.py <draft>              # validate an article
python3 scripts/newspic.py render <draft>           # render newspic
python3 scripts/newspic.py validate <draft>         # validate pages
python3 -m unittest discover -s tests -v            # offline regression tests
```

For an authorized draft operation, copy `secrets/weixin.example.json` to local `secrets/weixin.json`, configure the account and IP allowlist, then follow the [workflow](SKILL.md) for full duplicate checks, existing-draft protection and readback. Use `--draft-push` to add or `--draft-update <media_id>` to update; add `--type newspic` for image posts. The [daily-task guide](scripts/setup_daily_task.md) describes scheduling.

## Repository guide

| Path | Purpose |
| --- | --- |
| [`scripts/ai4s_topic_editor.py`](scripts/ai4s_topic_editor.py) | Candidate scoring, headline QA, feedback |
| [`scripts/gzh_contract.py`](scripts/gzh_contract.py) | Article layout, provenance, editorial lint |
| [`scripts/newspic.py`](scripts/newspic.py) | Multi-page renderer, validation, preview payload |
| [`scripts/newspic_events.py`](scripts/newspic_events.py) | Event calendar and QR codes |
| [`scripts/gzh_publish.py`](scripts/gzh_publish.py) | Draft validation, uploads, add and update |
| [`references/`](references/) · [`templates/`](templates/) | Editorial, brand and layout contracts |
| [`examples/`](examples/) · [`tests/`](tests/) | Input examples and offline regression tests |

## License and contact

[Business Source License 1.1](LICENSE), Change Date 2030-08-19, Change License Apache 2.0. Commercial licensing: [yetong0516@gmail.com](mailto:yetong0516@gmail.com). See [COPYRIGHT.md](COPYRIGHT.md), [NOTICE.md](NOTICE.md), and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for content rights, contacts, and third-party notices. Operated by 边缘行者（广州）技术有限公司.

Runtime drafts, internal ledgers, credentials and account readback data are kept locally and excluded from Git. Historical contract IDs remain compatible with existing drafts.

© 2026 AI For Bios · Based on AI For Bios WeChat OA Automation Pipeline · Licensed under BSL 1.1. [Repository](https://github.com/yetong0516/AI-For-Bios_WeChat-OA-Automation-Pipeline).
