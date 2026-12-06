#!/usr/bin/env python3
"""Lint SPEC.md and GOAL.md artifacts for the bazinga-spec-goal skill."""

from __future__ import annotations

import argparse
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path


SPEC_REQUIRED_HEADINGS = [
    "目标",
    "背景与当前状态",
    "未知清单 / Unknowns Ledger",
    "非目标",
    "用户可见行为 / 开发者可观察结果",
    "相关上下文",
    "执行环境与上层指令",
    "约束与风险边界",
    "done_when",
    "scorecard",
    "feedback_loop",
    "工作记忆与可观测性",
    "待确认",
]

GOAL_REQUIRED_TAGS = [
    "goal",
    "context",
    "runtime_contract",
    "unknowns_handling",
    "constraints",
    "scorecard",
    "done_when",
    "feedback_loop",
    "workflow",
    "goal_handoff",
    "agent_orchestration",
    "working_memory",
    "verification_loop",
    "execution_rules",
    "output_contract",
]

SPEC_SECTION_RULES = {
    "非目标": ["不做", "禁止", "不包括", "非目标"],
    "done_when": ["命令", "文件", "可观察", "通过", "达到", "产物"],
    "scorecard": ["阈值", "回归", "停止", "检查", "评分"],
    "feedback_loop": ["快速", "耗时", "节奏", "最终"],
    "工作记忆与可观测性": ["PLAN.md", "ATTEMPTS.md", "NOTES.md", "状态", "进度", "不需要"],
    "执行环境与上层指令": ["AGENTS.md", "agent guidance", "runtime", "运行时", "workflow", "提交", "验证", "禁止", "未发现", "不适用"],
    "未知清单 / Unknowns Ledger": ["Known Knowns", "Known Unknowns", "Unknown Knowns", "Unknown Unknowns", "盲点", "保守", "待确认", "未发现"],
}

GOAL_TAG_RULES = {
    "context": ["rg", "文件", "目录", "测试", "README", "入口"],
    "runtime_contract": ["AGENTS.md", "agent guidance", "runtime", "运行时", "workflow", "提交", "验证", "禁止", "未发现", "不适用"],
    "unknowns_handling": ["Known Knowns", "Known Unknowns", "Unknown Knowns", "Unknown Unknowns", "Deviations", "保守", "SPEC"],
    "constraints": ["非目标", "不做", "禁止", "约束", "风险"],
    "scorecard": ["阈值", "回归", "停止", "检查", "评分"],
    "done_when": ["命令", "文件", "可观察", "通过", "达到", "产物"],
    "feedback_loop": ["快速", "耗时", "节奏", "最终"],
    "workflow": ["探索", "实现", "验证", "修正", "阶段"],
    "goal_handoff": ["确认执行", "/goal", "等价", "降级", "GOAL.md", "PLAN.md", "ATTEMPTS.md", "NOTES.md"],
    "agent_orchestration": ["main agent", "owner", "sub agent", "lane", "只读", "不得", "禁止", "确认门", "回收"],
    "working_memory": ["PLAN.md", "ATTEMPTS.md", "NOTES.md", "状态", "进度", "不需要"],
    "verification_loop": ["命令", "检查", "失败", "最终", "验证"],
    "output_contract": ["最终", "回复", "产物", "未验证", "风险"],
}

PLACEHOLDER_PATTERNS = [
    re.compile(r"\[[^\]]*(?:待确认|路径|命令|说明|什么|如何|例如|填写|TODO)[^\]]*\]"),
    re.compile(r"\b(?:TODO|TBD|FIXME)\b", re.IGNORECASE),
]

AGENT_ORCHESTRATION_PATTERNS = [
    re.compile(r"\bsub[- ]?agents?\b", re.IGNORECASE),
    re.compile(r"\bmain agent\b", re.IGNORECASE),
    re.compile(r"Agent 协作"),
    re.compile(r"sub agent", re.IGNORECASE),
    re.compile(r"子\s*agent", re.IGNORECASE),
]

INTERVIEW_CONFIRMED_MARKERS = [
    "已确认",
    "仓库事实已收敛",
    "仓库事实",
    "已回答",
    "用户已",
    "已由",
    "不适用",
]

INTERVIEW_PENDING_MARKERS = [
    "待确认",
    "需用户",
    "阻塞",
    "未确认",
    "未回答",
]

UNKNOWN_LEDGER_MARKERS = [
    "Known Knowns",
    "Known Unknowns",
    "Unknown Knowns",
    "Unknown Unknowns",
]


@dataclass
class Finding:
    level: str
    path: Path
    message: str


def has_any(text: str, needles: list[str]) -> bool:
    return any(needle in text for needle in needles)


def mentions_agent_orchestration(text: str) -> bool:
    return any(pattern.search(text) for pattern in AGENT_ORCHESTRATION_PATTERNS)


