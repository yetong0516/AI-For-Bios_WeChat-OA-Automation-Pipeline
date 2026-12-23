# BioSpark · AI For Bios — 公众号自动化产线

> 一个 [Claude Code Skill](https://code.claude.com/docs/en/skills):输入一个生命科学主题,产出**可审核的双平台内容包**——公众号(WeChat)长图文 **+** 小红书 6 张卡片,然后**停在人工审核闸**。永不自动发布。

**English → [README.md](README.md)**

<div align="center">

<img src="assets/biospark-logo.jpg" alt="BioSpark logo" width="108">

### 📣 关注公众号 **AI For Bios** · BioSpark

BioSpark ｜ AI For BioScience 专属平台 —— 全球前沿文献解读、行业动态、算法应用与效率工具，汇聚科研灵感，高效探索新知。

**边缘行者（广州）技术有限公司** 出品

<img src="assets/biospark-wechat-qr.jpg" alt="AI For Bios 公众号二维码" width="150">

<sub>微信扫码关注，或搜索 **「AI For Bios」**</sub>

<sub>本仓库这条产线产出的内容，即发布于此公众号。</sub>

</div>

---

## 这是什么

**BioSpark** 是一条生物 / 生命科学资讯的日更内容产线,由 Agent 读取 [`SKILL.md`](SKILL.md) 驱动。你给它一个主题(或让它自己找当天热点),它跑一条 7 阶段流水线:选题去重 → 候选池与编辑评分 → 多源抓取 → 图片筛选 → 中文写稿与标题工作台 → 双平台渲染 → **人工审核**。审核通过后,只把文章推进公众号**草稿箱**——绝不群发。

它服务于科普账号 **「AI For Bios」**,内置了一套打磨出来的规则:产出不端着、不"AI 味"的中文文案,以及能在微信粘贴后不掉格式的内联样式 HTML。

用户说「做贴图」时，还可按需生成 **3 张 1080×1440 微信贴图 + 简短纯文本文案**。
三张分别是事件封面、关键证据、判断与边界；每张都必须有可溯源真实视觉，不接受纯文字海报。

新增的 **AI4S 编辑台** 只增强选题与标题，不改变现有正文风格：

- 分开记录科研价值 `/10` 与微信传播势能 `/16`；
- 用一手来源、真实验证层级、国内传播反查组成事实闸门；
- 生成多种不同标题公式，每个数字和高风险结论都绑定证据；
- 用可执行脚本做排序与 QA，并把“选择、拒绝、改标题、发布表现”追加到编辑反馈台账，供后续回测，而不是用关键词冒充 taste。

## 产线流程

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

## 演示 —— 看看产出长啥样

想直接看产线产出的效果?**[`demo/`](demo/)** 放了一篇真实的自动排版公众号长图文([HTML 源码](demo/wechat-article-demo.html) + [整页截图](demo/wechat-article-demo.png)),展示板块主题色、6 段学术架构、粘贴不掉格式的内联样式。(第三方配图已替换为占位框。)

![公众号自动排版演示](demo/wechat-article-demo.png)

## 板块与主题色

每篇文章判定为四个板块之一,对应各自的主题色:

| 板块 | 主题色 |
| --- | --- |
| 前沿科创 | aqua `#4ecdc4` |
| 顶刊精读 | orange `#ec7a26` |
| 人物专访 | indigo `#6366f1` |
| 工具介绍 | blue `#2563eb` |

## 安装

这是一个 Claude Code Skill,放到 Claude Code 能识别技能的目录即可:

```bash
# 方式 A —— clone 到你的 Claude 技能目录
git clone git@github.com:yetong0516/BioSpark_AI-For-Bios_WeChat-OA-Automation-Pipeline.git \
  ~/.claude/skills/ai4s-pipeline

# 选题评分依赖 references/、examples/ 和 scripts/，不要只复制 SKILL.md
```

重启 Claude Code,然后用下面的触发词唤起它。

## 配置

1. 复制凭证模板,填入你的公众号密钥:

   ```bash
   cp secrets/weixin.example.json secrets/weixin.json
   # 编辑 secrets/weixin.json → appId / appSecret
   ```

   `secrets/weixin.json` **已被 git 忽略**,绝不能入库。
   公众号作者统一为 **YeYe**，由 `scripts/gzh_publish.py` 的
   `DEFAULT_AUTHOR` 设置；旧凭证中的 `author` 字段不再覆盖署名。

2. 把本机的**出口 IP** 加进公众号后台的 IP 白名单
   (设置与开发 → 基本配置 → IP 白名单)。草稿直推会直连 `api.weixin.qq.com`。

## 依赖

- **Python 3.9+**,含 `requests`、`beautifulsoup4`、`lxml`、`Pillow`
- **Playwright**(Chromium)—— 用于抓取有 TLS 指纹过滤 / 403 拦截的站点
- **中文字体** —— 微软雅黑(Microsoft YaHei)或黑体(SimHei),用于卡片 / 封面渲染

```bash
pip install requests beautifulsoup4 lxml Pillow playwright
playwright install chromium
```

## 使用

触发词(命中任一即激活):`ai4s-xhs`、`生物产线`、`BioSpark`、`公众号`、`小红书产线`、`做一篇`、`产线跑一遍`、`今天的稿子`、`daily draft`。

```
你:   用 BioSpark 给 AlphaFold3 最新进展做今天的稿子
Claude:[激活产线]
       阶段0:读 topic_history 去重 → drafts/2026-06-19_alphafold3-xxx/
       阶段1:建立候选池 → 科研价值/传播势能双评分 → 事实闸门 → 定题
       阶段2:并行抓取 Nature / Cell / Broad …
       阶段3:筛 4 张配图 → images/figures/fig-1..4
       阶段4:写 article.md + caption + sources.json → 6 条标题 → 标题 QA
       阶段5:公众号 HTML + 封面;小红书 6 张卡片
       阶段6:生成 REVIEW.md → 停下,等你审核
你:   approve
Claude:记审核日志 + 推进公众号草稿箱(仅草稿)
```

按需做微信贴图：

```bash
# 先按 examples/newspic.example.json 写好 <draft>/newspic.json
python3 scripts/newspic.py render <draft>
python3 scripts/gzh_publish.py <draft> --type newspic          # 校验+预览载荷
python3 scripts/gzh_publish.py <draft> --type newspic --draft-push
```

贴图与普通文章复用同一份公众号密钥配置；只改变 `article_type` 和图片素材载荷。

### 日更模式

产线本身不内置定时器。每天早 8:00 出一篇草稿,可由 Claude Code 的 scheduled-tasks 机制驱动 —— 见 [`scripts/setup_daily_task.md`](scripts/setup_daily_task.md)。**定时运行只产草稿 + 通知,永不发布。**

## 安全设计

- **永远停在人工审核闸。** 发布只会是你回复 `approve` 之后的人工动作。
- **只进草稿箱,绝不群发。** approve 只把文章推进公众号草稿箱,群发永不自动化。
- **原图与样式有硬校验。** 每张图记来源页、原图 URL、授权、像素和 SHA-256；开头框、22px 分节标题和真图结构不再随生成路径改变。
- **去 AI 味不只靠提示词。** 终稿会检查套话开头、报告腔、机械三段式和超长段落。
- **贴图拒绝纯文字兜底。** 三张都要有可溯源的论文图、实拍照片或官方平台视觉。
- **敏感话题谨慎。** 涉及肿瘤 / 临床 / 财经的内容会带免责声明 —— 这是科普,**不构成医疗或投资建议**。

## 目录结构

```
ai4s_pipeline/
├── SKILL.md                    产线操作规范(技能清单)
├── THIRD_PARTY_NOTICES.md      开源借鉴与许可 notice
├── scripts/
│   ├── ai4s_topic_editor.py    16 分排序、事实闸门、标题 QA
│   ├── gzh_contract.py          稳定排版、原图溯源与去 AI 味硬校验
│   ├── newspic.py              微信贴图 JSON→HTML→PNG 与严格校验
│   ├── site_scraper.py         多源抓取(阶段 2)
│   ├── screenshot_cards.py     HTML → PNG 卡片 / 封面渲染
│   ├── gzh_publish.py          公众号草稿校验 + --draft-push
│   ├── gzh_theme.py            按板块给 HTML 套主题色
│   ├── fetch_openfig.py        从开放论文页下载原图字节（不截图/不重编码）
│   └── setup_daily_task.md     日更定时任务配置说明
├── references/                AI4S 选题、编辑文风、已发布样式基线、开源来源
├── examples/                  候选、标题与编辑反馈输入示例
├── tests/                     编辑台单元测试
├── templates/                  公众号长文、微信贴图与小红书固定视觉合同
├── state/                      运行台账(去重 / 审核)—— 已 git 忽略
├── secrets/
│   └── weixin.example.json     凭证模板(真实 weixin.json 已 git 忽略)
└── drafts/                     运行产物包 —— 已 git 忽略
```

## 许可

[Business Source License 1.1](LICENSE) © BioSpark / AI For Bios。第三方开源借鉴见 [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md)。

---

*运行产物(`drafts/`)、凭证(`secrets/weixin.json`)、内部台账(`state/`、`STATUS.md`)已刻意排除在本仓库之外。*
