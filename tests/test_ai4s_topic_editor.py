import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "ai4s_topic_editor", ROOT / "scripts" / "ai4s_topic_editor.py"
)
EDITOR = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(EDITOR)


class TopicRankingTests(unittest.TestCase):
    def test_example_ranks_high_signal_story_first(self):
        data = EDITOR.load_json(ROOT / "examples" / "ai4s_topic_candidates.example.json")
        result = EDITOR.rank_candidates(data)
        first = result["ranked_candidates"][0]
        second = result["ranked_candidates"][1]

        self.assertEqual(first["id"], "earth-deep-ai")
        self.assertEqual(first["viral_score"], 14)
        self.assertEqual(first["verdict"], "抢发")
        self.assertTrue(first["ready"])
        self.assertEqual(second["viral_score"], 4)
        self.assertGreater(second["scientific_importance"], first["scientific_importance"])

    def test_missing_primary_source_blocks_selection(self):
        data = EDITOR.load_json(ROOT / "examples" / "ai4s_topic_candidates.example.json")
        data["candidates"] = [dict(data["candidates"][0], primary_source_verified=False)]
        result = EDITOR.rank_candidates(data)

        self.assertFalse(result["ranked_candidates"][0]["ready"])
        self.assertEqual(result["ranked_candidates"][0]["verdict"], "待核验")

    def test_invalid_dimension_is_schema_error(self):
        data = EDITOR.load_json(ROOT / "examples" / "ai4s_topic_candidates.example.json")
        data["candidates"][0]["scores"]["china_lag"] = 3
        with self.assertRaises(EDITOR.InputError):
            EDITOR.rank_candidates(data)

    def test_score_without_reason_is_schema_error(self):
        data = EDITOR.load_json(ROOT / "examples" / "ai4s_topic_candidates.example.json")
        data["candidates"][0]["score_reasons"]["authority"] = ""
        with self.assertRaises(EDITOR.InputError):
            EDITOR.rank_candidates(data)


