---
name: ai4s-xhs-pipeline
description: BioSpark 生物资讯日更产线。输入一个生物/生命科学主题（或让我自动找最新热点），经过新闻搜索 → 多源抓取 → 素材筛选 → 中文写稿 → 双平台产出（公众号长图文 + 小红书6卡片），停在人工审核闸等你点头，再由你手动发布。支持一天一篇定时。触发关键词：ai4s-xhs, 生物产线, BioSpark, 公众号, 小红书产线, 做一篇, 产线跑一遍, 从头做一篇, 今天的稿子, daily draft。
---

# ai4s-xhs-pipeline — BioSpark 生物资讯 → 公众号(+小红书) 日更产线

> **当前交付规则（用户2026-11-17持续授权）**：用户要求制作的公众号推文或微信贴图完成事实、素材和排版检查后，自动入公众号草稿箱并完整回读，不再停等逐篇提醒或审批。已有稿先回读、保留后台编辑并更新原ID；新稿全量查重后创建。只找候选、只读审核或用户明确说暂不入箱时按指定范围停止。此规则取代下文旧版「阶段6等待approve」「逐篇授权后入箱」要求；仍绝不发布/群发、不生成未要求的平台产物、不把草稿状态记成published。白名单故障保留授权，恢复后直接继续。

## 用途

一键从一个生物/生命科学主题，到一份**待人工审核的草稿包**（公众号 + 小红书双产出）：

- **输入**：一个生物主题（中/英文均可），或不提供主题（自动搜索最近 7 天热点）
- **输出**：`drafts/<date>_<slug>/` 完整草稿包
  - **公众号**：`gongzhonghao.html`（全内联样式，可粘贴）+ `gongzhonghao.md`（md 备份）+ `cover_gzh.png`（900×383 封面）
  - **小红书**：`card-1.png` ~ `card-6.png`（1080×1440 @2x，3:4 竖版）+ `caption.txt`
  - **微信贴图（按需）**：`newspic-01.png` 起按顺序编号（3–20 张，1080×1440）+ `newspic.json` 短文案
  - **共用**：`article.md`（中文长文）+ `images/figures/fig-*.jpg`（配图）+ `sources.json`（溯源）+ `REVIEW.md`（审核清单）
- **关键**：产线在阶段 6 **停下来等人工审核**，绝不自动发布。

## 触发条件

满足任一即使用：

1. 用户要求做生物/生命科学相关的公众号或小红书内容
2. 提到关键词：`ai4s-xhs`、生物产线、BioSpark、公众号、小红书产线、做一篇、产线跑一遍、从头做一篇、今天的稿子
3. 用户给出一个生物主题，要求生产内容
4. 由每日定时任务触发（见「日更模式」）
5. 用户明确说「做贴图」、「贴图模式」、「小绿书」或 `newspic`；也可从已完成长文按需派生。

## 选题领域（生物 / 生命科学）

聚焦：分子生物学、结构生物学、基因组学、合成生物学、神经科学、免疫学、AI for biology（蛋白结构预测、单细胞、药物设计）、生态与进化。
**优先信源**：Nature / Science / Cell / bioRxiv / NIH / NEJM / Stanford Medicine / MIT News（生物方向）/ Broad Institute / EMBL。

---

## 产线流程（阶段 1–4 共享，阶段 5 分叉双平台，阶段 6 审核闸）

每次生成前必读：

- 涉及账号品牌图、Logo 或页眉时，读取 [品牌图规范](references/brand_identity.md)，使用 `assets/ai-for-bios/` 中用户选定的图标和组合素材。

1. [`references/published_style_baseline.md`](references/published_style_baseline.md)：从两篇已发布参考稿里提取的稳定样式；
2. [`templates/gzh_style.md`](templates/gzh_style.md) 和 [`templates/gongzhonghao_shell.html`](templates/gongzhonghao_shell.html)：唯一 HTML 合同；
3. [`references/editorial_voice.md`](references/editorial_voice.md)：去 AI 味的编辑规则。

### 阶段 0：确定输出目录 + 读历史去重

1. 确定今天日期 `<date>`（YYYY-MM-DD）。
2. **读 `state/topic_history.jsonl`**（不存在则视为空、稍后创建）：收集所有历史 `topic_key` 和 `main_url`。
3. 选题时**跳过**历史里已出现的主题（任何 status 都算用过，避免重复）。
4. 选定后生成 `<slug>`（核心发现的英文 kebab-case），输出目录为 `drafts/<date>_<slug>/`。