def has_agent_boundaries(text: str) -> bool:
    lower_text = text.lower()
    has_owner = "main agent" in lower_text or "owner" in lower_text or "唯一" in text
    has_limit = has_any(text, ["只读", "不得", "禁止", "边界", "停止条件"])
    has_gate = has_any(text, ["确认门", "用户确认", "Grill", "GOAL", "回收", "整合"])
    return has_owner and has_limit and has_gate


def agent_orchestration_disabled(text: str) -> bool:
    return has_any(text, ["不启用", "不使用", "不指派"]) and has_any(text, ["原因", "任务足够窄", "顺序执行"])


def has_goal_handoff_protocol(text: str) -> bool:
    has_trigger = has_any(text, ["确认执行", "开始执行", "进入 goal", "执行"])
    has_native_goal = has_any(text, ["/goal", "goal tool", "原生"])
    has_fallback = has_any(text, ["等价", "降级", "当前 Trae", "当前对话"])
    has_state = has_any(text, ["PLAN.md", "ATTEMPTS.md", "NOTES.md"])
    has_decision_gate = has_any(text, ["unresolved user decisions", "需用户决策", "再次确认", "二次确认"])
    return has_trigger and has_native_goal and has_fallback and has_state and has_decision_gate


def pending_decisions_cleared(text: str) -> bool:
    compact = re.sub(r"\s+", "", text)
    if not compact:
        return False
    cleared_markers = ["无", "没有", "无待确认", "无需"]
    return any(marker in compact for marker in cleared_markers)


def count_confirmed_interview_dimensions(text: str) -> int:
    count = 0
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not re.match(r"^(?:[-*]|\d+[.)、])\s*", line):
            continue
        if "完成门状态" in line or "下一轮最高影响问题" in line:
            continue
        if any(marker in line for marker in INTERVIEW_PENDING_MARKERS):
            continue
        if any(marker in line for marker in INTERVIEW_CONFIRMED_MARKERS):
            count += 1
    return count


def find_section_by_prefix(sections: dict[str, str], prefix: str) -> str:
    for heading, body in sections.items():
        if heading.startswith(prefix):
            return body
    return ""


def normalize_heading(line: str) -> str | None:
    match = re.match(r"^#{2,6}\s+(.+?)\s*$", line)
    if not match:
        return None
    return match.group(1).strip()


def split_markdown_sections(text: str) -> dict[str, str]:
    sections: dict[str, list[str]] = {}
    current: str | None = None
    for line in text.splitlines():
        heading = normalize_heading(line)
        if heading:
            current = heading
            sections.setdefault(current, [])
            continue
        if current:
            sections[current].append(line)
    return {heading: "\n".join(lines).strip() for heading, lines in sections.items()}


def lint_spec(path: Path) -> list[Finding]:
    findings: list[Finding] = []
    if not path.exists():
        return [Finding("ERROR", path, "file does not exist")]

    text = path.read_text(encoding="utf-8")
    sections = split_markdown_sections(text)

    for heading in SPEC_REQUIRED_HEADINGS:
        if heading not in sections:
            findings.append(Finding("ERROR", path, f"missing required section: {heading}"))
        elif not sections[heading].strip():
            findings.append(Finding("ERROR", path, f"empty required section: {heading}"))

    for heading, needles in SPEC_SECTION_RULES.items():
        body = sections.get(heading, "")
        if body and not has_any(body, needles):
            findings.append(
                Finding(
                    "WARN",
                    path,
                    f"section '{heading}' may be too vague; expected one of: {', '.join(needles)}",
                )
            )

    unknowns_body = find_section_by_prefix(sections, "未知清单")
    if unknowns_body:
        for marker in UNKNOWN_LEDGER_MARKERS:
            if marker not in unknowns_body:
                findings.append(Finding("ERROR", path, f"Unknowns Ledger missing category: {marker}"))

    for pattern in PLACEHOLDER_PATTERNS:
        for match in pattern.finditer(text):
            findings.append(Finding("WARN", path, f"placeholder remains: {match.group(0)}"))

    if mentions_agent_orchestration(text):
        agent_body = find_section_by_prefix(sections, "Agent 协作计划")
        if not agent_body:
            findings.append(Finding("WARN", path, "mentions agent orchestration but lacks an 'Agent 协作计划' section"))
        elif not has_agent_boundaries(agent_body):
            findings.append(
                Finding(
                    "WARN",
                    path,
                    "agent orchestration may be under-specified; expected main agent owner, sub agent boundaries, and confirmation/merge gates",
                )
            )

    if "待确认" in sections and "无" not in sections["待确认"] and "确认" in sections["待确认"]:
        findings.append(Finding("WARN", path, "SPEC still has confirmation items; Grill may need to block GOAL generation"))

    pending_body = sections.get("待确认", "")
    coverage_body = find_section_by_prefix(sections, "Interview 覆盖状态")
    if pending_body:
        if not coverage_body:
            level = "ERROR" if pending_decisions_cleared(pending_body) else "WARN"
            findings.append(
                Finding(
                    level,
                    path,
                    "SPEC lacks an 'Interview 覆盖状态' section; cannot prove the Interview completion gate",
                )
            )
        elif pending_decisions_cleared(pending_body):
            confirmed_count = count_confirmed_interview_dimensions(coverage_body)
            if confirmed_count < 5:
                findings.append(
                    Finding(
                        "ERROR",
                        path,
                        f"Interview completion gate not met: only {confirmed_count} confirmed dimensions recorded; need at least 5 before clearing 待确认",
                    )
                )
            if any(marker in coverage_body for marker in INTERVIEW_PENDING_MARKERS):
                findings.append(
                    Finding(
                        "ERROR",
                        path,
                        "Interview 覆盖状态 still contains pending/blocking markers while 待确认 is cleared",
                    )
                )

    return findings


