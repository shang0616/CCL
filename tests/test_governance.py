"""Negative tests for the generation boundary. No experiment or historical file is written."""
import base64
import gzip
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT))
from experiments.b1 import review as b1_review
from experiments.b2 import audit as b2_audit
from experiments.b2d import review as b2d_review
from experiments.b3 import review as b3_review
from experiments.b3 import prepare as b3_prepare
from experiments.b4 import prepare as b4_prepare
from experiments.b4 import review as b4_review
from experiments.b5 import prepare as b5_prepare
import document_check as docs
import traceability as tr


class Governance(unittest.TestCase):
    def setUp(self):
        self.spec = (ROOT / tr.SPEC).read_text("utf-8")
        self.csv = (ROOT / tr.MATRIX / "requirements.csv").read_text("utf-8")

    def test_exact_goal_set(self):
        rows, spans = tr.parse(self.spec, self.csv)
        self.assertEqual(list(spans), [f"N{i:02}" for i in range(1, 21)])
        self.assertEqual([row["id"] for row in rows], list(spans))

    def test_active_guidance_cannot_point_to_stale_version(self):
        for name in ("AGENTS.md", "docs/planning/current.md"):
            source = (ROOT / name).read_text(encoding="utf-8")
            docs.check_entry(name, source, [])
            with self.assertRaisesRegex(ValueError, "active specification"):
                docs.check_entry(name, source.replace(f"v{tr.VERSION}]", "v2.2]"), [])
        with self.assertRaisesRegex(ValueError, "goal range"):
            docs.check_entry("AGENTS.md", (ROOT/"AGENTS.md").read_text(encoding="utf-8")
                             .replace("N01–N20", "N01–N19"), [])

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
            for src in (*tr.INPUTS, *tr.reference.SOURCES):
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
            log = base / "docs/evidence/m0/review.json"
            archived = log.read_bytes()
            log.write_bytes(b"{}")
            with self.assertRaisesRegex(ValueError, "M0 evidence"):
                tr.check(base, write=True)
            log.write_bytes(archived)
            for target in ("public-01/self-frame.txt", "public-01/processes.jsonl.gz",
                           "public-01/snapshot/seed.cclng.txt", "review.json"):
                item = base / "docs/evidence/b1" / target
                saved = item.read_bytes()
                item.write_bytes(saved + b"0")
                with self.assertRaisesRegex(ValueError, "B1 evidence"):
                    tr.check(base, write=True)
                item.write_bytes(saved)
            index = base / tr.B1
            saved = index.read_bytes()
            for claim in ("self_hosted", "compiler_built", "independent_toolchain", "formal_freeze"):
                index.write_text(json.dumps({**json.loads(saved), claim: True}), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, "B1 evidence"):
                    tr.check(base, write=True)
            broken = json.loads(saved)
            del broken["sha256"]["docs/evidence/b1/public-01/rows.json"]
            index.write_text(json.dumps(broken), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "B1 evidence"):
                tr.check(base, write=True)
            index.write_bytes(saved)
            tr.check(base)
            path = base / tr.PLAN
            path.write_bytes(path.read_bytes() + b"\n")
            with self.assertRaises(ValueError):
                tr.check(base)

    def test_probe_record_is_not_language_acceptance(self):
        for log in (tr.M0, tr.B1):
            for bad in (self.csv.replace(log, "-", 1),
                        self.csv.replace(log + ",OPEN", log + ",ACCEPTED", 1)):
                with self.assertRaises(ValueError):
                    tr.parse(self.spec, bad)

    def test_b1_review_challenges_shared_wrong_trace(self):
        # All three receipts agree on the same impossible PC, with untouched final results.
        source = ROOT / "docs/evidence/b1/public-01"
        self.assertEqual(json.loads(json.dumps(b1_review.audit(source))),
                         json.loads((source.parent / "review.json").read_bytes()))
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / "public-01"
            shutil.copytree(source, copy)
            log = copy / "processes.jsonl.gz"
            changed = 0
            with gzip.open(log, "rt", encoding="utf-8") as f:
                records = [json.loads(line) for line in f]
            for row in records:
                if row["name"] != "self" or row["role"] not in ("interpreter", "independent"):
                    continue
                raw = base64.b64decode(row["stdout"])
                if row["role"] == "interpreter":
                    receipt = json.loads(raw)
                    receipt["output"][1] = "0"
                    raw = json.dumps(receipt).encode()
                else:
                    lines = raw.splitlines()
                    lines[1] = b"0"
                    raw = b"\n".join(lines) + b"\n"
                row["stdout"] = base64.b64encode(raw).decode()
                changed += 1
            self.assertEqual(changed, 3)
            with gzip.open(log, "wt", encoding="utf-8") as f:
                for row in records:
                    f.write(json.dumps(row) + "\n")
            with self.assertRaisesRegex(ValueError, "fetch"):
                b1_review.audit(copy)

    def test_b2_replay_detects_leaked_prefix(self):
        saved = ROOT / "docs/evidence/b2"
        review = json.loads(json.dumps(b2_audit.review()))
        self.assertEqual(review, json.loads((saved / "review.json").read_bytes()))
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "clean"
            shutil.copytree(saved / "clean-01", copy)
            bad = copy / "padding/task.words"
            bad.write_bytes((copy / "normal/task.words").read_bytes())
            with self.assertRaisesRegex(ValueError, "fault"):
                b2_audit.review(clean=copy)

    def test_b2_rebuild_is_scoped_and_preserves_failure(self):
        raw = {name: (ROOT / name).read_bytes() for name in tr.INPUTS}
        for key in ("full_self_hosting", "self_interpreter", "independent_toolchain", "formal_freeze"):
            amended = {**json.loads(raw[tr.B2]), key: True}
            with self.assertRaisesRegex(ValueError, "B2 evidence"):
                tr.check_rebuild({**raw, tr.B2: json.dumps(amended)})
        for path in ("clean-01/padding/task.status", "public-01/raw.jsonl.gz", "public-01/g2.txt"):
            with self.assertRaisesRegex(ValueError, "B2 evidence"):
                tr.check_rebuild({**raw, "docs/evidence/b2/" + path: b""})
        catalog = json.loads(raw[tr.reference.CATALOG])
        catalog["experimental"][-1]["scope"] = "STABLE"
        with self.assertRaisesRegex(ValueError, "experimental reference"):
            tr.check_reference({**raw, tr.reference.CATALOG: json.dumps(catalog)}, ROOT)

    def test_nested_interpreter_preserves_negative_results(self):
        raw = {p: (ROOT / p).read_bytes() for p in tr.INPUTS}
        for file in ("public-01/vm.words", "public-02/raw.jsonl.gz", "public-03/admission.json"):
            with self.assertRaisesRegex(ValueError, "B2d evidence"):
                tr.check_interpreter({**raw, "docs/evidence/b2d/" + file: b""})
        index = json.loads(raw[tr.B2D])
        for claim in ("full_self_hosting", "independent_toolchain", "formal_freeze"):
            with self.assertRaisesRegex(ValueError, "B2d evidence"):
                tr.check_interpreter({**raw, tr.B2D: json.dumps({**index, claim: True})})

    def test_b2d_shared_wrong_output_cannot_release_a_prefix(self):
        base = ROOT / "docs/evidence/b2d"
        self.assertEqual(json.loads(json.dumps(b2d_review.audit())),
                         json.loads((base / "review.json").read_bytes()))
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder) / "probe"
            shutil.copytree(base, copy)
            path = copy / "public-02/raw.jsonl.gz"
            with gzip.open(path, "rt", encoding="utf-8") as handle:
                records = [json.loads(line) for line in handle]
            for record in records:
                if record["name"] != "P-hosted":
                    continue
                if record["role"] == "native":
                    output = b"0\n"
                else:
                    receipt = json.loads(base64.b64decode(record["raw"]["stdout"]))
                    receipt["output"].append("0")
                    output = json.dumps(receipt).encode()
                record["raw"]["stdout"] = base64.b64encode(output).decode()
            with gzip.open(path, "wt", encoding="utf-8") as handle:
                for record in records:
                    handle.write(json.dumps(record) + "\n")
            with self.assertRaisesRegex(ValueError, "leaked prefix"):
                b2d_review.audit(copy)

    def test_probe_coverage(self):
        self.assertEqual({row["probe"] for row in tr.parse(self.spec, self.csv)[0]},
                         {"M0", "P1", "C1", "X1", "B1", "K1", "L1", "D1", "I1", "Q1"})

    def test_b3_preparation_carries_source_and_no_spent_public_batch(self):
        with tempfile.TemporaryDirectory() as scratch:
            folder = Path(scratch) / "b3"
            b3_prepare.prepare(folder)
            manifest = json.loads((b3_prepare.BASE / "public-01/sources.json").read_bytes())
            for path in manifest:
                self.assertEqual((folder/path).read_bytes(), (ROOT/path).read_bytes())
            base = folder / "docs/evidence/b3"
            self.assertFalse(list(base.glob("public-*/final.json")))
            self.assertEqual(json.loads((base/"precheck.json").read_bytes())["calls"], 0)
            with self.assertRaises(FileExistsError):
                b3_prepare.prepare(folder)

    def test_binding_receipts_and_limits_are_scoped(self):
        raw = {p: (ROOT / p).read_bytes() for p in tr.INPUTS}
        for path in ("examples/b3/bound.cclng", "docs/evidence/b3/public-01/raw.jsonl.gz"):
            with self.assertRaisesRegex(ValueError, "B3 evidence"):
                tr.check_binding({**raw, path: b""})
        obj = json.loads(raw[tr.B3])
        for flag in ("interactive_runtime", "full_self_hosting", "independent_toolchain", "formal_freeze"):
            with self.assertRaisesRegex(ValueError, "B3 evidence"):
                tr.check_binding({**raw, tr.B3: json.dumps({**obj, flag: True})})
        obj["table"]["executed_nested"] = True
        with self.assertRaisesRegex(ValueError, "B3 result"):
            tr.check_binding({**raw, tr.B3: json.dumps(obj)})

    def test_b3_audit_rejects_wrong_origin_and_staged_output(self):
        rows = json.loads((ROOT / "docs/evidence/b3/public-01/rows.json").read_bytes())
        slot, refusal = rows["slot/shared"], rows["refuse-8/shared"]
        self.assertEqual(slot["state"][3], refusal["state"][3])
        actual = slot["state"] + slot["diagnostic"]
        b3_review.compare(slot, actual, slot["state"], slot["diagnostic"])
        # A forged receipt and its projection agree. Independent execution still disagrees.
        forged = {**slot, "diagnostic": refusal["diagnostic"]}
        with self.assertRaisesRegex(ValueError, "site"):
            b3_review.compare(forged, slot["state"]+forged["diagnostic"], slot["state"], slot["diagnostic"])
        with self.assertRaisesRegex(ValueError, "output"):
            b3_review.compare({**slot, "payload": [0]}, actual+[0], slot["state"], slot["diagnostic"])

    def test_b4_translation_claim_and_failed_calls(self):
        raw = {p: (ROOT / p).read_bytes() for p in (tr.B4, *tr.probe_files(tr.B4))}
        tr.check_translation(raw)
        for p in ("examples/b4/verify_run.cclng", "docs/evidence/b4/public-01/failure.json",
                  "docs/evidence/b4/public-02/raw.jsonl.gz", "docs/evidence/b4/link-01/snapshot.zip",
                  "docs/evidence/b4/association.json"):
            with self.assertRaisesRegex(ValueError, "B4 evidence"):
                tr.check_translation({**raw, p: raw[p] + b"1"})
        idx = json.loads(raw[tr.B4])
        for flag in ("concurrent_runtime", "full_self_hosting", "formal_freeze", "independent_toolchain"):
            with self.assertRaisesRegex(ValueError, "B4 evidence"):
                tr.check_translation({**raw, tr.B4: json.dumps({**idx, flag: True}).encode()})
        idx["observed"]["ccl_calls"] -= 2
        with self.assertRaisesRegex(ValueError, "B4 result"):
            tr.check_translation({**raw, tr.B4: json.dumps(idx).encode()})

    def test_b4_independent_source_control(self):
        # Jump name 4 denotes PC 2. A second constructor with the same name-as-PC
        # mistake would agree with the faulty emitter and miss this error.
        src = [4,1,0,4, 5,1,0,0, 0,4,0,0, 2,2,1,0, 6,2,0,0, 5,1,0,0]
        code = [3,1,0,2, 4,1,0,0, 1,2,1,0, 5,2,0,0, 4,1,0,0]
        header = [1,8,len(src),len(code),2,64,4,0]
        packet = header + src + code + [37,-1]
        self.assertEqual(b4_review.classify(packet), [0,4,1,0,37])
        self.assertEqual(b4_review.classify(packet + [0]), [1,0,0,0])
        code[3] = src[3]
        self.assertEqual(b4_review.classify(header + src + code + [37,-1]), [9,0,0,0])
        self.assertEqual(b4_review.history(), json.loads((ROOT / "docs/evidence/b4/review.json").read_bytes()))

    def test_b4_saved_link_roundtrip(self):
        result = subprocess.run([sys.executable, "-B", str(ROOT/"experiments/b4/check_link.py")],
                                capture_output=True, timeout=20)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_b4_clean_reproduction_inputs(self):
        with tempfile.TemporaryDirectory() as parent:
            folder = Path(parent) / "clean"
            b4_prepare.prepare(folder)
            base = folder / "docs/evidence/b4"
            self.assertEqual({p.name for p in base.iterdir()}, {"review.json", "link-review.json"})
            self.assertTrue((folder / "experiments/b4/link.py").exists())
            self.assertTrue((folder / "examples/b4/verify_run.cclng").exists())
            with self.assertRaises(FileExistsError):
                b4_prepare.prepare(folder)

    def test_b5_bootstrap_is_scoped(self):
        raw = {p: (ROOT / p).read_bytes() for p in (tr.B5, *tr.probe_files(tr.B5))}
        tr.check_handoff(raw)
        for p in ("examples/b5/chain.cclng", "examples/b5/events.txt", "docs/evidence/b5/usage.jsonl",
                  "docs/evidence/b5/minimal/during-output.json", "docs/evidence/b5/public-01/raw.jsonl.gz"):
            with self.assertRaisesRegex(ValueError, "B5 evidence"):
                tr.check_handoff({**raw, p: raw[p] + b"0"})
        obj = json.loads(raw[tr.B5])
        for k in ("full_self_hosting", "no_bootstrap_required", "independent_toolchain", "formal_freeze"):
            with self.assertRaisesRegex(ValueError, "B5 evidence"):
                tr.check_handoff({**raw, tr.B5: json.dumps({**obj, k: True}).encode()})
        obj["observed"]["ccl_calls"] -= 7
        with self.assertRaisesRegex(ValueError, "B5 result"):
            tr.check_handoff({**raw, tr.B5: json.dumps(obj).encode()})

    def test_b5_clean_sources_without_trial_data(self):
        with tempfile.TemporaryDirectory() as parent:
            dest = Path(parent) / "clean"
            b5_prepare.prepare(dest)
            self.assertFalse((dest / "docs/evidence/b5").exists())
            self.assertTrue((dest / "examples/b2d/prefix.ma").exists())
            self.assertTrue((dest / "experiments/b5/review.py").exists())
            with self.assertRaises(FileExistsError):
                b5_prepare.prepare(dest)
            # Only load the tools. No compiler or earlier experiment is run.
            result = subprocess.run([sys.executable, "-B", "-c",
                                     "import precheck, runner, isolation, review"],
                                    cwd=dest/"experiments/b5",capture_output=True,timeout=20)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_b5_complete_payload_does_not_overrule_a_fault(self):
        folder = ROOT / "docs/evidence/b5/minimal"
        ok, fault = [json.loads((folder / p).read_bytes()) for p in ("demo.json", "during-output.json")]
        good, bad = [json.loads(base64.b64decode(r["raw"]["stdout"], validate=True)) for r in (ok, fault)]
        self.assertEqual(good["output"], bad["output"])
        self.assertIsNone(good["fault"])
        self.assertNotEqual(fault["code"], 0)
        self.assertEqual(bad["fault"]["code"], "E_STEPS")
        packet = list(map(int, (ROOT/"examples/b5/events.txt").read_bytes().split()))
        self.assertEqual(packet[:4], [4, 8, 472, 0])
        self.assertEqual(len(packet), 12 + packet[2] + packet[4] + packet[5])
        result = subprocess.run([sys.executable, "-B", str(ROOT/"experiments/b5/review.py")],
                                capture_output=True, timeout=30)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_feedback_and_fidelity_are_distinct_open_goals(self):
        for goal, decision, probe in (("N19", "0017", "I1"), ("N20", "0018", "Q1")):
            line = next(row for row in self.csv.splitlines() if row.startswith(goal+","))
            link = f"{decision},{probe}"
            self.assertIn(link, line)
            self.assertTrue(line.endswith(",-,-,OPEN"))
            for wrong in (f"0016,{probe}", f"{decision},L1", f"{decision},M0", f"0015,{probe}"):
                with self.subTest(goal=goal, wrong=wrong), self.assertRaises(ValueError):
                    tr.parse(self.spec, self.csv.replace(line, line.replace(link, wrong)))
            for record in (f"-,{tr.M0},OPEN", f"-,{tr.B3},OPEN", f"-,{tr.B2D},OPEN", "-,-,ACCEPTED"):
                with self.subTest(goal=goal, record=record), self.assertRaises(ValueError):
                    tr.parse(self.spec, self.csv.replace(line, line.replace("-,-,OPEN", record)))
            with self.assertRaises(ValueError):
                tr.parse(self.spec, self.csv.replace("0015,C1", f"0015,{probe}", 1))

    def test_feedback_links_and_plan_are_checked(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            for src in (*tr.INPUTS, *tr.reference.SOURCES):
                (base / src).parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(ROOT / src, base / src)
            projections = tr.render(base)
            mapping = json.loads(projections["source-map.json"])
            self.assertEqual(set(mapping["related"]["N19"]), {"N05", "N08", "N11", "N14", "N17"})
            self.assertIn(tr.FEEDBACK_STUDY, mapping["sha256"])
            self.assertEqual(set(mapping["related"]["N20"]), {"N02","N06","N08","N09","N11","N17","N19"})
            self.assertIn(tr.FIDELITY_STUDY, mapping["sha256"])
            for file, old, new in [(tr.FEEDBACK, "|N11 ", "|N14 "),
                                   (tr.FIDELITY, "|N17 ", "|N11 "),
                                   (tr.FIDELITY, "# ADR 0018 ", "# ADR 0017 "),
                                   (tr.PLAN, "## Q1 ", "## I1 "),
                                   (tr.PLAN, "## I1 ", "### I1 "),
                                   (tr.PLAN, "## I1 ", "## I1 duplicate\n## I1 ")]:
                path = base / file
                original = path.read_bytes()
                path.write_bytes(original.replace(old.encode(), new.encode(), 1))
                with self.subTest(file=file, change=new), self.assertRaises(ValueError):
                    tr.render(base)
                path.write_bytes(original)

    def test_snapshot_location(self):
        origin = docs.original("docs/evidence/e1-v0.1/freeze/inputs/docs/cognition/e1-v0.1.md")
        self.assertEqual(docs.resolve(origin, "../planning/current.md"), "docs/planning/current.md")
        origin = docs.original("docs/evidence/s6/prior-review-source/docs/adr/x.md.txt")
        self.assertEqual(origin, "docs/adr/x.md")

    def test_untracked_file_and_bad_anchor(self):
        for target in ("missing.md", "ok.md#absent"):
            with self.assertRaises(ValueError):
                docs.check_links("README.md", f"[test]({target})", {"ok.md"}, lambda _: {"ok"})

    def test_knowledge_goals_require_their_own_decision_and_probe(self):
        for replacement in ("0015,L1", "0016,M0", "0016,D1"):
            with self.assertRaises(ValueError):
                tr.parse(self.spec, self.csv.replace("0016,L1", replacement, 1))

    def test_reference_rejects_wrong_scope_and_missing_counterexample(self):
        for key, value in (("scope", "CCL_V2"), ("version", "2"), ("conditions", ""), ("cases", [])):
            data = json.loads((ROOT / tr.reference.CATALOG).read_bytes())
            data["entries"][0][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                tr.reference.check(data)

    def test_final_sum_only_would_accept_the_counterexample(self):
        data = json.loads((ROOT / tr.reference.CATALOG).read_bytes())
        bad = data["entries"][0]["cases"][1]
        bad["expect"] = {"output": [str(sum(map(int, bad["input"])))], "fault": None}
        with self.assertRaisesRegex(ValueError, "prefix"):
            tr.reference.check(data)

    def test_reference_rejects_source_drift(self):
        data = json.loads((ROOT / tr.reference.CATALOG).read_bytes())
        data["entries"][0]["sources"]["runtime/interpreter.rs"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "source drift"):
            tr.reference.check(data)

    def test_receipt_rejects_forged_output_and_wrong_checker(self):
        raw = {name: (ROOT / name).read_bytes() for name in tr.INPUTS}
        receipt = json.loads(raw[tr.RECEIPT])
        receipt["results"][0]["actual"]["output"] = ["999"]
        with self.assertRaisesRegex(ValueError, "does not match"):
            tr.check_reference({**raw, tr.RECEIPT: json.dumps(receipt)}, ROOT)
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            tr.check_reference({**raw, "tools/reference.py": b"changed"}, ROOT)

    def test_release_cannot_depend_on_untracked_references(self):
        tracked = set(tr.INPUTS) - {tr.RECEIPT}
        self.assertEqual(docs.include_inputs(tracked, False), [tr.RECEIPT])
        with self.assertRaisesRegex(ValueError, "untracked"):
            docs.include_inputs(tracked, True)
        self.assertEqual(docs.include_inputs(set(tr.INPUTS), True), [])

    def test_archive_substitution(self):
        info = json.loads((ROOT / docs.HISTORY).read_text("utf-8"))
        names = {item["path"] for item in info["files"].values()}
        info["files"]["SPEC.md"]["sha256"] = "0" * 64
        with self.assertRaisesRegex(ValueError, "digest mismatch"):
            docs.check_archive(info, names)


class ArchivedObservations(unittest.TestCase):
    """Check claims in the v2.3 notes from bytes only. Never invoke an archived tool."""

    @staticmethod
    def saved(folder, role):
        with gzip.open(ROOT / "docs/evidence" / folder / "public-01/raw.jsonl.gz") as records:
            for line in records:
                entry = json.loads(line)
                if entry["role"] != role:
                    continue
                data = entry["raw"]
                req = base64.b64decode(data["request.txt"], validate=True)
                res = json.loads(base64.b64decode(data["stdout"], validate=True))
                yield entry["name"], list(map(int, req.split())), list(map(int, res["output"]))

    def test_b3_arithmetic_progression_and_cost_shortcut(self):
        lengths = []
        for name, request, output in self.saved("b3", "s0-machine"):
            if name.startswith("last-") and name.endswith("/direct"):
                data = request[5+request[3]:]
                lengths.append(len(data))
                self.assertEqual(data, list(range(-873, -873+31*len(data), 31)))
                self.assertEqual(output[4:], [31*len(data)-904])
        self.assertEqual(sorted(lengths), [224,225,384,385,576,577])
        ledger = json.loads((ROOT/"docs/evidence/b3/public-01/rows.json").read_bytes())
        groups = {}
        for name, _, out in self.saved("b3", "s0-bound"):
            if out[0]:
                self.assertEqual(out[:4], ledger[name]["state"])
                key, layout = name.split("/")
                groups.setdefault(key, []).append((layout,out[1],ledger[name]["cause"]))
        expected = dict(empty=1275, negative=1716, right=1756, slot=1459, add=1545, capacity=1415)
        expected.update({"refuse-8":1667, "refuse-min":1647, "app-budget":956,
                         "mid-budget":81, "outer-budget":1})
        self.assertEqual(set(groups), set(expected))
        self.assertEqual(len(set(expected.values())), 11)
        self.assertEqual(len({cause for g in groups.values() for _,_,cause in g}), 8)
        for key, group in groups.items():
            self.assertCountEqual([layout for layout,_,_ in group], ["fixed","pooled","shared"])
            self.assertEqual({ticks for _,ticks,_ in group}, {expected[key]})
            self.assertEqual(len({cause for _,_,cause in group}), 1)

    def test_b4_costs_can_hide_different_artifacts(self):
        receipts = {}
        with gzip.open(ROOT / "docs/evidence/b4/link-01/raw.jsonl.gz") as records:
            for line in records:
                row = json.loads(line)
                if row["role"] != "s0-checked":
                    continue
                data = b4_review.unpack(row)
                report = json.loads(data["stdout"])
                req = data["request.txt"]
                out = list(map(int, report["output"]))
                metrics = (len(req), report["stats"]["steps"], report["stats"]["peak_bytes"], out[:4])
                receipts[row["name"]] = (b4_review.numbers(req), out, metrics)
        good, wrong = [receipts["check/emit-" + k] for k in "az"]
        self.assertEqual(good[2], (2060, 233493, 13760, [0, 253, 20, 0]))
        self.assertEqual(wrong[2], good[2])
        self.assertEqual([(i, a, b) for i, (a, b) in enumerate(zip(good[1][4:], wrong[1][4:], strict=True))
                          if a != b], [(3, 2, 4)])
        for k, (req, out, _), status in (("a", good, 0), ("z", wrong, 9)):
            next_req, result, _ = receipts["check/read-" + k]
            src, img, data = b4_review.parts(next_req)
            self.assertEqual((src, img), (b4_review.parts(req)[2], out[4:]))
            self.assertEqual(result[0], status)
            self.assertEqual(len(req) + len(next_req), 946)
            self.assertEqual(10 + len(req[8:]) + len(data), 896)

    def test_b4_archived_correspondence(self):
        # Static reading of these known valid artifacts only. Index by output pc,
        # then check the source name against the labels attached to the claimed pc.
        def corresponds(source, image):
            labels = {}
            ops = []
            for op,a,b,c in zip(*[iter(source)]*4):
                if op == 0:
                    labels.setdefault(len(ops), set()).add(a)
                else:
                    ops.append((op,a,b,c))
            if len(source)%4 or len(image)!=4*len(ops):
                return False
            for pc, (op,a,b,c) in enumerate(ops):
                t,x,y,z = image[4*pc:4*pc+4]
                if (t,x)!=(op-1,a):
                    return False
                if op == 4:
                    if b!=y or c not in labels.get(z, ()):
                        return False
                elif (y,z)!=((a,b) if op==3 else (b,0)):
                    return False
            return True

        paths = {"T/short":"examples/b2/reverse.ma", "T/table":"examples/b2d/table.ma",
                 "T/interpreter":"examples/b2d/interpreter.ma"}
        counts = {}
        for name, req, out in self.saved("b2d", "s0-machine"):
            if name not in paths:
                continue
            src, image = req[5+req[3]:], out[4:]
            self.assertEqual(src, list(map(int, (ROOT/paths[name]).read_bytes().split())))
            self.assertEqual((out[0],out[2]), (0,len(image)))
            self.assertNotIn(name, counts)
            counts[name] = (len(src),len(image),src[::4].count(4))
            self.assertTrue(corresponds(src,image))
            if name=="T/short":
                self.assertEqual(image[24:28], [3,2,1,1])
                self.assertEqual(image[28:32], [4,1,0,0])
                wrong = image.copy()
                wrong[27] = 7
                self.assertFalse(corresponds(src,wrong))
                renamed = src.copy()
                self.assertEqual((src[5], src[35]), (52,52))
                renamed[5] = renamed[35] = 99
                self.assertTrue(corresponds(renamed,image))
        self.assertEqual(counts, {"T/short":(40,32,2), "T/table":(472,388,51),
                                  "T/interpreter":(424,352,28)})


if __name__ == "__main__":
    unittest.main()