### 阶段 1：候选发现 → 编辑评分 → 定题

**目标**：不是随手挑一篇重要论文，而是选出“证据可靠、国内仍有时间差、普通读者五秒能懂”的 AI4S 故事。

自动找题或同时比较多个候选时，先读 [`references/ai4s_editorial_rubric.md`](references/ai4s_editorial_rubric.md)。用户已经指定唯一主题时仍过事实闸门，但不需要制造无关候选。

#### 1a. 建立候选池

1. 用可用的实时搜索工具查用户主题；自动找题时用 3–5 个查询覆盖近 24–72 小时的一手信号、论文和海外科技媒体。可用 Tavily/WebSearch；优先原论文、机构 Research Blog、期刊页面，再用海外媒体判断传播势能。
2. 默认收集 8–15 个候选，跳过 `topic_history.jsonl` 已出现主题。
3. 每个候选至少记录：一句话结果、原始来源、发布时间、验证层级、具体数字、海外传播信号。
4. 反查中文头部媒体并记录查询时间。时间差必须在最终发布前再查一次，不能沿用旧结论。

#### 1b. 双评分与事实闸门

1. 分开给 `scientific_importance /10` 和 8 项传播分（每项 0–2，总分 16）。每项写证据理由，不凭形容词打分。
2. 按 [`examples/ai4s_topic_candidates.example.json`](examples/ai4s_topic_candidates.example.json) 写入 `state/candidates/<date>.input.json`。
3. 运行：

   ```bash
   python3 scripts/ai4s_topic_editor.py rank state/candidates/<date>.input.json \
     --json-output state/candidates/<date>.ranked.json \
     --markdown-output state/candidates/<date>.md
   ```

4. 原论文/机构一手来源、真实验证层级、国内反查任一缺失时，只能标“待核验”，不能定题。高分也不能越过事实闸门。

#### 1c. 选出当天主稿

- 13–16：优先抢发；10–12：值得写，角度决定上限；7–9：适合垂直积累；≤6：通常不追。
- 总分相近时，优先：真实结果 > 方法指标；可验证的新发现 > 模型自述；强时间差 > 已拥挤热点。
- 不机械选最高分。若最高分依赖夸大“首次、治愈、独立完成、完全未知”，选择下一篇或先补证据。
- 确定 1 篇原论文/官方页面为主源，再配 3–5 个独立来源用于背景、交叉核验和配图。

**产物**：`state/candidates/<date>.input.json` + `.ranked.json` + `.md`，以及主源与 3–5 个辅助源 URL。

### 阶段 2：多源素材抓取

**目标**：从多个新闻源并行抓取文字和图片素材。

**脚本路径**：`scripts/site_scraper.py`

1. 对主文章和各报道源**并行执行** scraper：
   ```bash
   SCRAPER=scripts/site_scraper.py
   python3 "$SCRAPER" "<URL>" --depth 0 --out drafts/<date>_<slug>/scrape/<source-name> --render auto --quiet &
   # ... 并行多个
   wait
   ```
2. 每个源输出到独立子目录，避免文件名冲突
3. scraper 优先 `data-original`、图片链接和 `srcset` 最大候选，`manifest.json` 会记像素和 SHA-256。
4. 渲染页面中下载失败时会有截图兜底；`method:"screenshot"` 只能当截图，不得冒充原图。
5. 汇总各源的 `manifest.json`，统计成功/失败/图片数与下载/截图比例。

**产物**：`drafts/<date>_<slug>/scrape/` 下多个素材目录

### 阶段 3：素材筛选与整合

**目标**：从抓取的所有图片中筛选出 3-5 张高质量配图。

1. 用 Python/PIL 与各源 `manifest.json` 扫描所有 `scrape/*/images/` 下的图片。
2. 排除规则：
   - 宽 < 900px 或 高 < 300px（不进正文终稿）
   - 文件 < 25KB（图标/追踪像素/低质缩略图）
   - 文件名含 `logo`、`icon`、`avatar`、`brand`、`ad`、`banner`
   - 宽高比 > 5:1 或 < 1:5
