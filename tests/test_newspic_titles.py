"""Offline regression cases for editorial headings, independent of artwork and APIs."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from newspic_titles import headline_issues, title_issue


class HeadlineTests(unittest.TestCase):
    def test_questions_and_teasers_fail_even_without_a_final_question_mark(self):
        for value in ("AI 能发现新药吗", "2026年度播客，哪期值得听？",
                      "谁来出好题", "验证通过，就算发现吗？听研究者解释",
                      "模型能否\n独立提出假设", "它索引了什么", "实验结果如何",
                      "Can a model do this?", "新研究的答案揭晓", "实验究竟行不行"):
            with self.subTest(value=value):
                self.assertIsNotNone(title_issue(value))

    def test_facts_attribution_and_limits_pass(self):
        for value in ("实验组的平均用时减少了两分钟", "研究者认为模型需要实验反馈",
                      "临床效果是否改善仍待验证", "尚未证实这种方法能否推广",
                      "药物的临床效果尚不明确", "机构公开了三组评测结果"):
            with self.subTest(value=value):
                self.assertIsNone(title_issue(value))

    def test_only_editorial_titles_are_checked(self):
        post = {"title": "研究团队公布三组模型评测结果",
                "content": "原文 https://example.org/a?ref=1",
                "cards": [{"role": "cover", "headline": "研究团队公布评测结果",
                           "original_title": "Can AI reason?", "credit": "图1｜原题含问号？"},
                          {"role": "evidence", "headline": "样本来自三家机构",
                           "note": "受访者问，样本来自哪里？"},
                          {"role": "boundary", "headline": "推广效果尚待验证"}]}
        self.assertEqual(headline_issues(post), [])
        post["title"] = "谁来做评测"
        post["cards"][0]["dek"] = "为什么必须做评测"
        post["cards"][-1]["headline"] = "效果能否推广"
        issues = headline_issues(post)
        self.assertEqual(len(issues), 3)
        self.assertIn("主标题", issues[0][1])
        self.assertIn("第 1 页副标题", issues[1][1])
        self.assertIn("第 3 页标题", issues[2][1])


if __name__ == "__main__":
    unittest.main()
