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

    def test_archive_scope_and_content_survive_split(self):
        files = {p: (ROOT / p).read_bytes() for p in (*tr.RECORDS, tr.COUNTEREXAMPLES)}
        tr.check_records(files)
        for path, content in files.items():
            with self.subTest(path=path, change="status"), self.assertRaisesRegex(ValueError, "boundary"):
                tr.check_records({**files, path: content.replace(b"ARCHIVE_ONLY", b"ACTIVE")})
            with self.subTest(path=path, change="truncated"), self.assertRaisesRegex(ValueError, "drift"):
                tr.check_records({**files, path: content[:-8]})

    def test_research_locations_and_shared_batches(self):
        data = json.loads((ROOT / tr.MATRIX / "source-map.json").read_bytes())
        self.assertEqual(len(tr.BOOTSTRAP), 27)  # B1..B25 plus the B2d and B6b batches.
        evidence = [tr.lookup(f"B{i}")["evidence"] for i in range(1, 28)]
        self.assertEqual(evidence[-3:], [tr.B25] * 3)
        self.assertEqual(len(set(evidence)), 25)
        self.assertEqual(tr.lookup("b2f")["evidence"], tr.B2D)
        self.assertEqual(tr.lookup("B6b")["evidence"], tr.B6B)
        self.assertEqual(tr.lookup("N13")["status"], "OPEN")
        self.assertEqual(tr.lookup("B28")["kind"], "plan")
        self.assertNotIn("evidence", tr.lookup("B28"))
        self.assertEqual(tr.lookup("B17")["counterexample"]["file"], tr.COUNTEREXAMPLES)
        for key, route in data["locations"].items():
            with self.subTest(key=key):
                for entry in [route] + ([route["counterexample"]] if "counterexample" in route else []):
                    lines = (ROOT / entry["file"]).read_text("utf-8").splitlines()
                    start, end = entry["lines_inclusive"]
                    self.assertTrue(1 <= start <= end <= len(lines))
                    self.assertTrue(lines[start-1].endswith(entry["title"]))
                if route.get("kind") == "archive":
                    for field in ("evidence", "contract"):
                        self.assertIn(route[field], data["sha256"])
        self.assertEqual(data["followups"]["N13"], list(tr.BOOTSTRAP)[1:])
        self.assertEqual(data["followups"]["N19"], [tr.B13])
        with self.assertRaises(KeyError):
            tr.lookup("B999")

    def test_offline_lookup_needs_only_the_map(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            (base / tr.MATRIX).mkdir(parents=True)
            path = tr.MATRIX / "source-map.json"
            shutil.copyfile(ROOT / path, base / path)
            self.assertEqual(tr.lookup("b27", base)["batch"], "B25")
            self.assertEqual(tr.lookup("I1", base)["file"], tr.PLAN)
            self.assertEqual(tr.lookup("N20", base)["probe"], "Q1")

    def test_b27_cost_from_raw_process_stats(self):
        # Counts from observed execution. Neither the implementation nor the
        # saved aggregate report supplies the expected extra allocation sizes.
        rows = self._raw_batch("b25", "integration")
        totals = {}
        for mode in ("original", "silent"):
            stats = [json.loads(v["stdout"])["stats"] for k,v in rows.items() if k.startswith(mode+"/")]
            self.assertEqual(len(stats), 10)
            sizes = [int(ev.split(":")[2]) for st in stats for ev in st["resource_events"]
                     if ev.startswith("allocate:")]
            self.assertEqual(len(sizes), sum(st["allocations"] for st in stats))
            self.assertTrue(all(st["live_bytes"] == st["live_buffers"] == 0 for st in stats))
            totals[mode] = (sum(st["steps"] for st in stats), len(sizes), sum(sizes),
                            max(st["peak_bytes"] for st in stats))
        self.assertEqual(totals, {"original": (24325, 41, 7024, 824), "silent": (297830, 995, 234440, 1536)})
        for key in rows:
            if not key.startswith("original/"):
                continue
            _, group, case = key.split("/")
            datum = {mode: json.loads(rows[f"{mode}/{group}/{case}"]["stdout"])
                     for mode in ("original", "silent", "trace")}
            before, after = datum["original"]["stats"], datum["silent"]["stats"]
            trace = datum["trace"]["output"]
            calls = sum(tag=="-9091" and trace[i+1]=="1" for i,tag in enumerate(trace))
            unit, triple = (1804, [392, 8, 512]) if group=="nested" else (845, [184, 16, 512])
            self.assertEqual(after["steps"] - before["steps"], unit * calls)
            def sizes_for(record):
                return [int(ev.split(":")[2]) for ev in record["resource_events"] if ev.startswith("allocate:")]
            self.assertEqual(sorted(sizes_for(after)), sorted(sizes_for(before) + triple*calls))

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
            for src in (*tr.input_files(), *tr.reference.SOURCES):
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

    def test_q1_is_a_precheck_only(self):
        self.assertEqual(tr.lookup("Q1")["precheck"], tr.Q1)
        self.assertEqual(tr.lookup("N20")["precheck"], tr.Q1)
        self.assertEqual(tr.lookup("N20")["status"], "OPEN")
        paths = (tr.Q1, *tr.probe_files(tr.Q1), "experiments/e1/v1/meter.py")
        raw = {p: (ROOT / p).read_bytes() for p in paths}
        tr.check_q1(raw)
        for p in paths[1:]:
            with self.subTest(path=p), self.assertRaisesRegex(ValueError, "Q1"):
                tr.check_q1({**raw, p: raw[p] + b" "})
        for field in ("formal_freeze", "real_time", "learning", "ccl_calls"):
            changed = dict(json.loads(raw[tr.Q1]), **{field: True})
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "Q1"):
                tr.check_q1({**raw, tr.Q1: json.dumps(changed).encode()})

    def test_q1_decisions_from_raw_receipts(self):
        # No import of the probe, its verifier or aggregate counts.
        src = ROOT / "docs/evidence/q1/public-01"
        rows = [json.loads(line) for line in (src / "events.jsonl").read_bytes().splitlines()]
        trials = {(key, delay, arrival, method): (acts, work["full"])
                  for tag, key, delay, arrival, method, acts, work in (r for r in rows if r[0] == "trial")}
        self.assertEqual(len(trials), 16 * 6 * 9)
        cases = {r[1]: r for r in rows if r[0] == "case"}
        self.assertEqual(len(cases), 16)
        both = {"1GX", "1UY", "1UU", "1YU", "1Tr", "1bU"}
        only_value = {"1UG", "1Uc", "1Zc"}
        for key, row in cases.items():
            history = key.split("/")[1]
            denied = history.endswith("D")
            reuse = history in both
            self.assertEqual(row[4], [denied or reuse or history in only_value, denied or reuse])
            for delay in (0, 1):
                for arrival in (0, 1, None):
                    acts, work = trials[key, delay, arrival, "watch"]
                    self.assertEqual((acts, work), trials[key, delay, arrival, "one"])
                    self.assertEqual(work, int(not denied and not reuse))
                    for purpose, valid, (tick, answer, ticket) in zip("VS", row[4], acts, strict=True):
                        if arrival is None:
                            self.assertEqual((tick, answer, ticket), (1, "wait", None))
                        else:
                            self.assertEqual(ticket, ["item", purpose, 2, 2, not denied])
                            self.assertEqual(tick, arrival if denied or reuse else max(arrival, delay))
                            self.assertEqual(answer, "deny" if denied else "use" if valid else "renew")
            if denied:
                twin = key[:-1] + "U"
                self.assertEqual(row[5], cases[twin][5])
                for delay in (0, 1):
                    self.assertEqual(trials[key, delay, None, "watch"], trials[twin, delay, None, "watch"])

    def test_live_isolated_build_and_history_are_separately_bound(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_live(raw)
        self.assertEqual(tr.lookup("N13")["live_core"],tr.LIVE)
        for p in ("runtime/interpreter.rs","runtime/bound_input.rs",tr.PRE_LIVE+"interpreter.rs.txt",
                  "启动初知.cmd","examples/chuzhi/live.cclng","docs/evidence/live/desk01.log"):
            with self.subTest(path=p), self.assertRaisesRegex(ValueError,"live core"):
                tr.check_live({**raw,p:raw[p]+b" "})
        for flag in ("rust_bootstrap","independent_build","build_python","runtime_python"):
            data=json.loads(raw[tr.LIVE])
            data[flag]=not data[flag]
            with self.subTest(flag=flag), self.assertRaisesRegex(ValueError,"live core"):
                tr.check_live({**raw,tr.LIVE:json.dumps(data).encode()})

    def test_prism_rejects_future_feedback_and_rehashed_margins(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        audit = tr.prism_audit
        audit.check(raw)
        idx = json.loads(raw[tr.PRISM])
        self.assertEqual(tr.lookup("N16")["prism"], tr.PRISM)
        for key, result in (("A", False), ("B", False), ("D", True)):
            self.assertIs(idx["results"][key]["passed"], result)
        path = audit.HERE+"v02/result.json"
        for pos in (1, 3):
            batch = json.loads(raw[path])
            c = batch["calls"]["A271"]
            first, tail = c["stdout"].split("\n", 1)
            fields = first.split()
            fields[pos] = str(int(fields[pos])+1)
            c["stdout"] = " ".join(fields)+"\n"+tail
            c["stdout_sha"] = audit.sha(c["stdout"].encode())
            blob = json.dumps(batch).encode()
            idx["sha256"][path] = tr.digest(blob)
            with self.assertRaisesRegex(ValueError, "prism trace A271"):
                audit.check({**raw, path:blob, tr.PRISM:json.dumps(idx).encode()})

    def test_duet_same_answer_different_support_and_competing_law(self):
        audit = tr.duet_audit
        data = json.loads((ROOT/audit.DATA/"inputs.json").read_bytes())["worlds"]
        book = audit.model(data["w0"],4)[0]
        self.assertEqual([r[17:19] for r in book[42:]],[[64,9],[251,9],[64,9],[64,9],[64,252],[251,10]])
        self.assertEqual([r[22] for r in book[42:]],[3,2,3,1,3,2])
        self.assertEqual([r[19] for r in book[42:]],[43,0,45,45,45,0])
        self.assertEqual(audit.retrospective(book)["weak_twin_misses"],[31,32,41,42])
        for name,ready in (("w0",48),("blank",10),("changed",0)):
            self.assertEqual(audit.score(audit.model(data[name],4)[0])["transfer"]["ready"],ready)

    def test_duet_witnesses_identify_actions_before_the_full_model(self):
        # Exhaust the 3 * 3**6 deterministic descriptions directly against raw
        # receipts. No use of the learner, world generator or audit partitioner.
        from itertools import combinations, product
        evidence = ROOT/"docs/evidence/duet"
        trials = json.loads((evidence/"v02/result.json").read_bytes())["states"]
        idx = json.loads((evidence/"index.json").read_bytes())
        laws = list(product(combinations((2,3,4),2),product(range(3),repeat=6)))
        def predict(row,pair,table):
            a,b = pair
            return table[3*int(row[a]<row[b])+row[11]-1]
        for name,case in idx["comparison"]["diagnostic"]["post_hoc"].items():
            book = [bytes.fromhex(s[4:]) for s in trials[name+"-4-48"]["book"]]
            for key,count in (("action_witness",9),("map_witness",1)):
                samples = [book[i-1] for i in case[key]]
                matching = [law for law in laws if all(predict(r,*law)==r[12] for r in samples)]
                self.assertEqual(len(matching),count)
                for row in book[18:42]:
                    self.assertEqual({predict(row,*law) for law in matching},{row[5:7].index(251)+1})

    def test_duet_checks_paid_measurements_and_revision_even_if_rehashed(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        audit = tr.duet_audit
        audit.check(raw)
        for key in ("N06","N07","N11","N13","N16","N17","N20","C1","L1","Q1"):
            self.assertEqual(tr.lookup(key)["duet"],tr.DUET)
        for n,tag,folder,seq,offset in (("v01","smoke-48","book",42,11),
                                        ("v02","w0-4-48","book",44,19),
                                        ("v02","w1-4-48","book",44,19),
                                        ("v02","w2-5-48","bill",20,12),
                                        ("v03","split-48","book",43,22)):
            path = audit.HERE+n+"/result.json"
            batch = json.loads(raw[path])
            rows = batch["states"][tag][folder]
            buf = bytearray.fromhex(rows[seq][4:])
            buf[offset] ^= 1
            rows[seq] = rows[seq][:4]+buf.hex().upper()
            blob = json.dumps(batch).encode()
            idx = json.loads(raw[tr.DUET])
            idx["sha256"][path] = tr.digest(blob)
            reason = "duet cold reproduction" if tag=="w0-4-48" else "duet replay"
            with self.subTest(tag=tag), self.assertRaisesRegex(ValueError,reason):
                audit.check({**raw,path:blob,tr.DUET:json.dumps(idx).encode()})
        idx = json.loads(raw[tr.DUET])
        idx["comparison"]["public"]["ordinal"]["totals"]["transfer"]["ready"] -= 1
        with self.assertRaisesRegex(ValueError,"duet analysis"):
            audit.check({**raw,tr.DUET:json.dumps(idx).encode()})

    def test_fetch_reconstructs_both_actors_and_counts_the_failed_run(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        audit = tr.fetch_audit
        audit.check(raw)
        for key in ("N01","N02","N06","N07","N11","N13","N14","N17","N19","N20","C1","I1","Q1","L1"):
            self.assertEqual(tr.lookup(key)["fetch"],tr.FETCH)
        for n,key in (("v01","branch-1-worker"),("v02","stop-retry-client"),("v03","early-retry-client"),
                      ("v03","resume-client"),("v04","same"),("v04","aligned"),("v05","cold-worker")):
            path = audit.HERE+n+"/result.json"
            r = json.loads(raw[path])
            c = r["calls"][key]
            c["stdout"] = "0 8\n" if c["stdout"]!="0 8\n" else "15 9 6\n"
            c["stdout_sha"] = audit.sha(c["stdout"].encode())
            c["size"] = len(c["stdout"])
            blob = json.dumps(r).encode()
            idx = json.loads(raw[tr.FETCH])
            idx["sha256"][path] = tr.digest(blob)
            with self.subTest(n=n,key=key), self.assertRaisesRegex(ValueError,"fetch wire"):
                audit.check({**raw,path:blob,tr.FETCH:json.dumps(idx).encode()})
        idx = json.loads(raw[tr.FETCH])
        idx["comparison"]["public"]["3"]["totals"]["net"] += 1
        with self.assertRaisesRegex(ValueError,"fetch analysis"):
            audit.check({**raw,tr.FETCH:json.dumps(idx).encode()})

    def test_fetch_checks_live_dependencies_before_spending_and_ingestion(self):
        tasks = json.loads((ROOT/"experiments/fetch/tasks.json").read_bytes())
        model = tr.fetch_audit.model
        d,_,s = model(tasks["branch"],1)
        self.assertEqual(s["issued"][:2],[[2,0,0],[3,1,0]])
        self.assertEqual(list(d["book/003"][9:11]),[1,2])
        self.assertEqual(list(d["book/004"][7:9]),[81,11])
        self.assertEqual(list(d["book/006"][7:10]),[81,13,1])
        self.assertEqual(list(d["book/008"][9:11]),[2,3])
        self.assertEqual(list(d["book/011"][9:11]),[3,0])
        early,late = (model(tasks[name],3)[0]["book/005"] for name in ("early","late"))
        self.assertEqual(early[:10],late[:10])
        self.assertEqual((early[10],early[15],late[10],late[15]),(0,1,1,2))

    def test_pivot_observes_authority_replay_and_dynamic_dependencies(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        audit = tr.pivot_audit
        audit.check(raw)
        for key in ("N01","N02","N06","N07","N11","N13","N14","N19","N20","C1","I1","Q1"):
            self.assertEqual(tr.lookup(key)["pivot"],tr.PIVOT)
        for n,key in (("v01","switch-full"),("v02","switch-11"),("v03","duplex"),("v04","retry"),
                      ("v05","fork-original"),("v05","aligned"),("v06","deep-review"),("v07","later")):
            path = audit.HERE+n+"/result.json"
            r = json.loads(raw[path])
            c = r["calls"][key]
            c["stdout"] = "0 8\n" if c["stdout"]!="0 8\n" else "16 7\n"
            c["stdout_sha"] = audit.sha(c["stdout"].encode())
            c["size"] = len(c["stdout"])
            blob = json.dumps(r).encode()
            idx = json.loads(raw[tr.PIVOT])
            idx["sha256"][path] = tr.digest(blob)
            with self.subTest(n=n,key=key), self.assertRaisesRegex(ValueError,"pivot wire"):
                audit.check({**raw,path:blob,tr.PIVOT:json.dumps(idx).encode()})
        path = audit.HERE+"v04/result.json"
        r = json.loads(raw[path])
        r["arrivals"][3][0] += 1
        blob = json.dumps(r).encode()
        idx = json.loads(raw[tr.PIVOT])
        idx["sha256"][path] = tr.digest(blob)
        with self.assertRaisesRegex(ValueError,"pivot turn"):
            audit.check({**raw,path:blob,tr.PIVOT:json.dumps(idx).encode()})
        idx = json.loads(raw[tr.PIVOT])
        idx["comparison"]["live"]["chain"]["work"]["pivot"] -= 1
        with self.assertRaisesRegex(ValueError,"pivot analysis"):
            audit.check({**raw,tr.PIVOT:json.dumps(idx).encode()})

    def test_pivot_matches_conditional_support_with_same_output(self):
        audit = tr.pivot_audit
        task = json.loads((ROOT/"experiments/pivot/tasks.json").read_bytes())["switch"]
        files,replies,n,work = audit.simulate(task,audit.requests(task))
        self.assertEqual((n,len(replies),work["pivot"]),(16,27,21))
        # Equal values, distinct read sets, only one follows the retraction.
        self.assertEqual(list(files["book/005"][6:]),[2,81,11,5])
        self.assertEqual(list(files["book/006"][6:]),[2,81,13,6])
        self.assertEqual(files["book/006"][6:],files["book/007"][6:])
        self.assertEqual(list(files["book/008"][6:]),[1,251,13,0])
        self.assertEqual(list(files["book/015"][6:]),[3,251,0,0])

    def test_ground_protects_live_history_release_and_recovery(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        audit = tr.ground_audit
        audit.check(raw)
        for key in ("N01","N06","N07","N11","N13","N14","N20","C1","Q1"):
            self.assertEqual(tr.lookup(key)["ground"],tr.GROUND)
        for n,key in (("v01","mixed"),("v02","evidence-0-inspect"),("v03","cycle"),
                      ("v03","alternate"),("v03","contrary"),("v04","resume-intake"),
                      ("v05","cold-2-inspect"),("v06","routes-4-direct"),("v07","hidden")):
            path = audit.HERE+n+"/result.json"
            r = json.loads(raw[path])
            c = r["calls"][key]
            c["stdout"] = "815\n" if c["stdout"]!="815\n" else "814\n0\n"
            c["stdout_sha"] = audit.sha(c["stdout"].encode())
            c["size"] = len(c["stdout"])
            blob = json.dumps(r).encode()
            idx = json.loads(raw[tr.GROUND])
            idx["sha256"][path] = tr.digest(blob)
            with self.subTest(n=n,key=key), self.assertRaisesRegex(ValueError,"ground wire"):
                audit.check({**raw,path:blob,tr.GROUND:json.dumps(idx).encode()})
        path = audit.HERE+"v03/result.json"
        r = json.loads(raw[path])
        r["states"]["hidden"] = r["states"]["stale"]
        blob = json.dumps(r).encode()
        idx = json.loads(raw[tr.GROUND])
        idx["sha256"][path] = tr.digest(blob)
        with self.assertRaisesRegex(ValueError,"ground (records|intervention)"):
            audit.check({**raw,path:blob,tr.GROUND:json.dumps(idx).encode()})
        idx = json.loads(raw[tr.GROUND])
        self.assertEqual(idx["comparison"]["exposure"]["paths_for_1320"],[[2,3,6,7]])
        idx["comparison"]["exposure"]["singleton_sequences"] = 0
        with self.assertRaisesRegex(ValueError,"ground analysis"):
            audit.check({**raw,tr.GROUND:json.dumps(idx).encode()})

    def test_shutter_reconstructs_private_and_visible_channels(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        audit = tr.shutter_audit
        audit.check(raw)
        for key in ("N07","N11","N13","N14","N20","C1","Q1"):
            self.assertEqual(tr.lookup(key)["shutter"],tr.SHUTTER)
        for n,key,field in (("v01","mixed","tape"),("v01","limited","permit"),
                            ("v01","roots-1","stdin"),("v01","observer-0","stdout"),
                            ("v01","limited-2","stdout"),("v02","index","stdin"),
                            ("v02","revoked","stdout"),("v03","roots-2","stdout")):
            path = audit.HERE+n+"/result.json"
            r = json.loads(raw[path])
            if field in ("tape","permit"):
                self.assertNotEqual(r["states"][key][field],r["states"]["roots"][field])
                r["states"][key][field] = r["states"]["roots"][field]
            else:
                c = r["calls"][key]
                c[field] += "0\n1\n"
                c[field+"_sha"] = audit.sha(c[field].encode())
                c["size"] = len(c["stdout"])
            idx = json.loads(raw[tr.SHUTTER])
            blob = json.dumps(r).encode()
            idx["sha256"][path] = tr.digest(blob)
            with self.subTest(n=n,key=key), self.assertRaisesRegex(ValueError,"shutter"):
                audit.check({**raw,path:blob,tr.SHUTTER:json.dumps(idx).encode()})
        idx = json.loads(raw[tr.SHUTTER])
        idx["comparison"]["outcomes"]["mixed"] = idx["comparison"]["outcomes"]["roots"]
        with self.assertRaisesRegex(ValueError,"shutter analysis"):
            audit.check({**raw,tr.SHUTTER:json.dumps(idx).encode()})

    def test_pairstep_separates_build_transition_observation_and_permission(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        audit = tr.pairstep_audit
        audit.check(raw)
        for k in ("N06","N07","N08","N11","N13","N20","C1","Q1"):
            self.assertEqual(tr.lookup(k)["pairstep"],tr.PAIRSTEP)
        for n,tag,field in (("v01","mirror","image"),("v01","equal","stdout"),
                            ("v01","truncated","stdout"),("v02","observer","stdout"),
                            ("v02","forget-state-b","stdout"),("v03","normal","model/001"),
                            ("v03","reverse","stdout"),("v03","limited","stdout"),
                            ("v03","misbound","stdout"),("v03","swap-audit","stdin"),
                            ("v04","public","stdout")):
            path = audit.HERE+n+"/result.json"
            r = json.loads(raw[path])
            if field in ("stdin","stdout"):
                c = r["calls"][tag]
                w = c[field].splitlines()
                i = 1 if tag=="equal" else -1
                w[i] = str(int(w[i])^1)
                c[field] = audit.lines(*w)
                c[field+"_sha"] = audit.sha(c[field].encode())
                c["size"] = len(c["stdout"])
            else:
                # 000 and 001 are distinct sources with identical reports.
                alternative = (r["states"]["roots"]["image"] if field=="image"
                               else r["states"][tag]["model/002"])
                self.assertNotEqual(r["states"][tag][field],alternative)
                r["states"][tag][field] = alternative
            idx = json.loads(raw[tr.PAIRSTEP])
            blob = json.dumps(r).encode()
            idx["sha256"][path] = tr.digest(blob)
            with self.subTest(n=n,tag=tag), self.assertRaisesRegex(ValueError,"pairstep"):
                audit.check({**raw,path:blob,tr.PAIRSTEP:json.dumps(idx).encode()})
        idx = json.loads(raw[tr.PAIRSTEP])
        idx["comparison"]["pairs"]["adapter"]["wrong_observations"] = 0
        with self.assertRaisesRegex(ValueError,"pairstep analysis"):
            audit.check({**raw,tr.PAIRSTEP:json.dumps(idx).encode()})

    def test_custody_reconstructs_decisions_and_keeps_counterexamples(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        audit = tr.custody_audit
        for key in ("N02","N07","N11","N13","N14","N20","C1","Q1"):
            self.assertEqual(tr.lookup(key)["custody"],tr.CUSTODY)
        audit.check(raw)
        for stage,key,field in (("b01","gate-build","exit"),("v01","old-uniform","stdout"),
                                ("v02","denied","policy"),("v03","blocked","stdout"),
                                ("v03","partial","done/000"),("v03","digits-1-001","image"),
                                ("v04","coherent","src/004"),("v04","synthetic","stdout"),
                                ("v05","coherent","stdout")):
            path = audit.HERE+stage+"/result.json"
            r = json.loads(raw[path])
            c = r["calls"][key]
            if field=="stdout":
                if key=="coherent":
                    c[field] = r["calls"]["checked"]["stdout"]
                else:
                    c[field] = audit.lines(761,1,1)
                c["stdout_sha"] = audit.sha(c["stdout"].encode())
                c["size"] = len(c["stdout"])
            elif field=="image":
                c[field] = r["calls"]["digits-1-000"]["image"]
            elif field=="exit":
                c[field] = 0
            else:
                r["states"][key][field] = r["states"][key]["bundle"]
            idx = json.loads(raw[tr.CUSTODY])
            blob = json.dumps(r).encode()
            idx["sha256"][path] = tr.digest(blob)
            with self.subTest(stage=stage,key=key), self.assertRaisesRegex(ValueError,"custody"):
                audit.check({**raw,path:blob,tr.CUSTODY:json.dumps(idx).encode()})
        idx = json.loads(raw[tr.CUSTODY])
        idx["comparison"]["challenges"]["coherent_wrong"] = 0
        with self.assertRaisesRegex(ValueError,"custody analysis"):
            audit.check({**raw,tr.CUSTODY:json.dumps(idx).encode()})

    def test_batchlink_reconstructs_custody_and_distinguishes_reuse(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        audit = tr.batchlink_audit
        for key in ("N02","N05","N11","N13","N19","N20","I1","Q1"):
            self.assertEqual(tr.lookup(key)["batchlink"],tr.BATCHLINK)
        audit.check(raw)
        for batch,key,field in (("v01","digits-0","bundle"),("v02","digits-1-001","image"),
                                ("v03","sum-1","stdout"),("v04","shared","stdout"),
                                ("v04","alias","reply"),("v04","edit","bundle"),
                                ("v05","digits-1-check","reply"),("v06","position","bundle")):
            path = audit.HERE+batch+"/result.json"
            r = json.loads(raw[path])
            if field=="stdout":
                c = r["calls"][key]
                if batch=="v03":
                    c["stdout"] = r["calls"]["sum-0"]["stdout"]
                else:
                    # Alter one class while preserving all five review summaries.
                    rows = c["stdout"].splitlines()
                    self.assertEqual(rows[6],"0")
                    rows[6] = "1"
                    c["stdout"] = audit.lines(*rows)
                c["stdout_sha"] = audit.sha(c["stdout"].encode())
                c["size"] = len(c["stdout"])
            elif field=="image":
                r["calls"][key][field] = r["calls"]["digits-1-000"]["image"]
            else:
                state = r["states"][key+"-after" if batch=="v01" else key]
                state[field] = state["order"]
            idx = json.loads(raw[tr.BATCHLINK])
            blob = json.dumps(r).encode()
            idx["sha256"][path] = tr.digest(blob)
            with self.subTest(batch=batch,key=key), self.assertRaisesRegex(ValueError,"batchlink"):
                audit.check({**raw,path:blob,tr.BATCHLINK:json.dumps(idx).encode()})
        idx = json.loads(raw[tr.BATCHLINK])
        idx["comparison"]["shared"]["inferred"] = 0
        with self.assertRaisesRegex(ValueError,"batchlink analysis"):
            audit.check({**raw,tr.BATCHLINK:json.dumps(idx).encode()})

    def test_rebind_separates_image_equivalence_from_edit_and_output(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        audit = tr.rebind_audit
        for goal in ("N05","N08","N11","N13","N19","N20","I1","Q1"):
            self.assertEqual(tr.lookup(goal)["rebind"],tr.REBIND)
        audit.check(raw)
        for batch,key,pos in (("v01","absent",0),("v02","sum",5),
                              ("v03","digits-cut",10),("v03","digits",26),
                              ("v04","digits-009",0),("v04","sum",62),
                              ("v05","digits-001",0)):
            path = audit.HERE+batch+"/result.json"
            r = json.loads(raw[path])
            c = r["calls"][key]
            if batch=="v01":
                c["exit"] = 0
            elif batch=="v05":
                c["image"] = r["images"]["lab"]
            else:
                fields = c["stdout"].splitlines()
                fields[pos] = str(int(fields[pos])+1)
                c["stdout"] = audit.lines(*fields)
                c["stdout_sha"] = audit.sha(c["stdout"].encode())
                c["size"] = len(c["stdout"])
            blob = json.dumps(r).encode()
            idx = json.loads(raw[tr.REBIND])
            idx["sha256"][path] = tr.digest(blob)
            with self.subTest(batch=batch,key=key), self.assertRaisesRegex(ValueError,"rebind"):
                audit.check({**raw,path:blob,tr.REBIND:json.dumps(idx).encode()})
        idx = json.loads(raw[tr.REBIND])
        idx["comparison"]["sum"]["reply"]["questions"]["any"][0] = 1
        with self.assertRaisesRegex(ValueError,"rebind analysis"):
            audit.check({**raw,tr.REBIND:json.dumps(idx).encode()})

    def test_crosscheck_retains_dissent_and_same_summary_counterexample(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        audit = tr.crosscheck_audit
        for goal in ("N06","N07","N08","N11","N13","N20","C1","Q1"):
            self.assertEqual(tr.lookup(goal)["crosscheck"],tr.CROSSCHECK)
        audit.check(raw)
        for batch,key,pos in (("v02","tail-1",0),("v03","tail-1",34),
                              ("v04","copies-2",-1),("v04","shared-2",-2),
                              ("v04","veto-4",-3),("v04","sameor-4",-2),
                              ("v05","substitute",-2),("v06","failed",0),
                              ("v07","single-before",0)):
            path = audit.HERE+batch+"/result.json"
            r = json.loads(raw[path])
            if batch=="v02":
                r["memos"][key] = r["memos"]["short-1"]
            elif batch=="v06":
                r["ok"] = True
            elif batch=="v07":
                del r["states"][key]["memo"]
            else:
                c = r["calls"][key]
                fields = c["stdout"].splitlines()
                fields[pos] = str(int(fields[pos])+1)
                c["stdout"] = audit.lines(*fields)
                c["stdout_sha"] = audit.sha(c["stdout"].encode())
                c["size"] = len(c["stdout"])
            blob = json.dumps(r).encode()
            idx = json.loads(raw[tr.CROSSCHECK])
            idx["sha256"][path] = tr.digest(blob)
            with self.subTest(key=key), self.assertRaisesRegex(ValueError,"crosscheck"):
                audit.check({**raw,path:blob,tr.CROSSCHECK:json.dumps(idx).encode()})
        idx = json.loads(raw[tr.CROSSCHECK])
        idx["comparison"]["feedback"]["roots"]["wrong"] = 0
        with self.assertRaisesRegex(ValueError,"crosscheck analysis"):
            audit.check({**raw,tr.CROSSCHECK:json.dumps(idx).encode()})

    def test_footprint_distinguishes_hidden_support_and_preserves_wrong_reply(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        audit = tr.footprint_audit
        for goal in ("N06","N07","N13","N20","C1","Q1"):
            self.assertEqual(tr.lookup(goal)["footprint"],tr.FOOTPRINT)
        audit.check(raw)
        for batch,key,pos in (("b01","failed",0),("v01","backup-2",0),("v02","jump-2",5),
                              ("v02","second-4",8),("v02","backup-1",12),("v02","short-6",15),
                              ("v03","stale",-3),("v03","wrong",-2),("v03","tail",47),
                              ("v04","reroute/after",0)):
            path = audit.HERE+batch+"/result.json"
            r = json.loads(raw[path])
            if batch=="b01":
                r["ok"] = True
            elif batch=="v01":
                r["records"][key] = r["records"]["single-2"]
            elif batch=="v04":
                del r["states"][key+"-before"]["record"]
            else:
                c = r["calls"][key]
                fields = c["stdout"].splitlines()
                fields[pos] = str(int(fields[pos])+1)
                c["stdout"] = audit.lines(*fields)
                c["stdout_sha"] = audit.sha(c["stdout"].encode())
                c["size"] = len(c["stdout"])
            blob = json.dumps(r).encode()
            idx = json.loads(raw[tr.FOOTPRINT])
            idx["sha256"][path] = tr.digest(blob)
            with self.subTest(key=key), self.assertRaisesRegex(ValueError,"footprint"):
                audit.check({**raw,path:blob,tr.FOOTPRINT:json.dumps(idx).encode()})
        idx = json.loads(raw[tr.FOOTPRINT])
        idx["comparison"]["followup"]["incorrect"] = 0
        with self.assertRaisesRegex(ValueError,"footprint analysis"):
            audit.check({**raw,tr.FOOTPRINT:json.dumps(idx).encode()})

    def test_firstcut_rederives_local_probes_history_and_cost(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        for goal in ("N07","N08","N11","N13","N19","N20","C1"):
            self.assertEqual(tr.lookup(goal)["firstcut"],tr.FIRSTCUT)
        audit = tr.firstcut_audit
        audit.check(raw)
        for n,tag,field in (("v01","meter-2",8),("v02","site5-2",32),("v02","site9-3",-2),
                            ("v03","link",None),("v04","jump-2",-2),("v04","link-2",-1),
                            ("v05","scope-3",0),("v05","blind-2",-2),("v06","trail",None)):
            path = audit.HERE+n+"/result.json"
            r = json.loads(raw[path])
            if n=="v03":
                r["tapes"][tag] = r["tapes"]["past5"]
            elif n=="v06":
                del r["states"]["trail-before"]["gold"]
            else:
                c = r["calls"][tag]
                fields = c["stdout"].splitlines()
                fields[field] = str(int(fields[field])+1)
                c["stdout"] = audit.lines(*fields)
                c["stdout_sha"] = audit.sha(c["stdout"].encode())
                c["size"] = len(c["stdout"])
            revised = json.dumps(r).encode()
            idx = json.loads(raw[tr.FIRSTCUT])
            idx["sha256"][path] = tr.digest(revised)
            with self.subTest(tag=tag), self.assertRaisesRegex(ValueError,"firstcut"):
                audit.check({**raw,path:revised,tr.FIRSTCUT:json.dumps(idx).encode()})
        idx = json.loads(raw[tr.FIRSTCUT])
        idx["comparison"]["layout"]["adaptive"]["recovered"] = 1
        with self.assertRaisesRegex(ValueError,"firstcut analysis"):
            audit.check({**raw,tr.FIRSTCUT:json.dumps(idx).encode()})

    def test_triage_replays_both_domains_and_distrusts_shared_evidence(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        for goal in ("N07","N08","N13","N20","C1"):
            self.assertEqual(tr.lookup(goal)["triage"],tr.TRIAGE)
        audit = tr.triage_audit
        audit.check(raw)
        for name,case in (("v01","failure"),("v02","witness"),("v03","span"),
                          ("v03","mirror"),("v04","reroute"),("v05","missing"),
                          ("v05","blocked"),("v05","silent"),("v06","cold")):
            path = audit.HERE+name+"/result.json"
            r = json.loads(raw[path])
            if case=="failure":
                r["ok"] = True
            elif case=="witness":
                r["gold"][1] = r["gold"][0]
            elif case=="mirror":
                r["states"]["unit7-r1"] = r["states"]["unit7-r0"]
            elif case=="cold":
                r["states"]["trail-after"].pop("copy/000")
            else:
                tag,index = {"span":("unit12-r0-3",25),"reroute":("trail0-2",-1),
                             "missing":("missing-2",150),"blocked":("blocked-4",148),
                             "silent":("silent-2",7)}[case]
                c = r["calls"][tag]
                fields = c["stdout"].splitlines()
                fields[index] = str(int(fields[index])+1)
                c["stdout"] = audit.lines(*fields)
                c["stdout_sha"] = audit.sha(c["stdout"].encode())
                c["size"] = len(c["stdout"])
            revised = json.dumps(r).encode()
            idx = json.loads(raw[tr.TRIAGE])
            idx["sha256"][path] = tr.digest(revised)
            with self.subTest(case=case), self.assertRaisesRegex(ValueError,"triage"):
                audit.check({**raw,path:revised,tr.TRIAGE:json.dumps(idx).encode()})
        idx = json.loads(raw[tr.TRIAGE])
        self.assertEqual(idx["usage"]["calls"],198)
        self.assertEqual(idx["comparison"]["posthoc_build"]["best_fixed_pair_per_group"],20)
        idx["comparison"]["trail"]["3"]["restored"] = 8
        with self.assertRaisesRegex(ValueError,"triage analysis"):
            audit.check({**raw,tr.TRIAGE:json.dumps(idx).encode()})

    def test_splice_separates_edit_projection_and_dependencies(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        for goal in ("N05","N11","N13","N14","N20"):
            self.assertEqual(tr.lookup(goal)["splice"],tr.SPLICE)
        audit = tr.splice_audit
        audit.check(raw)
        for run,case in (("v01","self"),("v01","edit"),("v02","projection"),
                         ("v03","late"),("v03","parent"),("v04","stock"),
                         ("v05","cold"),("v06","shared"),("v07","sibling")):
            key = audit.HERE+run+"/result.json"
            r = json.loads(raw[key])
            states = r["states"]
            if case=="self":
                r["products"]["4"] = r["products"]["3"]
            elif case=="edit":
                r["deltas"]["author"] = r["deltas"]["copy3"]
            elif case=="projection":
                c = r["calls"]["projection2"]
                c["stdout"] = audit.lines(682,2,11,1,1,1631,1631,22016)
                c["stdout_sha"] = audit.sha(c["stdout"].encode())
            elif case=="late":
                states["late"].pop("built")
            elif case=="parent":
                states["bothWrong-before"]["unit/003"] = states["reserved"]["unit/003"]
            elif case=="stock":
                states["newLive"]["linked.exe"] = states["live"]["linked.exe"]
            elif case=="cold":
                r["files"].pop("proof")
            elif case=="shared":
                r["products"]["sibling"] = r["products"]["clean"]
            else:
                r["calls"]["sibling-both"] = r["calls"]["clean-both"]
            revised = json.dumps(r).encode()
            idx = json.loads(raw[tr.SPLICE])
            idx["sha256"][key] = tr.digest(revised)
            idx["usage"] = audit.costs({n:json.loads(raw[audit.HERE+n+"/result.json"])
                                        if n!=run else r for n in audit.RUNS})
            with self.subTest(case=case), self.assertRaisesRegex(ValueError,"splice"):
                audit.check({**raw,key:revised,tr.SPLICE:json.dumps(idx).encode()})

    def test_latch_separates_source_image_receipt_and_authority(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        self.assertEqual(tr.lookup("N13")["latch"],tr.LATCH)
        audit = tr.latch_audit
        audit.check(raw)
        for run,case in (("v01","build"),("v01","history"),("v01","reader"),
                         ("v02","late"),("v02","blind"),("v03","shell"),
                         ("v04","lost"),("v04","phantom"),("v04","revoked")):
            key = audit.HERE+run+"/result.json"
            r = json.loads(raw[key])
            states = r["states"]
            if case=="build":
                r["product3"] = r["product1"]
            elif case=="history":
                buf = bytearray(base64.b64decode(r["ref1"]))
                buf[-1] ^= 1
                r["ref1"] = base64.b64encode(buf).decode()
            elif case=="reader":
                r["calls"]["inspect1"]["image"] = r["images"]["issue"]
            elif case=="late":
                states["swap-before"] = states["swap-ok"]
            elif case=="blind":
                states["blind"]["archive"] = states["changed"]["archive"]
            elif case=="shell":
                r["denied"]["stdout"] = r["allowed"]["stdout"]
            elif case=="lost":
                r["calls"]["cut11"]["closed"] = False
            elif case=="phantom":
                states["cut9"]["built"] = states["cut11"]["built"]
            else:
                c = r["calls"]["noReissue"]
                c["stdout"] = audit.outcome(1,10,7615,7615,48640)
                c["stdout_sha"] = audit.sha(c["stdout"].encode())
                c["size"] = len(c["stdout"])
            revised = json.dumps(r).encode()
            idx = json.loads(raw[tr.LATCH])
            idx["sha256"][key] = tr.digest(revised)
            with self.subTest(case=case), self.assertRaisesRegex(ValueError,"latch"):
                audit.check({**raw,key:revised,tr.LATCH:json.dumps(idx).encode()})

    def test_proofpath_rechecks_bytes_scope_and_witness(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        self.assertEqual(tr.lookup("N07")["proofpath"], tr.PROOFPATH)
        a = tr.proofpath_audit
        a.check(raw)
        for run,case in (("v04","same-value"),("v03","publish"),("v06","cut"),
                         ("v07","payload"),("v08","pipe"),("v10","receipt"),("v11","build")):
            name = a.HERE+run+"/result.json"
            r = json.loads(raw[name])
            if case=="same-value":
                # The original path is still optimal by cost, but this root is excluded.
                files = r["mode3"]
                row = a.words(bytes.fromhex(files["draft/001"]))
                row[-3:-1] = [0,1]
                files["draft/001"] = a.pack(a.sealed(row[:-1])).hex()
                r["states"]["mode3-agent"]["draft/001"] = a.sha(bytes.fromhex(files["draft/001"]))
            elif case=="publish":
                r["rights"]["end/003"] = r["rights"]["end/000"]
            elif case=="cut":
                r["calls"]["stopped"]["alive"] = False
            elif case=="payload":
                r["block3-packed"]["packed/002"] = r["block3-packed"]["packed/000"]
            elif case=="pipe":
                r["pipe"]["stdout"] = r["pipe"]["stdout"].splitlines(True)[-1]
            elif case=="receipt":
                c = r["calls"]["replaced"]
                c["stdout"] = "666 123 7615\n"
                c["size"] = len(c["stdout"])
                c["stdout_sha"] = a.sha(c["stdout"].encode())
            else:
                r["images"]["live"] = r["images"]["recover"]
            revised = json.dumps(r).encode()
            idx = json.loads(raw[tr.PROOFPATH])
            idx["sha256"][name] = tr.digest(revised)
            with self.subTest(case=case), self.assertRaisesRegex(ValueError,"proofpath"):
                a.check({**raw,name:revised,tr.PROOFPATH:json.dumps(idx).encode()})

    def test_weave_sufficient_operands_and_release_order(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        self.assertEqual(tr.lookup("N07")["weave"], tr.WEAVE)
        tr.weave_audit.check(raw)
        job = (30,1,2,1)
        for left in (None,*range(10)):
            for right in (None,*range(10)):
                obs = {i:v for i,v in enumerate((left,right),1) if v is not None}
                result,proof = tr.weave_audit.solution(job,obs)
                if 0 in obs.values():
                    self.assertEqual((result,proof),(30,{1 if left==0 else 2}))
                elif len(obs)==2:
                    self.assertEqual((result,proof),(30+left*right,{1,2}))
                else:
                    self.assertEqual((result,proof),(-1,set()))
        for run,path,bad in (
            ("v01", ("calls","static-agent","stdin"), "1\n"),
            ("v01", ("proof","done/004"), "00"),
            ("v01", ("tight","ask/002"), "00"),
            ("v02", ("ok",), True),
            ("v03", ("conflict","loss/001"), "00"),
            ("v03", ("late","end/002"), "00"),
            ("v03", ("calls","late","stdout"), "653 1 5 1 4 1 0 1\n"),
            ("v04", ("calls","stopped","alive"), False),
            ("v04", ("states","duplicate","bill/000"), "0"*64),
            ("v04", ("calls","graft","exit"), 0),
            ("v05", ("later-loss","done/004"), "00"),
            ("v05", ("failure",), ""),
            ("v06", ("calls","first-meter","stdin"), "0\n"),
            ("v07", ("images","agent"), "0"*64),
            ("v07", ("pipe","stdout"), "653 1 5 1 4 0 1 1\n"),
        ):
            name = f"docs/evidence/weave/{run}/result.json"
            data = obj = json.loads(raw[name])
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = bad
            if path[0]=="calls" and path[-1] in ("stdout","stdin"):
                obj[path[-1]+"_sha"] = tr.digest(bad.encode()).upper()
                if path[-1]=="stdout":
                    obj["size"] = len(bad)
            revised = json.dumps(data).encode()
            idx = json.loads(raw[tr.WEAVE])
            idx["sha256"][name] = tr.digest(revised)
            with self.subTest(path=path), self.assertRaisesRegex(ValueError,"weave"):
                tr.weave_audit.check({**raw, name:revised, tr.WEAVE:json.dumps(idx).encode()})

    def test_stride_does_not_trust_an_updated_digest(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        self.assertEqual(tr.lookup("N11")["stride"], tr.STRIDE)
        tr.stride_audit.check(raw)
        for run, path, bad in (
            ("v01", ("ok",), True),
            ("v02", ("normal","end/000"), "00"),
            ("v02", ("calls","bill3","stdin"), "-1 3\n"),
            ("v02", ("full","w/012"), "00"),
            ("v03", ("calls","denied-agent","stdout"), "0\n"),
            ("v03", ("states","forged","w/002"), "0"*64),
            ("v04", ("calls","empty","exit"), 0),
            ("v05", ("calls","stopped","alive"), False),
            ("v05", ("calls","recovered-meter","stdin"), "-1\n"),
            ("v05", ("reject-swapped","end/000"), "00"),
            ("v05", ("states","rollback","permit"), "0"*64),
            ("v06", ("images","judge"), "0"*64),
            ("v06", ("pipe","stdout"), "643 1\n"),
            ("v07", ("differY","w/005"), "00"),
        ):
            name = f"docs/evidence/stride/{run}/result.json"
            data = obj = json.loads(raw[name])
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = bad
            if path[0] == "calls" and path[-1] in ("stdout","stdin"):
                obj[path[-1]+"_sha"] = tr.digest(bad.encode()).upper()
                if path[-1] == "stdout":
                    obj["size"] = len(bad)
            revised = json.dumps(data).encode()
            idx = json.loads(raw[tr.STRIDE])
            idx["sha256"][name] = tr.digest(revised)
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "stride"):
                tr.stride_audit.check({**raw, name:revised, tr.STRIDE:json.dumps(idx).encode()})

    def test_tally_charge_review_and_cold_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.tally_audit.check(raw)
        self.assertEqual(tr.lookup("N06")["tally"], tr.TALLY)
        for run, path, bad in (
            ("v01", ("calls","staleView","stdout"), "0\n"),
            ("v02", ("calls","swappedBill","exit"), 0),
            ("v03", ("ok",), True),
            ("v03", ("calls","crossed","stdout"), "1 6\n"),
            ("v05", ("calls","crossed","stdin"), "8 1\n"),
            ("v05", ("states","mismatch","end/000"), "0"*64),
            ("v06", ("calls","lost","closedReader"), False),
            ("v06", ("calls","approved","killedWhileBlocked"), False),
            ("v06", ("complete","anchor"), "00"),
            ("v06", ("complete","w/003"), "FF"*56),
            ("v06", ("states","duplicate","bill/001"), "0"*64),
            ("v06", ("images","meter"), "0"*64),
            ("v07", ("calls","late","exit"), 0),
            ("v07", ("calls","restart","stdout"), "1 7\n"),
        ):
            name = f"docs/evidence/tally/{run}/result.json"
            data = obj = json.loads(raw[name])
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = bad
            if path[-1] in ("stdout","stdin"):
                obj[path[-1]+"_sha"] = tr.digest(bad.encode()).upper()
                if path[-1] == "stdout":
                    obj["size"] = len(bad)
            revised = json.dumps(data).encode()
            idx = json.loads(raw[tr.TALLY])
            idx["sha256"][name] = tr.digest(revised)
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "tally"):
                tr.tally_audit.check({**raw, name:revised, tr.TALLY:json.dumps(idx).encode()})

    def test_pulse_checks_live_order_and_independent_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.pulse_audit.check(raw)
        self.assertEqual(tr.lookup("N13")["pulse"], tr.PULSE)
        for run, path, bad in (
            ("b02", ("ok",), True),
            ("v02", ("calls","s5","stdout"), "1\n"),
            ("v02", ("calls","reverse","stdin"), "5 0\n"),
            ("v02", ("calls","fork","exit"), 0),
            ("v02", ("calls","kill","visible_before_eof"), False),
            ("v03", ("watchProject","c"), "0"*64),
            ("v04", ("full","240"), "0"*64),
            ("v05", ("calls","interactive","marks",0,"in_bytes"), 999),
            ("v05", ("calls","wrongToken","exit"), 0),
            ("v05", ("calls","stop","records","003"), "0"*64),
            ("v06", ("raw","003"), "00"*56),
            ("v06", ("dialog",), "0"*64),
        ):
            name = f"docs/evidence/pulse/{run}/result.json"
            data = obj = json.loads(raw[name])
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = bad
            if path[-1] == "stdout":
                obj["stdout_sha"] = tr.digest(bad.encode()).upper()
                obj["size"] = len(bad)
            if path[-1] == "stdin":
                obj["stdin_sha"] = tr.digest(bad.encode()).upper()
            revised = json.dumps(data).encode()
            idx = json.loads(raw[tr.PULSE])
            idx["sha256"][name] = tr.digest(revised)
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "pulse"):
                tr.pulse_audit.check({**raw, name:revised, tr.PULSE:json.dumps(idx).encode()})

    def test_station_requires_parent_identity_and_preserves_limits(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_station(raw)
        self.assertEqual(tr.lookup("N13")["station"], tr.STATION)
        for run, path, bad in (
            ("b02", ("calls","build","exit"), 0),
            ("v03", ("calls","foreign","exit"), 0),
            ("v03", ("revised","009"), "0"*64),
            ("v03", ("new","keep.exe"), "0"*64),
            ("v04", ("calls","noBuild","exit"), 0),
            ("v04", ("calls","extra","exit"), 2),
            ("v04", ("reads","ready","after","bin/ready"), "0"*64),
            ("v05", ("second","audit.exe"), "0"*64),
            ("v05", ("calls","result","output"), "4\n"),
        ):
            name = f"docs/evidence/station/{run}/result.json"
            data = obj = json.loads(raw[name])
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = bad
            if path[-1]=="output":
                obj["stdout_sha"] = tr.digest(bad.encode()).upper()
            updated = json.dumps(data).encode()
            idx = json.loads(raw[tr.STATION])
            idx["sha256"][name] = tr.digest(updated)
            with self.subTest(path=path), self.assertRaisesRegex(ValueError,"station"):
                tr.check_station({**raw,tr.STATION:json.dumps(idx).encode(),name:updated})

    def test_bindkit_roles_and_independent_anchor(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_bindkit(raw)
        self.assertEqual(tr.lookup("C1")["bound_compiler"], tr.BINDKIT)
        for run, path, bad in (
            ("v03", ("calls","readonly306","exit"), 0),
            ("v03", ("calls","missing-product","exit"), 0),
            ("v05", ("calls","extendBoth","reply"), "1\n3\n2\n2\n1\n2\n1\n1\n"),
            ("v05", ("calls","blind","reply"), "3\n1\n2\n1\n3\n0\n1\n0\n"),
            ("v05", ("cases","forkBoth","after","w/002"), "0"*64),
            ("v05", ("anchors","reopened"), ""),
            ("v06", ("sources","tool.exe"), "0"*64),
        ):
            name = f"docs/evidence/bindkit/{run}/result.json"
            data = obj = json.loads(raw[name])
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = bad
            if path[-1]=="reply":
                obj["stdout_sha"] = tr.digest(bad.encode()).upper()
            updated = json.dumps(data).encode()
            idx = json.loads(raw[tr.BINDKIT])
            idx["sha256"][name] = tr.digest(updated)
            with self.subTest(path=path), self.assertRaisesRegex(ValueError,"bindkit"):
                tr.check_bindkit({**raw,tr.BINDKIT:json.dumps(idx).encode(),name:updated})

    def test_witness_keeps_both_sided_rollback_blind_spot(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_witness(raw)
        self.assertEqual(tr.lookup("C1")["recovery_observer"], tr.WITNESS)
        for path, bad in (
            (("calls","bothold","stdout"), "2\n6\n2\n3\n"),
            (("calls","truncated","stdout"), "0\n2\n2\n0\n"),
            (("calls","write","exit"), 0),
            (("cases","extra","after","t/p/001"), "0"*64),
            (("cases","image-15","before","t/compile.exe"), "0"*64),
        ):
            name = "docs/evidence/witness/v03/result.json"
            data = obj = json.loads(raw[name])
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = bad
            if path[-1]=="stdout":
                obj["stdout_sha"] = tr.digest(bad.encode()).upper()
            updated = json.dumps(data).encode()
            idx = json.loads(raw[tr.WITNESS])
            idx["sha256"][name] = tr.digest(updated)
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "witness"):
                tr.check_witness({**raw,tr.WITNESS:json.dumps(idx).encode(),name:updated})

    def test_root_rejects_hidden_dependencies_and_misattributed_effects(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_boot_root(raw)
        self.assertEqual(tr.lookup("N15")["bootstrap_root"], tr.BOOT_ROOT)
        for run, path, bad in (
            ("b01", ("calls","bridge","stdin_sha"), "0"*64),
            ("b01", ("calls","s0","stdout_sha"), "0"*64),
            ("v01", ("initial","start.exe"), "0"*64),
            ("v01", ("second","compile.exe"), "0"*64),
            ("v01", ("alternate","keep.exe"), "0"*64),
            ("v01", ("stopped","early","compile.exe"), "0"*64),
            ("v01", ("negative","occupied","after","mirror.exe"), "0"*64),
            ("v01", ("calls","read","exit"), 0),
            ("v02", ("final","lift.exe"), "0"*64),
            ("v02", ("calls","reference","stdout_sha"), "0"*64),
            ("v02", ("calls","old-on-new","exit"), 0),
            ("v02", ("inputs","new/base.exe"), "0"*64),
        ):
            name = f"docs/evidence/root/{run}/result.json"
            trial = obj = json.loads(raw[name])
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = bad
            altered = json.dumps(trial).encode()
            idx = json.loads(raw[tr.BOOT_ROOT])
            idx["sha256"][name] = tr.digest(altered)
            with self.subTest(path=path), self.assertRaisesRegex(ValueError, "boot root"):
                tr.check_boot_root({**raw,tr.BOOT_ROOT:json.dumps(idx).encode(),name:altered})

    def test_suite_requires_native_rebuild_and_scoped_rows(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_suite(raw)
        self.assertEqual(tr.lookup("C1")["standalone_core"], tr.SUITE)
        for run, part, key, bad in (
            ("v02","committed","006",base64.b64encode(bytes(184)).decode()),
            ("v02","final","p/003","0"*64),
            ("v03","new_compiler","sha","0"*64),
            ("v03","only","external.exe","0"*64),
            ("v04","input","packed","0"*64),
            ("v05","generated","size",75263),
            ("v05","control","source","0"*64),
        ):
            name = f"docs/evidence/suite/{run}/result.json"
            trial = json.loads(raw[name])
            trial[part][key] = bad
            altered = json.dumps(trial).encode()
            idx = json.loads(raw[tr.SUITE])
            idx["sha256"][name] = tr.digest(altered)
            with self.subTest(key=key), self.assertRaisesRegex(ValueError, "suite"):
                tr.check_suite({**raw,tr.SUITE:json.dumps(idx).encode(),name:altered})

    def test_turn_confirmation_scope_and_invalid_bytes(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_turn(raw)
        self.assertEqual(tr.lookup("N13")["stream_core"], tr.TURN)
        name = "docs/evidence/turn/t03/result.json"
        for group, i in (("first",5), ("bytes",3), ("scope",24)):
            trial = json.loads(raw[name])
            trial["dialogues"][group]["steps"][i]["reply"] = "已修改 X甲X|Y乙X"
            altered = json.dumps(trial).encode()
            idx = json.loads(raw[tr.TURN])
            idx["sha256"][name] = tr.digest(altered)
            with self.subTest(group=group), self.assertRaisesRegex(ValueError, "turn"):
                tr.check_turn({**raw,tr.TURN:json.dumps(idx).encode(),name:altered})

    def test_direct_rechecks_bootstrap_records_and_known_limits(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_direct(raw)
        self.assertEqual(tr.lookup("N13")["direct_core"], tr.DIRECT)
        for run, path, bad in (
            ("b02", ("products","build.exe","sha"), "0"*64),
            ("v01", ("calls","rollback-write","stdout"), "1\n1\n11\n"),
            ("v01", ("rows","2"), base64.b64encode(bytes(56)).decode()),
            ("v05", ("calls","build-fuel","stdout_sha"), "0"*64),
            ("v06", ("calls","broken-pipe","exit"), 0),
            ("v02", ("ok",), True),
        ):
            name = f"docs/evidence/direct/{run}/result.json"
            data = obj = json.loads(raw[name])
            for key in path[:-1]:
                obj = obj[key]
            obj[path[-1]] = bad
            altered = json.dumps(data).encode()
            idx = json.loads(raw[tr.DIRECT])
            idx["sha256"][name] = tr.digest(altered)
            with self.subTest(field=path), self.assertRaisesRegex(ValueError, "direct"):
                tr.check_direct({**raw, tr.DIRECT:json.dumps(idx).encode(), name:altered})

    def test_cell_physical_prefix_and_negative_result_survive_reindexing(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_cell(raw)
        self.assertEqual(tr.lookup("C1")["conditional_session"],tr.CELL)
        for path,field in (("result","rollback_detected"),("frames","world/v2/head.ints"),
                           ("result","writer-b")):
            name = "docs/evidence/cell/t02/"+path+".json"
            log = json.loads(raw[name])
            if field == "writer-b":
                log["calls"][field]["exit"] = 0
            elif path == "frames":
                log[field] = log["world/v1/head.ints"]
            else:
                log[field] = True
            altered = json.dumps(log).encode()
            idx = json.loads(raw[tr.CELL])
            idx["sha256"][name] = tr.digest(altered)
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,"cell"):
                tr.check_cell({**raw,tr.CELL:json.dumps(idx).encode(),name:altered})

    def test_forge_checks_native_generations_and_does_not_promote_scope(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_forge(raw)
        self.assertEqual(tr.lookup("N13")["native_core"],tr.FORGE)
        for key in ("full_self_hosted","default_switched","autonomous_discovery","stage_zero_cpp"):
            idx = json.loads(raw[tr.FORGE])
            idx[key] = not idx[key]
            with self.subTest(key=key), self.assertRaisesRegex(ValueError,"forge"):
                tr.check_forge({**raw,tr.FORGE:json.dumps(idx).encode()})
        for path in ("forge/compiler.cclng","forge/inspect.cclng","docs/evidence/forge/r02/alias.json"):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError,"forge"):
                tr.check_forge({**raw,path:raw[path]+b" "})
        path = "docs/evidence/forge/a02/result.json"
        audit = json.loads(raw[path])
        audit["controls"]["different-fuel"]["response"]["exit"] = 2
        fake = json.dumps(audit).encode()
        idx = json.loads(raw[tr.FORGE])
        idx["sha256"][path] = tr.digest(fake)
        with self.assertRaisesRegex(ValueError,"forge layout"):
            tr.check_forge({**raw,tr.FORGE:json.dumps(idx).encode(),path:fake})

    def test_seed_rebuild_does_not_upgrade_the_bootstrap_claim(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_seed(raw)
        self.assertEqual(tr.lookup("N13")["seed_core"], tr.SEED)
        for p in ("seed/layout.cclng","seed/build.ps1","seed/main.cpp","tools/core.ps1",
                  tr.PRE_SEED+"启动初知.cmd.txt","docs/evidence/seed/clean01.log"):
            with self.subTest(path=p), self.assertRaisesRegex(ValueError,"seed"):
                tr.check_seed({**raw,p:raw[p]+b" "})
        for flag in ("cpp_seed","self_hosted","build_rust","runtime_python","formal_freeze"):
            idx = json.loads(raw[tr.SEED])
            idx[flag] = not idx[flag]
            with self.subTest(flag=flag), self.assertRaisesRegex(ValueError,"seed"):
                tr.check_seed({**raw,tr.SEED:json.dumps(idx).encode()})
        # Even perfectly matching errors do not count as successful compilation.
        p = "docs/evidence/seed/diff05.json"
        data = json.loads(raw[p])
        data["rows"][0]["prior"] = data["rows"][0]["candidate"] = "reject:E_CLI"
        fake = json.dumps(data).encode()
        idx = json.loads(raw[tr.SEED])
        idx["sha256"][p] = tr.digest(fake)
        with self.assertRaisesRegex(ValueError, "seed comparison"):
            tr.check_seed({**raw,tr.SEED:json.dumps(idx).encode(),p:fake})

    def test_relay_has_a_rust_seed_and_no_formal_acceptance(self):
        raw = {p:(ROOT / p).read_bytes() for p in tr.input_files()}
        tr.check_relay(raw)
        self.assertEqual(tr.lookup("N13")["runtime_probe"],tr.RELAY)
        self.assertEqual(tr.lookup("L1")["runtime_probe"],tr.RELAY)
        for field in ("rust_bootstrap","independent_build","autonomous_discovery","formal_freeze"):
            idx = json.loads(raw[tr.RELAY])
            idx[field] = not idx[field]
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,"relay"):
                tr.check_relay({**raw,tr.RELAY:json.dumps(idx).encode()})
        for p in ("examples/relay/main.cclng","docs/evidence/relay/pre-01/snapshot.json",
                  "docs/evidence/relay/direct-01/3.ints","docs/evidence/relay/public-01/calls.jsonl"):
            with self.subTest(file=p), self.assertRaisesRegex(ValueError,"relay"):
                tr.check_relay({**raw,p:raw[p]+b" "})

    def test_relay_direct_receipts_and_silent_failures(self):
        base = ROOT / "docs/evidence/relay"
        records = {r["key"]:r for r in map(json.loads,(base/"pre-02/calls.jsonl").read_bytes().splitlines())}
        previous = (ROOT/"examples/relay/start.ints").read_bytes()
        for j in range(4):
            r = records[f"resume{j}"]
            self.assertEqual(base64.b64decode(r["input"]),previous)
            previous = (base/f"direct-01/{j+1}.ints").read_bytes()
            self.assertEqual(base64.b64decode(r["out"]),previous)
        self.assertEqual(previous,base64.b64decode(records["continuous"]["out"]))
        self.assertEqual(previous,base64.b64decode(records["repeat"]["out"]))
        error = json.loads((base/"pre-01/calls.jsonl").read_bytes())
        self.assertIn(b"E_NAME",base64.b64decode(error["err"]))
        verify = subprocess.run([sys.executable,"-B",str(ROOT/"experiments/relay/audit.py")],
                                capture_output=True,check=True,timeout=20)
        self.assertIn(b"'hidden_wrong': 24",verify.stdout)

    def test_reuse_scope_and_sources(self):
        self.assertEqual(tr.lookup("I1")["shared_probe"], tr.REUSE)
        self.assertEqual(tr.lookup("C1")["shared_probe"], tr.REUSE)
        raw = {p:(ROOT / p).read_bytes() for p in tr.input_files()}
        tr.check_reuse(raw)
        for p in ("examples/reuse/watch.cclng", "examples/e1/lineage.cclng",
                  "examples/bound-input/statistics-en.cclng", "docs/evidence/reuse/contrast/raw.jsonl"):
            with self.subTest(path=p), self.assertRaisesRegex(ValueError, "reuse"):
                tr.check_reuse({**raw,p:raw[p]+b" "})
        for field in ("formal_freeze","language_change","real_time","learning"):
            changed = dict(json.loads(raw[tr.REUSE]), **{field: True})
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "reuse"):
                tr.check_reuse({**raw,tr.REUSE:json.dumps(changed).encode()})

    def test_reuse_saved_effects_and_faults(self):
        verify = ROOT / "experiments/reuse/verify.py"
        run = subprocess.run([sys.executable,"-B",str(verify)],capture_output=True,check=True)
        self.assertEqual(json.loads(run.stdout),dict(calls=480,prefixes=42,
                                                     steps_wins=list("abcd"),verified=True))
        # Raw intervention checks must reject a no-op substituted for a real bounds fault.
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp)/"reuse"
            shutil.copytree(ROOT/"docs/evidence/reuse",copy)
            path = copy/"contrast/raw.jsonl"
            rows = [json.loads(r) for r in path.read_bytes().splitlines()]
            fault = next(r for r in rows if r["key"]=="branch/2/use/0")
            self.assertEqual(json.loads(base64.b64decode(fault["out"]))["fault"]["code"],"E_BOUNDS")
            fault.update(code=0,out=base64.b64encode(b'{"output":["0"],"fault":null}').decode())
            path.write_text("".join(json.dumps(r)+"\n" for r in rows),encoding="utf8")
            bad = subprocess.run([sys.executable,"-B",str(verify),str(copy)],capture_output=True)
            self.assertNotEqual(bad.returncode,0)
            self.assertIn(b"branch/2/use/0",bad.stderr)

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
        raw = {name: (ROOT / name).read_bytes() for name in tr.input_files()}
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
        raw = {p: (ROOT / p).read_bytes() for p in tr.input_files()}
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

    def test_same_decision_probe_swaps_are_rejected(self):
        # Preserve the same set of probes, evidence fields and ADR in each case.
        for a, b in (("C1", "X1"), ("P1", "K1"), ("L1", "D1")):
            with self.subTest(a=a, b=b):
                left, right = f",{a},", f",{b},"
                self.assertIn(left, self.csv)
                self.assertIn(right, self.csv)
                changed = self.csv.replace(left, ",TEMP,", 1).replace(right, left, 1)
                with self.assertRaisesRegex(ValueError, "incorrect probe"):
                    tr.parse(self.spec, changed.replace(",TEMP,", right, 1))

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
        raw = {p: (ROOT / p).read_bytes() for p in tr.input_files()}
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

    def test_b25_scope_and_offline_audit(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b25(raw)
        index = json.loads(raw[tr.B25])
        for field in ("self_hosted","whole_pipeline_speedup","host_authorization_removed",
                      "new_cognitive_result","translation_interrupted"):
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,"B25"):
                modified = {**index,field:not index[field]}
                tr.check_b25({**raw,tr.B25:json.dumps(modified).encode()})
        for p in ("examples/e1/lineage.cclng","experiments/b25/resume.py","experiments/b25/external.json",
                  "docs/evidence/b25/translation/raw.jsonl.gz","docs/evidence/b25/suffix/raw.jsonl.gz",
                  "docs/evidence/b25/integration/raw.jsonl.gz"):
            with self.subTest(path=p),self.assertRaisesRegex(ValueError,"B25"):
                tr.check_b25({**raw,p:b""})
        report = subprocess.check_output([sys.executable,"-B","experiments/b25/resume.py","audit","--record"],cwd=ROOT)
        self.assertEqual(json.loads(report),json.loads(raw["docs/evidence/b25/review/report.json"]))

    def test_b25_continuation_and_actual_tables(self):
        prefix = self._raw_batch("b25","translation")
        tail = self._raw_batch("b25","suffix")
        self.assertEqual((len(prefix),len(tail)),(23,4))
        self.assertTrue(prefix.keys().isdisjoint(tail))
        for batch,keys in ((prefix,("flat","nested","skip","col","swap","same")),
                           (self._raw_batch("b25","transfer"),("new0","new1"))):
            for key in keys:
                lower,check = batch["lower/"+key],batch["verify/"+key]
                self.assertEqual(lower["unit.cclng"],prefix["lower/flat"]["unit.cclng"])
                self.assertEqual(check["unit.cclng"],prefix["verify/flat"]["unit.cclng"])
                table = list(map(int,json.loads(lower["stdout"])["output"]))
                request = list(map(int,lower["frame.txt"].splitlines()))
                self.assertEqual(list(map(int,check["frame.txt"].splitlines())),[len(table),*table,*request])
                self.assertEqual(json.loads(check["stdout"])["output"],["1"])
        packet = tail["reject/duplicate"]
        n,*words = map(int,packet["frame.txt"].splitlines())
        self.assertEqual((n,len(words)+1),(10497,2626))
        unpacked = b"".join(w.to_bytes(4,"little") for w in words)
        src = (ROOT/"examples/e1/lineage.cclng").read_bytes()
        initial = bytes(map(int,prefix["verify/col"]["frame.txt"].splitlines()))
        table = bytes(map(int,json.loads(prefix["lower/col"]["stdout"])["output"]))
        self.assertEqual(initial,bytes([len(table)])+table+b"\x03col"+src)
        self.assertEqual(unpacked[:n],initial+b"\n"+src)
        self.assertEqual(unpacked[n:],bytes(3))
        self.assertEqual(json.loads(packet["stdout"])["output"],["-3"])

    def test_b25_transfer_same_value_distinct_reads_and_faults(self):
        rows = self._raw_batch("b25","transfer")
        for key,reads,first,step in (("new0",[1,3,2],"E_OVERFLOW",9),("new1",[2,1,3],"E_BOUNDS",4)):
            def receipt(mode,trial):
                return json.loads(rows[f"{mode}/{key}/{trial}"]["stdout"])
            self.assertEqual(receipt("direct",0)["output"],["-9"])
            trace = receipt("apply",0)["output"]
            self.assertEqual(trace[-1],"-9")
            self.assertEqual([int(trace[i+1]) for i,t in enumerate(trace) if t=="-9092"],reads)
            for mode in ("direct","apply"):
                self.assertEqual(receipt(mode,2)["fault"]["code"],first)
            events = receipt("apply",2)["output"]
            self.assertEqual([int(events[i+1]) for i,t in enumerate(events) if t=="-9091"],list(range(1,step+1)))

    def test_b25_linked_programs_are_used_and_reads_interleave(self):
        rows = self._raw_batch("b25","integration")
        prefix = self._raw_batch("b25","translation")
        for key,src,count,reads in (("nested","b14/check",4,20),("col","e1/lineage",6,313)):
            apps = [k for k in rows if k.startswith("original/"+key+"/")]
            self.assertEqual(len(apps),count)
            observed = 0
            for mode in ("silent","trace"):
                link = rows["link/"+key+"/"+mode]
                table = json.loads(prefix["lower/"+key]["stdout"])["output"]
                frame = link["frame.txt"].decode().splitlines()
                self.assertEqual(frame[:1+len(table)],[str(len(table)),*table])
                image = bytes(map(int,json.loads(link["stdout"])["output"]))
                original = (ROOT/"examples"/(src+".cclng")).read_bytes()
                self.assertNotEqual(image,original)
                for app in apps:
                    suffix = app[len("original"):]
                    base = rows[("original" if mode=="silent" else "watch")+suffix]
                    run = rows[mode+suffix]
                    self.assertEqual(rows[app]["unit.cclng"],original)
                    self.assertEqual(run["unit.cclng"],image)
                    self.assertEqual(run["frame.txt"],base["frame.txt"])
                    self.assertEqual(run["frame.txt"],rows[app]["frame.txt"])
                    actual = json.loads(run["stdout"])
                    self.assertIsNone(actual["fault"])
                    tokens = iter(actual["output"])
                    kept = []
                    for token in tokens:
                        if token=="-9091":
                            next(tokens)
                        else:
                            kept.append(token)
                    self.assertEqual(kept,json.loads(base["stdout"])["output"])
                    observed += kept.count("-9092")
            self.assertEqual(observed,reads)

    def test_b24_scope_and_raw_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b24(raw)
        index = json.loads(raw[tr.B24])
        for field in ("subject_execution","general_equivalence","whole_program_verified",
                      "host_authorization_removed","self_hosted"):
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,"B24"):
                tr.check_b24({**raw,tr.B24:json.dumps({**index,field:True}).encode()})
        for p in ("docs/evidence/b24/run/raw.jsonl.gz","docs/evidence/b23/run/raw.jsonl.gz",
                  "experiments/b18/review.py","examples/b24/check.cclng"):
            with self.subTest(path=p),self.assertRaisesRegex(ValueError,"B24"):
                tr.check_b24({**raw,p:b""})
        report = subprocess.check_output([sys.executable,"-B","experiments/b24/probe.py","audit","--record"],cwd=ROOT)
        self.assertEqual(json.loads(report),json.loads(raw["docs/evidence/b24/review/report.json"]))

    def test_b24_no_host_slices_or_table(self):
        parent = self._raw_batch("b23")
        log = self._raw_batch("b24")
        checker = (ROOT/"examples/b24/check.cclng").read_bytes()
        self.assertEqual(len(log),52)
        self.assertTrue(all(k.startswith("check/") and r["unit.cclng"]==checker for k,r in log.items()))
        count = 0
        for key,item in parent.items():
            if not key.startswith("generate/"):
                continue
            result = list(map(int,json.loads(item["stdout"])["output"]))
            if result[0]!=1:
                continue
            count += 1
            old = list(map(int,item["frame.txt"].splitlines()))
            source = bytes(old[1+old[0]:])
            image = bytes(result[4+2*result[3]:])
            task = key.split("/")[1]
            check = log["check/"+task]
            frame = list(map(int,check["frame.txt"].splitlines()))
            rule = 2 if task in ("pinned","wrongfirst","hop") else 1
            self.assertEqual(frame[:4],[len(source),len(image),rule,26])
            data = source+image
            self.assertEqual(b"".join(x.to_bytes(4,"little") for x in frame[4:]),
                             data+bytes(-len(data)%4))
            reply = list(map(int,json.loads(check["stdout"])["output"]))
            if task=="hang":
                self.assertEqual(reply,[-2])
            else:
                self.assertEqual(reply[2:],[result[1],image.index(b"    let tape = ["),26])
        self.assertEqual(count,14)

    def test_b24_bad_frames_are_physical_inputs(self):
        # results.json keeps identities of nominal objects even when the envelope is corrupt.
        log = self._raw_batch("b24")
        packets = {}
        for key in ("bad_rule","bad_size","bad_padding","word_missing"):
            raw = log["check/"+key]
            packets[key] = list(map(int,raw["frame.txt"].splitlines()))
            self.assertEqual(json.loads(raw["stdout"])["output"],["-1"])
        self.assertEqual(packets["bad_rule"][2],3)
        self.assertEqual(packets["bad_size"][0],16001)
        self.assertEqual(packets["bad_padding"][-1]>>24,1)
        truncated = packets["word_missing"]
        self.assertEqual(sum(truncated[:2])-4*(len(truncated)-4),4)

    def test_b24_budget_and_locality(self):
        log = self._raw_batch("b24")
        def pair(k):
            row = log["check/"+k]
            return list(map(int,row["frame.txt"].splitlines())),list(map(int,json.loads(row["stdout"])["output"]))
        for old,new,field in (("exit_hidden","exit_seen",3),("combined","combined_forward",2),
                              ("not_seen","first_op",3),("one_missing","original",3)):
            a,b = pair(old)[0],pair(new)[0]
            self.assertEqual(len(a),len(b))
            self.assertEqual([i for i in range(len(a)) if a[i]!=b[i]],[field])
        self.assertEqual(pair("exit_hidden")[1],[-4,0,429,4770,14])
        self.assertEqual(pair("exit_seen")[1],[0,0,429,4770,15])
        self.assertEqual(pair("combined_forward")[1][:2],[1,3])
        self.assertEqual(pair("combined")[1][:2],[1,1])
        self.assertEqual(pair("ignored_argument")[1],[0,0,429,4770,21])
        for key in ("other_vm","no_call"):
            self.assertNotEqual(pair(key)[0],pair("original")[0])
            self.assertEqual(pair(key)[1],pair("original")[1])

    def test_b23_scope_and_raw_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b23(raw)
        index = json.loads(raw[tr.B23])
        for field in ("host_supplied_candidate_tape","host_authorization_removed",
                      "whole_pipeline_speedup","self_hosted"):
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,"B23"):
                tr.check_b23({**raw,tr.B23:json.dumps({**index,field:True}).encode()})
        for p in ("docs/evidence/b23/run/raw.jsonl.gz","examples/b23/generate.cclng",
                  "experiments/b18/review.py","examples/b22/generate.cclng"):
            with self.subTest(path=p),self.assertRaisesRegex(ValueError,"B23"):
                tr.check_b23({**raw,p:b""})
        report = subprocess.check_output([sys.executable,"-B","experiments/b23/probe.py","audit","--record"],cwd=ROOT)
        self.assertEqual(json.loads(report),json.loads(raw["docs/evidence/b23/review/report.json"]))

    def test_b23_only_vm_and_whole_tool(self):
        log = self._raw_batch("b23")
        def frame(k):
            return list(map(int,log[k]["frame.txt"].splitlines()))
        def output(k):
            return list(map(int,json.loads(log[k]["stdout"])["output"]))
        generator = (ROOT/"examples/b23/generate.cclng").read_bytes()
        vm = (ROOT/"examples/b18/machine.cclng").read_bytes()
        self.assertEqual(generator.count(b"read_ints()"),1)
        self.assertEqual(bytes(frame("generate/original")[1+len(vm):]),
                         (ROOT/"examples/b16/lower.cclng").read_bytes())
        for name in (k[9:] for k in log if k.startswith("generate/")):
            with self.subTest(name=name):
                label = "generate/"+name
                self.assertEqual(log[label]["unit.cclng"],generator)
                inp,reply = frame(label),output(label)
                self.assertEqual(inp[:1+len(vm)],[len(vm),*vm])
                raw = inp[1+len(vm):]
                if "seed/"+name not in log:
                    self.assertEqual(reply,[{"syntax":-5,"extra":-5,"missing":-2}[name]])
                    self.assertNotIn("use/"+name,log)
                    continue
                self.assertEqual(frame("seed/"+name),[6,*b"prefix",*raw])
                tape = output("seed/"+name)[1:]
                image = bytes(reply[4+2*reply[3]:])
                literal = b"    let tape = ["+b",".join(str(w).encode() for w in tape)+b"]\n"
                self.assertEqual(image.count(literal),1)
                if "use/"+name not in log:
                    self.assertNotIn("assemble/"+name,log)
                    self.assertNotIn("direct/"+name,log)
                    continue
                self.assertEqual(frame("assemble/"+name),tape+inp)
                self.assertEqual(output("assemble/"+name),reply)
                self.assertEqual(log["use/"+name]["unit.cclng"],image)
                self.assertEqual(log["plain/"+name]["unit.cclng"],bytes(raw))
                self.assertEqual(frame("use/"+name),frame("direct/"+name))
                self.assertEqual(output("use/"+name),output("direct/"+name))

    def test_b23_same_program_different_permission(self):
        log = self._raw_batch("b23")
        rows = json.loads((ROOT/"docs/evidence/b23/run/results.json").read_bytes())["rows"]
        for allowed,denied in (("backward","pinned"),("operands","wrongfirst")):
            self.assertEqual(log["generate/"+allowed],log["generate/"+denied])
            self.assertIn("use/"+allowed,log)
            self.assertEqual(rows[denied]["gate"],"order")
            self.assertNotIn("use/"+denied,log)
        self.assertNotEqual(log["generate/alias"]["frame.txt"],log["generate/original"]["frame.txt"])
        self.assertEqual(log["use/alias"],log["use/original"])
        for key in ("skip","stride","strict","hang"):
            self.assertEqual(rows[key]["gate"],"translation" if key=="hang" else "coverage")
            self.assertNotIn("use/"+key,log)

    def test_b22_scope_and_raw_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b22(raw)
        index = json.loads(raw[tr.B22])
        for field in ("original_recoverable_from_output","host_authorization_removed",
                      "whole_pipeline_speedup","self_hosted"):
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,"B22"):
                tr.check_b22({**raw,tr.B22:json.dumps({**index,field:True}).encode()})
        for p in ("docs/evidence/b22/run/raw.jsonl.gz","docs/evidence/b21/run/raw.jsonl.gz",
                  "examples/b22/generate.cclng","experiments/b21/authority.py"):
            with self.subTest(path=p),self.assertRaisesRegex(ValueError,"B22"):
                tr.check_b22({**raw,p:b""})
        report = subprocess.check_output([sys.executable,"-B","experiments/b22/probe.py","audit","--record"],cwd=ROOT)
        self.assertEqual(json.loads(report),json.loads(raw["docs/evidence/b22/review/report.json"]))

    @staticmethod
    def _raw_batch(batch,stage="run"):
        # Work from wire bytes. Do not call the generator, gate or comparison code.
        with gzip.open(ROOT/"docs/evidence"/batch/stage/"raw.jsonl.gz") as f:
            return {r["name"]:{k:base64.b64decode(v,validate=True) for k,v in r["raw"].items()}
                    for r in map(json.loads,f)}

    def test_b22_single_frame_to_consumer(self):
        def words(r):
            return list(map(int,r["frame.txt"].splitlines()))
        def out(r):
            return list(map(int,json.loads(r["stdout"])["output"]))
        old = self._raw_batch("b21")
        new = self._raw_batch("b22")
        vm = (ROOT/"examples/b18/machine.cclng").read_bytes()
        gen = (ROOT/"examples/b22/generate.cclng").read_bytes()
        self.assertEqual(gen.count(b"read_ints()"),1)
        self.assertEqual(sum(k.startswith("generate/") for k in new),15)
        self.assertEqual(sum(k.startswith("use/permit/") for k in new),9)
        for k,row in new.items():
            if k.startswith("generate/"):
                self.assertEqual(row["unit.cclng"],gen)
        for name in (k.split("/")[1] for k in old if k.startswith("separate/")):
            with self.subTest(name=name):
                prior = old["separate/"+name]
                fused = new["generate/"+name]
                inp = words(fused)
                self.assertEqual(inp[54:],[len(vm),*vm,*words(prior)])
                if "assemble/"+name not in old:
                    self.assertNotIn("use/permit/"+name,new)
                    continue
                plan = out(old["plan/"+name])
                asm = old["assemble/"+name]
                self.assertEqual(inp[:54],words(asm)[len(plan):len(plan)+54])
                reply = out(fused)
                self.assertEqual(reply,[1,*out(prior)[1:3],*plan[1:],*out(asm)])
                consumer = new["use/permit/"+name]
                self.assertEqual(bytes(reply[4+2*reply[3]:]),consumer["unit.cclng"])
                self.assertEqual(consumer,old["use_static/"+name])

    def test_b22_output_does_not_prove_origin(self):
        log = self._raw_batch("b22")
        def reply(name):
            return list(map(int,json.loads(log["generate/"+name]["stdout"])["output"]))
        original,between = reply("original"),reply("between")
        self.assertEqual((original[1],between[1]),(429,1089))
        self.assertEqual(original[2:],between[2:])
        a,b = (log["generate/"+key]["frame.txt"].splitlines() for key in ("original","altered"))
        self.assertEqual(len(a),len(b))
        self.assertEqual(sum(x!=y for x,y in zip(a,b)),1)
        self.assertEqual(original,reply("altered"))
        self.assertNotIn("use/permit/altered",log)
        for key,code in {"badframe":-1,"missing":-2,"duplicate":-2,"collision":-3,"badvm":-4}.items():
            self.assertEqual(reply(key),[code])
            self.assertNotIn("use/permit/"+key,log)

    def test_b21_scope_and_raw_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b21(raw)
        index = json.loads(raw[tr.B21])
        for field in ("whole_pipeline_speedup","self_hosted","host_transport_removed","general_specializer"):
            with self.subTest(field=field),self.assertRaisesRegex(ValueError,"B21"):
                tr.check_b21({**raw,tr.B21:json.dumps({**index,field:True}).encode()})
        for p in ("docs/evidence/b21/run/raw.jsonl.gz","examples/b16/lower.cclng","examples/b18/machine.cclng",
                  "examples/b20/thread.cclng","examples/b21/assemble.cclng","experiments/b21/authority.py"):
            with self.subTest(path=p),self.assertRaisesRegex(ValueError,"B21"):
                tr.check_b21({**raw,p:b""})
        replay = subprocess.check_output([sys.executable,"-B","experiments/b21/probe.py","audit","--record"],cwd=ROOT)
        self.assertEqual(json.loads(replay),json.loads(raw["docs/evidence/b21/review/report.json"]))

    def test_b21_no_host_completion(self):
        # Reconstruct transport independently of batch() and of the reference assembler.
        def inputs(r):
            return list(map(int,base64.b64decode(r["frame.txt"]).splitlines()))
        def outputs(r):
            return list(map(int,json.loads(base64.b64decode(r["stdout"]))["output"]))
        def unit(r):
            return base64.b64decode(r["unit.cclng"])
        with gzip.open(ROOT/"docs/evidence/b18/run/raw.jsonl.gz") as f:
            parents = {r["name"]:r["raw"] for r in map(json.loads,f)}
        vm = (ROOT/"examples/b18/machine.cclng").read_bytes()
        schedule = json.loads((ROOT/"experiments/b21/cases.json").read_bytes())
        for stage,group in (("precheck-01","pre"),("run","main")):
            with gzip.open(ROOT/"docs/evidence/b21"/stage/"raw.jsonl.gz") as f:
                saved = {r["name"]:r["raw"] for r in map(json.loads,f)}
            for key,kind,target in schedule[group]:
                raw = bytes(inputs(saved["separate/"+key]))
                if kind=="original":
                    self.assertEqual(raw,(ROOT/"examples/b16/lower.cclng").read_bytes())
                split = outputs(saved["separate/"+key])
                if kind in ("missing","duplicate"):
                    self.assertEqual(split,[-1])
                    self.assertNotIn("plan/"+key,saved)
                    continue
                _,p,n = split[:3]
                removed,body = bytes(split[3:3+n]),bytes(split[3+n:])
                self.assertEqual(raw,body[:p]+removed+body[p:])
                if kind=="altered":
                    self.assertNotIn("plan/"+key,saved)
                    continue
                plan = saved["plan/"+key]
                self.assertEqual(inputs(plan),[0,*body])
                if kind=="collision":
                    self.assertEqual(outputs(plan),[-1])
                    self.assertNotIn("assemble/"+key,saved)
                    continue
                gen = saved["assemble/"+key]
                tape = outputs(parents["seed/"+target.split("/")[0]])[1:]
                self.assertEqual(inputs(gen),[*outputs(plan),*tape,len(vm),*vm,*body])
                used = saved["use_static/"+key]
                self.assertEqual(bytes(outputs(gen)),unit(used))
                self.assertEqual(inputs(used),inputs(parents["direct/"+target]))
                self.assertEqual(outputs(used),outputs(parents["direct/"+target]))
                self.assertEqual(outputs(used),outputs(saved["use_dynamic/"+key]))
                self.assertNotIn(b"fn dispatch(",unit(used))
                self.assertEqual(unit(used).count(b"    let tape = ["),1)

    def test_b21_roundtrip_does_not_prove_boundary(self):
        from experiments.b21.authority import split_check
        raw = (ROOT/"examples/b16/lower.cclng").read_bytes()
        p = raw.index(b"fn prefix(")
        end = raw.index(b"fn locate(")
        for q,gate in ((end,"allow"),(end-1,"boundary")):
            body = raw[:p]+raw[q:]
            piece = raw[p:q]
            self.assertEqual(body[:p]+piece+body[p:],raw)
            self.assertEqual(split_check(raw,[1,p,len(piece),*piece,*body]),gate)

    def test_b20_snapshot_and_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b20(raw)
        index = json.loads(raw[tr.B20])
        for field in ("universal_minimum","speedup","host_assembly_removed","self_hosted","independent_toolchain"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,"B20"):
                tr.check_b20({**raw,tr.B20:json.dumps({**index,field:True}).encode()})
        for p in ("docs/evidence/b20/precheck-01/thread.cclng.txt","docs/evidence/b20/precheck-01/raw.jsonl.gz",
                  "experiments/b20/verify.py","examples/b20/thread.cclng","docs/evidence/b18/run/raw.jsonl.gz"):
            with self.subTest(path=p), self.assertRaisesRegex(ValueError,"B20"):
                tr.check_b20({**raw,p:b""})
        report = subprocess.check_output([sys.executable,"-B","experiments/b20/probe.py","audit","--record"],cwd=ROOT)
        self.assertEqual(json.loads(report),json.loads(raw["docs/evidence/b20/review/report.json"]))

    def test_b20_minimum_on_saved_callers(self):
        # Enumerate every subset on these small inputs, independently of either search.
        import io
        import tokenize
        with gzip.open(ROOT/"docs/evidence/b20/run/raw.jsonl.gz") as log:
            records = [r for r in map(json.loads,log) if r["name"].startswith("plan_need/")]
        self.assertEqual(len(records),15)
        checked = 0
        for row in records:
            raw = row["raw"]
            result = list(map(int,json.loads(base64.b64decode(raw["stdout"]))["output"]))
            if result==[-1]:
                continue
            checked += 1
            frame = list(map(int,base64.b64decode(raw["frame.txt"]).splitlines()))
            self.assertEqual(frame[0],0)
            text = bytes(frame[1:]).decode("ascii")
            lines = text.splitlines(keepends=True)
            tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
            sites,conflicts,functions = [],set(),[]
            owner = None
            for i,t in enumerate(tokens):
                if t.type!=tokenize.NAME:
                    continue
                if t.string=="tape":
                    conflicts.add(owner)
                if tokens[i+1].string!="(" or tokens[i+1].start!=t.end:
                    continue
                if t.string in ("set","read_ints","print","len"):
                    continue
                definition = tokens[i-1].string=="fn"
                if definition:
                    owner = t.string
                    if owner!="main":
                        functions.append(owner)
                line,col = tokens[i+1].end
                sites.append((sum(map(len,lines[:line-1]))+col,1 if definition else 2,owner,t.string))
            self.assertLessEqual(len(functions),10)
            valid = []
            for bits in range(1<<len(functions)):
                chosen = {f for j,f in enumerate(functions) if bits & (1<<j)}
                targets = chosen | {"prefix"}
                if (not (chosen | {"main"}) & conflicts and
                        all(a=="main" or a in chosen or b not in targets for _,kind,a,b in sites if kind==2)):
                    valid.append([x for p,kind,a,b in sites if b in targets for x in (p,kind)])
            best = min(valid,key=len)
            self.assertEqual(sum(len(xs)==len(best) for xs in valid),1)
            self.assertEqual(result,[1,len(best)//2,*best],row["name"])
        self.assertEqual(checked,11)

    def test_b20_inputs_bound_before_use(self):
        from experiments.b20.protocol import authorize
        from experiments.b20.workload import CASES,caller,history
        from experiments.b20.verify import plan,worker
        bank,controls = history()
        task = CASES["main"][0]
        source = caller(task[1])
        patch = plan(source,"need")
        program = worker(source,patch)
        receipt = bank["exact"]
        frame = (len(receipt.words),*receipt.words,*controls[task[2]][0])
        def check(p=patch,image=program,r=receipt,data=frame):
            return authorize(task,"need",bank,controls,p,image,r,data)
        self.assertEqual(check(),"allow")
        self.assertEqual(check(data=(*frame[:-1],frame[-1]+1)),"input")
        self.assertEqual(check(r=bank["cosmetic"]),"source")
        self.assertEqual(check(data=(frame[0],*bank["skip"].words,*frame[55:])),"words")
        self.assertEqual(check(image=program+b"\n"),"program")
        self.assertEqual(check(p=[*patch[:2],patch[2]+1,*patch[3:]]),"patch")
        full = plan(source,"all")
        self.assertEqual(check(p=full,image=worker(source,full)),"patch")

    def test_b19_interruption_and_scope(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b19(raw)
        index = json.loads(raw[tr.B19])
        for field in ("uninterrupted","independent_toolchain","host_wiring_removed","speedup","self_hosted"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,"B19"):
                tr.check_b19({**raw,tr.B19:json.dumps({**index,field:True}).encode()})
        for path in ("docs/evidence/b19/run/raw.jsonl.gz","docs/evidence/b19/run/error.json",
                     "docs/evidence/b19/run/protocol.py.txt","docs/evidence/b18/run/raw.jsonl.gz",
                     "experiments/b19/permit.py","examples/b19/select.cclng"):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError,"B19"):
                tr.check_b19({**raw,path:b""})
        replay = subprocess.check_output([sys.executable,"-B","experiments/b19/probe.py","audit","--record"],
                                         cwd=ROOT)
        self.assertEqual(json.loads(replay),json.loads(raw["docs/evidence/b19/review/report.json"]))

    def test_b19_caller_governs_permit(self):
        from experiments.b19.permit import authorize, evidence
        from experiments.b19.protocol import assemble, construct
        bank,_ = evidence()
        exact,other = bank["exact"],bank["cosmetic"]
        self.assertEqual(exact.words,other.words)
        self.assertNotEqual(exact.origin,other.origin)
        self.assertNotEqual(exact.seq,bank["again_exact"].seq)
        caller = construct("north","")
        worker = assemble(caller,"north")
        offered = {1:exact,2:other,3:bank["again_exact"],4:bank["skip"],5:bank["reverse"]}

        def check(token,pin=0,mode=2,body=caller,program=worker,deliver=None):
            rules = (("north",mode,pin,0),)
            return authorize(body,rules,offered,[mode,pin,token],deliver or offered.get(token),program)

        self.assertEqual(check(2),"allow")
        self.assertEqual(check(2,exact.origin),"source")
        self.assertEqual(check(3,exact.origin),"allow")
        self.assertEqual(check(1,deliver=other),"delivery")
        self.assertEqual(check(4),"behavior")
        self.assertEqual(check(5),"behavior")
        self.assertEqual(check(5,mode=1),"allow")
        self.assertEqual(check(6,deliver=exact),"membership")
        self.assertEqual(check(1,body=construct("north","mixed")),"request")
        self.assertEqual(check(1,program=worker+b"\n"),"consumer")

    def test_b19_saved_processes_and_orders(self):
        base = ROOT/"docs/evidence/b19"
        calls = []
        for stage,n in (("run",4),("complete",69)):
            with gzip.open(base/stage/"raw.jsonl.gz") as f:
                part = list(map(json.loads,f))
            self.assertEqual([row["seq"] for row in part],list(range(1,n+1)))
            calls.extend(part)
        self.assertEqual(len({r["name"] for r in calls}),73)
        frames = {r["name"]:list(map(int,base64.b64decode(r["raw"]["frame.txt"]).splitlines())) for r in calls}
        self.assertFalse(any("fault/" in name for name in frames))
        a,b = frames["inspect/forward"],frames["inspect/backward"]
        self.assertNotEqual(a[2:2+a[1]],b[2:2+b[1]])
        self.assertEqual(a[2+a[1]:],b[2+b[1]:])
        used = {r["name"]:list(map(int,json.loads(base64.b64decode(r["raw"]["stdout"]))["output"]))
                for r in calls if r["name"].startswith("use_inspect/")}
        a,b = used["use_inspect/forward"],used["use_inspect/backward"]
        self.assertEqual(a[a.index(-20):],b[b.index(-20):])
        self.assertEqual([sum(v<=-100 for v in out) for out in (a,b)],[246,422])
        self.assertEqual(set(used),{"use_inspect/"+k for k in (
            "forward","backward","pinned","value","permutation","identifiers","declaration",
            "cosmetic","restored","sameorigin","differentorder","rightonly","wronghead","badmiddle","badtype")})

    def test_b18_scope_and_read_only_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b18(raw)
        index = json.loads(raw[tr.B18])
        for field in ("speedup","host_wiring_removed","self_hosted","native_execution","independent_toolchain"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,"B18"):
                tr.check_b18({**raw,tr.B18:json.dumps({**index,field:True}).encode()})
        for path in ("experiments/b18/link.py","examples/b18/machine.cclng","examples/b16/lower.cclng"):
            with self.subTest(path=path), self.assertRaisesRegex(ValueError,"B18"):
                tr.check_b18({**raw,path:b""})
        replay = subprocess.check_output([sys.executable,"-B","experiments/b18/probe.py","audit","--record"],
                                         cwd=ROOT)
        self.assertEqual(json.loads(replay),json.loads(raw["docs/evidence/b18/review/report.json"]))

    def test_b18_no_original_fallback_and_unmodified_handoff(self):
        from experiments.b18.link import programs
        with gzip.open(ROOT/"docs/evidence/b18/run/raw.jsonl.gz") as log:
            raw = {r["name"]:r for r in map(json.loads,log)}

        def frame(k):
            return list(map(int,base64.b64decode(raw[k]["raw"]["frame.txt"]).split()))

        def out(k):
            return list(map(int,json.loads(base64.b64decode(raw[k]["raw"]["stdout"]))["output"]))

        compiled = programs()
        for key in ("worker","single","bare","rebuild"):
            self.assertNotIn(b"prefix(",compiled[key])
            self.assertIn(b"fn dispatch(",compiled[key])
        self.assertEqual(compiled["worker"].count(b"dispatch(tape,"),3)
        self.assertEqual(frame("seed/exact"),[6,*b"prefix",*(ROOT/"examples/b16/lower.cclng").read_bytes()])
        self.assertEqual(out("absent/real"),[-9])
        self.assertEqual(out("recovery/real"),out("direct/exact/real"))
        tape = out("seed/exact")[1:]
        for src in ("exact","reverse"):
            key = "rebuild/"+src
            self.assertEqual(frame(key),[len(tape),*tape,*frame("seed/"+src)])
            self.assertEqual(out(key),out("observed_seed/"+src))
            self.assertEqual(out(key)[out(key).index(-20)+1:],out("seed/"+src)[1:])
        for key in raw:
            if not key.startswith("next/"):
                continue
            _,kind,label = key.split("/")
            control = "direct/"+kind+"/"+label
            if kind == "again_reverse":
                previous = out("rebuild/reverse")
                code = previous[previous.index(-20)+1:]
            else:
                code = out("seed/"+kind)[1:]
            self.assertEqual(frame(key),[len(code),*code,*frame(control)])
            self.assertEqual(out(key),out(control))
        a,b = out("next/exact/real"),out("next/reverse/real")
        self.assertEqual(a[a.index(-20):],b[b.index(-20):])
        self.assertNotEqual(a,b)

    def test_b18_wrong_receipt_is_invisible_in_identical_tapes(self):
        cases = json.loads((ROOT/"experiments/b18/cases.json").read_bytes())
        result = json.loads((ROOT/"docs/evidence/b18/run/results.json").read_bytes())
        tr.check_b18_bindings(cases,result)
        gates = result["gates"]
        self.assertEqual(gates["next/exact/noise"]["tape"],gates["next/cosmetic/noise"]["tape"])
        gates["next/exact/noise"] = gates["next/cosmetic/noise"]
        with self.assertRaisesRegex(ValueError,"B18 task to receipt"):
            tr.check_b18_bindings(cases,result)

    def test_b18_progress_authority_and_recognition(self):
        from experiments.b18.review import certify
        result = json.loads((ROOT/"docs/evidence/b18/run/results.json").read_bytes())
        rows,gates,tapes = (result[k] for k in ("downstream","gates","tapes"))
        source = (ROOT/"examples/b16/lower.cclng").read_bytes()
        self.assertTrue(certify(source,tapes["exact"]))
        self.assertFalse(certify(source,[True,*tapes["exact"][1:]]))
        self.assertFalse(certify(source,tapes["reverse"]))
        self.assertFalse(certify(source.replace(b"j = j+1",b"j = j+0"),tapes["stalled"]))
        for label in ("wrong_exit","unknown_op","truncated","missing"):
            self.assertFalse(certify(source,gates["deny/"+label]["tape"]))
        self.assertTrue(gates["deny/same_words_other_record"]["semantic"])
        self.assertFalse(gates["deny/same_words_other_record"]["identity"])
        self.assertTrue(gates["deny/no_progress"]["identity"])
        self.assertFalse(gates["deny/no_progress"]["semantic"])
        for alt,bad in (("skip","fake"),("stride","middle"),("stride","type")):
            self.assertLess(rows["exact/"+bad]["result"][0],0)
            self.assertEqual(rows[alt+"/"+bad]["result"],rows["exact/clean"]["result"])

    def test_b17_prefix_only_and_offline_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b17(raw)
        index = json.loads(raw[tr.B17])
        for field in ("whole_function","source_grouping_preserved","self_hosted","independent_toolchain"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,"B17"):
                tr.check_b17({**raw,tr.B17:json.dumps({**index,field:True}).encode()})
        with self.assertRaisesRegex(ValueError,"B17"):
            tr.check_b17({**raw,"examples/b16/unpack.cclng":b""})
        replay = subprocess.check_output([sys.executable,"-B","experiments/b17/probe.py","audit","--record"],
                                         cwd=ROOT)
        self.assertEqual(json.loads(replay),json.loads(raw["docs/evidence/b17/review/report.json"]))

    def test_b17_input_identity_and_overlap(self):
        def rows(stage):
            with gzip.open(ROOT/f"docs/evidence/b17/{stage}/raw.jsonl.gz") as f:
                return {r["name"]:r for r in map(json.loads,f)}

        def frame(r):
            return tuple(map(int,base64.b64decode(r["raw"]["frame.txt"]).split()))

        pre,run = rows("precheck-01"),rows("run")
        n,*words = frame(run["derive/origin"])
        driver = (ROOT/"examples/b14/check.cclng").read_bytes().split(b"fn main():")[0]
        driver += (ROOT/"examples/b15/objects.cclng").read_bytes()
        self.assertEqual(b"".join(w.to_bytes(4,"little") for w in words),b"\x05shell"+driver+bytes((-n)%4))
        self.assertEqual(n,len(driver)+6)
        frames = set()
        for key,r in run.items():
            if key.startswith("execute/"):
                _,name,tag = key.split("/")
                table = json.loads(base64.b64decode(run["derive/"+name]["raw"]["stdout"]))["output"]
                data = frame(run[f"plain/{name}/{tag}"])
                self.assertEqual(data,frame(run[f"traced/{name}/{tag}"]))
                self.assertEqual(frame(r),tuple(map(int,table))+data)
                frames.add(frame(r))
        self.assertEqual(len(frames),30)
        seen = {(r["cwd"],frame(r)) for r in run.values()}
        self.assertEqual(sum((r["cwd"],frame(r)) in seen for r in pre.values()),11)

    def test_b17_observations_and_lost_grouping(self):
        doc = json.loads((ROOT/"docs/evidence/b17/run/results.json").read_bytes())
        t,r = doc["tables"],doc["results"]
        self.assertEqual(t["origin"],t["split"])
        self.assertEqual(r["origin/onepast"]["attempts"],r["split/onepast"]["attempts"])
        self.assertEqual(r["origin/onepast"]["eager"][0],"E_BOUNDS")
        self.assertEqual(r["split/onepast"]["eager"][0],"REJECT")
        self.assertEqual(r["origin/tiny"]["attempts"],[])
        self.assertEqual(r["origin/onepast"]["attempts"][-4:],[8,9,10,11])
        self.assertEqual(r["reverse/onepast"]["attempts"][-4:],[129,130,131,132])
        self.assertEqual(r["reverse/huge"]["attempts"][-1],4294967331)
        for label,start in (("base",128),("moved",144),("chain",160)):
            self.assertEqual(r["origin/"+label]["attempts"][-4:],list(range(start,start+4)))
        self.assertEqual(r["origin/base"]["attempts"],r["origin/tail"]["attempts"])
        self.assertEqual([r[k]["full"] for k in ("origin/base","origin/tail")],[1,0])
        self.assertEqual([r[k]["attempts"] for k in ("origin/earlytwo","order/earlytwo")],
                         [[0,1,2,3],[4,5,6,7]])

    def test_b16_scope_snapshots_and_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b16(raw)
        index = json.loads(raw[tr.B16])
        for field in ("uninterrupted_run","self_hosted","native_execution","independent_toolchain"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,"B16"):
                tr.check_b16({**raw,tr.B16:json.dumps({**index,field:True}).encode()})
        for p in ("run/protocol.py.txt","supplement/error.json","transport/raw.jsonl.gz"):
            with self.subTest(p=p), self.assertRaisesRegex(ValueError,"B16"):
                tr.check_b16({**raw,"docs/evidence/b16/"+p:b""})
        replay = subprocess.check_output([sys.executable,"-B","experiments/b16/probe.py","audit","--record"],
                                         cwd=ROOT)
        self.assertEqual(json.loads(replay),json.loads(raw["docs/evidence/b16/review/report.json"]))

    def test_b16_original_source_transfer_and_no_reissued_prefix(self):
        def records(stage):
            with gzip.open(ROOT/f"docs/evidence/b16/{stage}/raw.jsonl.gz") as log:
                return list(map(json.loads,log))

        def frame(r):
            return list(map(int,base64.b64decode(r["raw"]["frame.txt"]).split()))

        def output(r):
            return json.loads(base64.b64decode(r["raw"]["stdout"]))

        self.assertEqual(records("run"),[])
        *prefix,failed = records("supplement")
        tail = records("transport")
        done = {r["name"]:r for r in prefix+tail}
        self.assertEqual((len(prefix),len(tail),len(done)),(42,59,101))
        nested = (ROOT/"examples/b14/check.cclng").read_bytes()
        driver = nested.split(b"fn main():")[0]+(ROOT/"examples/b15/objects.cclng").read_bytes()
        self.assertEqual(frame(failed),[4,*b"word",*driver])
        self.assertEqual(output(failed)["fault"]["code"],"E_INPUT_ELEMENTS")
        self.assertEqual(output(failed)["output"],[])
        for key,source in (("lower/driver",driver),("reject/dupe",nested*2)):
            n,*words = frame(done[key])
            decoded = b"".join(v.to_bytes(4,"little") for v in words)
            self.assertEqual(decoded[:n],b"\x04word"+source)
            self.assertEqual(decoded[n:],bytes((-n)%4))
        for key,source in (("nested",nested),("flat",(ROOT/"examples/b10/resolve.cclng").read_bytes())):
            self.assertEqual(frame(done["lower/"+key]),[4,*b"word",*source])
        for key,row in done.items():
            if key.startswith("apply/"):
                _,source,label = key.split("/")
                table = list(map(int,output(done["lower/"+source])["output"]))
                self.assertEqual(frame(row),table+frame(done[f"direct/{source}/{label}"]))

    def test_b16_value_is_not_fault_order(self):
        result = json.loads((ROOT/"docs/evidence/b16/transport/results.json").read_bytes())
        tables, rows = result["tables"],result["results"]
        self.assertEqual(tables["nested"],tables["driver"])
        self.assertEqual(tables["nested"],tables["rename"])
        self.assertNotEqual(tables["flat"],tables["nested"])
        for k,code,step in (("flat","E_OVERFLOW",8),("nested","E_BOUNDS",12)):
            self.assertEqual(rows[k+"/wide"]["value"],[4294967295])
            r = rows[k+"/pair"]
            self.assertEqual((r["status"],r["attempts"],r["value"]),(code,step,[]))
        self.assertEqual(rows["minus/mix"]["value"],[-184877817])
        self.assertEqual(rows["indirect/mix"]["status"],"E_BOUNDS")
        self.assertEqual(rows["indirect/indirect"]["value"],[15])
        self.assertEqual(result["rejected"]["dupe"],[-3])

    def test_b15_scope_and_read_only_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b15(raw)
        index = json.loads(raw[tr.B15])
        for field in ("origin_from_bytes","actual_delivery","address_written","linked","native_execution"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "B15"):
                tr.check_b15({**raw,tr.B15:json.dumps({**index,field:True}).encode()})
        with self.assertRaisesRegex(ValueError, "B15"):
            tr.check_b15({**raw,"docs/evidence/b15/precheck-01/objects.cclng.txt":b""})
        replay = subprocess.check_output([sys.executable,"-B","experiments/b15/probe.py","audit","--record"],
                                         cwd=ROOT)
        self.assertEqual(json.loads(replay),json.loads(raw["docs/evidence/b15/review/report.json"]))

    def test_b15_original_frames_have_no_host_boundary_map(self):
        with gzip.open(ROOT/"docs/evidence/b15/run/raw.jsonl.gz") as log:
            records = {r["name"]:r for r in map(json.loads,log)}
        samples = json.loads((ROOT/"experiments/b15/cases.json").read_bytes())["requests"]
        for key,case in samples.items():
            generated = records["original/"+key]["raw"]
            request = list(map(int,base64.b64decode(generated["frame.txt"]).split()))
            objects = list(map(int,json.loads(base64.b64decode(generated["stdout"]))["output"]))
            self.assertEqual(len(objects),2+objects[0]+objects[1+objects[0]])
            check = records["inspect/"+key+"/clean"]
            self.assertEqual(check["cwd"], "objects")
            self.assertFalse(check["raw"]["stdin"])
            words = list(map(int,base64.b64decode(check["raw"]["frame.txt"]).split()))
            self.assertEqual(words,[*case["xy"],len(request),*request,*objects])
        inputs = [r["raw"]["frame.txt"] for r in records.values() if r["cwd"] == "objects"]
        self.assertEqual((len(inputs),len(set(inputs))),(38,34))
        with gzip.open(ROOT/"docs/evidence/b15/precheck-01/raw.jsonl.gz") as log:
            failed = list(map(json.loads,log))
        self.assertEqual([r["code"] for r in failed],[0,0,1])
        self.assertEqual(json.loads(base64.b64decode(failed[-1]["raw"]["stdout"]))["diagnostic"]["code"],"E_NAME")

    def test_b15_distinct_claims_and_low_tag(self):
        r = json.loads((ROOT/"docs/evidence/b15/run/results.json").read_bytes())
        self.assertEqual(r["base/normal_zero"]["reply"][8:],[0,-1,-1,0,0])
        self.assertEqual(r["base/low_tag"]["reply"][8:],[1,2,9,-2147483648,0])
        self.assertFalse(r["base/low_tag"]["local"])
        self.assertEqual(r["chain/clean"]["reply"][8:],[1,7,23,2,2147483650])
        self.assertEqual(r["chain/reverse_exits"]["reply"][8:],[1,7,17,2,2147483650])
        self.assertEqual(r["chain/swap_operands"]["reply"][8:],[1,2,17,1,2147483649])
        self.assertEqual({k for k,v in r.items() if v["local"] and not v["whole"]},
                         {"base/other_bad","base/other_changed","base/literal","base/high_word",
                          "moved/old_pair","moved/other_padding"})
        self.assertEqual({k for k,v in r.items() if v["byte_match"] and not v["original_pair"]},
                         {"base/repeat","base/other_mode","moved/old_reference","twin/other_mode"})
        self.assertEqual({k for k,v in r.items() if v["whole"] and not v["byte_match"]},
                         {"first/reverse_symbols","names/reverse_symbols","first/alternate",
                          "names/alternate","chain/reverse_exits"})

    def test_b14_scope_and_read_only_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b14(raw)
        index = json.loads(raw[tr.B14])
        for field in ("general_equivalence","origin_verified","linked","native_execution","independent_toolchain"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "B14"):
                tr.check_b14({**raw,tr.B14:json.dumps({**index,field:True}).encode()})
        with self.assertRaisesRegex(ValueError, "B14"):
            tr.check_b14({**raw,"experiments/b14/independent.json":b"[]"})
        replay = subprocess.check_output([sys.executable,"-B","experiments/b14/probe.py","audit","--record"],
                                         cwd=ROOT)
        self.assertEqual(json.loads(replay),json.loads(raw["docs/evidence/b14/review/report.json"]))

    def test_b14_fault_identity_and_non_witnesses(self):
        results = json.loads((ROOT/"docs/evidence/b14/run/results.json").read_bytes())
        sample = results["independent/wide-pair-swapped"]["sample"]
        self.assertEqual((sample["normal_equal"],sample["normal_pairs"]), (108,108))
        self.assertEqual(sample["differences"], sample["both_failed_different_tags"])
        self.assertEqual(sample["first"], [0,2147483520,2147483650,2147483649])
        for name in ("dead","commute"):
            row = results["paired/"+name+"/counter"]
            self.assertEqual((row["trace"][0],row["sample"]["differences"]), (2,0))
        self.assertEqual(results["independent/absent-declaration"]["trace"], [0])
        self.assertEqual(results["independent/two-branches-one-block"]["trace"], [3])

    def test_b14_saved_tag_domain_and_repeated_frames(self):
        # The value-only diagnostic cannot classify a taken overflow exit with
        # a normal-range tag. Keep its reported domain explicit.
        with gzip.open(ROOT/"docs/evidence/b14/run/raw.jsonl.gz") as log:
            requests = [r["raw"] for r in map(json.loads,log) if r["cwd"]=="check"]
        decoded = [(r["frame.txt"],list(map(int,json.loads(base64.b64decode(r["stdout"]))["output"])))
                   for r in requests]
        parsed = [(f,w) for f,w in decoded if w[0] in (1,2)]
        self.assertEqual((len(requests),len({f for f,_ in decoded})), (47,45))
        self.assertEqual((len(parsed),len({f for f,_ in parsed})), (41,39))
        ordinals = [n for _,w in parsed for n in w[7::5]]
        self.assertEqual(len(ordinals),60)
        self.assertEqual(set(ordinals), {1,2,3,4})

    def test_b14_only_declaration_and_bytes_reach_the_checker(self):
        with gzip.open(ROOT/"docs/evidence/b14/run/raw.jsonl.gz") as log:
            records = {r["name"]:r for r in map(json.loads,log)}
        samples = json.loads((ROOT/"experiments/b14/independent.json").read_bytes())
        for s in samples:
            row = records["independent/"+s["name"]]
            self.assertEqual(row["cwd"], "check")
            body = bytes.fromhex(s["hex"])
            words = list(map(int,base64.b64decode(row["raw"]["frame.txt"]).split()))
            self.assertEqual(words, [len(s["p"]),*s["p"],len(body),*body])
            self.assertFalse(row["raw"]["stdin"])
        raw = records["independent/mixed-zero-permuted-exits"]["raw"]
        trace = list(map(int,json.loads(base64.b64decode(raw["stdout"]))["output"]))
        # Reversed physical exit order, with one optional zero omitted and one kept.
        self.assertEqual(trace, [1,1,3, 2,0,0,28,2, 9,0,128,34,3, 14,-1,0,21,4])
        self.assertEqual(records["history/3"]["raw"]["frame.txt"],records["history/4"]["raw"]["frame.txt"])

    def test_b13_scope_and_read_only_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b13(raw)
        index = json.loads(raw[tr.B13])
        for field in ("streaming","persistent_cache","wall_time_advantage","linked","native_execution"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, "B13"):
                tr.check_b13({**raw,tr.B13:json.dumps({**index,field:True}).encode()})
        with self.assertRaisesRegex(ValueError, "B13"):
            tr.check_b13({**raw,"docs/evidence/b13/run/raw.jsonl.gz":b""})
        replay = subprocess.check_output([sys.executable,"-B","experiments/b13/probe.py","audit","--record"],
                                         cwd=ROOT)
        report = json.loads(raw["docs/evidence/b13/review/report.json"])
        self.assertEqual(json.loads(replay), {k:v for k,v in report.items() if k != "costs"})

    def test_b13_old_bytes_can_have_a_new_origin(self):
        from experiments.b13.review import verify
        cases = json.loads((ROOT/"experiments/b13/cases.json").read_bytes())
        with gzip.open(ROOT/"docs/evidence/b13/run/raw.jsonl.gz") as log:
            rows = {r["name"]:r["raw"] for r in map(json.loads,log)}
        for name, version, wrong_origins in (("layout",3,[2,1]), ("repeat",5,[1,1]), ("fence",3,[1,1])):
            raw = rows[name+"/part/edits"]
            frame = list(map(int,base64.b64decode(raw["frame.txt"]).split()))
            words = list(map(int,json.loads(base64.b64decode(raw["stdout"]))["output"]))
            actual = verify(cases[name],2,frame,words)
            # The first definition in this pair is byte-identical to the substituted ancestor.
            self.assertEqual(actual[version-1]["definition"], actual[wrong_origins[0]-1]["definition"])
            at = sum(2 if r.get("rejected") else 5+len(r["definition"])+len(r["reference"])
                     for r in actual[:version-1])
            words[at+1:at+3] = wrong_origins
            with self.subTest(name=name), self.assertRaisesRegex(ValueError, "generation versions"):
                verify(cases[name],2,frame,words)

    def test_b13_synthetic_mixed_origins_in_checker_only(self):
        # Post-run reviewer counterexample. No S0 receipt exists for this sequence.
        from experiments.b13.review import verify
        from experiments.b13.series import tape
        a, b = json.loads((ROOT/"experiments/b13/cases.json").read_bytes())["layout"][:2]
        c = [*b[:3], [30,"reed"]]
        seq = [a,b,c,c]
        with gzip.open(ROOT/"docs/evidence/b13/run/raw.jsonl.gz") as log:
            raw = next(r["raw"] for r in map(json.loads,log) if r["name"]=="layout/part/edits")
        words = list(map(int,json.loads(base64.b64decode(raw["stdout"]))["output"]))
        # Keep revisions 1 and 2. At 3 change only the first literal, at 4 repeat 3.
        second = 5 + words[3] + words[4+words[3]]
        ref_size = second + 4 + words[second+3]
        end = ref_size + 1 + words[ref_size]
        blobs = words[second+3:end]
        literal = 2 + blobs[0] + 60
        self.assertEqual(blobs[literal],29)
        blobs[literal] = 30
        synthetic = words[:end]+[3,2,3]+blobs+[4,2,3]+blobs
        checked = verify(seq,2,tape(seq,2),synthetic)
        self.assertEqual([v["origins"] for v in checked], [[1,1],[2,1],[2,3],[2,3]])
        synthetic[-len(blobs)-2] = 3
        with self.assertRaisesRegex(ValueError, "generation versions"):
            verify(seq,2,tape(seq,2),synthetic)

    def test_b13_revision_costs_and_work_witnesses(self):
        # Secondary check on the saved S0 allocation trace. In these frames only
        # B12's leaf scratch array uses 64 words. This is not a general call counter.
        records = {}
        with gzip.open(ROOT/"docs/evidence/b13/run/raw.jsonl.gz") as log:
            for row in map(json.loads,log):
                if row["name"].endswith("/edits"):
                    records[row["name"]] = json.loads(base64.b64decode(row["raw"]["stdout"]))
        for name, expected in (("data",[10,10,2]), ("layout",[10,10,10]), ("cold",[10,10,10]),
                               ("repeat",[10,6,6]), ("fence",[10,10,6])):
            lanes = [records[name+"/"+m+"/edits"] for m in ("full","whole","part")]
            self.assertEqual(len({len(v["output"]) for v in lanes}), 1)
            actual = [sum(e.startswith("allocate:") and e.endswith(":512")
                          for e in v["stats"]["resource_events"]) for v in lanes]
            self.assertEqual(actual, expected)
            if name in ("layout","fence"):
                prefix = records[name+"/prefix/edits"]["output"]
                self.assertEqual(lanes[2]["output"][:len(prefix)], prefix)
            if name in ("data","layout"):
                self.assertLess(lanes[2]["stats"]["steps"], min(v["stats"]["steps"] for v in lanes[:2]))

    def test_b12_scope_and_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b12(raw)
        index = json.loads(raw[tr.B12])
        for field in ("native_execution","linked","actual_delivery","independent_toolchain","cache_measured"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,"B12"):
                tr.check_b12({**raw,tr.B12:json.dumps({**index,field:True}).encode()})
        replay = subprocess.check_output([sys.executable,"-B","experiments/b12/probe.py","audit","--record"],
                                         cwd=ROOT)
        report = json.loads(raw["docs/evidence/b12/review/report.json"])
        self.assertEqual(json.loads(replay),{k:v for k,v in report.items() if k not in ("trials","tickets")})

    def test_b12_identity_table_after_initial_approval(self):
        # Given already verified originals, a simpler exact per-role table can recheck
        # eligibility. It cannot explain a different-but-equivalent byte sequence.
        from zipfile import ZipFile
        base = ROOT/"docs/evidence/b12"
        report = json.loads((base/"review/report.json").read_bytes())
        trials = json.loads((ROOT/"experiments/b12/contract-cases.json").read_bytes())["trials"]
        with gzip.open(base/"run/raw.jsonl.gz") as log:
            rows = {r["name"]:r for r in map(json.loads,log)}
        roles = ["definition","reference"]
        with ZipFile(base/"run/objects.zip") as archive:
            items = {(k,r):archive.read(f"{k}/{r}.obj") for k in report["tickets"] for r in roles}
        for key,request,d,r,action,*_ in trials:
            seq = rows[request+"/joint"]["seq"]
            claims = [(rows[k+"/joint"]["seq"],items[k,role]) for k,role in zip([d,r],roles)]
            if action=="segmented":
                claims = []
                for part in ("define","refer"):
                    row = rows[request+"/"+part]
                    doc = json.loads(base64.b64decode(row["raw"]["stdout"],validate=True))
                    claims.append((row["seq"],bytes(map(int,doc["output"]))))
            if action=="changed-order":
                n,a = claims[0]
                p = int.from_bytes(a[8:12],"little")
                claims[0] = (n,a[:p]+a[p+18:p+36]+a[p:p+18]+a[p+36:])
            allowed = {(seq,role,tr.digest(items[request,role])) for role in roles}
            original = allowed.copy()
            if action=="unrecorded":
                allowed.clear()
            if action in ("drop-def","drop-ref","restore","drop-else"):
                owner = rows["again/joint"]["seq"] if action=="drop-else" else seq
                role = roles[0] if action=="drop-def" else roles[1]
                allowed.discard((owner,role,tr.digest(items[request,role])))
                if action=="restore":
                    self.assertNotEqual(allowed,original)
                    allowed = original
            ok = all((n,role,tr.digest(blob)) in allowed for (n,blob),role in zip(claims,roles,strict=True))
            self.assertEqual(ok,report["trials"][key]["eligibility"]=="eligible",key)

    def test_b12_original_error_site_and_ignored_content(self):
        from experiments.b12.review import verify
        from zipfile import ZipFile
        cases = json.loads((ROOT/"experiments/b12/cases.json").read_bytes())["requests"]
        with ZipFile(ROOT/"docs/evidence/b12/run/objects.zip") as archive:
            def objects(key):
                return (archive.read(key+"/definition.obj"),archive.read(key+"/reference.obj"))
            a,b = objects("prefix")
            tag = a.index(bytes([184,2,0,0,128,195]),60)
            with self.assertRaises(ValueError):
                verify(cases["prefix"],a[:tag+1]+bytes([1])+a[tag+2:],b)
            a,b = objects("base")
            with self.assertRaises(ValueError):
                verify(cases["base"],objects("neighbor")[0],b)
            with self.assertRaises(ValueError):
                verify(cases["base"],a,b[:64]+bytes([1])+b[65:])
            self.assertEqual(objects("wider"),objects("othermode"))
            self.assertNotEqual(cases["wider"],cases["othermode"])

    def test_b11_scope_and_separate_receipts(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b11(raw)
        index = json.loads(raw[tr.B11])
        for change in (dict(comparison_complete=True),dict(independent_toolchain=True),
                       dict(generation_tools=["s0","as"]),dict(linked=True),dict(native_execution=True)):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError,"B11"):
                tr.check_b11({**raw,tr.B11:json.dumps({**index,**change}).encode()})
        out = subprocess.check_output([sys.executable,"-B","experiments/b11/probe.py","audit","--record"],
                                      cwd=ROOT)
        replay = json.loads(out)
        self.assertTrue(replay["prefix"]["interrupted"])
        self.assertEqual(replay["prefix"]["costs"]["control"]["count"],8)
        self.assertEqual(replay["separate"]["control"]["count"],5)

    def test_b11_reordered_controls_never_edit_the_ledger(self):
        # Offline only. Take the inputs and responses as recorded in the two separate batches.
        code = """
from record import BASE,CASES,Replay,need,read
from experiments.b11.probe import stored
from compare import controls,ledger
objects,_=stored(BASE)
db=ledger()
by_key={}
for phase in ('compare','supplement'):
    replay=Replay(BASE/phase)
    for i,(row,_) in enumerate(replay.rows):
        if row['name'].startswith('control/'):
            by_key[row['name']]=(replay,i)
def recorded(key,tool,argv,data):
    replay,i=by_key[key]
    replay.index=i
    return replay(key,tool,argv,data)
expected=read(BASE/'review/report.json')['reconstructed']['controls'] | read(BASE/'supplement/results.json')
for order in (CASES['controls'],list(reversed(CASES['controls']))):
    need(controls(recorded,objects,db,order)==expected,'order-dependent result')
    need(db==ledger(),'changed ledger')
"""
        subprocess.check_call([sys.executable,"-B","-c",code],cwd=ROOT/"experiments/b11")

    def test_b11_local_reference_does_not_certify_export_or_literal(self):
        from experiments.b11.review import check
        from experiments.b10.review import inspect
        from zipfile import ZipFile
        with ZipFile(ROOT/"docs/evidence/b11/generate/objects.zip") as archive:
            for key,label,cells,at,value in [("one","slot",["alpha"],96,112),
                                             ("before","anchor",[0,"beta"],60,1)]:
                obj = archive.read(key+".obj")
                mutated = obj[:at]+bytes([value])+obj[at+1:]
                self.assertEqual(check(obj,label,cells),inspect(mutated))
                with self.assertRaises(ValueError):
                    check(mutated,label,cells)

    def test_b10_static_only_and_raw_replay(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b10(raw)
        index = json.loads(raw[tr.B10])
        for field in ("native_execution","linked","address_written","source_identity_from_bytes",
                      "independent_toolchain","formal_freeze"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,"B10"):
                tr.check_b10({**raw,tr.B10:json.dumps({**index,field:True}).encode()})
        replay = subprocess.check_output([sys.executable,"-B","experiments/b10/probe.py","audit","--record"],
                                         cwd=ROOT)
        report = json.loads(raw["docs/evidence/b10/review/report.json"])
        report.pop("cases")
        self.assertEqual(json.loads(replay),report)

    def test_b10_origin_is_external_to_object(self):
        frames = {}
        with gzip.open(ROOT/"docs/evidence/b10/run/raw.jsonl.gz") as log:
            for row in map(json.loads,log):
                if row["role"] == "s0-b10":
                    fields = row["raw"]
                    packet = list(map(int,base64.b64decode(fields["frame.txt"],validate=True).split()))
                    result = json.loads(base64.b64decode(fields["stdout"],validate=True))
                    frames[row["name"].split("/")[1]] = (packet,list(map(int,result["output"])))
        self.assertEqual(len(frames),28)
        # One mode word changes in the attached evidence, then one in the request.
        for left,right,at in [("mode-ok","other-mode",608),("other-mode","mode-restored",8)]:
            a,b = frames[left][0],frames[right][0]
            self.assertEqual([(i,x,y) for i,(x,y) in enumerate(zip(a,b,strict=True)) if x!=y],[(at,1,0)])
        self.assertEqual([frames[k][1] for k in ("mode-ok","other-mode","mode-restored","mode-unknown")],
                         [[0,0,0],[5],[0,0,0],[4]])

    def test_b9_interruption_cannot_be_upgraded(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b9(raw)
        index = json.loads(raw[tr.B9])
        for field in ("main_complete","native_execution","linked","formal_freeze","independent_toolchain"):
            with self.subTest(field=field), self.assertRaisesRegex(ValueError,"B9"):
                tr.check_b9({**raw,tr.B9:json.dumps({**index,field:True}).encode()})
        # Changing the snapshot and its index still conflicts with the preflight source identity.
        name = "docs/evidence/b9/run/audit.py.txt"
        raw[name] = raw[name].replace(b"Second reader",b"Altered audit",1)
        index["sha256"][name] = tr.digest(raw[name])
        raw[tr.B9] = json.dumps(index).encode()
        with self.assertRaisesRegex(ValueError,"B9 snapshot"):
            tr.check_b9(raw)

    def test_b9_assembler_got_same_bodies_without_offsets(self):
        # Decode the GNU control back to the candidate input, without the host frame encoder.
        with gzip.open(ROOT/"docs/evidence/b9/run/raw.jsonl.gz") as f:
            rows = {r["name"]:r["raw"] for r in map(json.loads,f)}
        cases = json.loads((ROOT/"experiments/b9/cases.json").read_bytes())["pairs"]
        for key in cases:
            lines = base64.b64decode(rows["as/"+key]["pair.s"],validate=True).splitlines()
            self.assertEqual((len(lines),lines[:2]),(10,[b".text",b".p2align 4,0x90"]))
            packet = []
            for i in (2,6):
                directive,label,data,pad = lines[i:i+4]
                name = label.removesuffix(b":")
                self.assertEqual([directive,label,pad],[b".globl "+name,name+b":",lines[1]])
                self.assertTrue(data.startswith(b".byte "))
                body = bytes(map(int,data[6:].split(b",")))
                packet.extend([len(name),*name,len(body),*body])
            encoded = base64.b64decode(rows["object/"+key]["frame.txt"],validate=True)
            self.assertEqual(packet,list(map(int,encoded.split())),key)

    def test_b9_static_handoff_and_separate_boundary(self):
        from zipfile import ZipFile
        from experiments.b9.review import check
        base = ROOT/"docs/evidence/b9"
        text = subprocess.check_output([sys.executable,"-B","experiments/b9/audit.py",str(base)],
                                       cwd=ROOT,text=True)
        self.assertIn("interrupted E_INPUT_EMPTY separate boundary 11 8868",text)
        self.assertIn("invalid 0 controls 10 template 5",text)
        with ZipFile(base/"run/objects.zip") as archive:
            self.assertEqual(archive.read("moved.obj"),archive.read("twin.obj"))
            blob = archive.read("base.obj")
        with gzip.open(base/"hand/raw.jsonl.gz") as f:
            hand = {r["name"]:r["raw"] for r in map(json.loads,f)}
        self.assertEqual(base64.b64decode(hand["hand"]["pair.obj"]),blob)
        swapped = base64.b64decode(hand["swap"]["pair.obj"])
        self.assertEqual([i for i,(a,b) in enumerate(zip(blob,swapped,strict=True)) if a!=b],[100,118])
        pair = [("alpha",blob[60:75]),("beta",blob[76:91])]
        with self.assertRaises(ValueError):
            check(swapped,pair)
        # With no external body grammar a trailing NOP may belong to either body or padding.
        self.assertEqual(check(blob,pair)["padding"],2)
        self.assertEqual(check(blob,[("alpha",blob[60:76]),pair[1]])["padding"],1)

    def test_b8_static_boundary_and_mode_review(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b8(raw)
        index = json.loads(raw[tr.B8])
        for change in (dict(native_execution=True), dict(candidate_object_file=True),
                       dict(independent_toolchain=True), dict(post_review={})):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError,"B8"):
                tr.check_b8({**raw,tr.B8:json.dumps({**index, **change}).encode()})
        report = json.loads(raw["docs/evidence/b8/review/report.json"])
        for script, expected in (("audit", {k:v for k,v in report.items()
                                             if k not in ("controls","images_by_case")}),
                                 ("modes", index["post_review"])):
            result = subprocess.check_output([sys.executable, "-B", f"experiments/b8/{script}.py"],
                                             cwd=ROOT,timeout=15)
            self.assertEqual(json.loads(result), expected)

    def test_b8_controls_stop_at_objects(self):
        # Do not invoke the C toolchain. Rebuild the C text from its recorded IR.
        import importlib.util
        path = ROOT/"experiments/native-core/v2/emit_c.py"
        spec = importlib.util.spec_from_file_location("b8_control",path)
        lower = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lower)
        base = ROOT/"docs/evidence/b8"
        with gzip.open(base/"precheck/raw.jsonl.gz") as stream:
            records = [json.loads(line) for line in stream]
        self.assertEqual([r["name"] for r in records], [
            "check/direct.cclng","check/emit.cclng","gcc.exe","objdump.exe","machine","decode",
            "IR","direct/gcc","direct/object","leaf/gcc","leaf/object"])
        by_name = {r["name"]:r for r in records}
        def data(name, field):
            return base64.b64decode(by_name[name]["raw"][field],validate=True)
        ir = json.loads(data("IR","stdout"))
        self.assertEqual(lower.lower(ir).encode(),data("direct/gcc","direct.c"))
        self.assertEqual((ROOT/"experiments/b8/leaf.c").read_bytes(),data("leaf/gcc","leaf.c"))
        for stem in ("direct","leaf"):
            self.assertEqual(by_name[stem+"/gcc"]["args"][-4:],["-c",stem+".c","-o",stem+".o"])
            obj = data(stem+"/object",stem+".o")
            self.assertEqual(obj[:2],bytes.fromhex("64 86"))
            self.assertEqual(len(obj),json.loads((base/"precheck/plan.json").read_bytes())
                             ["objects"][stem]["object_bytes"])
        with gzip.open(base/"run/raw.jsonl.gz") as stream:
            run = [json.loads(line) for line in stream]
        self.assertEqual(run[-1]["args"][1:],["-D","-z","-w","-b","binary","-m",
                                               "i386:x86-64","-M","intel","leaves.bin"])
        tools = json.loads((base/"run/environment.json").read_bytes())["tools"]
        for row in records+run:
            self.assertIn(row["args"][0],tools)
            self.assertEqual(row["code"],0)

    def test_b7_comparison_and_separate_counterexample(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b7(raw)
        index = json.loads(raw[tr.B7])
        for change in (dict(self_validation=True), dict(original_calls=80),
                       dict(post_review_finding="unresolved")):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError,"B7"):
                tr.check_b7({**raw,tr.B7:json.dumps({**index, **change}).encode()})
        base = "docs/evidence/b7/"
        for path, expected in (("review.py","review/independent"),("edge.py","countercheck/finding")):
            report = subprocess.check_output([sys.executable, "-B", "experiments/b7/"+path],
                                             cwd=ROOT,timeout=30)
            self.assertEqual(json.loads(report),json.loads(raw[base+expected+".json"]))

    def test_b7_handoff_and_staged_timeout(self):
        from experiments.b7.workload import bind, link, verifier
        base = ROOT/"docs/evidence/b7"
        with gzip.open(base/"run/raw.jsonl.gz") as stream:
            calls = {r["name"]:r["raw"] for r in map(json.loads,stream)}
        def packet(k):
            return list(map(int,base64.b64decode(calls[k]["frame.txt"],validate=True).split()))
        def output(k):
            return list(map(int,json.loads(base64.b64decode(calls[k]["stdout"],validate=True))["output"]))
        v = packet("seed/V")
        self.assertEqual(v[5+v[3]:],list(map(int,(ROOT/"examples/b7/verify.ma").read_bytes().split())))
        for k in ("T","V"):
            values = output("seed/"+k)[4:]
            src = ROOT/("examples/b2d/table.ma" if k=="T" else "examples/b7/verify.ma")
            with self.assertRaisesRegex(ValueError,"verifier interface"):
                verifier(list(map(int,src.read_bytes().split())),values)
        controls = 0
        for row in json.loads((base/"run/gates.json").read_bytes()):
            name = row["name"]
            baseline = packet(name+"/B4")
            start, end = 8+baseline[2], 8+baseline[2]+baseline[3]
            ticket = bind(baseline[8:start],baseline[start:end],baseline[end:],packet(name+"/V")[1])
            reply = output(name+"/V")
            self.assertEqual(link(ticket,True,ticket,reply),row["status"])
            self.assertEqual(name+"/app" in calls,row["status"]=="grant")
            for c in row["controls"]:
                self.assertEqual(link(bind(*c["request"]),c["active"],ticket,reply),"unbound")
                self.assertEqual(c["result"],"unbound")
                controls += 1
        self.assertEqual(controls,16)
        edge = json.loads((base/"countercheck/finding.json").read_bytes())["validator"]
        sample = bind([5,1,0,0],[4,1,0,0],[],65536)
        with self.assertRaisesRegex(ValueError,"unusable verification response"):
            link(sample,True,sample,edge,archived=True)
        self.assertEqual(link(sample,True,sample,edge),"unresolved")
        for invalid in (edge+[1], [5,65536,2,0], [5,65535,1,0], [0,4,1,0,True]):
            with self.assertRaises(ValueError):
                link(sample,True,sample,invalid)

    def test_b6b_budget_and_decision(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b6b(raw)
        index = json.loads(raw[tr.B6B])
        for change in (dict(independent_toolchain=True), dict(planned=97), dict(decision="default_expand")):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "B6b"):
                tr.check_b6b({**raw, tr.B6B:json.dumps({**index, **change}).encode()})
        key = "docs/evidence/b6b/review/independent.json"
        report = json.loads(raw[key])
        report["cold_s0_steps"]["A2"]["s512"]["G"] -= 1
        raw[key] = (json.dumps(report, indent=2)+"\n").encode()
        index["sha256"][key] = tr.digest(raw[key])
        raw[tr.B6B] = json.dumps(index).encode()
        with self.assertRaisesRegex(ValueError, "B6b generation cost"):
            tr.check_b6b(raw)

    def test_b6b_receipts_and_release_positions(self):
        from experiments.b6b import review
        base = ROOT/"docs/evidence/b6b"
        self.assertEqual(review.review(base), json.loads((base/"review/independent.json").read_bytes()))
        events = json.loads((base/"run/gates.json").read_bytes())
        with gzip.open(base/"run/raw.jsonl.gz") as stream:
            names = [json.loads(line)["name"] for line in stream]
        for e in events:
            group = e["name"].split("/")[0]
            if e["status"] == "pass":
                self.assertEqual(names[e["before"]], e["name"])
            else:
                self.assertNotIn(e["name"], names)
                self.assertEqual(names[e["before"]-1], group+"/H/build")

    def test_b6b_reconstructed_bindings(self):
        # Independent offline mutations of the delivered words. Rejected inputs were not logged.
        from experiments.b6b import protocol
        from experiments.b2d import oracle
        with gzip.open(ROOT/"docs/evidence/b6b/run/raw.jsonl.gz") as stream:
            outputs = {row["name"]:list(map(int,json.loads(base64.b64decode(row["raw"]["stdout"]))["output"]))
                       for row in map(json.loads,stream) if row["name"].endswith("/build")}
        for key, receipt in outputs.items():
            group, route, _ = key.split("/")
            text = receipt[4:]
            self.assertEqual(protocol.verify(group,route,text,150), "pass")
            if route == "G":
                definitions = [i+1 for i in range(0,len(text),4) if text[i]==0]
                self.assertEqual(len(definitions),int(group[1]))
                for src, dst in ((0,-1),(-1,0)):
                    bad = text.copy()
                    # Rebind the jump targeting this definition to the opposite local name.
                    target, other = text[definitions[src]], text[definitions[dst]]
                    pos, = [i+3 for i in range(0,len(text),4) if text[i]==4 and text[i+3]==target]
                    bad[pos] = other
                    self.assertTrue(oracle.legal(oracle.assemble(bad),8))
                    self.assertEqual(protocol.verify(group, route, bad, 150), "wrong")
                self.assertEqual(protocol.verify(group,route,text,len(text)//4-1), "unknown")
                self.assertEqual(protocol.verify(group,route,text[:-1],150), "invalid")
            else:
                # Move SET outside the loop. Same result at ample fuel, different tight-budget contract.
                moved = text[:4]+text[-12:-8]+text[4:-12]+text[-8:]
                n = int(group[1])
                data = [n]+([-1] if group[0]=="A" else [1])*n
                old, new = [oracle.replay(oracle.assemble(x), data, 8, 256, 16, 0)[0]
                            for x in (text,moved)]
                self.assertEqual(old[0], 0)
                self.assertEqual(old[:1]+old[2:],new[:1]+new[2:])
                self.assertEqual(old[1]-new[1], n-1)
                self.assertEqual(protocol.verify(group,route,moved,150),"wrong")

    def test_b6_schedule_and_incomplete_evidence(self):
        raw = {p:(ROOT/p).read_bytes() for p in tr.input_files()}
        tr.check_b6(raw)
        index = json.loads(raw[tr.B6])
        for change in (dict(complete=True), dict(missing=[]), dict(planned=83)):
            with self.subTest(change=change), self.assertRaisesRegex(ValueError, "B6"):
                tr.check_b6({**raw, tr.B6: json.dumps({**index, **change}).encode()})
        with self.assertRaisesRegex(ValueError, "B6"):
            tr.check_b6({**raw, "docs/evidence/b6/run/probe.py.txt":raw["experiments/b6/probe.py"]})
        plan = json.loads(subprocess.check_output(
            [sys.executable, "-B", "experiments/b6/probe.py", "plan"], cwd=ROOT))
        with gzip.open(ROOT / "docs/evidence/b6/run/raw.jsonl.gz") as stream:
            names = [json.loads(line)["name"] for line in stream]
        self.assertEqual(plan, names + ["fault/last/gen"])
        self.assertEqual(len(set(plan)), 84)

    def test_b6_precheck_uses_same_gate_as_consumer(self):
        # Change only a bound name in offline H output before preflight checks it.
        script = """
import binding, probe
from experiments.b5 import semantics
from unittest.mock import patch
import unittest
case = unittest.TestCase()
case.assertIs(probe.trial_check, binding.trial_check)
saved = semantics.expected
observed = []
def rename(packet):
    result, stages = saved(packet)
    if packet[10:10+packet[4]] == binding.program("H"):
        proto = packet[11+packet[4]:]
        words = result[4:]
        for i in range(0, len(words), 4):
            if words[i] == 0 and words[i+1] != -1:
                words[i+1] = 78
            if words[i] == 4 and words[i+3] != -1:
                words[i+3] = 78
        observed.append(words)
        for bad in (2**31, -2**31-1, True):
            for field in (5, 19, -5):
                tampered = words.copy()
                tampered[field] = bad
                case.assertEqual(probe.trial_check(proto, packet[10+packet[4]], tampered), 'invalid')
        result = result[:4] + words
        return result, [result]
    return result, stages
with patch.object(semantics, "expected", rename):
    binding.precheck()
case.assertEqual(len(observed), 11)
"""
        subprocess.run([sys.executable, "-B", "-c", script], cwd=ROOT/"experiments/b6",
                       check=True, timeout=20)

    def test_b6_offline_review_and_label_counterexamples(self):
        for name in ("audit.py", "countercheck.py"):
            with self.subTest(script=name):
                subprocess.run([sys.executable,"-B",str(ROOT/"experiments/b6"/name)],
                               capture_output=True, check=True, timeout=20)

    def test_feedback_and_fidelity_are_distinct_open_goals(self):
        for goal, decision, probe in (("N19", "0017", "I1"), ("N20", "0018", "Q1")):
            line = next(row for row in self.csv.splitlines() if row.startswith(goal+","))
            link = f"{decision},{probe}"
            self.assertIn(link, line)
            self.assertTrue(line.endswith(",-,-,OPEN"))
            for wrong in (f"0016,{probe}", f"{decision},L1", f"{decision},M0", f"0015,{probe}"):
                with self.subTest(goal=goal, wrong=wrong), self.assertRaises(ValueError):
                    tr.parse(self.spec, self.csv.replace(line, line.replace(link, wrong)))
            for record in (f"-,{tr.M0},OPEN", f"-,{tr.B3},OPEN", f"-,{tr.B2D},OPEN", f"-,{tr.Q1},OPEN", "-,-,ACCEPTED"):
                with self.subTest(goal=goal, record=record), self.assertRaises(ValueError):
                    tr.parse(self.spec, self.csv.replace(line, line.replace("-,-,OPEN", record)))
            with self.assertRaises(ValueError):
                tr.parse(self.spec, self.csv.replace("0015,C1", f"0015,{probe}", 1))

    def test_feedback_links_and_plan_are_checked(self):
        with tempfile.TemporaryDirectory() as folder:
            base = Path(folder)
            for src in (*tr.input_files(), *tr.reference.SOURCES):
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
        raw = {name: (ROOT / name).read_bytes() for name in tr.input_files()}
        receipt = json.loads(raw[tr.RECEIPT])
        receipt["results"][0]["actual"]["output"] = ["999"]
        with self.assertRaisesRegex(ValueError, "does not match"):
            tr.check_reference({**raw, tr.RECEIPT: json.dumps(receipt)}, ROOT)
        with self.assertRaisesRegex(ValueError, "identity mismatch"):
            tr.check_reference({**raw, "tools/reference.py": b"changed"}, ROOT)

    def test_release_cannot_depend_on_untracked_references(self):
        tracked = set(tr.input_files()) - {tr.RECEIPT}
        self.assertEqual(docs.include_inputs(tracked, False), [tr.RECEIPT])
        with self.assertRaisesRegex(ValueError, "untracked"):
            docs.include_inputs(tracked, True)
        self.assertEqual(docs.include_inputs(set(tr.input_files()), True), [])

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