3. 选图策略：
   - 正文至少 1 张 `source_original`：论文原图、机构原始照片或官方视觉；不用 AI 生成图当证据。
   - 论文有开放版本时可用 `scripts/fetch_openfig.py`；它下载原始字节并写 manifest，不截图、不重编码。
   - 优先高分辨率（>= 1000px 宽）
   - 同一张图的不同尺寸只保留最大的
   - 至少 3 张不同内容的配图
4. 保留 `scrape/` 中的原始下载文件；将发布副本复制到 **`drafts/<date>_<slug>/images/figures/`**，
   按正文顺序命名 `fig-1.ext`、`fig-2.ext`…。不为凑 900px 而放大缩略图。
5. 每张图在 `sources.json.images` 记录来源页 URL、原图 URL、`asset_type`、`retrieval_method`、
   授权、图注、署名、SHA-256 和像素尺寸。公众号正文的可见图注只保留一句“图N｜具体说明”，
   不附图源、署名、授权、版权或“非实景”等尾注；完整溯源只放 `sources.json`。
6. 读取主文章 `text/*.txt` 提取完整文章内容。

**产物**：`images/figures/fig-1..N` + 主文章全文

### 阶段 4：中文内容生产（共用底稿）

**目标**：基于英文原文写中文稿，供公众号和小红书共用。

#### 4a. 中文长文稿 `article.md`

写作要求：
- 先完整读 [`references/editorial_voice.md`](references/editorial_voice.md)
- 像熟悉这个领域的人在跟朋友讲事
- **开头直接进事件或细节**，禁止「在当今……的时代」式起手
- 用原文的具体事实、数字、人名、引语说话
- 禁用词：赋能、抓手、闭环、底层逻辑、总而言之、综上所述、众所周知、值得注意的是、毫无疑问、干货满满、重新定义
- 不写「首先/其次/最后」三段式
- 少用「不是……而是……」「不在于……而在于……」等二元对照句；直接写事实、限制和结论
- 结尾留一个具体问题，不写「总结」
- 字数 1500-2500 字

#### 4b. 小红书文案 `caption.txt`

- 3-5 句话概括核心发现
- 带 5-8 个话题标签（#AI4Science #生物 #领域标签 ...）
- 口语化，但有信息量

#### 4c. 数据溯源 `sources.json`

```json
{
  "format_contract": "biospark-gzh-2026-09",
  "topic": "主题",
  "topic_key": "核心发现-kebab-case",
  "main_source": {"title": "...", "url": "...", "published": "..."},
  "additional_sources": [...],
  "images": [
    {
      "file": "images/figures/fig-1.jpg",
      "source_page_url": "https://来源页",
      "origin_url": "https://原图文件",
      "asset_type": "source_original",
      "retrieval_method": "download-original",
      "license": "CC BY 4.0 / Public Domain / 官方媒体使用条款",
      "caption": "图内容的具体说明",
      "credit": "作者 / 机构",
      "sha256": "64位小写哈希",
      "width": 1800,
      "height": 1200
    }
  ],
  "produced_at": "ISO8601"
}
```

#### 4d. 标题工作台

事实和正文结构确定后，读取 [`references/ai4s_title_playbook.md`](references/ai4s_title_playbook.md)：

1. 默认生成 6 条标题，至少覆盖 4 种不同公式，不做同义改写；
2. 每条绑定 `sources.json` 中可核验的证据编号，并写明正文必须兑现什么；
3. 包含“首次、唯一、治愈、完全未知、自主完成”等词时，写 `risk_note` 限定范围；
4. 按 [`examples/ai4s_titles.example.json`](examples/ai4s_titles.example.json) 保存为 `state/candidates/<date>.titles.input.json`；
5. 运行标题 QA：

   ```bash
   python3 scripts/ai4s_topic_editor.py titles state/candidates/<date>.titles.input.json \
     --json-output state/candidates/<date>.titles.checked.json \
     --strict
   ```

6. 只把通过 QA 的首选标题写入 `title.txt`，并保持后续 `板块｜标题` 格式。QA 检查表达和证据绑定，最终首选仍由编辑判断。

**产物**：`article.md` + `caption.txt` + `sources.json` + 标题候选/QA 记录 + `title.txt`

---

### 阶段 5-GZH：公众号长图文生成 ⭐新增

**目标**：把 `article.md` 转写成一份**可直接粘进公众号后台**的带样式文章。

> **核心约束**：公众号编辑器粘贴时会**剥掉** `<style>` 块、`class`、外部 CSS，**只有内联 `style="..."` 能存活**。
> 所以**必须**严格照 [`templates/gzh_style.md`](templates/gzh_style.md) 的配方，给每个块内联 `style=`。

