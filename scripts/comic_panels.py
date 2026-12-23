#!/usr/bin/env python3
"""Render and validate BioSpark four-panel WeChat explainers."""

from __future__ import annotations

import argparse
import html
import json
import sys
from pathlib import Path

from screenshot_cards import render_cards

CONTRACT = "biospark-gzh-comic-2026-09"
ROLES = ["problem", "method", "result", "boundary"]
SCENES = {"ct-stack", "volume-reasoning", "benchmark-timer", "study-boundary"}


def load_payload(draft: Path) -> dict:
    path = draft / "comic.json"
    if not path.exists():
        raise ValueError(f"缺少 {path}")
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"comic.json 不是合法 JSON: {exc}") from exc


def validate_payload(draft: Path, data: dict, require_outputs: bool) -> dict:
    checks = []

    def add(name: str, ok: bool, detail: str = "") -> None:
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    add("四格合同版本固定", data.get("format_contract") == CONTRACT, str(data.get("format_contract")))
    add("topic_key 存在", bool(str(data.get("topic_key", "")).strip()))
    basis = data.get("basis_source_urls")
    add("全局来源链接非空", isinstance(basis, list) and bool(basis) and all(str(x).startswith("http") for x in basis or []))
    panels = data.get("panels")
    add("恰好四格", isinstance(panels, list) and len(panels) == 4, f"{len(panels) if isinstance(panels, list) else 0} 格")
    if isinstance(panels, list):
        add("四格角色顺序固定", [p.get("role") for p in panels] == ROLES, str([p.get("role") for p in panels]))
        add("四格编号固定", [p.get("number") for p in panels] == ["01", "02", "03", "04"])
        for index, panel in enumerate(panels, 1):
            title = str(panel.get("title", "")).strip()
            body = str(panel.get("body", "")).strip()
            note = str(panel.get("note", "")).strip()
            evidence = panel.get("evidence_ids")
            add(f"第{index}格文字密度", 1 <= len(title) <= 14 and 1 <= len(body) <= 52 and 1 <= len(note) <= 36,
                f"标题{len(title)} / 正文{len(body)} / 说明{len(note)}")
            add(f"第{index}格绑定证据", isinstance(evidence, list) and bool(evidence) and all(str(x).strip() for x in evidence or []))
            add(f"第{index}格场景受支持", panel.get("scene") in SCENES, str(panel.get("scene")))
    if isinstance(panels, list) and len(panels) == 4:
        boundary_text = "".join(str(panels[-1].get(key, "")) for key in ("title", "body", "note"))
        add("第四格明确验证边界", any(term in boundary_text for term in ("样本", "医生", "顺序", "偏差", "前瞻", "限制")), boundary_text)
    if require_outputs:
        outputs = [draft / "images" / "figures" / f"fig-{idx}.png" for idx in range(1, 5)]
        add("四格 PNG 均已生成", all(path.exists() for path in outputs), ", ".join(path.name for path in outputs if not path.exists()))
        try:
            from PIL import Image
            sizes = []
            for path in outputs:
                with Image.open(path) as image:
                    sizes.append(image.size)
            add("四格尺寸均为 1800x1350", sizes == [(1800, 1350)] * 4, str(sizes))
        except Exception as exc:
            add("四格尺寸可读取", False, str(exc))
    return {"passed": all(item["ok"] for item in checks), "checks": checks}


def scene_markup(scene: str) -> str:
    if scene == "ct-stack":
        scans = "".join(f'<div class="scan s{i}"><span></span></div>' for i in range(1, 6))
        return f'<div class="scene ct-stack"><div class="desk"></div><div class="doctor"><i></i><b></b></div><div class="scan-stack">{scans}</div><div class="clock"><b>300+</b><span>层切片</span></div><div class="scene-tag">概念示意</div></div>'
    if scene == "volume-reasoning":
        layers = "".join(f'<div class="volume-layer v{i}"></div>' for i in range(1, 6))
        return f'<div class="scene volume"><div class="volume-cube">{layers}<div class="axis">X · Y · Z</div></div><div class="flow-arrow">→</div><div class="ai-core"><b>3D</b><span>整卷输入</span></div><div class="flow-arrow second">→</div><div class="report"><i></i><i></i><i></i><strong>所见 +<br>推理</strong></div><div class="scene-tag">概念示意</div></div>'
    if scene == "benchmark-timer":
        return '<div class="scene benchmark"><div class="metric"><span>macro-F1</span><b>0.614</b></div><div class="metric second"><span>macro-AUROC</span><b>0.871</b></div><div class="timer"><div class="time old">26.25<small>分钟</small></div><div class="time-arrow">→</div><div class="time new">13.13<small>分钟</small></div></div><div class="scene-tag">论文报告结果</div></div>'
    return '<div class="scene boundary"><div class="sample"><b>2</b><span>名医生</span></div><div class="sample cases"><b>10</b><span>个病例</span></div><div class="order"><span>先独立读</span><b>→</b><span>再看AI</span></div><div class="warning"><i>!</i><strong>固定顺序会带来回忆与顺序偏差</strong></div><div class="scene-tag">研究限制</div></div>'


