#!/usr/bin/env python3
"""AI For Bios 公众号成稿合同。

这里放「可机器验证」的规则；文案说明放在 templates/gzh_style.md 与
references/editorial_voice.md。生成端可以变化选题和内容，但不能再随意变更开头框、
章节标题、配图形态和溯源字段。
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from urllib.parse import urlparse

from bs4 import BeautifulSoup


FORMAT_CONTRACT = "biospark-gzh-2026-09"

THEME_ACCENTS = {"#4ecdc4", "#ec7a26", "#6366f1", "#2563eb"}
THEME_TINTS = {"#f0fbfa", "#fef3ea", "#f0f1fe", "#eef3fd"}
THEME_TEXT = {"#16a394", "#cf6411", "#4f46e5", "#1d4ed8"}
THEME_PALETTES = {
    "#4ecdc4": {"text": "#16a394", "tint": "#f0fbfa"},
    "#ec7a26": {"text": "#cf6411", "tint": "#fef3ea"},
    "#6366f1": {"text": "#4f46e5", "tint": "#f0f1fe"},
    "#2563eb": {"text": "#1d4ed8", "tint": "#eef3fd"},
}

HARD_BANNED_TERMS = (
    "赋能", "抓手", "闭环", "底层逻辑", "总而言之", "综上所述", "总的来说",
    "众所周知", "值得注意的是", "需要指出的是", "不可否认", "毫无疑问",
    "干货满满", "重新定义", "让我们", "想象一下",
)

HARD_BANNED_PATTERNS = (
    ("generic_era_opening", re.compile(r"在当今[^\n。！？]{0,24}(?:时代|背景|浪潮)")),
    ("with_development_opening", re.compile(r"(?:^|\n)随着[^\n。！？]{0,36}(?:发展|进步|普及)[,，]")),
    ("canned_conclusion", re.compile(r"(?:^|\n)(?:总之|综上|展望未来)[,，：:]")),
)

SOFT_PATTERNS = (
    ("not_only_but_also", re.compile(r"不仅[^\n。！？]{0,60}(?:更是|还是|也是)")),
    ("binary_not_but", re.compile(r"不是[^\n。！？]{0,80}而是")),
    ("binary_not_about_but", re.compile(r"不在于[^\n。！？]{0,80}而在于")),
    ("important_signal", re.compile(r"释放了一个[^\n。！？]{0,24}信号")),
    ("new_chapter", re.compile(r"开启了[^\n。！？]{0,24}(?:新篇章|新纪元)")),
)

ASSET_TYPES = {"source_original", "source_screenshot", "source_video_frame", "biospark_explainer"}
RETRIEVAL_METHODS = {
    "download-original",
    "browser-download-original",
    "browser-screenshot",
    "pdf-render-crop",
    "biospark-render",
    "local-copy-original",
    "video-frame-extract",
}
REQUIRED_IMAGE_FIELDS = {
    "file",
    "source_page_url",
    "origin_url",
    "asset_type",
    "retrieval_method",
    "license",
    "caption",
    "credit",
    "sha256",
    "width",
    "height",
}


def _check(name: str, ok: bool, detail: str = "") -> dict:
    return {"name": name, "ok": bool(ok), "detail": detail}


def parse_style(value: str | None) -> dict[str, str]:
    result: dict[str, str] = {}
    for item in (value or "").split(";"):
        if ":" not in item:
            continue
        key, val = item.split(":", 1)
        result[key.strip().lower()] = re.sub(r"\s+", " ", val.strip().lower())
    return result


def _compact(value: str | None) -> str:
    return re.sub(r"\s+", "", (value or "").lower())


def _has_style(style: dict[str, str], required: dict[str, str | set[str]]) -> tuple[bool, list[str]]:
    missing = []
    for key, expected in required.items():
        actual = _compact(style.get(key))
        if isinstance(expected, set):
            accepted = {_compact(x) for x in expected}
            if actual not in accepted:
                missing.append(f"{key}={style.get(key, '缺失')}")
        elif actual != _compact(expected):
            missing.append(f"{key}={style.get(key, '缺失')}")
    return not missing, missing


def _direct_elements(node):
    return [x for x in node.children if getattr(x, "name", None)]


def _last_hex(value: str | None) -> str | None:
    matches = re.findall(r"#[0-9a-f]{3,6}", (value or "").lower())
    return matches[-1] if matches else None


def extract_section_label(html: str) -> str | None:
    soup = BeautifulSoup(html, "html.parser")
    for span in soup.find_all("span"):
        text = span.get_text(" ", strip=True)
        if text in {"前沿科创", "顶刊精读", "人物专访", "工具介绍"}:
            return text
    return None


def validate_html_contract(html: str) -> tuple[list[dict], list[dict]]:
    """校验稳定版公众号 HTML。返回 (硬检查, 警告)。"""
    checks: list[dict] = []
    warnings: list[dict] = []
    soup = BeautifulSoup(html, "html.parser")
    body = soup.body or soup
    roots = _direct_elements(body)
    outer = roots[0] if roots else None

    checks.append(_check("正文唯一外层 section", bool(len(roots) == 1 and outer and outer.name == "section"),
                         f"body 直接元素 {len(roots)} 个，首个为 <{outer.name}>" if outer else "body 为空"))
    if not outer or outer.name != "section":
        return checks, warnings

    outer_style = parse_style(outer.get("style"))
    outer_ok, outer_bad = _has_style(outer_style, {
        "max-width": "677px",
        "margin": "0 auto",
        "padding": "24px 20px",
        "background": {"#fff", "#ffffff"},
        "font-size": "16px",
        "line-height": "1.75",
        "color": "#333",
        "word-break": "break-word",
        "box-sizing": "border-box",
    })
    checks.append(_check("外层排版合同固定", outer_ok, "、".join(outer_bad)))
    family = outer_style.get("font-family", "")
    checks.append(_check("外层字体包含 PingFang SC", "pingfang sc" in family, family or "缺失"))

    direct = _direct_elements(outer)
    featured_lines = [
        node for node in direct
        if node.name == "p" and node.get_text(" ", strip=True) == "「往期精选，期待你的关注」"
    ]
    featured_ok = False
    featured_detail = f"找到 {len(featured_lines)} 个"
    if len(featured_lines) == 1:
        featured = featured_lines[0]
        featured_style_ok, featured_bad = _has_style(parse_style(featured.get("style")), {
            "margin": "0 0 18px", "font-size": "15px", "color": "#999", "line-height": "1.6",
        })
        featured_ok = direct.index(featured) == 0 and featured_style_ok
        featured_detail = "、".join(featured_bad) or ("位于正文首行" if direct.index(featured) == 0 else "不在正文首行")
    checks.append(_check("顶部固定灰色往期精选小字", featured_ok, featured_detail))

    section_labels = []
    for node in direct:
        if node.name != "div":
            continue
        span = node.find("span", recursive=False)
        if span and span.get_text(" ", strip=True) in {"前沿科创", "顶刊精读", "人物专访", "工具介绍"}:
            section_labels.append((node, span))
    checks.append(_check("开头恰有一个板块胶囊", len(section_labels) == 1,
                         f"找到 {len(section_labels)} 个"))
    label_accent = None
    label_text = None
    if section_labels:
        label_box, label_span = section_labels[0]
        label_style = parse_style(label_span.get("style"))
        label_accent = _last_hex(label_style.get("border"))
        label_text = _last_hex(label_style.get("color"))
        box_ok, box_bad = _has_style(parse_style(label_box.get("style")), {
            "margin": "0 0 -1px", "font-size": "0", "line-height": "0",
        })
        span_ok, span_bad = _has_style(label_style, {
            "display": "inline-block",
            "border": {f"1.5px solid {x}" for x in THEME_ACCENTS},
            "color": THEME_TEXT,
            "font-size": "13px",
            "font-weight": "700",
            "line-height": "18px",
            "padding": "4px 14px",
            "border-radius": "20px",
            "letter-spacing": "1px",
        })
        checks.append(_check("板块胶囊样式固定且不撑开下方间距", box_ok and span_ok,
                             "、".join(box_bad + span_bad)))

    first_narrative_index = next((
        idx for idx, node in enumerate(direct)
        if node.name == "p" and "text-indent" in parse_style(node.get("style"))
    ), len(direct))
    opening_candidates = [
        x for x in direct[:first_narrative_index]
        if x.name == "section" and "border-left" in parse_style(x.get("style"))
    ]
    checks.append(_check("开头恰有一个固定观点框", len(opening_candidates) == 1,
                         f"找到 {len(opening_candidates)} 个"))
    if opening_candidates:
        opening = opening_candidates[0]
        op_style = parse_style(opening.get("style"))
        opening_accent = _last_hex(op_style.get("border-left"))
        opening_tint = _last_hex(op_style.get("background"))
        op_ok, op_bad = _has_style(op_style, {
            "margin": "0 0 24px",
            "padding": "16px 18px",
            "background": THEME_TINTS,
            "border-left": {f"4px solid {x}" for x in THEME_ACCENTS},
            "border-radius": "0 8px 8px 0",
        })
        checks.append(_check("开头观点框样式固定", op_ok, "、".join(op_bad)))
        palette = THEME_PALETTES.get(label_accent or "")
        palette_ok = bool(
            palette
            and label_text == palette["text"]
            and opening_accent == label_accent
            and opening_tint == palette["tint"]
        )
        checks.append(_check("板块胶囊与开头框使用同一主题色", palette_ok,
                             f"胶囊 {label_accent}/{label_text} · 开头框 {opening_accent}/{opening_tint}"))
        op_children = _direct_elements(opening)
        paragraph = next((x for x in op_children if x.name == "p"), None)
        para_ok, para_bad = _has_style(parse_style(paragraph.get("style") if paragraph else ""), {
            "margin": "0", "font-size": "15px", "color": "#333", "line-height": "1.8",
        })
        opening_text = opening.get_text(" ", strip=True)
        forbidden_label = "编者按" in opening_text or "BioSpark" in opening_text
        checks.append(_check("开头框只放观点，不放「编者按」或栏目自称标签",
                             bool(paragraph and para_ok and not forbidden_label),
                             "、".join(para_bad) or ("检出已删标签" if forbidden_label else "")))
        opening_index = direct.index(opening)
        narrative_before = [
            x for x in direct[:opening_index]
            if x.name == "p" and "text-indent" in parse_style(x.get("style"))
        ]
        checks.append(_check("开头观点框位于第一段正文之前", not narrative_before,
                             f"前面有 {len(narrative_before)} 个缩进正文段"))
        checks.append(_check("板块胶囊位于开头观点框之前",
                             bool(section_labels and direct.index(section_labels[0][0]) < opening_index)))

    h2s = outer.find_all("h2")
    checks.append(_check("分节数量 3-7", 3 <= len(h2s) <= 7, f"{len(h2s)} 节"))
    numbers: list[str] = []
    header_issues: list[str] = []
    for idx, h2 in enumerate(h2s, 1):
        parent = h2.parent
        if parent.name != "section":
            header_issues.append(f"第{idx}节 h2 不在 section 内")
            continue
        p_ok, p_bad = _has_style(parse_style(parent.get("style")), {
            "margin": "40px 0 18px", "padding-top": "22px",
        })
        border = _compact(parse_style(parent.get("style")).get("border-top"))
        if not border.startswith("1pxsolid#"):
            p_ok = False
            p_bad.append("border-top=缺失/非1px实线")
        h_ok, h_bad = _has_style(parse_style(h2.get("style")), {
            "font-size": "22px", "font-weight": "800", "color": "#1a1a1a",
            "line-height": "1.3", "margin": "4px 0 0",
        })
        first = _direct_elements(parent)[0] if _direct_elements(parent) else None
        number_ok, number_bad = _has_style(parse_style(first.get("style") if first else ""), {
            "font-size": "14px", "font-weight": "700", "color": {label_text} if label_text else THEME_TEXT,
            "letter-spacing": "1.5px",
        })
        number_match = re.fullmatch(r"\s*(\d{2})\s*", first.get_text() if first else "")
        if number_match:
            numbers.append(number_match.group(1))
        else:
            header_issues.append(f"第{idx}节缺两位序号")
        if not p_ok or not h_ok or not number_ok:
            header_issues.append(f"第{idx}节: " + "、".join(p_bad + h_bad + number_bad))
    expected_numbers = [f"{i:02d}" for i in range(1, len(h2s) + 1)]
    checks.append(_check("分节标题样式与序号固定",
                         not header_issues and numbers == expected_numbers,
                         "、".join(header_issues) or f"序号 {'/'.join(numbers)}"))

    figures = outer.find_all("figure")
    article_figures = [f for f in figures if f.find("img") and not f.find("a")]
    figure_issues: list[str] = []
    figure_numbers: list[int] = []
    for idx, fig in enumerate(article_figures, 1):
        img = fig.find("img")
        cap = fig.find("figcaption")
        img_ok, img_bad = _has_style(parse_style(img.get("style")), {
            "width": "100%", "border-radius": "8px", "display": "block",
        })
        cap_ok, cap_bad = _has_style(parse_style(cap.get("style") if cap else ""), {
            "font-size": "13px", "color": "#888", "text-align": "center",
            "margin-top": "8px", "line-height": "1.6",
        })
        src = img.get("src", "")
        src_match = re.fullmatch(r"images/figures/fig-(\d+)\.[A-Za-z0-9]+", src)
        if not src_match:
            figure_issues.append(f"图{idx} src 不是标准本地路径: {src}")
        else:
            figure_numbers.append(int(src_match.group(1)))
        if not cap or not cap.get_text(" ", strip=True):
            figure_issues.append(f"图{idx}缺图注")
        if not img_ok or not cap_ok:
            figure_issues.append(f"图{idx}: " + "、".join(img_bad + cap_bad))
    checks.append(_check("正文配图全为真 img + 固定图注", bool(article_figures) and not figure_issues,
                         "、".join(figure_issues) or f"{len(article_figures)} 张"))
    checks.append(_check("正文配图按 fig-1..N 顺序出现",
                         figure_numbers == list(range(1, len(article_figures) + 1)),
                         str(figure_numbers)))
    placeholders = re.findall(r"【图\s*\d+[^\u3011]*】", outer.get_text(" "))
    checks.append(_check("正式稿不含手工上传占位框", not placeholders,
                         "、".join(placeholders[:3])))

    lower_html = str(outer).lower()
    unsafe = [token for token in ("display:flex", "display:grid", "linear-gradient", "position:absolute")
              if token in _compact(lower_html)]
    checks.append(_check("不使用微信高风险 CSS", not unsafe, "、".join(unsafe)))
    checks.append(_check("不使用 mark 荧光高亮", not outer.find("mark"), "检出 <mark>" if outer.find("mark") else ""))
    empty_ps = [p for p in outer.find_all("p") if not p.get_text(" ", strip=True) and not p.find(("img", "br"))]
    checks.append(_check("无空段落撑行", not empty_ps, f"找到 {len(empty_ps)} 个空 <p>"))

    interaction_nodes = [x for x in direct if x.name == "section" and "／ 留言区见 ／" in x.get_text(" ", strip=True)]
    source_nodes = [x for x in direct if x.name == "section" and "参考来源：" in x.get_text(" ", strip=True)]
    ending_ok = (
        len(interaction_nodes) == 1
        and len(source_nodes) == 1
        and direct.index(interaction_nodes[0]) < direct.index(source_nodes[0])
    )
    checks.append(_check("结尾固定为留言卡 → 参考来源", ending_ok,
                         f"留言卡 {len(interaction_nodes)} / 来源 {len(source_nodes)}"))

    class_nodes = outer.find_all(class_=True)
    if class_nodes:
        warnings.append({"code": "class_will_be_stripped", "detail": f"{len(class_nodes)} 个元素依赖 class"})
    return checks, warnings


def lint_article_text(text: str) -> tuple[list[dict], list[dict]]:
    """返回 (必须修改, 编辑提醒)。"""
    hard: list[dict] = []
    soft: list[dict] = []
    for term in HARD_BANNED_TERMS:
        count = text.count(term)
        if count:
            hard.append({"code": "banned_term", "detail": f"{term} ×{count}"})
    for code, pattern in HARD_BANNED_PATTERNS:
        matches = pattern.findall(text)
        if matches:
            hard.append({"code": code, "detail": f"命中 {len(matches)} 处"})

    signposts = {word: len(re.findall(rf"(?:^|[\n。！？])\s*{word}[,，]", text))
                 for word in ("首先", "其次", "最后")}
    if sum(1 for n in signposts.values() if n) >= 2:
        hard.append({"code": "mechanical_three_part", "detail": str(signposts)})

    for code, pattern in SOFT_PATTERNS:
        matches = pattern.findall(text)
        if matches:
            soft.append({"code": code, "detail": f"命中 {len(matches)} 处"})
    means_count = text.count("这意味着")
    if means_count > 2:
        soft.append({"code": "repeated_this_means", "detail": f"这意味着 ×{means_count}"})

    paragraphs = []
    for raw in text.splitlines():
        line = re.sub(r"^[#>*\-\d.|、\s]+", "", raw).strip()
        if line:
            paragraphs.append(line)
    very_long = [(i + 1, len(p)) for i, p in enumerate(paragraphs) if len(p) > 260]
    long = [(i + 1, len(p)) for i, p in enumerate(paragraphs) if 180 < len(p) <= 260]
    if very_long:
        hard.append({"code": "paragraph_too_long", "detail": str(very_long[:8])})
    if long:
        soft.append({"code": "paragraph_long", "detail": str(long[:8])})

    headings = re.findall(r"^#{1,6}\s*(.+)$", text, flags=re.M)
    generic_headings = [h for h in headings if re.fullmatch(r"(?:总结|结语|展望|未来展望)", h.strip())]
    if generic_headings:
        hard.append({"code": "generic_heading", "detail": "、".join(generic_headings)})

    starters = [re.sub(r"[^一-鿿A-Za-z0-9].*", "", p[:10])[:4] for p in paragraphs]
    repeated = []
    for idx in range(len(starters) - 2):
        if starters[idx] and starters[idx] == starters[idx + 1] == starters[idx + 2]:
            repeated.append(starters[idx])
    if repeated:
        soft.append({"code": "repeated_paragraph_starter", "detail": "、".join(sorted(set(repeated)))})
    return hard, soft


def _is_http_url(value: object) -> bool:
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return parsed.scheme in {"http", "https"} and bool(parsed.netloc)


def _image_size(path: Path) -> tuple[int, int] | None:
    try:
        from PIL import Image
        with Image.open(path) as image:
            return image.size
    except Exception:
        return None


def _verified_local_refs(item: dict, cache: dict) -> dict[str, str]:
    """User-owned case media must retain the real local input and its digest."""
    sources = item.get("local_sources")
    if not isinstance(sources, list) or not sources:
        return {}
    refs = {}
    for source in sources:
        if not isinstance(source, dict):
            return {}
        path = Path(str(source.get("file", "")))
        expected = str(source.get("sha256", ""))
        if not path.is_absolute() or not re.fullmatch(r"[0-9a-f]{64}", expected):
            return {}
        try:
            resolved = path.resolve()
            if resolved not in cache:
                cache[resolved] = hashlib.sha256(resolved.read_bytes()).hexdigest()
            if cache[resolved] != expected:
                return {}
            refs[path.as_uri()] = expected
            refs[resolved.as_uri()] = expected
        except (OSError, ValueError):
            return {}
    return refs


def validate_image_provenance(draft: Path, data: dict, figure_files: list[Path]) -> tuple[list[dict], list[dict]]:
    checks: list[dict] = []
    warnings: list[dict] = []
    version = data.get("format_contract")
    checks.append(_check("成稿合同版本固定", version == FORMAT_CONTRACT,
                         str(version or f"缺失 format_contract，应为 {FORMAT_CONTRACT}")))
    images = data.get("images")
    checks.append(_check("sources.json.images 为非空列表", isinstance(images, list) and bool(images),
                         f"{len(images) if isinstance(images, list) else 0} 项"))
    if not isinstance(images, list):
        return checks, warnings

    expected = [p.name for p in figure_files]
    declared = [Path(str(item.get("file", ""))).name for item in images if isinstance(item, dict)]
    checks.append(_check("溯源图片与本地 fig 一一对应", sorted(declared) == sorted(expected),
                         f"声明 {declared} / 本地 {expected}"))

    issues: list[str] = []
    originals = 0
    hashes: list[str] = []
    local_cache: dict = {}
    for idx, item in enumerate(images, 1):
        if not isinstance(item, dict):
            issues.append(f"图{idx}不是对象")
            continue
        missing = sorted(REQUIRED_IMAGE_FIELDS - set(item))
        if missing:
            issues.append(f"图{idx}缺字段: {','.join(missing)}")
            continue
        asset_type = item.get("asset_type")
        method = item.get("retrieval_method")
        if asset_type not in ASSET_TYPES:
            issues.append(f"图{idx} asset_type={asset_type}")
        if method not in RETRIEVAL_METHODS:
            issues.append(f"图{idx} retrieval_method={method}")
        local_refs = _verified_local_refs(item, local_cache)
        def valid_ref(value):
            return _is_http_url(value) or str(value) in local_refs
        if not valid_ref(item.get("source_page_url")) or not valid_ref(item.get("origin_url")):
            issues.append(f"图{idx}缺可访问的来源页/原图 URL")
        if not str(item.get("caption", "")).strip() or not str(item.get("credit", "")).strip():
            issues.append(f"图{idx}缺图注或署名")
        if str(item.get("license", "")).strip().lower() in {"", "unknown", "未知"}:
            issues.append(f"图{idx}授权不明")
        if asset_type == "source_original":
            originals += 1
            if method not in {"download-original", "browser-download-original", "local-copy-original"}:
                issues.append(f"图{idx}标为原图却使用 {method}")
            if method == "local-copy-original" and str(item.get("origin_url")) not in local_refs:
                issues.append(f"图{idx}本地原图缺来源文件哈希")
        elif asset_type == "source_screenshot":
            if method not in {"browser-screenshot", "pdf-render-crop"} or not str(item.get("reason", "")).strip():
                issues.append(f"图{idx}截图必须写 reason 且声明真实截图方法")
            if method == "pdf-render-crop":
                pdf_file = draft / str(item.get("pdf_source_file", ""))
                crop = item.get("pdf_crop_points")
                page = item.get("pdf_page")
                valid_crop = (isinstance(crop, list) and len(crop) == 4
                              and all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in crop)
                              and 0 <= crop[0] < crop[2] and 0 <= crop[1] < crop[3])
                valid_page = isinstance(page, int) and not isinstance(page, bool) and page >= 1
                try:
                    valid_pdf = (pdf_file.is_file() and pdf_file.read_bytes().startswith(b"%PDF-")
                                 and hashlib.sha256(pdf_file.read_bytes()).hexdigest() == item.get("pdf_sha256"))
                except OSError:
                    valid_pdf = False
                if not (valid_crop and valid_page and valid_pdf):
                    issues.append(f"图{idx}PDF截图缺有效原PDF哈希、页码或裁切坐标")
        elif asset_type == "biospark_explainer":
            if method != "biospark-render" or not item.get("basis_source_urls"):
                issues.append(f"图{idx}自制解读图必须写 basis_source_urls")
        elif asset_type == "source_video_frame":
            timestamp = item.get("frame_seconds")
            if (method != "video-frame-extract" or not local_refs
                    or not isinstance(timestamp, (int, float)) or isinstance(timestamp, bool)
                    or timestamp < 0):
                issues.append(f"图{idx}成片帧缺原视频哈希或提帧时间")

        local = draft / "images" / "figures" / Path(str(item.get("file"))).name
        if not local.exists():
            issues.append(f"图{idx}本地文件不存在")
            continue
        digest = hashlib.sha256(local.read_bytes()).hexdigest()
        if method == "local-copy-original" and digest != local_refs.get(str(item.get("origin_url"))):
            issues.append(f"图{idx}本地原图副本与源文件不一致")
        hashes.append(digest)
        if digest.lower() != str(item.get("sha256", "")).lower():
            issues.append(f"图{idx} sha256 与文件不符")
        size = _image_size(local)
        if not size:
            issues.append(f"图{idx}无法读取像素尺寸")
            continue
        width, height = size
        if (width, height) != (item.get("width"), item.get("height")):
            issues.append(f"图{idx}尺寸声明 {item.get('width')}x{item.get('height')} != {width}x{height}")
        if width < 900 or height < 300:
            issues.append(f"图{idx}清晰度不足 {width}x{height}（最小 900x300）")
        origin = str(item.get("origin_url", ""))
        if re.search(r"(?:/|[?&](?:w|width)=)640(?:[/?&#]|$)", origin, re.I):
            warnings.append({"code": "possibly_downscaled_origin", "detail": f"图{idx}: {origin}"})

    checks.append(_check("每张图的原图/截图/自制图溯源完整", not issues, "、".join(issues)))
    checks.append(_check("正文至少有 1 张可核验来源原图", originals >= 1, f"{originals} 张"))
    checks.append(_check("正文配图内容不重复", len(hashes) == len(set(hashes)),
                         f"{len(hashes)} 张 / {len(set(hashes))} 个内容哈希"))
    return checks, warnings


def validate_caption_alignment(html: str, data: dict) -> dict:
    """可见图注只显示一句内容说明；署名和授权留在 sources.json。"""
    records = {
        Path(str(item.get("file", ""))).name: item
        for item in data.get("images", [])
        if isinstance(item, dict)
    }
    soup = BeautifulSoup(html, "html.parser")
    issues = []
    seen = []
    for figure in soup.find_all("figure"):
        image = figure.find("img")
        caption = figure.find("figcaption")
        if not image or not caption:
            continue
        name = Path(image.get("src", "")).name
        match = re.fullmatch(r"fig-(\d+)\.[A-Za-z0-9]+", name)
        if not match:
            continue
        seen.append(name)
        record = records.get(name)
        if not record:
            issues.append(f"{name}在 sources.json 无对应记录")
            continue
        visible = re.sub(r"\s+", "", caption.get_text(" ", strip=True))
        expected_caption = str(record.get("caption", "")).strip().rstrip("。！？.!?")
        _, caption_warnings = lint_article_text(expected_caption)
        binary_codes = {"binary_not_but", "binary_not_about_but"}
        if any(item["code"] in binary_codes for item in caption_warnings):
            issues.append(f"{name}图注含模板化二元对照")
        expected = re.sub(r"\s+", "", f"图{match.group(1)}｜{expected_caption}")
        normalized_visible = visible.rstrip("。！？.!?")
        if normalized_visible != expected:
            issues.append(f"{name}图注应仅为：图{match.group(1)}｜{expected_caption}")
    if set(seen) != set(records):
        issues.append(f"图注映射 {seen} / 溯源映射 {sorted(records)}")
    return _check("可见图注仅保留一句内容说明", not issues, "、".join(issues))