def parse_goal_xml(path: Path) -> tuple[ET.Element | None, list[Finding]]:
    text = path.read_text(encoding="utf-8")
    wrapped = f"<root>\n{text}\n</root>"
    try:
        return ET.fromstring(wrapped), []
    except ET.ParseError as exc:
        return None, [Finding("ERROR", path, f"GOAL XML is not well formed: {exc}")]


def lint_goal(path: Path) -> list[Finding]:
    findings: list[Finding] = []
    if not path.exists():
        return [Finding("ERROR", path, "file does not exist")]

    root, parse_findings = parse_goal_xml(path)
    findings.extend(parse_findings)
    if root is None:
        return findings

    seen = {child.tag: "".join(child.itertext()).strip() for child in root}
    for tag in GOAL_REQUIRED_TAGS:
        if tag not in seen:
            findings.append(Finding("ERROR", path, f"missing required tag: <{tag}>"))
        elif not seen[tag]:
            findings.append(Finding("ERROR", path, f"empty required tag: <{tag}>"))

    for tag, needles in GOAL_TAG_RULES.items():
        body = seen.get(tag, "")
        if body and not has_any(body, needles):
            findings.append(
                Finding(
                    "WARN",
                    path,
                    f"<{tag}> may be too vague; expected one of: {', '.join(needles)}",
                )
            )

    for tag, body in seen.items():
        for pattern in PLACEHOLDER_PATTERNS:
            for match in pattern.finditer(body):
                findings.append(Finding("WARN", path, f"<{tag}> placeholder remains: {match.group(0)}"))

    combined_goal_text = "\n".join(seen.values())
    goal_handoff_body = seen.get("goal_handoff", "")
    if goal_handoff_body and not has_goal_handoff_protocol(goal_handoff_body):
        findings.append(
            Finding(
                "WARN",
                path,
                "goal handoff may be under-specified; expected execution trigger, native /goal attempt, Trae fallback, state files, and decision gate handling",
            )
        )

    agent_body = seen.get("agent_orchestration", "")
    if mentions_agent_orchestration(combined_goal_text):
        if not agent_body:
            findings.append(Finding("WARN", path, "mentions agent orchestration but lacks <agent_orchestration> tag"))
        elif not agent_orchestration_disabled(agent_body) and not has_agent_boundaries(agent_body):
            findings.append(
                Finding(
                    "WARN",
                    path,
                    "agent orchestration may be under-specified; expected main agent owner, sub agent boundaries, and confirmation/merge gates",
                )
            )

    if "goal" in seen and len(seen["goal"]) < 20:
        findings.append(Finding("WARN", path, "<goal> is very short; make the outcome measurable"))

    return findings


def print_findings(findings: list[Finding]) -> None:
    if not findings:
        print("PASS bazinga-spec-goal lint")
        return

    for finding in findings:
        print(f"{finding.level} {finding.path}: {finding.message}")

    errors = sum(1 for finding in findings if finding.level == "ERROR")
    warnings = sum(1 for finding in findings if finding.level == "WARN")
    print(f"SUMMARY errors={errors} warnings={warnings}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Lint bazinga-spec-goal SPEC.md and GOAL.md artifacts.")
    parser.add_argument("--spec", type=Path, help="Path to SPEC.md")
    parser.add_argument("--goal", type=Path, help="Path to GOAL.md")
    parser.add_argument("--warnings-as-errors", action="store_true", help="Exit non-zero when warnings exist.")
    args = parser.parse_args(argv)

    if not args.spec and not args.goal:
        parser.error("provide --spec, --goal, or both")

    findings: list[Finding] = []
    if args.spec:
        findings.extend(lint_spec(args.spec))
    if args.goal:
        findings.extend(lint_goal(args.goal))

    print_findings(findings)
    has_error = any(finding.level == "ERROR" for finding in findings)
    has_warning = any(finding.level == "WARN" for finding in findings)
    if has_error or (args.warnings_as_errors and has_warning):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
