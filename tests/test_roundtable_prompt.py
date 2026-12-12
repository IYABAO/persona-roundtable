#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""--format prompt 的验收断言（先写测试，再写实现）。"""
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


class PromptFormatTest(unittest.TestCase):
    def test_prompt_contains_three_roles_and_full_personas(self):
        code, stdout, stderr = run_main(
            ["我要不要辞职做独立开发？", "--format", "prompt"]
        )
        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        self.assertTrue(stdout.startswith("# 圆桌提示词包"))
        for heading in ("### [最懂] 李想", "### [反对] 曾国藩", "### [跨界] 坂本龙一"):
            self.assertIn(heading, stdout)
        self.assertIn("members/li-xiang.md", stdout)
        self.assertIn("小钱靠努力，大钱靠选择", stdout)
        self.assertIn("每人不超过 3 句", stdout)

    def test_prompt_marks_fallback(self):
        code, stdout, stderr = run_main(["今天晚饭吃什么？", "--format", "prompt"])
        self.assertEqual(code, 0)
        self.assertEqual(stderr, "")
        self.assertIn("rule_id: fallback", stdout)
        self.assertIn("通用三角", stdout)

    def test_prompt_keeps_original_question(self):
        code, stdout, _ = run_main(["首付还差一截，现在要不要买房？", "--format", "prompt"])
        self.assertEqual(code, 0)
        self.assertIn("首付还差一截，现在要不要买房？", stdout)
        self.assertIn("命中词: 买房", stdout)

    def test_default_output_is_still_json(self):
        code, stdout, _ = run_main(["我要不要辞职做独立开发？"])
        self.assertEqual(code, 0)
        self.assertIn("members", json.loads(stdout))


if __name__ == "__main__":
    unittest.main()
