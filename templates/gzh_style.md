# 公众号内联样式契约（gzh_style）

> 这不是 CSS 文件，**不能**用 `<link>`/`<style>`/`class`。
> 微信公众号网页编辑器在「全选复制粘贴」时会**剥掉** `<style>` 块、`<link>`、`class` 和一切外部 CSS，
> **只有写在每个元素上的内联 `style="..."` 能存活**。
> 所以 `gongzhonghao.html` 必须给每一个块都内联 `style=`，照下面的配方抄。
> 品牌色与 [`xhs_cards.css`](xhs_cards.css) 一致，两平台一个观感：主色 `#4ecdc4`、标题 `#1a1a1a`、正文 `#333`、引语/数据卡浅灰底。

---

## 0. 文件骨架

```html
<!DOCTYPE html>
<html lang="zh-CN">
<head><meta charset="utf-8"><title>公众号草稿</title></head>
<body style="margin:0;background:#f5f5f5;">
<!-- 外层容器：677px 是公众号正文实际宽度 -->
<section style="max-width:677px;margin:0 auto;padding:24px 20px;background:#fff;font-family:-apple-system,'PingFang SC','HarmonyOS Sans SC','Source Han Sans SC','Noto Sans CJK SC','Microsoft YaHei',sans-serif;font-size:16px;line-height:1.75;color:#333;word-break:break-word;box-sizing:border-box;">

  <!-- 标题（粘贴进公众号后，公众号标题栏单独填，这里的 h1 仅正文导语用，可选） -->
  <!-- 正文从这里开始，按下面各组件拼 -->

</section>
</body>
</html>
```

> **外层 section 一律 `padding:24px 20px`，不要改成 0。**
> 2026-07-29 对已发布文章实测（375px 视口）：微信 `.rich_media_area_primary` 自带左右 20px，
> 我们的 section 再加 20px，**最终正文文字左右各 40px、宽 295px** —— 这就是正常值。
> （开头观点框等自带内边距的卡片组件会更窄，也正常。）
> **推草稿箱前必查**：按 375px 渲染，外面套一层 `padding:0 20px` 模拟微信容器，
> 量**正文段落**（不是最外层盒子）到左右边缘的距离，应为 40/40 且左右相等。
> 判断"正不正常"永远以**已发布文章的实测值**为准，不要靠推算改基线。

> 注意：公众号文章**标题**是在后台单独的标题输入框里填的，不在正文里。
> 正文里可以放一个「导语 / 一句话摘要」，但不要再放一个大 H1 标题（会重复）。

---

## 0.5 顶部「往期精选」（固定小字）

正文最前面固定保留一行灰色小字，方便编辑器内继续补同板块文章链接：

```html
<p style="margin:0 0 18px;font-size:15px;color:#999;line-height:1.6;">「往期精选，期待你的关注」</p>
```

只保留这一行文字，不生成虚线占位框、假卡片或配乐位。若需要往期文章，发布前在编辑器中给这行文字加真实公众号文章内链。

## 1. 板块标签

正文最顶部放一个**板块标签**（前沿科创 / 顶刊精读 / 人物专访 / 工具介绍），
用描边胶囊（不填色，跨主题都清晰）。后面零间距紧接 §1.5 的开头观点框，
两块不得留白带。胶囊容器用 `font-size:0;line-height:0` 消除微信继承行高，
再用 `margin-bottom:-1px` 与观点框边缘贴合。

**不再另加灰底导语**，避免和开头观点框重复。

```html
<!-- 板块标签：accent 描边胶囊 -->
<div style="margin:0 0 -1px;font-size:0;line-height:0;">
  <span style="display:inline-block;border:1.5px solid #4ecdc4;color:#16a394;font-size:13px;font-weight:700;line-height:18px;padding:4px 14px;border-radius:20px;letter-spacing:1px;">前沿科创</span>
</div>
```

## 1.5 开头观点框（必带，无标签）

放在板块标签之后、第一段正文之前。用一至两句给出一个可核验的判断：真正的看点、
证据边界或容易被夸大的地方。不复述标题，不写口号。

**框内只有观点正文，不放编者按或栏目自称标签。**

```html
<section style="margin:0 0 24px;padding:16px 18px;background:#f0fbfa;border-left:4px solid #4ecdc4;border-radius:0 8px 8px 0;">
  <p style="margin:0;font-size:15px;color:#333;line-height:1.8;">一至两句具体判断。先说证据能支持什么，再说不能支持什么。</p>
</section>
```

> 左竖线是单边框，按规约该侧不圆角 → `border-radius:0 8px 8px 0`。

## 2. 分节标题（序号 + 标题）

