import importlib.util
import json
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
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
