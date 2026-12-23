# 公众号四格漫画模式

## 定位

四格漫画是公众号长文的叙事模式，不是微信 `newspic` 贴图，也不替代正文事实说明。成稿仍遵守 `biospark-gzh-2026-09` 合同，仍需 `article.md`、`gongzhonghao.html`、封面、来源、移动端检查和微信回读。

## 固定结构

四格按以下顺序组织，分别回答一个问题：

1. **问题**：研究对象或现实工作流卡在哪里。
2. **方法**：模型接收什么输入，执行什么推理或实验步骤。
3. **结果**：只放一至两个最能说明结果的数字，并注明验证层级。
4. **边界**：样本量、对照、偏差、外部验证或临床验证还缺什么。

每格只承担一个叙事动作。标题不超过14个汉字，主文案不超过52个汉字，底部说明不超过36个汉字。禁止在漫画里使用“首次、治愈、替代医生、自主完成”等超出来源的表述。

## 视觉规则

- 每格固定为 900×675 CSS 像素，按 2 倍渲染为 1800×1350 PNG。
- 四格保持同一角色、线条、字号层级和页码位置；可变化背景色与场景。
- 主色使用深绿、青绿、珊瑚红、纸白和炭黑，避免单色铺满。
- 漫画源 HTML 可以使用定位、渐变和 CSS 图形；生成后的 PNG 才进入公众号正文。
- 不生成冒充真实 CT、实验现场、医生或患者的图像。真实影像必须来自论文或机构页面，并单独记录为 `source_original`。
- 漫画用于解释，至少另放一张未经内容改造的一手来源原图作为证据锚点。

## 数据合同

草稿目录新增 `comic.json`，顶层字段：

- `format_contract`: 固定为 `biospark-gzh-comic-2026-09`
- `title`: 漫画组标题
- `topic_key`: 与 `sources.json` 一致
- `basis_source_urls`: 支撑全部画面的来源 URL
- `panels`: 恰好四项

每个 panel 必须包含：

- `number`: `01` 至 `04`
- `role`: 依次为 `problem`、`method`、`result`、`boundary`
- `title`
- `body`
- `note`
- `evidence_ids`: 至少一个
- `scene`: 模板支持的场景名

## 文件与渲染

```bash
python3 scripts/comic_panels.py render drafts/<date>_<slug>
python3 scripts/comic_panels.py validate drafts/<date>_<slug>
```

固定产物：

- `comic.json`
- `comic_panels.html`
- `images/figures/fig-1.png` 至 `fig-4.png`

若正文还使用论文原图，按顺序继续命名为 `fig-5.*`。四格在 `sources.json.images` 中记录为：

- `asset_type: biospark_explainer`
- `retrieval_method: biospark-render`
- `basis_source_urls`: 非空
- `credit: AI For Bios，依据论文事实绘制`

可见图注仍只写一句 `图N｜具体说明`；来源、授权与绘制依据只保存在 `sources.json`。

## 审核闸

除公众号长文原有检查外，四格模式还必须确认：

- 四格顺序与角色固定；
- 每格证据编号都能在 `sources.json.evidence` 找到；
- 第三格数字与原文一致；
- 第四格明确至少一个研究限制；
- 漫画没有被当作真实医学影像或临床证据；
- 375px 与 430px 页面中四图均加载、无横向溢出；
- 微信 `draft/get` 回读四张漫画和至少一张一手证据图。