#### 5G-a. 写 `gongzhonghao.html`

1. 从 [`templates/gongzhonghao_shell.html`](templates/gongzhonghao_shell.html) 复制骨架，不从记忆重写；再按
   [`templates/gzh_style.md`](templates/gzh_style.md) 添加需要的引语/数据卡组件。
2. 固定结构：顶部灰色「往期精选」小字 → 板块胶囊 → **无标签开头观点框** → 正文 → 3-7 个「两位序号 + 22px H2」分节
   → 具体留言问题卡 → 来源页脚。
3. 开头框内只放一至两句判断。**不出现「编者按」或「BioSpark」标签**。
4. 每张配图固定放真 `<img src="images/figures/fig-N.ext" ...>`。数量必须等于
   `images/figures/` 里的图数；不再生成占位 div 版。
5. 正文最前面固定放灰色小字「往期精选，期待你的关注」；只保留文字，不放假卡片。需要时在微信编辑器给它补真实文章内链。
6. 板块胶囊与开头观点框必须贴紧，不得出现白色空带；按 `gzh_style.md` 使用零行高容器和 `margin-bottom:-1px`。
7. **结尾互动话题卡**：针对本文抛一个具体、有张力的讨论问题，引导评论。
8. 末尾必带「来源页脚」，列主源（与 sources.json 一致）。
9. 不用 emoji；**统一用青绿 aqua 基准色书写**（`#4ecdc4` 及其浅色调），主题在 5G-e 一步切换。中性色：`#1a1a1a / #333 / #666 / #888 / #f8f9fa`。

#### 5G-b. 写预览版 `gongzhonghao_preview.html`（可选）

如工具需要独立预览文件，它必须与 `gongzhonghao.html` 内容完全同源；两份都是真图。
没有工具需求时不创建，避免维护两份漂移文件。

#### 5G-c. 写 `gongzhonghao.md`（纯 md 备份，mdnice/秀米 路径备用）

#### 5G-d. 写封面 `cover_gzh.html`

一个 `<div class="card card-cover-gzh">`，内联或外链 [`templates/gzh_cover.css`](templates/gzh_cover.css)（封面是截图源，可用 class/外链 CSS），含全幅配图 + 中文标题 + 领域标签。同样用 **aqua 基准色**写。

#### 5G-e. 定板块 + 套主题（见 [`templates/gzh_themes.md`](templates/gzh_themes.md)）

先定这篇属于哪个板块，主题色随之确定：
- **前沿科创**（前沿技术/工具/产业突破）→ `aqua`
- **顶刊精读**（单篇顶刊论文深读）→ `orange`
- **人物专访**（以人/团队为主角）→ `indigo`

正文顶部放对应**板块标签**（见 gzh_style.md §1），然后切主题：

```bash
python3 scripts/gzh_theme.py drafts/<date>_<slug>/ --theme <aqua|orange|indigo>
```

（一步把正文 + 封面 HTML 的主色整体换掉；aqua 则原样不变。）

约定：
- **`title.txt` 一律 `板块｜标题` 格式**（如 `前沿科创｜……`），方便订阅者在推送列表分栏。
- 板块名在三处统一出现：**标题前缀 + 封面左上标签（cover_gzh.html 的 `.tag`）+ 正文顶部胶囊**（gzh_style.md §1）。
- **每个分节标题都用固定组件**（上分隔线 + 两位序号 + 22px H2，见 gzh_style.md §2）。

#### 5G-f. 生成封面 PNG `cover_gzh.png`（900×383 @2x，主题套用之后）

```bash
python3 scripts/screenshot_cards.py \
    drafts/<date>_<slug>/cover_gzh.html \
    --out drafts/<date>_<slug>/ \
    --width 900 --height 383 --name cover_gzh --scale 2
```
产出 `cover_gzh-1.png`，重命名/另存为 `cover_gzh.png`。

#### 5G-g. 校验 + 推草稿箱

公众号作者统一为 **YeYe**，由 `scripts/gzh_publish.py` 的 `DEFAULT_AUTHOR` 定义。
新稿、原稿更新和推送后作者核验均使用这个值；旧凭证中的 `author` 不再覆盖署名。
正文需要整理署名时也使用 YeYe；BioSpark 仍是项目/品牌名，原图作者和历史回读证据保持原记录。

