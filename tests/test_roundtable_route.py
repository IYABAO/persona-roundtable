#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""三角路由 CLI 的验收断言（先写测试，再写实现）。"""
import io
import json
import sys
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import roundtable_route  # noqa: E402


def run_main(args):
    stdout = io.StringIO()
    stderr = io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr):
        code = roundtable_route.main(args)
    return code, stdout.getvalue(), stderr.getvalue()


class RoundtableRouteTest(unittest.TestCase):
    def test_index_contains_42_members(self):
        members = roundtable_route.load_members(ROOT)
        self.assertEqual(len(members), 42)
        self.assertIn("li-xiang.md", members)
        self.assertEqual(members["li-xiang.md"]["name"], "李想")

    def test_every_rule_points_to_existing_distinct_members(self):
        members = roundtable_route.load_members(ROOT)
        for rule in roundtable_route.ROUTES + (roundtable_route.FALLBACK,):
            with self.subTest(rule=rule.rule_id):
                selected = (rule.best, rule.opponent, rule.crossover)
                self.assertEqual(len(set(selected)), 3)
                for file_name in selected:
                    self.assertIn(file_name, members)
                domains = [members[name]["domain"] for name in selected]
                self.assertEqual(len(set(domains)), 3)

    def test_startup_question_returns_three_roles(self):
        result = roundtable_route.route("我要不要辞职做独立开发？", ROOT)
        self.assertEqual(result["rule_id"], "startup")
        roles = [m["role"] for m in result["members"]]
        self.assertEqual(roles, ["best", "opponent", "crossover"])
        names = [m["name"] for m in result["members"]]
        self.assertEqual(names, ["李想", "曾国藩", "坂本龙一"])

    def test_selected_files_and_domains_are_distinct(self):
        result = roundtable_route.route("最近很迷茫，人生有什么意义？", ROOT)
        files = [m["file"] for m in result["members"]]
        domains = [m["domain"] for m in result["members"]]
        self.assertEqual(len(set(files)), 3)
        self.assertEqual(len(set(domains)), 3)
        self.assertEqual(result["members"][0]["name"], "尼采")

    def test_unknown_question_uses_fallback(self):
        result = roundtable_route.route("今天晚饭吃什么？", ROOT)
        self.assertEqual(result["rule_id"], "fallback")
        self.assertEqual(len(result["members"]), 3)
        self.assertEqual(len({m["file"] for m in result["members"]}), 3)

    def test_cli_outputs_json(self):
        code, stdout, stderr = run_main(["我要不要辞职做独立开发？"])
        self.assertEqual(code, 0)
        self.assertIn("members", json.loads(stdout))
        self.assertEqual(stderr, "")


class RoundtableTopicCoverageTest(unittest.TestCase):
    """钱 / 房 / 孩子三类日常问题必须命中专门的规则，不能落到通用兜底。"""

    def test_money_question_routes_to_investor(self):
        result = roundtable_route.route("手里有50万闲钱，该不该重仓指数基金？", ROOT)
        self.assertEqual(result["rule_id"], "money")
        self.assertFalse(result["fallback"])
        self.assertEqual(result["members"][0]["name"], "李笑来")
        self.assertIn("闲钱", result["matched_keywords"])

    def test_housing_question_routes_to_property_persona(self):
        result = roundtable_route.route("首付还差一截，现在要不要买房？", ROOT)
        self.assertEqual(result["rule_id"], "housing")
        self.assertEqual(result["members"][0]["name"], "王石")
        self.assertIn("买房", result["matched_keywords"])

    def test_parenting_question_routes_to_educator(self):
        result = roundtable_route.route("孩子上小学，要不要报补习班？", ROOT)
        self.assertEqual(result["rule_id"], "parenting")
        self.assertEqual(result["members"][0]["name"], "梁启超")
        self.assertIn("孩子", result["matched_keywords"])

    def test_fallback_exposes_no_keywords(self):
        result = roundtable_route.route("今天晚饭吃什么？", ROOT)
        self.assertEqual(result["matched_keywords"], [])


class RouteMatchingRobustnessTest(unittest.TestCase):
    """ASCII 词边界 + 并列时领域锚点优先，防止子串误命中与通用词抢路由。"""

    def test_ascii_keyword_does_not_match_inside_email(self):
        result = roundtable_route.route(
            "please send me an email about the plan", ROOT
        )
        self.assertTrue(result["fallback"])
        self.assertEqual(result["rule_id"], "fallback")
        self.assertEqual(result["matched_keywords"], [])

    def test_ascii_keyword_does_not_match_wait_main_training(self):
        result = roundtable_route.route(
            "wait, the main topic is training", ROOT
        )
        self.assertTrue(result["fallback"])
        self.assertEqual(result["rule_id"], "fallback")

    def test_ascii_keyword_does_not_match_in_chinese_mixed_email(self):
        result = roundtable_route.route("帮我看看 email 怎么写", ROOT)
        self.assertTrue(result["fallback"])
        self.assertEqual(result["rule_id"], "fallback")

    def test_standalone_ai_still_routes_technology(self):
        result = roundtable_route.route("AI 编程用什么语言", ROOT)
        self.assertEqual(result["rule_id"], "technology")
        self.assertIn("ai", result["matched_keywords"])
        self.assertIn("编程", result["matched_keywords"])

    def test_offer_word_boundary_matches_career(self):
        result = roundtable_route.route("I got an offer from a startup", ROOT)
        self.assertEqual(result["rule_id"], "career")
        self.assertIn("offer", result["matched_keywords"])

    def test_offer_does_not_match_inside_offering(self):
        result = roundtable_route.route("I am offering help", ROOT)
        self.assertTrue(result["fallback"])
        self.assertEqual(result["rule_id"], "fallback")

    def test_specific_housing_beats_generic_choice_when_tied(self):
        result = roundtable_route.route("我该怎么选择买房的时机？", ROOT)
        self.assertEqual(result["rule_id"], "housing")
        self.assertEqual(result["members"][0]["name"], "王石")
        self.assertEqual(result["matched_keywords"], ["买房"])

    def test_specific_money_beats_generic_choice_when_tied(self):
        result = roundtable_route.route("理财怎么选择？", ROOT)
        self.assertEqual(result["rule_id"], "money")
        self.assertEqual(result["members"][0]["name"], "李笑来")
        self.assertEqual(result["matched_keywords"], ["理财"])

    def test_career_beats_generic_choice_when_tied(self):
        result = roundtable_route.route("我想跳槽，怎么选择？", ROOT)
        self.assertEqual(result["rule_id"], "career")
        self.assertEqual(result["members"][0]["name"], "李笑来")

    def test_generic_words_alone_still_route_philosophy(self):
        result = roundtable_route.route("最近很迷茫，人生有什么意义？", ROOT)
        self.assertEqual(result["rule_id"], "philosophy")
        self.assertEqual(result["members"][0]["name"], "尼采")

    def test_cli_email_question_returns_fallback_json(self):
        code, stdout, stderr = run_main(
            ["please send me an email about the plan"]
        )
        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        payload = json.loads(stdout)
        self.assertTrue(payload["fallback"])
        self.assertEqual(payload["rule_id"], "fallback")


if __name__ == "__main__":
    unittest.main()
