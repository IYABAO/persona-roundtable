#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""人格库结构、索引与评分表的一致性测试。"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SECTIONS = (
    "## 一、表达 DNA",
    "## 二、心智模型",
    "## 三、决策启发式",
    "## 四、反模式",
    "## 五、诚实边界",
)
INDEX_ROW = re.compile(r"\| ([a-z0-9-]+\.md) \| ([^|]+) \| ([^|]+) \|")
FIDELITY_ROW = re.compile(
    r"\| ([a-z0-9-]+\.md) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|")


class CatalogTest(unittest.TestCase):
    def test_index_and_42_files_match(self):
        index_text = (ROOT / "members" / "INDEX.md").read_text(encoding="utf-8")
        indexed = {row[0] for row in INDEX_ROW.findall(index_text)}
        files = {
            path.name for path in (ROOT / "members").glob("*.md")
            if not path.name.startswith("_") and path.name != "INDEX.md"
        }
        self.assertEqual(len(indexed), 42)
        self.assertEqual(indexed, files)

    def test_every_member_has_five_layers(self):
        files = sorted(
            path for path in (ROOT / "members").glob("*.md")
            if not path.name.startswith("_") and path.name != "INDEX.md"
        )
        self.assertEqual(len(files), 42)
        for path in files:
            text = path.read_text(encoding="utf-8")
            missing = [section for section in SECTIONS if section not in text]
            self.assertFalse(missing, f"{path.name} 缺少 {missing}")

    def test_fidelity_has_42_rows_and_scores_sum(self):
        text = (ROOT / "references" / "FIDELITY.md").read_text(encoding="utf-8")
        rows = [
            [row[0]] + [int(value) for value in row[1:]]
            for row in FIDELITY_ROW.findall(text)
        ]
        self.assertEqual(len(rows), 42)
        for row in rows:
            self.assertEqual(sum(row[1:6]), row[6], row[0])

    def test_fidelity_average_is_86_45(self):
        text = (ROOT / "references" / "FIDELITY.md").read_text(encoding="utf-8")
        rows = FIDELITY_ROW.findall(text)
        average = round(sum(int(row[6]) for row in rows) / len(rows), 2)
        self.assertEqual(average, 86.45)


if __name__ == "__main__":
    unittest.main()
