#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""冒烟测试。运行：python -m unittest discover -s tests -v

只测纯逻辑，不联网、不依赖外部包。
"""

import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

import pipeline_core as core  # noqa: E402
import audit  # noqa: E402
import evidence  # noqa: E402
import export_html  # noqa: E402
import lint  # noqa: E402
import validate_package as vp  # noqa: E402


class TestFrontmatter(unittest.TestCase):
    """SKILL.md 的 frontmatter 必须满足平台的上架要求。"""

    @classmethod
    def setUpClass(cls):
        path = os.path.join(ROOT, "SKILL.md")
        cls.text = open(path, encoding="utf-8").read()
        cls.fm, cls.err = vp.parse_frontmatter(cls.text)

    def test_parsable(self):
        self.assertIsNone(self.err, self.err)

    def test_all_required_fields(self):
        missing = [f for f in vp.REQUIRED_FIELDS if not self.fm.get(f)]
        self.assertEqual(missing, [], "缺少字段：%s" % missing)

    def test_name_pattern(self):
        self.assertRegex(self.fm["name"], vp.NAME_RE)

    def test_version_is_semver(self):
        self.assertRegex(self.fm["version"], vp.SEMVER_RE)

    def test_description_has_no_hype(self):
        hits = [w for w in vp.HYPE_WORDS if w in self.fm["description"]]
        self.assertEqual(hits, [])

    def test_description_long_enough_to_trigger(self):
        self.assertGreaterEqual(len(self.fm["description"]), 40)


class TestPlan(unittest.TestCase):
    def test_standard_has_all_stages(self):
        doc = core.build_plan("测试主题：某个关系", "standard")
        for s in core.STAGES:
            self.assertIn("| %s " % s["code"], doc)

    def test_quick_skips_evidence_stage(self):
        doc = core.build_plan("测试主题：某个关系", "quick")
        self.assertIn("| S0 命题诊断", doc)
        self.assertNotIn("| S2 证据地图", doc)

    def test_topic_too_short(self):
        with self.assertRaises(ValueError):
            core.build_plan("短", "standard")

    def test_unknown_level(self):
        with self.assertRaises(ValueError):
            core.build_plan("测试主题：某个关系", "medium")


class TestSchedule(unittest.TestCase):
    def test_days_sum_to_total(self):
        for weeks in (4, 8, 12, 24):
            sc = core.schedule("standard", weeks)
            self.assertEqual(sum(i["days"] for i in sc["items"]), weeks * 7)

    def test_every_stage_has_a_day(self):
        for it in core.schedule("standard", 12)["items"]:
            self.assertGreaterEqual(it["days"], 1)

    def test_with_start_date(self):
        sc = core.schedule("quick", 4, "2026-12-01")
        self.assertEqual(sc["items"][0]["start_date"], "2026-12-01")

    def test_bad_start_date(self):
        with self.assertRaises(ValueError):
            core.schedule("quick", 4, "12/01/2026")


class TestAudit(unittest.TestCase):
    def test_empty_dir_reports_missing(self):
        with tempfile.TemporaryDirectory() as d:
            r = core.audit_dir(d, "quick")
            self.assertEqual(r["ready"], 0)
            self.assertGreater(r["missing"], 0)

    def test_missing_dir(self):
        r = core.audit_dir("/no/such/dir/for/research-pipeline", "quick")
        self.assertFalse(r["exists"])

    def test_audit_main_returns_nonzero_when_incomplete(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(audit.main(["--path", d, "--level", "quick"]), 1)


class TestLint(unittest.TestCase):
    def _write(self, d, name, body):
        p = os.path.join(d, name)
        with open(p, "w", encoding="utf-8") as f:
            f.write(body)
        return p

    def test_detects_banned_word(self):
        with tempfile.TemporaryDirectory() as d:
            self._write(d, "00-probe.md", "# 命题\n\n本问题显然重要。\n放弃条件：无\n")
            r = lint.lint_dir(d)
            rules = [x["rule"] for f in r["files"] for x in f["findings"]]
            self.assertIn("banned-word", rules)

    def test_detects_missing_section(self):
        with tempfile.TemporaryDirectory() as d:
            self._write(d, "03-design.md", "# 设计\n\n方法：观察。\n")
            r = lint.lint_dir(d)
            msgs = " ".join(x["message"] for f in r["files"] for x in f["findings"])
            self.assertIn("判定", msgs)

    def test_figure_gap(self):
        with tempfile.TemporaryDirectory() as d:
            self._write(d, "04-claims.md",
                        "# 论证\n\n见图 1 与图 3。证据 E-01。\n\n## 局限\n\n样本有限。\n")
            r = lint.lint_dir(d)
            rules = [x["rule"] for f in r["files"] for x in f["findings"]]
            self.assertIn("figure-gap", rules)


class TestEvidence(unittest.TestCase):
    HEADER = "id,来源,年份,类型,结论,与假设关系,质量备注\n"

    def _make(self, d, rows):
        p = os.path.join(d, "02-evidence.csv")
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(self.HEADER)
            for r in rows:
                f.write(r + "\n")
        return p

    def test_gate_fails_when_too_few(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._make(d, ["E-01,甲,2021,一手,结论一,支持,"])
            a = evidence.analyze(p, min_rows=15)
            self.assertFalse(a["gate_g2"])
            self.assertEqual(a["total"], 1)

    def test_gate_passes_with_full_rows(self):
        with tempfile.TemporaryDirectory() as d:
            rows = ["E-%02d,期刊%d,20%02d,一手,结论%d,支持," % (i, i, i % 30, i)
                    for i in range(1, 16)]
            rows.append("E-16,期刊9,2019,一手,相反结论,反对,")
            rows.append("E-17,期刊8,2018,一手,另一个相反结论,反对,")
            rows.append("E-18,期刊7,2017,一手,又一个相反结论,反对,")
            p = self._make(d, rows)
            a = evidence.analyze(p, min_rows=15, min_oppose=3)
            self.assertTrue(a["gate_g2"])
            self.assertEqual(a["relations"]["反对"], 3)

    def test_duplicate_detected(self):
        with tempfile.TemporaryDirectory() as d:
            p = self._make(d, ["E-01,甲刊,2021,一手,结论,支持,",
                               "E-02,甲刊,2021,一手,结论,支持,"])
            a = evidence.analyze(p, min_rows=1, min_oppose=0)
            self.assertEqual(len(a["duplicates"]), 1)


class TestExport(unittest.TestCase):
    def test_html_renders_and_escapes(self):
        doc = export_html.build_html("<研究> 主题", "quick", "课程论文", 4)
        self.assertTrue(doc.startswith("<!DOCTYPE html>"))
        self.assertIn("&lt;研究&gt;", doc)
        self.assertNotIn("<script", doc)

    def test_html_has_all_stages_of_level(self):
        doc = export_html.build_html("主题一", "standard")
        for s in core.STAGES:
            self.assertIn(s["name"], doc)


if __name__ == "__main__":
    unittest.main(verbosity=2)
