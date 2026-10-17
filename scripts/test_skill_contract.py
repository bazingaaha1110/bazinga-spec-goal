from __future__ import annotations

import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
RUNTIME_GUIDANCE = [
    SKILL_ROOT / "SKILL.md",
    SKILL_ROOT / "references" / "spec_template.md",
    SKILL_ROOT / "references" / "grill_rubric.md",
    SKILL_ROOT / "references" / "goal_template.md",
    SKILL_ROOT / "references" / "observability_state.md",
]


def read_runtime_guidance() -> dict[Path, str]:
    return {path: path.read_text(encoding="utf-8") for path in RUNTIME_GUIDANCE}


class SkillContractTests(unittest.TestCase):
    def test_knowledge_search_capability_is_absent(self) -> None:
        forbidden_markers = [
            "知识搜",
            "knowledge-search",
            "知识来源",
            "飞书消息",
            "飞书文档",
            "飞书知识",
            "lark_",
            "chat_id",
            "open_id",
            "组织架构",
        ]

        for path, text in read_runtime_guidance().items():
            for marker in forbidden_markers:
                with self.subTest(path=path.name, marker=marker):
                    self.assertNotIn(marker, text)

    def test_web_research_capability_is_retained(self) -> None:
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("联网搜", skill)
        self.assertIn("web-research", skill)

    def test_web_research_requires_github_comparison(self) -> None:
        guidance = read_runtime_guidance()
        for path, text in guidance.items():
            with self.subTest(path=path.name):
                self.assertIn("GitHub", text)

        skill = guidance[SKILL_ROOT / "SKILL.md"]
        self.assertIn("每次触发联网搜都必须至少执行 1 次 GitHub 定向检索", skill)
        self.assertIn("2-3 个", skill)
        self.assertIn("不足 2 个", skill)

    def test_grill_asks_exactly_one_non_compound_question_per_round(self) -> None:
        skill = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
        grill_section = skill.split("## Grill", 1)[1].split("## GOAL", 1)[0]
        rubric = (SKILL_ROOT / "references" / "grill_rubric.md").read_text(encoding="utf-8")
        grill_guidance = f"{grill_section}\n{rubric}"

        self.assertIn("每轮只询问 1 个", grill_guidance)
        self.assertIn("不得把多个阻塞决策合并成一个复合问题", grill_guidance)
        self.assertNotIn("本轮列出最多 3 个", grill_guidance)
        self.assertNotIn("最多 3 个必须回答", grill_guidance)


if __name__ == "__main__":
    unittest.main()
