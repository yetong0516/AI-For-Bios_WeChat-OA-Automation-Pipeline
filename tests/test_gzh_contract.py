import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

SPEC = importlib.util.spec_from_file_location("gzh_contract", SCRIPTS / "gzh_contract.py")
CONTRACT = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(CONTRACT)

PUBLISH_SPEC = importlib.util.spec_from_file_location("gzh_publish", SCRIPTS / "gzh_publish.py")
PUBLISH = importlib.util.module_from_spec(PUBLISH_SPEC)
assert PUBLISH_SPEC.loader is not None
PUBLISH_SPEC.loader.exec_module(PUBLISH)


def stable_html():
    shell = (ROOT / "templates" / "gongzhonghao_shell.html").read_text(encoding="utf-8")
    figure_2 = """
  <p style="margin:0 0 16px;letter-spacing:.3px;text-indent:2em;">第二节写事实和边界。</p>
  <figure style="margin:24px 0;">
    <img src="images/figures/fig-2.jpg" style="width:100%;border-radius:8px;display:block;">
    <figcaption style="font-size:13px;color:#888;text-align:center;margin-top:8px;line-height:1.6;">图2｜来源图</figcaption>
  </figure>
  """
    figure_3 = """
  <p style="margin:0 0 16px;letter-spacing:.3px;text-indent:2em;">第三节继续写具体结果。</p>
  <figure style="margin:24px 0;">
    <img src="images/figures/fig-3.jpg" style="width:100%;border-radius:8px;display:block;">
    <figcaption style="font-size:13px;color:#888;text-align:center;margin-top:8px;line-height:1.6;">图3｜来源图</figcaption>
  </figure>
  """
    replacements = {
        "{{SECTION}}": "前沿科创",
        "{{OPENING_JUDGEMENT}}": "这是一句具体判断，不放栏目自称。",
        "{{LEAD_PARAGRAPH_1}}": "9月10日，研究团队公布了可核验结果。",
        "{{LEAD_PARAGRAPH_2}}": "这里写第二个具体事实。",
        "{{FIGURE_1_CAPTION_AND_CREDIT}}": "图1｜来源图",
        "{{SECTION_TITLE_1}}": "第一个问题",
        "{{SECTION_TITLE_2}}": "第二个问题",
        "{{SECTION_TITLE_3}}": "第三个问题",
        "{{SECTION_BODY_1}}": '<p style="margin:0 0 16px;letter-spacing:.3px;text-indent:2em;">第一节写可核验事实。</p>',
        "{{SECTION_BODY_2}}": figure_2,
        "{{SECTION_BODY_3}}": figure_3,
        "{{CONCRETE_DISCUSSION_QUESTION}}": "你认为最先应该验证的会是外部数据，还是前瞻实验？",
        "{{MAIN_SOURCE}}": "测试主源，2026-09-10",
    }
    for old, new in replacements.items():
        shell = shell.replace(old, new)
    return shell


class HtmlContractTests(unittest.TestCase):
    def test_stable_shell_passes(self):
        checks, warnings = CONTRACT.validate_html_contract(stable_html())
        self.assertTrue(all(item["ok"] for item in checks), checks)
        self.assertEqual(warnings, [])

    def test_deleted_editor_label_is_rejected(self):
        html = stable_html().replace(
            '<p style="margin:0;font-size:15px;color:#333;line-height:1.8;">',
            '<div>编者按 · BioSpark</div><p style="margin:0;font-size:15px;color:#333;line-height:1.8;">',
            1,
        )
        checks, _ = CONTRACT.validate_html_contract(html)
        item = next(check for check in checks if "不放「编者按" in check["name"])
        self.assertFalse(item["ok"])

    def test_placeholder_figure_is_rejected(self):
        html = stable_html().replace(
            '<img src="images/figures/fig-1.jpg" style="width:100%;border-radius:8px;display:block;">',
            '<div>【图1：fig-1.jpg — 在此处手动上传】</div>',
            1,
        )
        checks, _ = CONTRACT.validate_html_contract(html)
        item = next(check for check in checks if "占位框" in check["name"])
        self.assertFalse(item["ok"])


class EditorialLintTests(unittest.TestCase):
    def test_canned_opening_and_three_part_structure_fail(self):
        text = "在当今人工智能时代，这很重要。\n首先，介绍背景。\n其次，介绍方法。\n最后，总结。"
        hard, _ = CONTRACT.lint_article_text(text)
        codes = {item["code"] for item in hard}
        self.assertIn("generic_era_opening", codes)
        self.assertIn("mechanical_three_part", codes)

    def test_binary_contrast_patterns_warn(self):
        _, soft = CONTRACT.lint_article_text(
            "变化不在于模型更大，而在于实验反馈更快。这里不是展示能力，而是检验结果。"
        )
        codes = {item["code"] for item in soft}
        self.assertIn("binary_not_but", codes)
        self.assertIn("binary_not_about_but", codes)

    def test_fact_first_copy_passes(self):
        hard, soft = CONTRACT.lint_article_text(
            "9月10日，团队公布了一组独立测试结果。\n样本来自两个中心，论文没有报告临床结局。"
        )
        self.assertEqual(hard, [])
        self.assertEqual(soft, [])


