#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""机制/通路图专项测试：关系方向、抑制样式、区室、图例与逐边证据。"""
from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "scripts"))

import run_case  # noqa: E402

FIX = ROOT / "tests" / "fixtures" / "pathway"
PAPER = "EGFR 激活 PI3K，PI3K 激活 AKT。\nPTEN 抑制 PI3K。\nAKT 导致周期阻滞。"


def run_with(case: dict, paper: str = PAPER):
    with tempfile.TemporaryDirectory() as tmp:
        indir = Path(tmp) / "in"
        outdir = Path(tmp) / "out"
        indir.mkdir()
        (indir / "case.json").write_text(json.dumps(case, ensure_ascii=False), encoding="utf-8")
        (indir / "paper.md").write_text(paper, encoding="utf-8")
        res = run_case.run(indir, outdir)
        svg = (outdir / "diagram.svg").read_text(encoding="utf-8") if (outdir / "diagram.svg").exists() else ""
        report = (outdir / "diagram_report.md").read_text(encoding="utf-8") if (outdir / "diagram_report.md").exists() else ""
    return res, svg, report


class PathwayTest(unittest.TestCase):
    def good_case(self) -> dict:
        return json.loads((FIX / "case.json").read_text(encoding="utf-8"))

    def test_good_pathway_passes(self):
        res, svg, report = run_with(self.good_case())
        self.assertEqual(res["status"], "ok")
        self.assertEqual(len(res["nodes"]), 5)
        self.assertEqual(len(res["edges"]), 4)
        for edge in res["edges"]:
            self.assertTrue(edge["label"])
            self.assertTrue((edge.get("evidence") or {}).get("quote"))
        inhibit = [e for e in res["edges"] if e["label"] == "抑制"]
        self.assertTrue(inhibit and inhibit[0]["style"] == "inhibit")
        self.assertNotIn("INHIBIT_STYLE_WRONG", res["validation"]["codes"])
        self.assertIn("激活 / 促进", svg)
        self.assertIn("抑制 / 阻断", svg)
        self.assertIn("原文行", report)

    def test_bad_pathway_flags(self):
        case = {
            "case_id": "bad-pathway",
            "diagram": {
                "title": "坏通路",
                "kind": "pathway",
                "nodes": [{"id": "a", "label": "A"}, {"id": "b", "label": "B"}],
                "edges": [{"from": "a", "to": "b", "label": "抑制", "style": "arrow"}],
                "notes": [],
            },
        }
        res, _, _ = run_with(case)
        codes = set(res["validation"]["codes"])
        self.assertIn("INHIBIT_STYLE_WRONG", codes)
        self.assertIn("EDGE_EVIDENCE_MISSING", codes)
        self.assertIn("COMPARTMENT_MISSING", codes)
        self.assertIn("LEGEND_MISSING", codes)

    def test_inhibit_label_mismatch(self):
        case = {
            "case_id": "mismatch",
            "diagram": {
                "title": "样式不符",
                "kind": "pathway",
                "nodes": [{"id": "a", "label": "A", "group": "胞内"},
                          {"id": "b", "label": "B", "group": "胞内"}],
                "edges": [{"from": "a", "to": "b", "label": "激活", "style": "inhibit",
                           "evidence": {"line": 1, "quote": "A 激活 B"}}],
                "notes": ["箭头示原文关系。"],
            },
        }
        res, _, _ = run_with(case)
        self.assertIn("INHIBIT_LABEL_MISMATCH", res["validation"]["codes"])


if __name__ == "__main__":
    unittest.main()
