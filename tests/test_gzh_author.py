import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import gzh_publish as publish


class AuthorMigrationTests(unittest.TestCase):
    def test_legacy_author_is_normalized_without_rewriting_credentials(self):
        for old_author in (None, "", "BioSpark", "Another author"):
            with self.subTest(old_author=old_author), tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "test-config.json"
                original = {"appId": "test-app", "appSecret": "test-secret",
                            "needOpenComment": 0, "onlyFansCanComment": 1}
                if old_author is not None:
                    original["author"] = old_author
                path.write_text(json.dumps(original), encoding="utf-8")
                before = path.read_bytes()
                with mock.patch.object(publish, "SECRETS", path):
                    effective = publish._load_creds()
                self.assertEqual(effective["author"], "YeYe")
                self.assertEqual({k: v for k, v in effective.items() if k != "author"},
                                 {k: v for k, v in original.items() if k != "author"})
                self.assertEqual(path.read_bytes(), before)

    def test_add_and_update_payloads_ignore_legacy_author(self):
        for existing_id in (None, "existing-draft"):
            with self.subTest(existing_id=existing_id), tempfile.TemporaryDirectory() as tmp:
                draft = Path(tmp)
                content = '<p style="color:#333;">Test content</p>'
                (draft / "gongzhonghao.html").write_text(content, encoding="utf-8")
                (draft / "cover_gzh.png").write_bytes(b"mocked-cover")
                (draft / "title.txt").write_text("Test title", encoding="utf-8")
                (draft / "article.md").write_text("Test digest", encoding="utf-8")
                source_url = "https://example.org/paper"
                (draft / "sources.json").write_text(json.dumps({
                    "main_source": {"url": source_url}
                }), encoding="utf-8")
                session = mock.Mock()
                session.post.return_value.json.return_value = {
                    "errcode": 0, "media_id": "new-draft"
                }
                legacy = {"appId": "test-app", "appSecret": "test-secret",
                          "author": "BioSpark", "needOpenComment": 0,
                          "onlyFansCanComment": 1}
                with mock.patch.object(publish, "_load_creds", return_value=legacy), \
                     mock.patch.object(publish, "get_access_token", return_value="test-token") as auth, \
                     mock.patch.object(publish, "upload_thumb", return_value="test-cover"), \
                     mock.patch.object(publish, "rewrite_images", return_value=(content, [], [])), \
                     mock.patch.object(publish, "_wx", return_value=session), \
                     contextlib.redirect_stdout(io.StringIO()):
                    result = publish.draft_push(draft, update_media_id=existing_id)
                auth.assert_called_once_with("test-app", "test-secret")
                session.post.assert_called_once()
                args, kwargs = session.post.call_args
                payload = json.loads(kwargs["data"].decode("utf-8"))
                if existing_id:
                    self.assertIn("/draft/update?", args[0])
                    self.assertEqual(payload["media_id"], existing_id)
                    article = payload["articles"]
                    self.assertEqual(result["media_id"], existing_id)
                else:
                    self.assertIn("/draft/add?", args[0])
                    article = payload["articles"][0]
                    self.assertEqual(result["media_id"], "new-draft")
                self.assertEqual(article["author"], "YeYe")
                self.assertEqual(article["title"], "Test title")
                self.assertEqual(article["content"], content)
                self.assertEqual(article["content_source_url"], source_url)
                self.assertEqual(article["thumb_media_id"], "test-cover")
                self.assertEqual(article["need_open_comment"], 0)
                self.assertEqual(article["only_fans_can_comment"], 1)


if __name__ == "__main__":
    unittest.main()
