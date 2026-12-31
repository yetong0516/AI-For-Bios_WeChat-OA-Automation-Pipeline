"""Offline checks for editor-written WeChat titles. Never infer a claim from a question."""
from __future__ import annotations

import re
import unicodedata


_QUESTION = re.compile(
    r"\?|[吗呢嘛]$|什么|为何|怎样|怎么|如何|"
    r"能不能|是不是|行不行|好不好|会不会|要不要|有没有|值不值|该不该|"
    r"哪[个种些里儿一期项位家类座条]|谁[来能会愿还在]|谁$|多少$|多久$|何时|何在$"
)
# “模型能否泛化仍待验证” states a limitation, preserving uncertainty.
_LIMIT = re.compile(r"尚未|尚不|未能|未证实|无法确定|仍待|有待|还需验证|仍不明确")
_TEASER = re.compile(r"(?:答案(?:来了|揭晓)|结果出人意料|一文看懂|一图读懂|点击揭晓|速看|一探究竟)$")
# Distinguish reporting verbs from factual phrases such as “误认为” and nouns such as “假说”.
_SPEAKER_LEAD = re.compile(
    r"^(?:[^|:，,。]{1,8}[|:])?(?:在[\u4e00-\u9fff]{2,6}看来|"
    r"[\u4e00-\u9fffA-Za-z·.üÜ-]{1,24}(?:(?<![被误确公辨默])认为|指出|强调|(?:表示|(?<![假学传小解])说)[,:]))"
)
GUIDANCE = "请直接写事实或观点，保留证据范围和不确定性"


def title_issue(text: str) -> str | None:
    """Flag common questions, speaker introductions and empty suspense hooks."""
    text = unicodedata.normalize("NFKC", text)
    compact = re.sub(r"[\s\u200b\ufeff]+", "", text).rstrip("。.!…’”」』")
    if _QUESTION.search(compact):
        return "question_title"
    if re.search(r"能否|是否|可否", compact) and not _LIMIT.search(compact):
        return "question_title"
    if _SPEAKER_LEAD.match(compact):
        return "speaker_lead"
    if _TEASER.search(compact):
        return "teaser_title"
    return None


def message(code: str, label: str) -> str:
    if code == "speaker_lead":
        return f"{label}使用转述式开头，姓名和职务放在嘉宾栏，{GUIDANCE}"
    reason = "含问句" if code == "question_title" else "只留悬念"
    return f"{label}{reason}，{GUIDANCE}"


def editorial_titles(post: dict):
    """Only display headings. Do not scan body copy, credits, URLs or source titles."""
    yield "微信主标题", post.get("title")
    cards = post.get("cards")
    if not isinstance(cards, list):
        return
    for n, card in enumerate(cards, 1):
        if not isinstance(card, dict):
            continue
        yield f"第 {n} 页标题", card.get("headline")
        if card.get("role") == "cover":
            yield f"第 {n} 页副标题", card.get("dek")
        if card.get("role") == "event":
            yield f"第 {n} 页活动简题", card.get("short")
        if card.get("role") == "schedule" and isinstance(card.get("listings"), list):
            for j, row in enumerate(card["listings"], 1):
                if isinstance(row, dict):
                    yield f"第 {n} 页第 {j} 条活动简题", row.get("short")


def headline_issues(post: dict) -> list[tuple[str, str]]:
    issues = []
    for label, text in editorial_titles(post):
        if isinstance(text, str):
            code = title_issue(text)
            if code:
                issues.append((code, message(code, label)))
    return issues