```bash
python3 scripts/gzh_publish.py drafts/<date>_<slug>/              # 严格校验稳定样式+原图+文风
python3 scripts/gzh_publish.py drafts/<date>_<slug>/ --draft-push # 校验通过后推到公众号草稿箱
```
`--legacy` 只用于明确处理 2026-09 前的历史草稿，新稿禁止使用它绕过合同。
`--draft-push` 走微信 `draft/add`：自动上传封面+正文配图、创建草稿，**只建草稿绝不群发**，落到后台草稿箱等人工审核后手动发布。需 `secrets/weixin.json` + 调用方 IP 在白名单内。

**产物**：`gongzhonghao.html` + `gongzhonghao.md` + `cover_gzh.png`（+ 可选 preview）+ 后台一条草稿

---

### 阶段 5-XHS：小红书卡片生成（保持原样）

**目标**：生成 6 张图文并茂的小红书卡片。**此路径与旧版完全一致，未改动。**

#### 5X-a. 卡片结构（固定 6 张）

| 卡片 | 类型 | CSS class | 内容 |
|---|---|---|---|
| card-1 | 封面 | `card-cover` | 全幅配图 + 标题 + 标签 + 来源 |
| card-2 | 内容 | `card-white` | 编号 01 + 背景/问题 + 配图 |
| card-3 | 内容 | `card-white` | 编号 02 + 核心方法/发现 + 时间线 |
| card-4 | 数据 | `card-white` | 编号 03 + 关键数字 + 对比表 |
| card-5 | 内容 | `card-white` | 编号 04 + 意义/影响 + 引语 |
| card-6 | 总结 | `card-dark` | 5 条要点 + 标签 + 来源 |

#### 5X-b. 编写 `_cards.html`

1. 引入 [`templates/xhs_cards.css`](templates/xhs_cards.css)（建议内联到 `<style>`，确保 file:// 加载）
2. 每张卡片是一个 `<div class="card card-xxx">`
3. 配图用 `images/figures/fig-N.jpg`
4. 可用组件：`.qbox`、`.data-row`、`.ctable`、`.timeline`
5. 避免 emoji；主色 `#4ecdc4`

#### 5X-c. 截图

```bash
python3 scripts/screenshot_cards.py drafts/<date>_<slug>/_cards.html --out drafts/<date>_<slug>/
```
（默认 1080×1440 @2x，行为与旧版一致。）

#### 5X-d. 质量检查

用 Read 查看至少 card-1 和 card-4：图片正常、中文渲染正确、尺寸 2160×2880。

**产物**：`card-1.png` ~ `card-6.png` + `_cards.html`

---

### 阶段 5-NEWSPIC：微信贴图（按需，不自动伴随每篇长文）

国内 AI4S 线下合集按 [活动日历](references/newspic_events.md) 核实主题、嘉宾身份、内容、时间、地点与到场条件。第 2 页把讲座等简讯合并为一行一场，每行附对应二维码。后续页另选有圆桌、分会、墙报、实操或讨论的活动，不重列第 2 页的场次。图包和微信回读都须逐码核验。此分支使用 `cover → schedule → event`，其余板块沿用下文流程。

**封面准则（2026-11-21用户确认）**：封面先选与主题直接相关、主体清楚的实验照片、显微画面或官方主视觉，满版铺底；标题直接叠在上部渐变压暗的画面上，中下部保留主体与细节。默认不使用深色大底板加白色圆角截图框，密集流程图、表格和整页论文截图通常放正文证据页。用focal_point调整竖向裁切，逐页检查；不得用稿件内追加CSS把默认封面重新改成上下分框。三页版和多页版都遵循此准则。

1. 完整读 [`references/newspic_design.md`](references/newspic_design.md)。
2. 基于 `article.md` 和 `sources.json` 写 `newspic.json`；可从
   [`examples/newspic.example.json`](examples/newspic.example.json) 复制结构。
3. 按题材确定页数（3–20 张）：`cover` 事件封面、一个或多个 `evidence` 证据页、`boundary` 收尾。
   每页讲清一个问题，主图与并排图都必须引用 `sources.json.images` 中有溯源的真实视觉；禁止纯文字卡。
4. 标题 12-24 字符；发布文案 80-180 个汉字，必须带原文 URL 和 2-4 个标签。
5. 渲染与校验：

   ```bash
   python3 scripts/newspic.py render drafts/<date>_<slug>
   python3 scripts/newspic.py validate drafts/<date>_<slug>
   ```

