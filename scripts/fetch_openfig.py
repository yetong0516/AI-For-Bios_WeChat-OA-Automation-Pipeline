#!/usr/bin/env python3
"""从开放论文页下载论文原图，不截图、不重编码。

支持 bioRxiv 常见的 F1.full.jpg / F1.large.jpg 链接。脚本使用正常浏览器
加载页面，再通过同一浏览器上下文下载图片原始字节。如页面要求人机验证或
登录且无法正常访问，脚本会停止；不绕过验证，不用 canvas/JPEG 重编码
冒充「原图」。

下载仅用于来源核验和素材筛选。逐图记录实际许可、署名和裁切范围；
开放访问不等于获得转载或改编授权，授权不明时保留为内部参考。

用法：
    python3 scripts/fetch_openfig.py <开放论文页URL> <输出目录> [最大图号=9]

产物：F1.jpg、F2.jpg… + manifest.json（原图 URL、像素尺寸、SHA-256）。
"""

import hashlib
import io
import json
import re
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright


PAGE = sys.argv[1] if len(sys.argv) > 1 else ""
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("rawfigs")
MAXN = int(sys.argv[3]) if len(sys.argv) > 3 else 9
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)


def _dimensions(data: bytes):
    try:
        from PIL import Image
        with Image.open(io.BytesIO(data)) as image:
            return image.size
    except Exception:
        return None


def _candidate_urls(page) -> dict[int, list[str]]:
    urls = page.eval_on_selector_all(
        "img,a",
        """els => [...new Set(els.flatMap(e => [e.href, e.currentSrc, e.src])
          .filter(Boolean).map(u => u.split('#')[0]))]""",
    )
    grouped: dict[int, list[str]] = {}
    for url in urls:
        match = re.search(r"/F(\d+)\.(full|large)\.(jpe?g|png)(?:\?|$)", url, re.I)
        if not match:
            continue
        number = int(match.group(1))
        if number > MAXN:
            continue
        clean = url.split("?", 1)[0]
        candidates = grouped.setdefault(number, [])
        if ".large." in clean:
            candidates.append(clean.replace(".large.", ".full."))
        candidates.append(clean)
    for number, candidates in grouped.items():
        grouped[number] = list(dict.fromkeys(sorted(
            candidates,
            key=lambda value: (".full." not in value, value),
        )))
    return grouped


def _download_original(context, page_url: str, candidates: list[str]):
    errors = []
    for url in candidates:
        try:
            response = context.request.get(url, headers={"Referer": page_url}, timeout=60000)
            content_type = (response.headers.get("content-type") or "").split(";", 1)[0].lower()
            if not response.ok or not content_type.startswith("image/"):
                errors.append(f"{url} -> HTTP {response.status} {content_type}")
                continue
            data = response.body()
            if not data:
                errors.append(f"{url} -> 空响应")
                continue
            return url, content_type, data, errors
        except Exception as exc:
            errors.append(f"{url} -> {exc}")
    return None, None, None, errors


def main():
    if not PAGE:
        print("用法: fetch_openfig.py <开放论文页URL> <输出目录> [最大图号]")
        return 1
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {
        "source_page_url": PAGE,
        "retrieval_method": "browser-download-original",
        "images": [],
        "errors": [],
    }

    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(headless=True)
        context = browser.new_context(user_agent=UA, viewport={"width": 1400, "height": 1000})
        page = context.new_page()
        try:
            page.goto(PAGE, wait_until="domcontentloaded", timeout=60000)
        except Exception as exc:
            print(f"❌ 页面无法正常打开: {exc}")
            browser.close()
            return 2

        title = page.title().lower()
        body_text = page.locator("body").inner_text(timeout=10000).lower()
        blocked_markers = ("just a moment", "captcha", "verify you are human", "人机验证")
        if any(marker in title or marker in body_text[:2000] for marker in blocked_markers):
            print("❌ 页面要求人机验证，本脚本不绕过。请改用作者/机构公开图或手动获取已授权原图。")
            browser.close()
            return 2

        grouped = _candidate_urls(page)
        if not grouped:
            print("⚠ 页面里没找到 F*.full/large 原图链接。")
            browser.close()
            return 3

        got = 0
        for number in sorted(grouped):
            url, content_type, data, errors = _download_original(context, PAGE, grouped[number])
            if not data:
                manifest["errors"].append({"figure": number, "attempts": errors})
                print(f"  F{number}: 失败（原图下载均未成功）")
                continue
            suffix = ".png" if content_type == "image/png" else ".jpg"
            target = OUT / f"F{number}{suffix}"
            target.write_bytes(data)
            dims = _dimensions(data)
            record = {
                "figure": number,
                "file": target.name,
                "origin_url": url,
                "content_type": content_type,
                "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
                "width": dims[0] if dims else None,
                "height": dims[1] if dims else None,
            }
            manifest["images"].append(record)
            got += 1
            size_text = f" {dims[0]}x{dims[1]}" if dims else ""
            print(f"  F{number}: OK {len(data)//1024}KB{size_text} [原始字节]")

        browser.close()

    (OUT / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"完成：{got}/{len(grouped)} 张 → {OUT}")
    return 0 if got else 4


if __name__ == "__main__":
    sys.exit(main())