class TitleCheckTests(unittest.TestCase):
    def test_newspic_rejects_questions_even_in_non_selected_candidates(self):
        data = EDITOR.load_json(ROOT / "examples" / "ai4s_titles.example.json")
        data["titles"][1]["text"] = "AI 从 200 万条地震记录里找出了什么"
        self.assertTrue(EDITOR.check_titles(data)["pass"])  # Unrelated article mode.
        data["article_type"] = "newspic"
        result = EDITOR.check_titles(data)
        self.assertFalse(result["pass"])
        self.assertIn("question_title", [i["code"] for i in result["titles"][1]["issues"]])

    def test_newspic_title_checks_are_scoped_to_editorial_fields(self):
        post = EDITOR.load_json(ROOT / "examples" / "newspic.example.json")
        post["cards"][1]["original_title"] = "它索引了什么？"
        post["cards"][2]["headline"] = "临床效果是否改善仍待验证"
        post["content"] += "原文链接 https://example.org/?id=1"
        self.assertEqual(EDITOR.check_newspic_titles(post, post["title"]), [])
        post["title"] = "年度十大 AI4S 播客，哪期值得听？"
        for card, text in zip(post["cards"], [
            "AI 研究能否省时", "它索引了\n什么", "医生用上它之后会更好吗?",
        ]):
            card["headline"] = text
        errors = EDITOR.check_newspic_titles(post, post["title"])
        self.assertEqual([e["code"] for e in errors], ["question_title"] * 4)

    def test_schedule_without_headline_and_source_questions_are_preserved(self):
        post = EDITOR.load_json(ROOT / "examples" / "newspic_events.example.json")
        self.assertEqual(EDITOR.check_newspic_titles(post, post["title"]), [])
        post["cards"][-1]["headline"] = "AI 会不会取代实验"
        self.assertEqual(EDITOR.check_newspic_titles(post, post["title"])[0]["code"], "question_title")

    def test_newspic_cli_checks_final_copy_against_selected_candidate(self):
        data = EDITOR.load_json(ROOT / "examples" / "ai4s_titles.example.json")
        post = {"title": data["titles"][0]["text"],
                "cards": [{"role": "cover", "headline": "AI 重读 35 年地震记录"},
                          {"role": "evidence", "headline": "模型标出六个候选区域"},
                          {"role": "boundary", "headline": "这些区域仍需进一步验证"}]}
        with tempfile.TemporaryDirectory() as tmpdir:
            draft = Path(tmpdir) / "newspic.json"
            report = Path(tmpdir) / "report.json"
            args = ["titles", str(ROOT / "examples" / "ai4s_titles.example.json"),
                    "--newspic", str(draft), "--strict", "--json-output", str(report)]
            EDITOR.write_json(post, draft)
            self.assertEqual(EDITOR.main(args), 0)
            post["cards"][1]["headline"] = "模型找到了哪些区域"
            post["title"] = "地震记录包含哪些信息？"
            EDITOR.write_json(post, draft)
            self.assertEqual(EDITOR.main(args), 1)
            errors = EDITOR.load_json(report)["group_issues"]
            self.assertIn("newspic_title_mismatch", [e["code"] for e in errors])
            self.assertEqual(sum(e["code"] == "question_title" for e in errors), 2)

    def test_example_titles_pass(self):
        data = EDITOR.load_json(ROOT / "examples" / "ai4s_titles.example.json")
        result = EDITOR.check_titles(data)

        self.assertTrue(result["pass"])
        self.assertEqual(result["selected_title"], data["titles"][0]["text"])
        self.assertEqual(len({item["pattern"] for item in result["titles"]}), 6)

    def test_hype_and_missing_evidence_fail(self):
        data = EDITOR.load_json(ROOT / "examples" / "ai4s_titles.example.json")
        data["titles"][0]["text"] = "重磅！AI 发现了颠覆世界的地球内部结构"
        data["titles"][0]["evidence_ids"] = []
        result = EDITOR.check_titles(data)

        self.assertFalse(result["pass"])
        codes = {item["code"] for item in result["titles"][0]["issues"]}
        self.assertIn("hype_phrase", codes)
        self.assertIn("title_without_evidence", codes)


class FeedbackTests(unittest.TestCase):
    def test_feedback_appends_one_json_line(self):
        record = EDITOR.build_feedback_record(
            {
                "topic_id": "earth-deep-ai",
                "decision": "selected",
                "reason": "时间差和结果具体性都强",
                "editorial_tags": ["旧数据", "数字冲击"],
            }
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            ledger = Path(tmpdir) / "editorial_feedback.jsonl"
            EDITOR.append_feedback(record, ledger)
            lines = ledger.read_text(encoding="utf-8").splitlines()

        self.assertEqual(len(lines), 1)
        self.assertEqual(json.loads(lines[0])["decision"], "selected")

    def test_feedback_rejects_unknown_metric(self):
        with self.assertRaises(EDITOR.InputError):
            EDITOR.build_feedback_record(
                {
                    "topic_id": "x",
                    "decision": "outcome",
                    "reason": "回填数据",
                    "metrics": {"mystery_metric": 1},
                }
            )

    def test_feedback_cli_writes_ledger_and_output(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            ledger = Path(tmpdir) / "feedback.jsonl"
            output = Path(tmpdir) / "record.json"
            code = EDITOR.main(
                [
                    "feedback",
                    str(ROOT / "examples" / "ai4s_editorial_feedback.example.json"),
                    "--ledger",
                    str(ledger),
                    "--json-output",
                    str(output),
                ]
            )

            self.assertEqual(code, 0)
            self.assertTrue(ledger.exists())
            self.assertEqual(json.loads(output.read_text(encoding="utf-8"))["decision"], "title_edited")


if __name__ == "__main__":
    unittest.main()