6. 向用户展示全部本地预览，停在审核闸。用户确认后才推草稿箱：

   ```bash
   python3 scripts/gzh_publish.py drafts/<date>_<slug> --type newspic --draft-push
   # 已有草稿只就地更新：
   python3 scripts/gzh_publish.py drafts/<date>_<slug> --type newspic --draft-update <media_id>
   ```

`newspic` 复用现有公众号 `AppID/AppSecret`，但图片必须逐张上传为永久素材。
创建/更新后必须 `draft/get` 回读类型、标题、短文案、数量和顺序。
结果不确定时先查草稿箱，不得直接重建。

**产物**：`newspic.json` + `newspic.html` + 顺序编号的 `newspic-*.png` +
`newspic_preview_payload.json`；推草稿后增加脱敏载荷、上传缓存、推送结果和回读记录。

---

### 阶段 6：人工审核闸 ⭐新增（必须停在这里）

**目标**：产线在此**停下**，把草稿包交给人工审核，**绝不自动发布、绝不移动到 `published/`、绝不调用任何发布 API**。

#### 6a. 生成 `REVIEW.md`

在 `drafts/<date>_<slug>/REVIEW.md` 写审核清单（模板见下「REVIEW.md 模板」）。

#### 6b. 追加历史

向 `state/topic_history.jsonl` 追加一行（**append，不要重写整个文件**）：
```json
{"date":"<date>","topic_key":"<key>","topic":"<中文主题>","main_url":"<主源URL>","source_site":"<域名>","status":"drafted","slug":"<slug>"}
```

#### 6c. 向用户呈现（轻量，一屏内）

1. 一句话摘要：选题 + `Scientific Importance /10` + `WeChat Viral Potential /16` + 为何选它 + 主源 URL + 国内反查时间
2. 用 Read 内联预览 `cover_gzh.png`、`card-1.png`、`card-4.png`
3. 首选标题及另外 2 条不同公式候选 + 公众号正文前 ~200 字 + 小红书 caption
4. 打开提示：在浏览器打开 `drafts/<date>_<slug>/gongzhonghao_preview.html`（看真图）
5. `REVIEW.md` 路径
6. 末尾一句：**回复「approve」发布 / 「edit: …」修改 / 「skip」放弃今天这条**

#### 6d. 审核循环

- **approve** → ① **立即自动推草稿箱**：`python3 scripts/gzh_publish.py <draft> --draft-push`（默认动作，别问、别让用户复制粘贴；不改动本机代理/梯子状态）；成功后把返回的 draft media_id 报给用户；② 向 `state/review_log.md` 追加一行（日期/slug/approved/备注）；③ 向 `topic_history.jsonl` 追加 `status:"published"` 一行；④ 用下方反馈命令追加 `decision:"published"`；⑤ 提醒用户：草稿箱已就绪，去后台核对后手动点「发布」；如需往期文章，只给固定灰色小字插真实公众号内链、不放假卡片；发布后把目录移到 `published/`。仅当 `--draft-push` 报错（如 IP 白名单/凭证）才如实报告、把本地草稿留着。
- **edit: <说明>** → 只就地重生成受影响产物（如只改标题就只改 html/cover），更新 `REVIEW.md`，重新呈现 6c。向 `review_log.md` 记 `edit`；若涉及选题或标题判断，追加 `selected` 或 `title_edited` 反馈并保留用户原始理由。
- **skip** → 草稿留在 `drafts/`；向 `topic_history.jsonl` 追加 `status:"skipped"`（明天不再选它），并追加 `decision:"rejected"` 反馈。

编辑反馈用 [`examples/ai4s_editorial_feedback.example.json`](examples/ai4s_editorial_feedback.example.json) 的结构，append-only 写入：

```bash
python3 scripts/ai4s_topic_editor.py feedback <feedback.json> \
  --ledger state/editorial_feedback.jsonl
```

文章发布 24h / 72h 后可用 `decision:"outcome"` 回填阅读、点赞、分享和新增关注，用真实结果校准 taste。没有数据就不编。

#### REVIEW.md 模板