两篇参考发布稿共同使用「上分隔线 + 两位序号 + 22px H2」。固定为这三个元素，
不再有时加短下划线、有时加小导语。

```html
<section style="margin:40px 0 18px;border-top:1px solid #f0f0f0;padding-top:22px;">
  <div style="font-family:Georgia,'Times New Roman',serif;font-size:14px;font-weight:700;color:#16a394;letter-spacing:1.5px;">01</div>
  <h2 style="font-size:22px;font-weight:800;color:#1a1a1a;line-height:1.3;margin:4px 0 0;letter-spacing:.3px;">小标题文字</h2>
</section>
```

> 序号用 `01 / 02 / 03…` 顺延。标题尽量短而有信息量。

## 3. 正文段落

```html
<p style="margin:0 0 16px;letter-spacing:.3px;text-indent:2em;">
  正文。用 `text-indent:2em` 做整段首行缩进。用原文的具体事实、数字、人名、引语说话。
</p>
```

> **首行缩进用 CSS `text-indent:2em`（写在 `<p>` 样式里），不要用段首全角空格**。
> 原因：这是段落级样式，作者在公众号编辑器里回车另起一段，新段会自动带缩进（全角空格做不到，且显得怪）。
> **注意**：`text-indent` 对"以 `<mark>` 高亮开头"的段落，微信里会渲染得偏一点 → **别让正文段以 `<mark>` 开头**，
> 前面垫一个引导词（如"说白了，""换句话说，"）即可。以 `<strong>` 开头没问题。
> 只加在叙述性正文段；开头观点框、图注、要点列表、数据卡、表格、互动卡、页脚**都不加**。
```

### 强调两档（⭐读者反馈：标重点的形式太多，已砍掉荧光高亮）

**① 普通加粗**（中性深色，给人名/术语/机构）：
```html
<strong style="color:#1a1a1a;font-weight:600;">需要强调的关键词</strong>
```

**② 彩色加粗**（主色，给关键数字、核心结论、对比落点 —— 全篇重点统一用它）：
```html
<strong style="color:#16a394;font-weight:700;">35 分钟</strong>
```

> **不再用荧光高亮 `<mark>`。** 一段里标重点的形式只有"普通加粗/彩色加粗"两种，别再叠第三种。
> **想让某句更突出，不靠更多标注，而是换行分段**——把那句单独拎成一段（或用要点列表/引语卡/数据卡打断），比再加一种高亮更清爽。
> 配色用 aqua 基准（`#16a394` 彩色字），主题切换时随主色一起变。
> 节制：通篇②+③加起来别超过 8-10 处，否则等于没重点。数字优先用②，金句用③。

## 4. 引语卡（人物发言 / 原文 quote）

> 用 `<section>` 而非 `<blockquote>`（微信对 blockquote 默认样式有干扰）。
> 大引号 + 虚线分隔 + 青绿署名，比纯左竖线更精致。不要用 emoji 引号。

```html
<section style="margin:26px 0;padding:20px 22px 16px;background:#f4fbfa;border:1px solid #e0f3f1;border-radius:12px;">
  <div style="font-size:46px;line-height:.6;color:#4ecdc4;font-family:Georgia,'Times New Roman',serif;font-weight:700;height:24px;">“</div>
  <p style="margin:0;font-size:16px;color:#1a1a1a;line-height:1.85;">引语正文（中文重新表达，但保留原文含义）。</p>
  <div style="margin-top:14px;padding-top:12px;border-top:1px dashed #cfeae6;text-align:right;line-height:1.5;">
    <span style="font-size:15px;color:#16a394;font-weight:700;">说话人</span>
    <span style="font-size:13px;color:#999;">　身份 / 出处</span>
  </div>
</section>
```

## 5. 配图 figure（固定为真图）

正式 `gongzhonghao.html` 和本地预览都放真 `<img>`。推送脚本会把本地路径换成微信 URL。
不再产生占位版，也不再维护「正式占位 + 预览真图」两套容易漂移的 HTML。
可见图注固定只写一句“图N｜具体说明”，不在正文追加图源、署名、授权、版权或“非实景”等尾注；这些信息完整保存在 `sources.json`。

```html
<figure style="margin:24px 0;">
  <img src="images/figures/fig-1.jpg" style="width:100%;border-radius:8px;display:block;">
  <figcaption style="font-size:13px;color:#888;text-align:center;margin-top:8px;line-height:1.6;">
    图1｜具体说明
  </figcaption>
</figure>
```

本地实做案例的照片与成片，按 [本地案例溯源](../references/user_case_media.md) 记录源文件、SHA-256及提帧时间，不虚构网页原图地址。

