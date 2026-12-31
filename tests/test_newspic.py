import hashlib
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image, ImageDraw


ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

SPEC = importlib.util.spec_from_file_location("newspic", SCRIPTS / "newspic.py")
NEWSPIC = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(NEWSPIC)

PUBLISH_SPEC = importlib.util.spec_from_file_location("gzh_publish_newspic", SCRIPTS / "gzh_publish.py")
PUBLISH = importlib.util.module_from_spec(PUBLISH_SPEC)
assert PUBLISH_SPEC.loader is not None
PUBLISH_SPEC.loader.exec_module(PUBLISH)


def make_draft(root: Path):
    figure_dir = root / "images" / "figures"
    figure_dir.mkdir(parents=True)
    records = []
    for index, color in enumerate(("#173d3a", "#dcefeb", "#324e6a"), 1):
        path = figure_dir / f"fig-{index}.png"
        image = Image.new("RGB", (1200, 900), color)
        draw = ImageDraw.Draw(image)
        draw.rectangle((100 * index, 120, 850, 720), outline="#4ecdc4", width=18)
        image.save(path)
        records.append({
            "file": f"images/figures/{path.name}",
            "origin_url": f"https://example.org/F{index}.png",
            "credit": f"Example Authors · Fig.{index}",
            "license": "CC BY 4.0",
        })
    (root / "sources.json").write_text(json.dumps({
        "main_source": {"url": "https://example.org/paper"},
        "images": records,
    }, ensure_ascii=False), encoding="utf-8")
    content = (
        "研究团队公布了一组可核验的序列检索结果，公开数据覆盖多个样本与物种。"
        "这项工作补上了模型回查真实观测证据的检索层，但还没有证明能直接改变临床结局。"
        "目前更适合把它理解成研究基础设施，而不是自动给出医疗决策的按钮。"
        "\n\n原文：https://example.org/paper\n\n#AI4Science #BioSpark"
    )
    data = {
        "format_contract": NEWSPIC.FORMAT_CONTRACT,
        "title": "真实序列数据变成搜索入口",
        "section": "前沿科创",
        "date": "2026-09-11",
        "source_url": "https://example.org/paper",
        "hashtags": ["#AI4Science", "#BioSpark"],
        "content": content,
        "cards": [
            {"role": "cover", "image": "images/figures/fig-1.png",
             "headline": "真实序列数据\n变成搜索入口", "kicker": "NATURE · DATA SEARCH",
             "credit": "Example Authors · Fig.1", "focal_point": {"x": .5, "y": .5}},
            {"role": "evidence", "image": "images/figures/fig-2.png",
             "headline": "索引覆盖公开单细胞原始数据", "stat": "140+ TB",
             "stat_label": "公开单细胞原始数据", "note": "数据覆盖多个样本与物种。",
             "credit": "Example Authors · Fig.2", "focal_point": {"x": .5, "y": .5}},
            {"role": "boundary", "image": "images/figures/fig-3.png",
             "headline": "更像检索层\n不是临床按钮",
             "claim": "能回查公共数据中的真实序列记录。",
             "limit": "没证明它能直接改善诊断或患者结局。",
             "credit": "Example Authors · Fig.3", "focal_point": {"x": .5, "y": .5}},
        ],
    }
    (root / "newspic.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return data


class NewspicContractTests(unittest.TestCase):
    def test_questions_stop_render_before_writing_output(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            data = make_draft(draft)
            data["cards"][1]["headline"] = "它索引了什么"
            (draft / "newspic.json").write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(NEWSPIC.NewspicError, "第 2 页标题"):
                NEWSPIC.render_newspic(draft)
            self.assertFalse((draft / "newspic.html").exists())
            with self.assertRaisesRegex(NEWSPIC.NewspicError, "第 2 页标题"):
                NEWSPIC.preview_payload(data)

    def test_valid_source_contract_passes_before_render(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            data = make_draft(draft)
            result = NEWSPIC.validate_newspic(draft, data, require_rendered=False)
            self.assertTrue(result["passed"], result["checks"])

    def test_pure_text_card_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            data = make_draft(draft)
            data["cards"][1].pop("image")
            result = NEWSPIC.validate_newspic(draft, data, require_rendered=False)
            self.assertFalse(result["passed"])
            detail = next(c["detail"] for c in result["checks"] if "真实视觉" in c["name"])
            self.assertIn("缺真实视觉文件", detail)

    def test_preview_payload_uses_newspic_without_thumb(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            data = make_draft(Path(tmpdir))
            article = NEWSPIC.preview_payload(data)["articles"][0]
            self.assertEqual(article["article_type"], "newspic")
            self.assertNotIn("thumb_media_id", article)
            self.assertEqual(len(article["image_info"]["image_list"]), 3)
            crops = article["cover_info"]["crop_percent_list"]
            self.assertEqual([crop["ratio"] for crop in crops], ["1_1", "16_9", "2.35_1"])
            self.assertEqual(crops[1], {
                "ratio": "16_9", "x1": "0", "y1": "0", "x2": "1", "y2": "0.421875"
            })

    def test_section_theme_recolors_fixed_template(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            data = make_draft(draft)
            data["section"] = "顶刊精读"
            rendered = NEWSPIC.build_html(draft, data)
            self.assertIn("#ec7a26", rendered)
            self.assertIn("1080px", rendered)
            self.assertIn("1440px", rendered)

    def test_render_outputs_three_exact_size_images(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            make_draft(draft)
            rendered = NEWSPIC.render_newspic(draft)
            self.assertEqual(len(rendered["images"]), 3)
            for output in rendered["images"]:
                with Image.open(output) as image:
                    self.assertEqual(image.size, NEWSPIC.CANVAS_SIZE)


class FakeResponse:
    def __init__(self, data):
        self.data = data

    def json(self):
        return self.data


class FakeWechatSession:
    def __init__(self):
        self.added_article = None

    def post(self, url, data=None, **kwargs):
        payload = json.loads(data.decode("utf-8")) if isinstance(data, bytes) else data
        if "/draft/add" in url:
            self.added_article = payload["articles"][0]
            return FakeResponse({"media_id": "draft-newspic-1"})
        if "/draft/update" in url:
            self.added_article = payload["articles"]
            return FakeResponse({"errcode": 0})
        if "/draft/get" in url:
            return FakeResponse({"news_item": [self.added_article]})
        raise AssertionError(url)


class Utf8WechatSession:
    def post(self, url, **kwargs):
        response = FakeResponse({"news_item": [{"title": "wrong"}]})
        response.content = json.dumps(
            {"news_item": [{"title": "中文贴图标题"}]}, ensure_ascii=False
        ).encode("utf-8")
        return response


class NewspicPublishTests(unittest.TestCase):
    def test_title_override_checked_before_account_access(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            data = make_draft(draft)
            for n, filename in enumerate(NEWSPIC.output_files(data)):
                Image.new("RGB", NEWSPIC.CANVAS_SIZE, (n, 100, 100)).save(draft / filename)
            with mock.patch.object(PUBLISH, "_load_creds") as creds:
                with self.assertRaisesRegex(PUBLISH.WeixinError, "主标题含问句"):
                    PUBLISH.draft_push_newspic(draft, title_override="这些单细胞数据究竟来自哪里？")
                creds.assert_not_called()
            self.assertEqual(NEWSPIC.load_newspic(draft), data)

    def test_draft_readback_forces_utf8_json(self):
        with mock.patch.object(PUBLISH, "_wx", return_value=Utf8WechatSession()):
            readback = PUBLISH._get_draft("token", "media-id")
        self.assertEqual(readback["news_item"][0]["title"], "中文贴图标题")

    def test_uses_same_credentials_and_verifies_readback(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            make_draft(draft)
            NEWSPIC.render_newspic(draft)
            fake = FakeWechatSession()
            media = iter(("media-1", "media-2", "media-3"))
            with mock.patch.object(PUBLISH, "_load_creds", return_value={"appId": "same-app", "appSecret": "same-secret"}), \
                 mock.patch.object(PUBLISH, "get_access_token", return_value="same-token") as token_call, \
                 mock.patch.object(PUBLISH, "upload_thumb", side_effect=lambda token, path: next(media)), \
                 mock.patch.object(PUBLISH, "_wx", return_value=fake):
                result = PUBLISH.draft_push_newspic(draft)
            token_call.assert_called_once_with("same-app", "same-secret")
            self.assertEqual(result["status"], "verified")
            self.assertEqual(fake.added_article["article_type"], "newspic")
            self.assertEqual(fake.added_article["author"], "YeYe")
            self.assertEqual(result["verification"]["author_returned"], "YeYe")
            self.assertNotIn("thumb_media_id", fake.added_article)
            self.assertEqual(result["images_uploaded"], 3)

    def test_partial_upload_cache_survives_failure(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            make_draft(draft)
            NEWSPIC.render_newspic(draft)
            with mock.patch.object(PUBLISH, "upload_thumb", side_effect=("media-1", RuntimeError("upload failed"))):
                with self.assertRaises(RuntimeError):
                    PUBLISH._upload_newspic_images("token", draft, "app-id")
            cache = json.loads((draft / "newspic_upload_cache.json").read_text(encoding="utf-8"))
            self.assertEqual(len(cache["images"]), 1)
            self.assertEqual(next(iter(cache["images"].values()))["media_id"], "media-1")

    def test_existing_result_blocks_duplicate_create(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            make_draft(draft)
            NEWSPIC.render_newspic(draft)
            (draft / "wechat_newspic_push_result.json").write_text(
                json.dumps({"media_id": "existing-draft"}), encoding="utf-8"
            )
            with mock.patch.object(PUBLISH, "_load_creds") as creds:
                with self.assertRaises(PUBLISH.WeixinError):
                    PUBLISH.draft_push_newspic(draft)
            creds.assert_not_called()

    def test_uncertain_previous_create_also_blocks_retry(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            make_draft(draft)
            NEWSPIC.render_newspic(draft)
            (draft / "wechat_newspic_push_result.json").write_text(
                json.dumps({"status": "outcome_uncertain", "media_id": None}), encoding="utf-8"
            )
            with mock.patch.object(PUBLISH, "_load_creds") as creds:
                with self.assertRaises(PUBLISH.WeixinError):
                    PUBLISH.draft_push_newspic(draft)
            creds.assert_not_called()

    def test_update_reuses_existing_media_id_and_verifies(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir)
            make_draft(draft)
            NEWSPIC.render_newspic(draft)
            fake = FakeWechatSession()
            media = iter(("media-1", "media-2", "media-3"))
            with mock.patch.object(PUBLISH, "_load_creds", return_value={"appId": "same-app", "appSecret": "same-secret"}), \
                 mock.patch.object(PUBLISH, "get_access_token", return_value="same-token"), \
                 mock.patch.object(PUBLISH, "upload_thumb", side_effect=lambda token, path: next(media)), \
                 mock.patch.object(PUBLISH, "_wx", return_value=fake):
                result = PUBLISH.draft_push_newspic(draft, update_media_id="existing-draft")
            self.assertEqual(result["media_id"], "existing-draft")
            self.assertEqual(result["status"], "verified")


if __name__ == "__main__":
    unittest.main()
