"""Negative tests for the generation boundary. No experiment or historical file is written."""
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import document_check as docs
import traceability as tr


class Governance(unittest.TestCase):
    def setUp(self):
        self.spec = (ROOT / tr.SPEC).read_text("utf-8")
        self.csv = (ROOT / tr.MATRIX / "requirements.csv").read_text("utf-8")

    def test_exact_goal_set(self):
        rows, spans = tr.parse(self.spec, self.csv)
        self.assertEqual(list(spans), [f"N{i:02}" for i in range(1, 16)])
        self.assertEqual([row["id"] for row in rows], list(spans))

    def test_foreign_missing_and_duplicate(self):
        for bad in (self.csv.replace("N01,", "G-01,"), self.csv.replace("N02,", "N01,"),
                    "\n".join(self.csv.splitlines()[:-1])):
            with self.subTest(bad=bad[:124]), self.assertRaises(ValueError):
                tr.parse(self.spec, bad)

    def test_title_mismatch(self):
        with self.assertRaises(ValueError):
            tr.parse(self.spec.replace("### N13 ", "### N13 wrong "), self.csv)

    def test_v1_cannot_close_v2(self):
        with self.assertRaises(ValueError):
            tr.parse(self.spec, self.csv.replace("-,-,OPEN", "S0,docs/evidence/s0,ACCEPTED", 1))

    def test_generation_scope_and_drift(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            for src in [tr.SPEC, tr.DECISION, tr.PLAN, tr.MATRIX / "requirements.csv"]:
                (base / src).parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(ROOT / src, base / src)
            sentinel = base / docs.HISTORY
            sentinel.parent.mkdir(parents=True)
            sentinel.write_bytes(b"history")
            before = set(base.rglob("*"))
            tr.check(base, write=True)
            self.assertEqual(set(base.rglob("*")) - before, {base / tr.MATRIX / f for f in
                             ["requirements.md", "matrix-summary.json", "source-map.json"]})
            tr.check(base)
            self.assertEqual(sentinel.read_bytes(), b"history")
            path = base / tr.PLAN
            path.write_bytes(path.read_bytes() + b"\n")
            with self.assertRaises(ValueError):
                tr.check(base)

    def test_probe_coverage(self):
        self.assertEqual({row["probe"] for row in tr.parse(self.spec, self.csv)[0]},
                         {"M0", "P1", "C1", "X1", "B1", "K1"})

    def test_snapshot_location(self):
        origin = docs.original("docs/evidence/e1-v0.1/freeze/inputs/docs/cognition/e1-v0.1.md")
        self.assertEqual(docs.resolve(origin, "../planning/current.md"), "docs/planning/current.md")
        origin = docs.original("docs/evidence/s6/prior-review-source/docs/adr/x.md.txt")
        self.assertEqual(origin, "docs/adr/x.md")

    def test_untracked_file_and_bad_anchor(self):
        for target in ("missing.md", "ok.md#absent"):
            with self.assertRaises(ValueError):
                docs.check_links("README.md", f"[test]({target})", {"ok.md"}, lambda _: {"ok"})

    def test_archive_substitution(self):
        info = json.loads((ROOT / docs.HISTORY).read_text("utf-8"))
        names = {item["path"] for item in info["files"].values()}
        info["files"]["SPEC.md"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            docs.check_archive(info, names)


if __name__ == "__main__":
    unittest.main()