## 6. 数据卡（关键数字高亮）

> ⚠️ **不要用 `display:flex` 做多栏**——微信编辑器会剥掉 flex 和 `linear-gradient`，
> 盒子背景和大字号全丢，文字挤成乱折行（实测教训）。**多栏一律用 `<table>`**，实色背景。
> 列宽用 `table-layout:fixed`，列间距用 `border-spacing`，标签尽量短（4 字内）避免折行。

```html
<table style="width:100%;border-collapse:separate;border-spacing:8px 0;margin:24px 0;table-layout:fixed;">
  <tbody><tr>
    <td style="width:33.3%;background:#f0fbfa;border:1px solid #e0f3f1;border-radius:12px;padding:18px 6px;text-align:center;vertical-align:top;">
      <div style="font-size:27px;font-weight:800;color:#4ecdc4;line-height:1.15;">98.5<span style="font-size:14px;font-weight:700;">%</span></div>
      <div style="font-size:12px;color:#666;margin-top:6px;line-height:1.4;">指标名</div>
    </td>
    <td style="width:33.3%;background:#f0fbfa;border:1px solid #e0f3f1;border-radius:12px;padding:18px 6px;text-align:center;vertical-align:top;">
      <div style="font-size:27px;font-weight:800;color:#4ecdc4;line-height:1.15;">3.2<span style="font-size:14px;font-weight:700;">倍</span></div>
      <div style="font-size:12px;color:#666;margin-top:6px;line-height:1.4;">指标名</div>
    </td>
    <td style="width:33.3%;background:#f0fbfa;border:1px solid #e0f3f1;border-radius:12px;padding:18px 6px;text-align:center;vertical-align:top;">
      <div style="font-size:27px;font-weight:800;color:#4ecdc4;line-height:1.15;">35<span style="font-size:14px;font-weight:700;">分钟</span></div>
      <div style="font-size:12px;color:#666;margin-top:6px;line-height:1.4;">指标名</div>
    </td>
  </tr></tbody>
</table>
```

## 7. 对比表

```html
<table style="width:100%;border-collapse:collapse;margin:20px 0;font-size:14px;">
  <thead>
    <tr>
      <th style="background:#1a1a1a;color:#fff;padding:10px 12px;text-align:left;border-radius:8px 0 0 0;">项目</th>
      <th style="background:#1a1a1a;color:#fff;padding:10px 12px;text-align:center;">旧方法</th>
      <th style="background:#4ecdc4;color:#1a1a1a;padding:10px 12px;text-align:center;border-radius:0 8px 0 0;">新方法</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td style="padding:10px 12px;border-bottom:1px solid #eee;color:#666;">准确率</td>
      <td style="padding:10px 12px;border-bottom:1px solid #eee;text-align:center;">81%</td>
      <td style="padding:10px 12px;border-bottom:1px solid #eee;text-align:center;font-weight:600;color:#16a394;">98%</td>
    </tr>
  </tbody>
</table>
```

## 7.5 要点列表（把并列内容拆成短条，别堆成长段）

并列的事实/步骤/特点，**别写成一长段**，拆成带色点的短条，可读性翻倍：

```html
<section style="margin:20px 0;">
  <p style="margin:0 0 10px;padding-left:14px;border-left:3px solid #4ecdc4;line-height:1.7;">
    <strong style="color:#1a1a1a;font-weight:600;">150 个专业工具</strong>：从 bioRxiv 2500 篇论文里提取、人工核验。
  </p>
  <p style="margin:0 0 10px;padding-left:14px;border-left:3px solid #4ecdc4;line-height:1.7;">
    <strong style="color:#1a1a1a;font-weight:600;">105 个软件包</strong>：覆盖主流生信分析。
  </p>
  <p style="margin:0;padding-left:14px;border-left:3px solid #4ecdc4;line-height:1.7;">
    <strong style="color:#1a1a1a;font-weight:600;">59 个数据库</strong>：一处接入，免去多门户切换。
  </p>
</section>
```

## 8. 来源页脚（必带，溯源）

```html
<section style="margin-top:36px;padding-top:18px;border-top:1px solid #eee;font-size:13px;color:#888;line-height:1.8;">
  <div style="margin-bottom:4px;">参考来源：</div>
  <div>· 主源：<span style="color:#16a394;">Nature, 2026-06-18, 文章标题</span></div>
  <div>· 配图来源见 sources.json</div>
  <div style="margin-top:10px;color:#aaa;">本文由 YeYe 整理，仅作学术科普。</div>
</section>
```

## 8.5 AI 辅助生成与署名

