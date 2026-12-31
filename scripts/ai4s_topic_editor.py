#!/usr/bin/env python3
"""Deterministic editorial checks for AI For Bios topic and title decisions.

The agent/editor supplies evidence-backed judgments. This program validates the
contract, calculates comparable scores, ranks candidates, and catches common
headline failures. It deliberately does not pretend that taste is reducible to
keyword matching.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple


if __package__:
    from .newspic_titles import headline_issues, message, title_issue
else:
    from newspic_titles import headline_issues, message, title_issue


DIMENSIONS: Tuple[str, ...] = (
    "concrete_result",
    "audience_theme",
    "number_contrast",
    "authority",
    "capability_crossing",
    "real_world_validation",
    "china_lag",
    "five_second_clarity",
)

DIMENSION_LABELS = {
    "concrete_result": "结果具体",
    "audience_theme": "大众母题",
    "number_contrast": "数字冲击",
    "authority": "权威背书",
    "capability_crossing": "能力跨越",
    "real_world_validation": "真实验证",
    "china_lag": "国内时间差",
    "five_second_clarity": "一句话可懂",
}

STORY_ARCHETYPES = {
    "new_discovery",
    "search_compression",
    "capability_boundary",
    "cognitive_bridge",
    "authority_first",
    "buried_data",
    "reality_check",
}

DOMESTIC_SCORE = {"crowded": 0, "sparse": 1, "none": 2}
VALIDATION_SCORE = {
    "benchmark": 0,
    "simulation": 1,
    "retrospective": 1,
    "real_world": 2,
    "wet_lab": 2,
}

FEEDBACK_DECISIONS = {
    "selected",
    "rejected",
    "title_edited",
    "published",
    "outcome",
}
METRIC_FIELDS = {"views_24h", "views_72h", "likes", "shares", "new_followers"}

BANNED_TITLE_PHRASES = (
    "震惊",
    "重磅",
    "炸裂",
    "必看",
    "史诗级",
    "颠覆世界",
    "干货满满",
)
VAGUE_NUMBER_PHRASES = ("多个", "若干", "大量", "一系列")
HIGH_RISK_CLAIMS = (
    "首次",
    "第一",
    "唯一",
    "完全未知",
    "治愈",
    "独立完成",
    "自主完成",
    "零人工",
    "无需人工",
)
PRESS_RELEASE_PATTERNS = (
    re.compile(r"^.{0,18}(发布了|推出了|提出了)"),
    re.compile(r"^关于.+的(思考|分析|研究)$"),
    re.compile(r"^.{0,18}取得(重大)?新进展"),
)


class InputError(ValueError):
    """Raised when the input contract is malformed."""


def load_json(path: Path) -> Dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise InputError(f"找不到输入文件：{path}") from exc
    except json.JSONDecodeError as exc:
        raise InputError(f"JSON 无法解析：{exc}") from exc
    if not isinstance(data, dict):
        raise InputError("顶层 JSON 必须是 object")
    return data


def write_json(data: Dict[str, Any], path: Optional[Path]) -> None:
    text = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    if path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)


def issue(code: str, message: str, severity: str = "error") -> Dict[str, str]:
    return {"severity": severity, "code": code, "message": message}


def require_text(record: Dict[str, Any], key: str, context: str) -> str:
    value = record.get(key)
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"{context}.{key} 必须是非空字符串")
    return value.strip()


def visible_length(text: str) -> int:
    return len(re.sub(r"\s+", "", text))


def score_band(total: int) -> Tuple[str, str]:
    if total >= 13:
        return "抢发", "立刻进入标题工作台；发布前复查国内时间差"
    if total >= 10:
        return "值得写", "角度和标题决定上限"
    if total >= 7:
        return "垂直积累", "适合专业用户，不按热点抢发"
    return "不追", "除非具有明确的品牌或栏目价值"


def validate_evidence(evidence: Any, context: str) -> Tuple[Dict[str, Dict[str, Any]], List[Dict[str, str]]]:
    if not isinstance(evidence, list) or not evidence:
        return {}, [issue("missing_evidence", f"{context} 没有证据条目")]
    index: Dict[str, Dict[str, Any]] = {}
    issues: List[Dict[str, str]] = []
    for pos, item in enumerate(evidence):
        if not isinstance(item, dict):
            raise InputError(f"{context}.evidence[{pos}] 必须是 object")
        evidence_id = require_text(item, "id", f"{context}.evidence[{pos}]")
        require_text(item, "claim", f"{context}.evidence[{pos}]")
        require_text(item, "url", f"{context}.evidence[{pos}]")
        if evidence_id in index:
            raise InputError(f"{context} 出现重复证据 id：{evidence_id}")
        index[evidence_id] = item
        if item.get("verified") is not True:
            issues.append(issue("unverified_evidence", f"证据 {evidence_id} 尚未核验"))
    return index, issues


def rank_candidates(data: Dict[str, Any]) -> Dict[str, Any]:
    candidates = data.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise InputError("candidates 必须是非空数组")

    ranked: List[Dict[str, Any]] = []
    seen_ids = set()
    for pos, candidate in enumerate(candidates):
        context = f"candidates[{pos}]"
        if not isinstance(candidate, dict):
            raise InputError(f"{context} 必须是 object")
        candidate_id = require_text(candidate, "id", context)
        if candidate_id in seen_ids:
            raise InputError(f"候选 id 重复：{candidate_id}")
        seen_ids.add(candidate_id)
        topic = require_text(candidate, "topic", context)
        require_text(candidate, "one_sentence_result", context)
        archetype = require_text(candidate, "story_archetype", context)
        if archetype not in STORY_ARCHETYPES:
            raise InputError(f"{context}.story_archetype 值无效：{archetype}")

        scores = candidate.get("scores")
        if not isinstance(scores, dict):
            raise InputError(f"{context}.scores 必须是 object")
        missing = [name for name in DIMENSIONS if name not in scores]
        if missing:
            raise InputError(f"{context}.scores 缺少维度：{', '.join(missing)}")
        for name in DIMENSIONS:
            value = scores[name]
            if isinstance(value, bool) or not isinstance(value, int) or value not in (0, 1, 2):
                raise InputError(f"{context}.scores.{name} 必须是整数 0、1 或 2")

        score_reasons = candidate.get("score_reasons")
        if not isinstance(score_reasons, dict):
            raise InputError(f"{context}.score_reasons 必须是 object")
        for name in DIMENSIONS:
            reason = score_reasons.get(name)
            if not isinstance(reason, str) or not reason.strip():
                raise InputError(f"{context}.score_reasons.{name} 必须写证据理由")

        scientific = candidate.get("scientific_importance")
        if isinstance(scientific, bool) or not isinstance(scientific, (int, float)) or not 0 <= scientific <= 10:
            raise InputError(f"{context}.scientific_importance 必须在 0–10")

        issues: List[Dict[str, str]] = []
        _, evidence_issues = validate_evidence(candidate.get("evidence"), context)
        issues.extend(evidence_issues)

        if candidate.get("primary_source_verified") is not True:
            issues.append(issue("primary_source_unverified", "原论文或机构一手来源尚未核验"))

        checked_at = candidate.get("china_lag_checked_at")
        if not isinstance(checked_at, str) or not checked_at.strip():
            issues.append(issue("china_lag_not_checked", "缺少国内传播反查时间"))
        else:
            try:
                datetime.fromisoformat(checked_at.replace("Z", "+00:00"))
            except ValueError:
                issues.append(issue("china_lag_bad_time", "国内传播反查时间不是 ISO 8601"))

        domestic = candidate.get("domestic_coverage", "unknown")
        if domestic not in (*DOMESTIC_SCORE.keys(), "unknown"):
            raise InputError(f"{context}.domestic_coverage 值无效：{domestic}")
        if domestic == "unknown":
            issues.append(issue("domestic_coverage_unknown", "国内媒体拥挤度尚未确认"))
        elif scores["china_lag"] != DOMESTIC_SCORE[domestic]:
            issues.append(
                issue(
                    "china_lag_mismatch",
                    f"国内报道状态 {domestic} 应对应 china_lag={DOMESTIC_SCORE[domestic]}",
                    "warning",
                )
            )

        validation = candidate.get("validation_level", "unknown")
        if validation not in (*VALIDATION_SCORE.keys(), "unknown"):
            raise InputError(f"{context}.validation_level 值无效：{validation}")
        if validation == "unknown":
            issues.append(issue("validation_unknown", "真实验证层级尚未确认"))
        elif scores["real_world_validation"] != VALIDATION_SCORE[validation]:
            issues.append(
                issue(
                    "validation_score_mismatch",
                    f"验证层级 {validation} 建议 real_world_validation={VALIDATION_SCORE[validation]}",
                    "warning",
                )
            )

        total = sum(scores[name] for name in DIMENSIONS)
        verdict, action = score_band(total)
        blockers = [item for item in issues if item["severity"] == "error"]
        ready = not blockers
        if not ready:
            action = "先补齐一手来源、真实验证和国内传播反查，再决定是否写"

        ranked.append(
            {
                **candidate,
                "viral_score": total,
                "verdict": verdict if ready else "待核验",
                "recommended_action": action,
                "ready": ready,
                "issues": issues,
                "_input_order": pos,
            }
        )

    ranked.sort(
        key=lambda item: (
            item["ready"],
            item["viral_score"],
            item["scientific_importance"],
            -item["_input_order"],
        ),
        reverse=True,
    )
    for rank, item in enumerate(ranked, 1):
        item["rank"] = rank
        item.pop("_input_order", None)

    return {
        "date": data.get("date"),
        "rubric_version": "biospark-ai4s-v1",
        "dimensions": list(DIMENSIONS),
        "ranked_candidates": ranked,
    }


def normalize_title(text: str) -> str:
    return re.sub(r"[\W_]+", "", text, flags=re.UNICODE).lower()


def check_newspic_titles(post: Dict[str, Any], selected: Optional[str]) -> List[Dict[str, str]]:
    title = require_text(post, "title", "newspic")
    cards = post.get("cards")
    if not isinstance(cards, list) or not cards or not all(isinstance(c, dict) for c in cards):
        raise InputError("newspic.cards 必须是非空对象数组")
    problems = []
    if selected and title != selected.strip():
        problems.append(issue("newspic_title_mismatch", "贴图主标题与首选标题不一致"))
    for n, card in enumerate(cards, 1):
        if card.get("role") != "schedule" or "headline" in card:
            require_text(card, "headline", f"第 {n} 页标题")
    problems.extend(issue(code, detail) for code, detail in headline_issues(post))
    return problems


def check_titles(data: Dict[str, Any], *, newspic: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    topic_id = require_text(data, "topic_id", "input")
    is_newspic = newspic is not None or data.get("article_type") == "newspic"
    evidence_index, shared_issues = validate_evidence(data.get("evidence"), "input")
    titles = data.get("titles")
    if not isinstance(titles, list) or not titles:
        raise InputError("titles 必须是非空数组")

    results: List[Dict[str, Any]] = []
    seen_text = set()
    patterns = set()
    selected_count = 0
    for pos, title in enumerate(titles):
        context = f"titles[{pos}]"
        if not isinstance(title, dict):
            raise InputError(f"{context} 必须是 object")
        text = require_text(title, "text", context)
        pattern = require_text(title, "pattern", context)
        promise = title.get("promise")
        title_issues: List[Dict[str, str]] = []
        patterns.add(pattern)

        if title.get("selected") is True:
            selected_count += 1
        length = visible_length(text)
        if is_newspic:
            code = title_issue(text)
            if code:
                title_issues.append(issue(code, message(code, f"第 {pos + 1} 个候选标题")))
        if length < 18 or length > 36:
            title_issues.append(issue("length_outside_range", f"可见字符 {length}，建议 18–36", "warning"))
        for phrase in BANNED_TITLE_PHRASES:
            if phrase in text:
                title_issues.append(issue("hype_phrase", f"含空喊词：{phrase}"))
        for phrase in VAGUE_NUMBER_PHRASES:
            if phrase in text:
                title_issues.append(issue("vague_number", f"含模糊数量：{phrase}"))
        if any(regex.search(text) for regex in PRESS_RELEASE_PATTERNS):
            title_issues.append(issue("press_release_style", "标题像新闻通稿，没有突出具体结果"))

        normalized = normalize_title(text)
        if normalized in seen_text:
            title_issues.append(issue("duplicate_title", "标题与同组候选重复"))
        seen_text.add(normalized)

        evidence_ids = title.get("evidence_ids")
        if not isinstance(evidence_ids, list) or not evidence_ids:
            title_issues.append(issue("title_without_evidence", "标题没有绑定证据"))
        else:
            for evidence_id in evidence_ids:
                if evidence_id not in evidence_index:
                    title_issues.append(issue("unknown_evidence", f"引用了不存在的证据：{evidence_id}"))
                elif evidence_index[evidence_id].get("verified") is not True:
                    title_issues.append(issue("title_uses_unverified_evidence", f"证据 {evidence_id} 尚未核验"))

        if not isinstance(promise, str) or not promise.strip():
            title_issues.append(issue("missing_promise", "没有写明正文必须兑现什么"))

        risky = [term for term in HIGH_RISK_CLAIMS if term in text]
        if risky and not str(title.get("risk_note", "")).strip():
            title_issues.append(
                issue("unqualified_high_risk_claim", f"高风险表述需写核验边界：{', '.join(risky)}")
            )

        results.append(
            {
                **title,
                "visible_length": length,
                "pass": not any(item["severity"] == "error" for item in title_issues),
                "issues": title_issues,
            }
        )

    group_issues = list(shared_issues)
    if len(titles) < 4:
        group_issues.append(issue("too_few_titles", "至少生成 4 条候选标题"))
    required_patterns = min(4, len(titles))
    if len(patterns) < required_patterns:
        group_issues.append(
            issue("insufficient_pattern_diversity", f"需要至少 {required_patterns} 种标题公式，当前 {len(patterns)} 种")
        )
    if selected_count != 1:
        group_issues.append(issue("selected_count", f"必须且只能标 1 条首选，当前 {selected_count} 条"))

    selected = next((item for item in results if item.get("selected") is True), None)
    if selected and not selected["pass"]:
        group_issues.append(issue("selected_title_failed", "首选标题未通过事实与表达检查"))
    if newspic is not None:
        group_issues.extend(check_newspic_titles(newspic, selected["text"] if selected else None))

    passed = not any(item["severity"] == "error" for item in group_issues)
    passed = passed and all(item["pass"] for item in results)
    return {
        "topic_id": topic_id,
        "rubric_version": "biospark-title-v1",
        "pass": passed,
        "selected_title": selected["text"] if selected else None,
        "group_issues": group_issues,
        "titles": results,
    }


def rank_markdown(result: Dict[str, Any]) -> str:
    lines = [
        "# AI4S 每日候选排序",
        "",
        "| 排名 | 选题 | 科研价值 | 传播分 | 结论 |",
        "|---:|---|---:|---:|---|",
    ]
    for item in result["ranked_candidates"]:
        lines.append(
            f"| {item['rank']} | {item['topic']} | {item['scientific_importance']}/10 | "
            f"{item['viral_score']}/16 | {item['verdict']} |"
        )
    for item in result["ranked_candidates"]:
        lines.extend(["", f"## {item['rank']}. {item['topic']}", ""])
        lines.append(item["one_sentence_result"])
        lines.extend(["", f"建议：{item['recommended_action']}"])
        if item["issues"]:
            lines.extend(["", "检查项："])
            for editorial_issue in item["issues"]:
                lines.append(f"- [{editorial_issue['severity']}] {editorial_issue['message']}")
    return "\n".join(lines) + "\n"


def build_feedback_record(data: Dict[str, Any]) -> Dict[str, Any]:
    topic_id = require_text(data, "topic_id", "input")
    decision = require_text(data, "decision", "input")
    if decision not in FEEDBACK_DECISIONS:
        raise InputError(f"input.decision 值无效：{decision}")
    reason = require_text(data, "reason", "input")

    timestamp = data.get("timestamp")
    if timestamp is None:
        timestamp = datetime.now().astimezone().isoformat(timespec="seconds")
    elif not isinstance(timestamp, str) or not timestamp.strip():
        raise InputError("input.timestamp 必须是 ISO 8601 字符串")
    else:
        try:
            datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
        except ValueError as exc:
            raise InputError("input.timestamp 不是有效的 ISO 8601") from exc

    tags = data.get("editorial_tags", [])
    if not isinstance(tags, list) or any(not isinstance(tag, str) or not tag.strip() for tag in tags):
        raise InputError("input.editorial_tags 必须是字符串数组")

    metrics = data.get("metrics", {})
    if not isinstance(metrics, dict):
        raise InputError("input.metrics 必须是 object")
    unknown_metrics = sorted(set(metrics) - METRIC_FIELDS)
    if unknown_metrics:
        raise InputError(f"input.metrics 含未知字段：{', '.join(unknown_metrics)}")
    for name, value in metrics.items():
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value < 0:
            raise InputError(f"input.metrics.{name} 必须是非负数")

    record = {
        "timestamp": timestamp,
        "topic_id": topic_id,
        "decision": decision,
        "reason": reason,
        "editorial_tags": [tag.strip() for tag in tags],
    }
    for optional in ("candidate_title", "selected_title", "edited_title", "notes"):
        value = data.get(optional)
        if value is not None:
            if not isinstance(value, str):
                raise InputError(f"input.{optional} 必须是字符串")
            record[optional] = value.strip()
    if metrics:
        record["metrics"] = metrics
    return record


def append_feedback(record: Dict[str, Any], ledger: Path) -> None:
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with ledger.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")) + "\n")


def has_blockers(result: Dict[str, Any], command: str) -> bool:
    if command == "rank":
        return any(not item["ready"] for item in result["ranked_candidates"])
    if command == "titles":
        return not result["pass"]
    return False


def main(argv: Optional[Iterable[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="AI For Bios AI4S 选题排序与标题 QA")
    subparsers = parser.add_subparsers(dest="command", required=True)

    rank_parser = subparsers.add_parser("rank", help="计算 16 分、执行事实闸门并排序")
    rank_parser.add_argument("input", type=Path)
    rank_parser.add_argument("--json-output", type=Path)
    rank_parser.add_argument("--markdown-output", type=Path)
    rank_parser.add_argument("--strict", action="store_true", help="任一候选未过事实闸门则返回 1")

    title_parser = subparsers.add_parser("titles", help="检查标题事实绑定、公式多样性和表达")
    title_parser.add_argument("input", type=Path)
    title_parser.add_argument("--newspic", type=Path, help="同时检查贴图主标题与各页标题，传入 newspic.json")
    title_parser.add_argument("--json-output", type=Path)
    title_parser.add_argument("--strict", action="store_true", help="标题 QA 不通过则返回 1")

    feedback_parser = subparsers.add_parser("feedback", help="追加编辑选择、修改原因或发布后表现")
    feedback_parser.add_argument("input", type=Path)
    feedback_parser.add_argument("--ledger", type=Path, required=True)
    feedback_parser.add_argument("--json-output", type=Path)

    args = parser.parse_args(list(argv) if argv is not None else None)
    try:
        data = load_json(args.input)
        if args.command == "rank":
            result = rank_candidates(data)
            if args.markdown_output:
                args.markdown_output.parent.mkdir(parents=True, exist_ok=True)
                args.markdown_output.write_text(rank_markdown(result), encoding="utf-8")
        elif args.command == "titles":
            post = load_json(args.newspic) if args.newspic is not None else None
            result = check_titles(data, newspic=post)
        else:
            result = build_feedback_record(data)
            append_feedback(result, args.ledger)
        write_json(result, args.json_output)
        if getattr(args, "strict", False) and has_blockers(result, args.command):
            return 1
        return 0
    except InputError as exc:
        print(f"输入错误：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