```markdown
# 审核清单 — <date> <中文主题>

## 公众号
- [ ] 选题已通过一手来源、验证层级、国内时间差三道事实闸门
- [ ] 已记录 Scientific Importance 与 16 分传播势能，不把论文质量当传播分
- [ ] 首选标题已通过 `ai4s_topic_editor.py titles --strict`，数字与高风险词均绑定证据
- [ ] 标题准确、不标题党
- [ ] 正文 1500-2500 字，已通过 `gzh_publish.py` 去 AI 味硬校验
- [ ] 数字/人名/引语与原文一致（核对 sources.json）
- [ ] 配图 fig-1..N 已就绪；至少 1 张 source_original；每图 URL/授权/SHA-256/像素齐全
- [ ] 开头观点框样式固定，框内无「编者按」或「BioSpark」标签
- [ ] cover_gzh.png 主题相符、文字清晰
- [ ] 结尾互动话题卡：问题具体、能引发讨论
- [ ] 自动 HTML 最前面有灰色小字「往期精选，期待你的关注」，且没有假卡片
- [ ] 板块胶囊与开头观点框贴紧，无白色空带
- [ ] 浏览器打开 gongzhonghao.html，真图、序号、22px H2 与段落缩进正常

## 小红书
- [ ] card-1 封面正常、标题准确
- [ ] card-4 数据正确
- [ ] 6 张卡片中文渲染无方块
- [ ] caption 话题标签合适

## 溯源
- [ ] 主源与各配图来源 URL 在 sources.json 可追溯
- [ ] 与历史选题无重复（topic_history.jsonl）

## 微信贴图（仅用户要求时）
- [ ] 每张都有真实视觉主体，无纯文字卡，尺寸均为 1080×1440
- [ ] 标题 12-24 字符，短文案 80-180 个汉字，带原文 URL 和 2-4 个标签
- [ ] 首张为事件封面，中间按证据分页，末张收尾，编号、顺序和图注可读
- [ ] 已展示本地预览；未经确认不推草稿箱

回复「approve」发布 / 「edit: …」修改 / 「skip」放弃今天这条
```

---

## 日更模式（一天一篇）

由定时任务每天触发，**自包含**地跑一遍阶段 0–6，产出一份草稿后**停在阶段 6**，发通知给用户。
**定时跑只产草稿 + 通知，永不发布**——发布永远是用户审核后的独立人工动作。

定时任务提示词要点（详见 `scripts/setup_daily_task.md` 若存在，或下方）：
1. 读 `state/topic_history.jsonl` 去重
2. 建候选池，执行 16 分排序、事实闸门和国内时间差反查，选一个**新**主题
3. 在写稿前完成多公式标题工作台并通过事实绑定 QA
4. 跑阶段 2–4 + 5-GZH + 5-XHS 写进 `drafts/<today>_<slug>/`
5. 追加历史 `status: drafted`
6. **停在审核闸**，生成 `REVIEW.md`，不发布、不移 published、不调 API
7. 通知用户：选题双评分 + 一句为何 + 首选标题 + 草稿路径 + 审核清单

---

## 关键约束

### 网络环境
本机 curl/openssl 无法直接访问部分外网（TLS 指纹过滤），但 playwright/Chromium 可以。scraper 的 `--render auto` 已处理（静态 403 自动回退渲染）。

### 公众号发布（当前模式：approve 后自动直推草稿箱）
- **凭证已配齐**（`secrets/weixin.json` 有 appId/appSecret，用户已把真实/节点 IP 加进公众号白名单、并把 `api.weixin.qq.com` 设为 FlClash 直连）。所以 **approve 的默认动作就是自动 `gzh_publish.py --draft-push`**，一步把封面+正文配图上传、创建草稿，落到后台草稿箱。**不要**再让用户复制粘贴 HTML、也不要打印手动清单——那是旧模式，已废弃。
- `--draft-push` 会自动上传正文真 `<img>` 并替换成微信 URL；新稿不再使用 `【图N】` 占位。
- **绝不碰梯子**：直推靠 FlClash 直连规则，梯子开着就能成，禁用 `scripts/push_wechat.sh`（它会关梯子）。见 memory [[never-touch-proxy]]。
- **可选的人工编辑**：固定保留「往期精选，期待你的关注」灰色小字；如需往期文章，用「超链接→公众号文章」给这行文字插真实内链，不放假卡片。
- 后备：仅当 `--draft-push` 失败（IP 白名单/凭证/网络）才如实报告，把本地草稿留着让用户定夺；手动复制粘贴只作应急后备，**不作默认**。