新稿在来源页脚后保留简短、可见的 AI 辅助生成说明和品牌归属。使用下列内联样式，`gzh_theme.py` 只负责换色，不自动追加旧品牌页脚。人工审核通过后再由编辑决定是否发布。

```html
<div style="margin:16px 0 0;font-size:12px;color:#888;line-height:1.75;">
  <div>本文由 AI 辅助生成，YeYe 整理。</div>
  <div>AI For Bios · 公众号</div>
</div>
```

代码与内容版权、授权联系见 [LICENSE](../LICENSE)、[COPYRIGHT.md](../COPYRIGHT.md) 和 [NOTICE.md](../NOTICE.md)。

---

## 9. 互动话题卡（每篇结尾必带，引导评论）

文章结尾针对本文内容抛一个**可讨论的问题**，用一张醒目卡片包起来，邀请读者留言。
问题要具体、有张力、能站队或能各抒己见，别问空泛的"你怎么看"。

```html
<section style="margin:32px 0 8px;padding:18px 20px;background:#f0fbfa;border:1px solid #e0f3f1;border-radius:12px;">
  <div style="font-size:13px;font-weight:700;color:#16a394;letter-spacing:1px;margin-bottom:8px;">／ 留言区见 ／</div>
  <p style="margin:0;font-size:16px;color:#1a1a1a;line-height:1.75;font-weight:600;">针对本文的讨论问题（一句，具体、有张力、能让人想接话）。</p>
  <p style="margin:8px 0 0;font-size:14px;color:#888;line-height:1.65;">你站哪一边？评论区聊聊。</p>
</section>
```

## 排版规约（写 gongzhonghao.html 时遵守）

- **不用 emoji**（本机无 emoji 字体，且公众号端显示不稳定）。
- 字号：H2 = 22px、正文 = 16px、图注/页脚 = 13px。手机端正文 16px 最舒适。
- 段落之间用 `margin-bottom`，**不要**用空 `<p>` 撑行（公众号会清掉）。
- **段落要短**：每段最多 2-3 句、约 3-5 行手机屏。出现"一段四五句以上"就拆开，或改用「要点列表」「数据卡」打断。手机端长段是可读性头号杀手。
- **每 2-3 段就有一个视觉落点**：彩色加粗 / 配图 / 数据卡 / 引语卡 / 要点列表 / 换行分段，轮着来，别让读者连看四五段纯文字。（**不再用荧光高亮**）
- **重点标注只用「彩色加粗」一种**（读者反馈：形式太多太乱）。要更突出就**换行分段**，不叠更多高亮。
- **微信会剥掉 `display:flex` / `display:grid` / `linear-gradient` / `position:absolute`**：多栏布局一律用 `<table>`，背景用实色，不要靠 flex 或绝对定位排版（否则手机端塌成乱码）。
- 颜色：中性色 `#1a1a1a / #333 / #666 / #888 / #f8f9fa`；强调色用 aqua 基准——**行内文字**重点用深色 `#16a394`（白底可读），**色块/大数字/边框/下划线**用亮色 `#4ecdc4`。主题切换时随主色一起变。
- **自制图/卡片字体要统一**：一张图里字体形式（字号档位 + 粗细 + 字族）尽量收敛，**别在一张卡里堆三种以上**。标题一档、正文一档、辅助说明一档，够了。中英文用同一 font-family 优先级，别中文用系统字、英文又换成 serif。
- **配图必须高清**：优先**下载原始字节**，再从原图生成发布副本；不能把元素截图、页面截屏或放大后的缩略图写成 `source_original`。正文图宽默认 ≥ 900px，每图记录来源页、原图 URL、授权、像素和 SHA-256。
- **PDF原图表裁切**：直接渲染论文PDF的原始区域时，标为 `source_screenshot`，方法写 `pdf-render-crop`；记录 `pdf_source_file`、`pdf_sha256`、从1开始的 `pdf_page` 和 `pdf_crop_points`（PDF点坐标）。这类裁图保留原标注，不重绘数据，也不冒充直接下载的完整原图。
- **字体不可内嵌**：公众号正文用的是读者手机系统字体（iOS=苹方 PingFang SC，安卓=各自默认），微信会剥掉 @font-face，无法强制统一字体。只能排好 font-family 优先级（已 PingFang SC 优先）。要精确控制字体只能在**封面图**上做（封面是我们渲染的 PNG）。
- 文风执行 [`../references/editorial_voice.md`](../references/editorial_voice.md)：开头直接进事件，先写事实再下判断，删掉套话、机械三段式和报告腔。
- 字数 1500–2500 字（与 `article.md` 同源，可直接由 article.md 转写为带样式的段落）。