def build_html(data: dict) -> str:
    cards = []
    for panel in data["panels"]:
        role = html.escape(panel["role"])
        card = f'''<article class="card role-{role}">
  <header><span class="eyebrow">NV-REASON-CT · FOUR FRAMES</span><b>{html.escape(panel["number"])} / 04</b></header>
  <section class="copy"><div class="role-label">{html.escape(panel["role_label"])}</div><h1>{html.escape(panel["title"])}</h1><p>{html.escape(panel["body"])}</p></section>
  {scene_markup(panel["scene"])}
  <footer><span>{html.escape(panel["note"])}</span><b>BioSpark · AI For Bios</b></footer>
</article>'''
        cards.append(card)
    return f'''<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}html,body{{margin:0;padding:0;background:#d9dfdc}}body{{font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;color:#15201e}}.card{{width:900px;height:675px;position:relative;overflow:hidden;background:#f5f4ef;page-break-after:always}}header{{position:absolute;left:42px;right:42px;top:28px;height:28px;display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #18332d;padding-bottom:12px;font-size:13px;letter-spacing:1.5px}}header b{{font-size:16px;color:#168f83}}.copy{{position:absolute;left:46px;top:92px;width:350px;z-index:4}}.role-label{{display:inline-block;background:#173b34;color:#fff;padding:6px 12px;border-radius:4px;font-size:13px;font-weight:750;letter-spacing:1px}}h1{{margin:16px 0 12px;font-size:38px;line-height:1.14;letter-spacing:0;font-weight:900}}.copy p{{margin:0;font-size:21px;line-height:1.55;color:#41514e;font-weight:600}}.scene{{position:absolute;right:38px;top:96px;width:430px;height:485px;border:2px solid #173b34;background:#e3ece8;overflow:hidden}}.scene-tag{{position:absolute;right:14px;bottom:12px;font-size:12px;color:#53635f;letter-spacing:1px}}footer{{position:absolute;left:46px;right:46px;bottom:23px;display:flex;justify-content:space-between;align-items:center;border-top:1px solid #9baaa6;padding-top:12px;font-size:13px;color:#5a6865}}footer b{{color:#173b34}}.role-method{{background:#eef3f1}}.role-result{{background:#13342e;color:#f8fbfa}}.role-result header{{border-color:#84d8cc}}.role-result .copy p,.role-result footer{{color:#c9d9d5}}.role-result .role-label{{background:#f07d68;color:#17201e}}.role-result header b,.role-result footer b{{color:#84d8cc}}.role-result .scene{{background:#f7f6f1;border-color:#84d8cc;color:#17201e}}.role-boundary{{background:#f3e7e3}}.role-boundary .role-label{{background:#d96757}}.role-boundary .scene{{background:#fff6f2;border-color:#9d493e}}.desk{{position:absolute;left:0;right:0;bottom:70px;height:18px;background:#b56c52}}.doctor{{position:absolute;left:34px;bottom:88px;width:130px;height:250px;background:#f7fbfa;border:2px solid #173b34;border-radius:65px 65px 10px 10px}}.doctor i{{position:absolute;width:82px;height:82px;border:2px solid #173b34;border-radius:50%;left:22px;top:-58px;background:#d99a79}}.doctor b{{position:absolute;left:21px;top:34px;width:86px;height:8px;background:#4ecdc4;transform:rotate(-5deg)}}.scan-stack{{position:absolute;right:28px;top:72px;width:215px;height:300px}}.scan{{position:absolute;width:178px;height:145px;background:#1d2728;border:3px solid #f7f7f3;box-shadow:0 0 0 1px #173b34}}.scan span{{position:absolute;width:88px;height:88px;border:12px solid #7c8987;border-radius:50%;left:42px;top:24px;background:#263231}}.s1{{left:0;top:100px}}.s2{{left:9px;top:79px}}.s3{{left:18px;top:58px}}.s4{{left:27px;top:37px}}.s5{{left:36px;top:16px}}.clock{{position:absolute;right:26px;bottom:48px;background:#f07d68;color:#14201e;width:185px;padding:14px 10px;text-align:center;border:2px solid #173b34}}.clock b{{font-size:31px}}.clock span{{display:block;font-size:15px;font-weight:700}}.volume-cube{{position:absolute;left:24px;top:78px;width:145px;height:220px}}.volume-layer{{position:absolute;width:128px;height:128px;border:3px solid #173b34;background:rgba(78,205,196,.16)}}.v1{{left:0;top:72px}}.v2{{left:10px;top:58px}}.v3{{left:20px;top:44px}}.v4{{left:30px;top:30px}}.v5{{left:40px;top:16px;background:rgba(240,125,104,.22)}}.axis{{position:absolute;left:42px;top:160px;font-size:13px;font-weight:800}}.flow-arrow{{position:absolute;left:174px;top:169px;font-size:38px;font-weight:900;color:#168f83}}.flow-arrow.second{{left:315px}}.ai-core{{position:absolute;left:214px;top:119px;width:92px;height:112px;border:3px solid #173b34;background:#4ecdc4;text-align:center;padding-top:20px}}.ai-core b{{font-size:31px;display:block}}.ai-core span{{font-size:13px;font-weight:800}}.report{{position:absolute;right:12px;top:112px;width:84px;height:176px;background:#fff;border:3px solid #173b34;padding:22px 10px 8px}}.report i{{display:block;height:5px;background:#9bad9f;margin:0 0 10px}}.report strong{{font-size:12px;line-height:1.3}}.metric{{position:absolute;left:26px;top:40px;width:176px;height:145px;background:#e7f3ef;border-left:8px solid #4ecdc4;padding:20px 14px}}.metric.second{{left:226px;border-color:#f07d68;background:#f6e9e5}}.metric span{{display:block;font-size:14px;font-weight:700;color:#596a66}}.metric b{{display:block;font-size:43px;margin-top:12px}}.timer{{position:absolute;left:26px;right:26px;top:225px;height:170px;background:#15201e;color:#fff;display:flex;align-items:center;justify-content:center;gap:16px}}.time{{font-size:41px;font-weight:900}}.time small{{font-size:14px;display:block;text-align:center;color:#b7c8c3}}.time.old{{color:#f19a87}}.time.new{{color:#78dbcd}}.time-arrow{{font-size:34px}}.sample{{position:absolute;left:28px;top:38px;width:165px;height:150px;background:#173b34;color:#fff;text-align:center;padding-top:21px}}.sample.cases{{left:219px;background:#4ecdc4;color:#17201e}}.sample b{{font-size:62px;line-height:1}}.sample span{{display:block;font-size:15px;font-weight:700;margin-top:8px}}.order{{position:absolute;left:28px;right:28px;top:220px;height:66px;border:2px solid #173b34;display:flex;align-items:center;justify-content:center;gap:15px;font-size:16px;font-weight:800}}.order b{{font-size:27px;color:#d96757}}.warning{{position:absolute;left:28px;right:28px;top:315px;height:102px;background:#f3cfc6;border-left:8px solid #d96757;padding:19px 18px 10px 63px}}.warning i{{position:absolute;left:18px;top:20px;width:32px;height:32px;border-radius:50%;background:#d96757;color:#fff;font-style:normal;text-align:center;font-size:23px;font-weight:900}}.warning strong{{font-size:16px;line-height:1.5}}@media print{{body{{background:#fff}}}}
</style></head><body>{''.join(cards)}</body></html>'''


def render(draft: Path, data: dict) -> dict:
    precheck = validate_payload(draft, data, require_outputs=False)
    if not precheck["passed"]:
        return precheck
    html_path = draft / "comic_panels.html"
    html_path.write_text(build_html(data), encoding="utf-8")
    out_dir = draft / "images" / "figures"
    render_cards(html_path, out_dir, width=900, height=675, name="fig", scale=2, zero_pad=1)
    result = validate_payload(draft, data, require_outputs=True)
    (draft / "comic_check.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="BioSpark 公众号四格漫画渲染与校验")
    parser.add_argument("command", choices=("render", "validate"))
    parser.add_argument("draft", type=Path)
    args = parser.parse_args()
    draft = args.draft.resolve()
    try:
        data = load_payload(draft)
        result = render(draft, data) if args.command == "render" else validate_payload(draft, data, require_outputs=True)
    except (ValueError, RuntimeError) as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