class ImageProvenanceTests(unittest.TestCase):
    def test_complete_original_image_records_pass(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            figure_dir = draft / "images" / "figures"
            figure_dir.mkdir(parents=True)
            files = []
            records = []
            for index, color in enumerate(("red", "green", "blue"), 1):
                path = figure_dir / f"fig-{index}.jpg"
                Image.new("RGB", (1000, 400), color).save(path, quality=90)
                files.append(path)
                records.append({
                    "file": f"images/figures/{path.name}",
                    "source_page_url": f"https://example.org/paper#{index}",
                    "origin_url": f"https://example.org/F{index}.full.jpg",
                    "asset_type": "source_original",
                    "retrieval_method": "download-original",
                    "license": "CC BY 4.0",
                    "caption": "来源图",
                    "credit": "测试机构",
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "width": 1000,
                    "height": 400,
                })
            data = {"format_contract": CONTRACT.FORMAT_CONTRACT, "images": records}
            checks, warnings = CONTRACT.validate_image_provenance(draft, data, files)
            self.assertTrue(all(item["ok"] for item in checks), checks)
            self.assertEqual(warnings, [])

    def test_screenshot_cannot_claim_original(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            figure_dir = draft / "images" / "figures"
            figure_dir.mkdir(parents=True)
            path = figure_dir / "fig-1.jpg"
            Image.new("RGB", (1000, 400), "white").save(path)
            data = {
                "format_contract": CONTRACT.FORMAT_CONTRACT,
                "images": [{
                    "file": "images/figures/fig-1.jpg",
                    "source_page_url": "https://example.org/paper",
                    "origin_url": "https://example.org/F1.jpg",
                    "asset_type": "source_original",
                    "retrieval_method": "browser-screenshot",
                    "license": "CC BY 4.0",
                    "caption": "说明",
                    "credit": "Authors",
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "width": 1000,
                    "height": 400,
                }],
            }
            checks, _ = CONTRACT.validate_image_provenance(draft, data, [path])
            item = next(check for check in checks if "溯源完整" in check["name"])
            self.assertFalse(item["ok"])


class PublishValidationIntegrationTests(unittest.TestCase):
    def test_complete_stable_draft_passes_strict_validation(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            figure_dir = draft / "images" / "figures"
            figure_dir.mkdir(parents=True)
            (draft / "gongzhonghao.html").write_text(stable_html(), encoding="utf-8")
            (draft / "article.md").write_text(
                "\n".join(
                    f"9月10日，团队公布了第{i}组可核验结果；它只支持当前测试范围内的结论。"
                    for i in range(1, 48)
                ),
                encoding="utf-8",
            )
            Image.new("RGB", (1800, 766), "white").save(draft / "cover_gzh.png")
            (draft / "cover_gzh.html").write_text("<div>前沿科创</div>", encoding="utf-8")
            (draft / "title.txt").write_text("前沿科创｜一个可核验的测试标题\n", encoding="utf-8")

            records = []
            for index, color in enumerate(("red", "green", "blue"), 1):
                path = figure_dir / f"fig-{index}.jpg"
                Image.new("RGB", (1000, 400), color).save(path, quality=90)
                records.append({
                    "file": f"images/figures/{path.name}",
                    "source_page_url": f"https://example.org/paper#{index}",
                    "origin_url": f"https://example.org/F{index}.full.jpg",
                    "asset_type": "source_original",
                    "retrieval_method": "download-original",
                    "license": "CC BY 4.0",
                    "caption": "来源图",
                    "credit": "测试机构",
                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                    "width": 1000,
                    "height": 400,
                })
            (draft / "sources.json").write_text(
                json.dumps({
                    "format_contract": CONTRACT.FORMAT_CONTRACT,
                    "main_source": {"url": "https://example.org/paper"},
                    "images": records,
                }, ensure_ascii=False),
                encoding="utf-8",
            )

            result = PUBLISH.validate(draft, strict=True)
            self.assertTrue(result["passed"], [c for c in result["checks"] if not c["ok"]])

    def test_visible_caption_rejects_credit_and_license_tail(self):
        html = stable_html().replace(
            "图1｜来源图",
            "图1｜来源图。图源：测试机构。授权：CC BY 4.0",
            1,
        )
        data = {
            "images": [
                {
                    "file": f"images/figures/fig-{index}.jpg",
                    "caption": "来源图",
                    "credit": "测试机构",
                    "license": "CC BY 4.0",
                }
                for index in range(1, 4)
            ]
        }
        check = CONTRACT.validate_caption_alignment(html, data)
        self.assertFalse(check["ok"])
        self.assertIn("图注应仅为", check["detail"])

    def test_visible_caption_rejects_binary_contrast(self):
        for caption in ("这不是概念图，而是实验结果", "重点不在于规模，而在于验证"):
            with self.subTest(caption=caption):
                html = stable_html().replace("图1｜来源图", f"图1｜{caption}", 1)
                data = {
                    "images": [
                        {
                            "file": f"images/figures/fig-{index}.jpg",
                            "caption": caption if index == 1 else "来源图",
                            "credit": "测试机构",
                            "license": "CC BY 4.0",
                        }
                        for index in range(1, 4)
                    ]
                }
                check = CONTRACT.validate_caption_alignment(html, data)
                self.assertFalse(check["ok"])
                self.assertIn("图注含模板化二元对照", check["detail"])


if __name__ == "__main__":
    unittest.main()
