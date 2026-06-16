#!/usr/bin/env python3
"""Lint SPEC.md and GOAL.md artifacts for the spec-goal skill."""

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
    "非目标",
    "用户可见行为 / 开发者可观察结果",
    "相关上下文",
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
    "constraints",
    "scorecard",
    "done_when",
    "feedback_loop",
    "workflow",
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
}

GOAL_TAG_RULES = {
    "context": ["rg", "文件", "目录", "测试", "README", "入口"],
    "constraints": ["非目标", "不做", "禁止", "约束", "风险"],
    "scorecard": ["阈值", "回归", "停止", "检查", "评分"],
    "done_when": ["命令", "文件", "可观察", "通过", "达到", "产物"],
    "feedback_loop": ["快速", "耗时", "节奏", "最终"],
    "workflow": ["探索", "实现", "验证", "修正", "阶段"],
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
    agent_body = seen.get("agent_orchestration", "")
    if mentions_agent_orchestration(combined_goal_text):
        if not agent_body:
            findings.append(Finding("WARN", path, "mentions agent orchestration but lacks optional <agent_orchestration> tag"))
        elif not has_agent_boundaries(agent_body):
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
        print("PASS spec-goal lint")
        return

    for finding in findings:
        print(f"{finding.level} {finding.path}: {finding.message}")

    errors = sum(1 for finding in findings if finding.level == "ERROR")
    warnings = sum(1 for finding in findings if finding.level == "WARN")
    print(f"SUMMARY errors={errors} warnings={warnings}")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Lint spec-goal SPEC.md and GOAL.md artifacts.")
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