### 图片质量
优先真实照片/显微图/实验图，拒绝明显 AI 生成图；每图需标来源；封面必须有全幅配图。

2026-10-18用户补充：公众号正文配图使用可核验的海外报道、官方原图或页面截图，以及X、Reddit、YouTube的原帖、视频帧或评论截图。除非用户另行要求，不用本地自制流程图、概念图或数据卡代替真实素材。截图直接取自原页面，不伪造界面、互动量或评论；官方演示、本文实测与网友说法必须分别说明。封面仍用真实素材做编辑设计。可见图注只说明图中内容，完整来源、截图范围、裁切和许可状态保存在sources.json。

### 文风
不端着、不汇报腔、不 AI 味；用原文数据说话；引语保留原文含义、用中文重新表达。

---

## 目录结构

```
ai4s_pipeline/
├── SKILL.md                      本文件
├── THIRD_PARTY_NOTICES.md        开源借鉴与 MIT notice
├── scripts/
│   ├── ai4s_topic_editor.py      16 分排序、事实闸门与标题 QA
│   ├── site_scraper.py           多源抓取（阶段2）
│   ├── screenshot_cards.py       卡片/封面截图（支持 --width/--height/--name）
│   ├── newspic.py                微信贴图 JSON 合同、HTML/PNG 渲染与校验
│   └── gzh_publish.py            公众号草稿校验 + 手动发布清单（不碰 API）
├── references/
│   ├── ai4s_editorial_rubric.md  AI4S 选题双评分与事实闸门
│   ├── ai4s_title_playbook.md    AI4S 标题公式与证据绑定
│   └── open_source_provenance.md 开源参考与整合边界
├── examples/
│   ├── ai4s_topic_candidates.example.json
│   ├── ai4s_titles.example.json
│   └── ai4s_editorial_feedback.example.json
├── tests/
│   └── test_ai4s_topic_editor.py
├── templates/
│   ├── xhs_cards.css             小红书卡片样式
│   ├── gzh_style.md              公众号内联样式契约（粘贴存活）
│   ├── newspic_cards.css         贴图视觉系统
│   └── gzh_cover.css             公众号封面样式（900×383）
├── state/
│   ├── topic_history.jsonl       选题去重台账
│   └── review_log.md             人工审核日志
├── drafts/                       待审核草稿
│   └── <date>_<slug>/
│       ├── gongzhonghao.html         公众号正文（真图+稳定内联样式）
│       ├── gongzhonghao_preview.html 同源预览（仅工具需要时可选）
│       ├── gongzhonghao.md           md 备份
│       ├── cover_gzh.png             公众号封面 900×383@2x
│       ├── card-1.png ~ card-6.png   小红书卡片
│       ├── newspic.json              微信贴图唯一内容源（按需）
│       ├── newspic-01.png ~ -NN.png  微信贴图（1080×1440）
│       ├── _cards.html               小红书卡片源码
│       ├── caption.txt               小红书文案
│       ├── article.md                中文长文（共用底稿）
│       ├── images/figures/fig-*.jpg  配图
│       ├── sources.json              溯源
│       ├── REVIEW.md                 审核清单
│       └── scrape/                   原始抓取素材
├── published/                    审核通过并发布后移入这里
└── output/                       （旧）手动单跑兼容目录，仍可用
```

## 依赖

- Python 3.9+（脚本兼容），requests, beautifulsoup4, lxml, Pillow
- playwright (chromium)
- 字体：Microsoft YaHei 或 SimHei（中文渲染）

## 示例调用

```
用户: 用 BioSpark 给 AlphaFold3 最新进展做今天的稿子
AI:   [触发 ai4s-xhs-pipeline]
      阶段0: 读 topic_history.jsonl 去重 → 确定 drafts/2026-06-19_alphafold3-xxx/
      阶段1: WebSearch → 找到 Nature 报道 ...
      阶段2: 并行抓取 Nature/Cell/Broad ...
      阶段3: 筛 4 张配图 → images/figures/fig-1..4
      阶段4: 写 article.md + caption + sources.json
      阶段5-GZH: 写 gongzhonghao.html（内联样式）+ 封面 → gzh_publish.py 校验
      阶段5-XHS: 写 _cards.html → 6 张卡片 → 质量检查
      阶段6: 生成 REVIEW.md，追加历史 drafted，呈现预览 → 停下等审核
      用户: approve
      AI:   记 review_log + 历史 published + 打印手动发布清单
```
