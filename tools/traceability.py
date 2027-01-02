"""Project v2 goals to review files. No v1 generator or evidence writer is invoked."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
import re
from pathlib import Path

import reference
import pulse_audit
import tally_audit
import stride_audit
import weave_audit
import proofpath_audit
import latch_audit
import splice_audit
import triage_audit
import firstcut_audit
import footprint_audit
import crosscheck_audit
import rebind_audit
import batchlink_audit
import custody_audit
import pairstep_audit
import shutter_audit
import ground_audit
import pivot_audit
import fetch_audit
import duet_audit
import prism_audit

ROOT = Path(__file__).resolve().parents[1]
MATRIX = Path("docs/traceability")
VERSION = "2.3"
IDS = [f"N{i:02}" for i in range(1, 21)]
FIELDS = "id goal decision probe measure falsifier implementation evidence status".split()
SPEC = "SPEC.md"
DECISION = "docs/adr/0015-machine-native.md"
PLAN = "docs/planning/m0.md"
KNOWLEDGE = "docs/adr/0016-knowledge.md"
FEEDBACK = "docs/adr/0017-interactive-feedback.md"
FEEDBACK_STUDY = "docs/research/interactive-feedback.md"
FIDELITY = "docs/adr/0018-information-fidelity.md"
FIDELITY_STUDY = "docs/research/fidelity.md"
COUNTEREXAMPLES = "docs/history/fidelity.md"
RECEIPT = "docs/reference/receipts/s0-sum-01.json"
S0_CATALOG = "docs/reference/receipts/s0-catalog-01.json"
M0 = "docs/evidence/m0/index.json"
B1 = "docs/evidence/b1/index.json"
B2 = "docs/evidence/b2/index.json"
B2D = "docs/evidence/b2d/index.json"
B3 = "docs/evidence/b3/index.json"
B4 = "docs/evidence/b4/index.json"
B5 = "docs/evidence/b5/index.json"
B6 = "docs/evidence/b6/index.json"
B6B = "docs/evidence/b6b/index.json"
B7 = "docs/evidence/b7/index.json"
B8 = "docs/evidence/b8/index.json"
B9 = "docs/evidence/b9/index.json"
B10 = "docs/evidence/b10/index.json"
B11 = "docs/evidence/b11/index.json"
B12 = "docs/evidence/b12/index.json"
B13 = "docs/evidence/b13/index.json"
B14 = "docs/evidence/b14/index.json"
B15 = "docs/evidence/b15/index.json"
B16 = "docs/evidence/b16/index.json"
B17 = "docs/evidence/b17/index.json"
B18 = "docs/evidence/b18/index.json"
B19 = "docs/evidence/b19/index.json"
B20 = "docs/evidence/b20/index.json"
B21 = "docs/evidence/b21/index.json"
B22 = "docs/evidence/b22/index.json"
B23 = "docs/evidence/b23/index.json"
B24 = "docs/evidence/b24/index.json"
B25 = "docs/evidence/b25/index.json"
Q1 = "docs/evidence/q1/index.json"
REUSE = "docs/evidence/reuse/index.json"
RELAY = "docs/evidence/relay/index.json"
LIVE = "docs/evidence/live/index.json"
PRE_LIVE = "docs/history/pre-live/"
SEED = "docs/evidence/seed/index.json"
FORGE = "docs/evidence/forge/index.json"
CELL = "docs/evidence/cell/index.json"
DIRECT = "docs/evidence/direct/index.json"
TURN = "docs/evidence/turn/index.json"
SUITE = "docs/evidence/suite/index.json"
BOOT_ROOT = "docs/evidence/root/index.json"
WITNESS = "docs/evidence/witness/index.json"
BINDKIT = "docs/evidence/bindkit/index.json"
STATION = "docs/evidence/station/index.json"
PULSE = pulse_audit.INDEX
TALLY = tally_audit.INDEX
STRIDE = stride_audit.INDEX
WEAVE = weave_audit.INDEX
PROOFPATH = proofpath_audit.INDEX
LATCH = latch_audit.INDEX
SPLICE = splice_audit.INDEX
TRIAGE = triage_audit.INDEX
FIRSTCUT = firstcut_audit.INDEX
FOOTPRINT = footprint_audit.INDEX
CROSSCHECK = crosscheck_audit.INDEX
REBIND = rebind_audit.INDEX
BATCHLINK = batchlink_audit.INDEX
CUSTODY = custody_audit.INDEX
PAIRSTEP = pairstep_audit.INDEX
SHUTTER = shutter_audit.INDEX
GROUND = ground_audit.INDEX
PIVOT = pivot_audit.INDEX
FETCH = fetch_audit.INDEX
DUET = duet_audit.INDEX
PRISM = prism_audit.INDEX
NATIVE = (SEED, FORGE, CELL, DIRECT, TURN, SUITE, BOOT_ROOT, WITNESS, BINDKIT, STATION, PULSE, TALLY, STRIDE, WEAVE, PROOFPATH, LATCH, SPLICE, TRIAGE,
          FIRSTCUT, FOOTPRINT, CROSSCHECK, REBIND, BATCHLINK, CUSTODY, PAIRSTEP, SHUTTER, GROUND, PIVOT, FETCH, DUET, PRISM)
PRE_SEED = "docs/history/pre-seed/"
REPLACED_LAUNCHERS = {"tools/core.ps1", "启动初知.cmd", "启动CCL.cmd"}
PROBE_LOGS = {"M0": M0, "B1": B1}


def probe_files(manifest=M0):
    if manifest not in (M0, Q1, REUSE, RELAY, LIVE, *NATIVE, *BOOTSTRAP):
        raise ValueError(f"unknown manifest: {manifest}")
    batch = Path(manifest).parent.name
    prefixes = (f"docs/evidence/{batch}/", f"experiments/{batch}/")
    if manifest not in (M0, Q1):
        prefixes += (f"examples/{batch}/",)
    members = json.loads((ROOT / manifest).read_bytes())["sha256"]
    special = set()
    if manifest == LIVE:
        prefixes += ("examples/chuzhi/", PRE_LIVE)
        special = REPLACED_LAUNCHERS | {"tools/reference.py"}
    if manifest == SEED:
        prefixes += ("seed/", PRE_SEED)
    if manifest in NATIVE and manifest not in (SEED, DIRECT):
        prefixes += (batch + "/",)
    if manifest == DIRECT:
        prefixes += ("native/",)
    if not all((p.startswith(prefixes) or p in special) and p != manifest
               and ".." not in Path(p).parts and Path(p).as_posix() == p for p in members):
        raise ValueError(f"unexpected manifest path for {manifest}")
    return tuple(members)


def input_files():
    probes = tuple(p for manifest in (M0, Q1, REUSE, RELAY, LIVE, *NATIVE, *BOOTSTRAP) for p in (manifest, *probe_files(manifest)))
    built = json.loads((ROOT / "docs/evidence/live/sources.json").read_bytes())["source_files"]
    if any(p.startswith("/") or "\\" in p or ":" in p or ".." in Path(p).parts or
           Path(p).suffix not in {".rs",".json",".cclng",".ccl",".txt",".ints",".toml",".lock",".ps1"}
           for p in built):
        raise ValueError("unsafe live build inventory")
    return (SPEC, (MATRIX / "requirements.csv").as_posix(), DECISION, PLAN, KNOWLEDGE,
            FEEDBACK, FEEDBACK_STUDY, FIDELITY, FIDELITY_STUDY, COUNTEREXAMPLES, *RECORDS,
            "docs/research/knowledge.md", "docs/research/machine-native.md",
            "docs/research/bootstrap.md", "docs/research/reading-guide.md", "docs/planning/current.md",
            reference.CATALOG, RECEIPT, S0_CATALOG, *probes, *(p for p in built if p not in probes),
            "examples/e1/lineage.cclng", "tools/pulse_audit.py", "tools/tally_audit.py",
            "tools/stride_audit.py", "tools/weave_audit.py", "tools/proofpath_audit.py", "tools/latch_audit.py",
            "tools/splice_audit.py", "tools/triage_audit.py", "tools/firstcut_audit.py", "tools/footprint_audit.py",
            "tools/crosscheck_audit.py", "tools/rebind_audit.py", "tools/batchlink_audit.py", "tools/custody_audit.py",
            "tools/pairstep_audit.py", "tools/shutter_audit.py", "tools/ground_audit.py", "tools/pivot_audit.py",
            "tools/fetch_audit.py", "tools/duet_audit.py",
            "tools/prism_audit.py", "tools/gemini-review.ps1",
            "experiments/e1/v1/meter.py", "experiments/native-core/v2/emit_c.py",
            "experiments/native-core/v2/runtime.h", "experiments/native-core/v2/host_input.h")


# The set of probes alone cannot detect swaps between goals under the same ADR.
GOAL_ROUTES = {
    goal: (decision, probe)
    for decision, probe, goals in (
        ("0015", "M0", ("N01", "N02", "N05", "N11", "N12")),
        ("0015", "P1", ("N03", "N04")),
        ("0015", "C1", ("N06", "N07", "N08")),
        ("0015", "X1", ("N09", "N10")),
        ("0015", "B1", ("N13",)),
        ("0015", "K1", ("N14", "N15")),
        ("0016", "L1", ("N16", "N17")),
        ("0016", "D1", ("N18",)),
        ("0017", "I1", ("N19",)),
        ("0018", "Q1", ("N20",)),
    )
    for goal in goals
}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def parse(spec, table):
    lines = spec.splitlines()
    sections = [(i, m[1], m[2]) for i, line in enumerate(lines)
                if (m := re.fullmatch(r"### (N\d+) (.+)", line))]
    if [s[1] for s in sections] != IDS:
        raise ValueError(f"SPEC must define exactly {IDS[0]}–{IDS[-1]} in order")
    rows = list(csv.DictReader(io.StringIO(table)))
    if [r.get("id") for r in rows] != IDS:
        raise ValueError("missing, duplicate, out of order or foreign ID")
    spans = {}
    for (i, key, title), row in zip(sections, rows):
        if list(row) != FIELDS or not all(v and v.strip() == v for v in row.values()):
            raise ValueError(f"{key}: unexpected schema, whitespace or missing field")
        decision, probe = GOAL_ROUTES[key]
        if row["goal"] != title or row["decision"] != decision:
            raise ValueError(f"{key}: wrong title or decision")
        if row["probe"] != probe:
            raise ValueError(f"{key}: incorrect probe")
        # Probe records are scoped observations, not completed language goals.
        probe_log = PROBE_LOGS.get(row["probe"], "-")
        if (row["implementation"], row["evidence"], row["status"]) != ("-", probe_log, "OPEN"):
            raise ValueError(f"{key}: v{VERSION} has no implementation or validation decisions")
        end = next((j for j in range(i + 1, len(lines)) if lines[j].startswith("#")), len(lines))
        while end > i and not lines[end - 1].strip():
            end -= 1
        if end <= i + 1:
            raise ValueError(f"{key}: empty goal")
        spans[key] = [i + 1, end]
    return rows, spans


def check_reference(raw, root):
    data = json.loads(raw[reference.CATALOG])
    # The original S0 receipt binds its historical catalog, before experiment links.
    proposals = data.pop("experimental", None)
    ports = data.pop("host_ports", [])
    if (len(ports) != 1 or ports[0]["scope"] != "HOST_ONLY" or ports[0]["evidence"] != LIVE
            or ports[0]["id"] != "s0.read_ints.snapshot@1" or ports[0]["binding"] != "execute_with_snapshot"
            or (ports[0]["max_bytes"],ports[0]["max_items"]) != (1048576,10000)):
        raise ValueError("host port drift")
    if data != json.loads(raw[S0_CATALOG]):
        raise ValueError("S0 catalog projection drift")
    expected = []
    for manifest in (*BOOTSTRAP, *NATIVE):
        folder = Path(manifest).parent.name
        path = f"experiments/{folder}/contract.json"
        spec = json.loads(raw[path])
        key = spec["machine_reference"]["id"] if folder == "b1" else spec["id"]
        goal = {CELL:"N06", WITNESS:"N11", TALLY:"N06", STRIDE:"N11", WEAVE:"N07",
                PROOFPATH:"N07", TRIAGE:"N08", FIRSTCUT:"N08", FOOTPRINT:"N20",
                CROSSCHECK:"N20", REBIND:"N20", PAIRSTEP:"N20", DUET:"N16", PRISM:"N16"}.get(manifest, "N13")
        expected.append(dict(id=key, scope="PROBE_ONLY", goal=goal, contract=path, evidence=manifest))
    if proposals != expected:
        raise ValueError("experimental reference drift")
    item = reference.check(data, root)
    receipt = json.loads(raw[RECEIPT])
    if (receipt["catalog_sha256"] != digest(raw[S0_CATALOG])
            or receipt["checker_sha256"] != digest(raw[PRE_LIVE+"reference.py.txt"])
            or digest(raw["tools/reference.py"]) != json.loads(raw[LIVE])["sha256"]["tools/reference.py"]
            or receipt["entry"] != item["id"] or receipt["version"] != item["version"]
            or receipt["program"] != reference.PROGRAM):
        raise ValueError("reference receipt identity mismatch")
    for case, run in zip(item["cases"], receipt["results"], strict=True):
        result = run["actual"]
        code = None if result["fault"] is None else result["fault"]["code"]
        if (case["role"] != run["role"] or case["input"] != run["input"]
                or case["expect"] != {"output": result["output"], "fault": code}
                or run["exit"] != int(code is not None) or result["stats"]["live_buffers"] != 0):
            raise ValueError("reference receipt does not match the declared example")


def check_q1(raw):
    base = "docs/evidence/q1/public-01/"
    index = json.loads(raw[Q1])
    sources = {"experiments/q1/" + f for f in ("contract.json", "run.py", "probe.py", "reference.py")}
    outputs = {base + f for f in ("events.jsonl", "report.json", "usage.json")}
    if (index["scope"] != "PREFLIGHT_ONLY" or index["goals"] != ["N20"] or index["ccl_calls"] != 0
            or any(index[k] is not False for k in ("learning", "real_time", "formal_freeze"))
            or set(index["sha256"]) != sources | outputs
            or any(digest(raw[p]) != h for p, h in index["sha256"].items())):
        raise ValueError("Q1 evidence or scope mismatch")
    contract = json.loads(raw["experiments/q1/contract.json"])
    usage = json.loads(raw[base + "usage.json"])
    report = json.loads(raw[base + "report.json"])
    limits = contract["limits"]
    if (contract["id"] != "q1.same-value@preflight-1" or index["id"] != contract["id"]
            or index["base"] != contract["base"] or report["answers"] != contract["expected"]
            or not usage["ok"] or usage["rows"] != 880 or len(raw[base + "events.jsonl"].splitlines()) != 880
            or usage["sha256"] != {p: digest(raw[p]) for p in sources | {"experiments/e1/v1/meter.py"}}
            or any(not 0 <= usage[k] < limits[k] for k in ("cpu_s", "wall_s"))
            or not 0 < usage["peak_commit"] <= limits["peak_mib"] * 1024**2
            or sum(len(raw[p]) for p in outputs | {Q1}) > limits["output_mib"] * 1024**2):
        raise ValueError("Q1 preflight receipt mismatch")


def check_reuse(raw):
    base = "docs/evidence/reuse/"
    index = json.loads(raw[REUSE])
    limits = json.loads(raw["experiments/reuse/contract.json"])["limits"]
    log = [json.loads(line) for line in raw[base+"usage.jsonl"].splitlines()]
    stages = ["pre", "check-1", "open", "resume", "isolate", "audit", "contrast", "contrast-audit"]
    files = index["sha256"]
    if (index["id"] != "reuse.scope@1" or index["scope"] != "PUBLIC_PROBE_ONLY"
            or index["goals"] != ["N05", "N07", "N19", "N20"]
            or any(index[k] is not False for k in ("formal_freeze","learning","real_time","language_change"))
            or index["preflight"] != Q1 or index["baseline"] != json.loads(raw[Q1])["base"]
            or len(files) != 30 or "experiments/reuse/verify.py" not in files
            or set(files) != set(probe_files(REUSE))
            or any(digest(raw[p]) != h for p,h in files.items())):
        raise ValueError("reuse evidence or scope mismatch")
    costs = dict(calls=sum(e["calls"] for e in log), cpu=sum(e["cpu"] for e in log),
                 wall=sum(e["wall"] for e in log), peak_commit=max(e["peak_commit"] for e in log),
                 bytes_excluding_index=sum(len(raw[p]) for p in files if p.startswith(base)))
    if (index["batch_keys"] != stages or [e["stage"] for e in log] != stages
            or [e["calls"] for e in log] != [14,9,80,112,160,0,105,0] or log[2]["pid"] == log[3]["pid"]
            or index["interpreter"] != json.loads(raw["docs/evidence/b25/integration/environment.json"])["sha256"]
            or costs != index["observed"] or costs["calls"] > limits["calls"]
            or any(costs[k] > limits[k+"_s"] for k in ("cpu","wall"))
            or costs["peak_commit"] > limits["peak_mib"] * 1024**2
            or costs["bytes_excluding_index"] + len(raw[REUSE]) > limits["output_mib"] * 1024**2):
        raise ValueError("reuse run or budget mismatch")
    for entry in log:
        name = base + entry["stage"] + "/"
        if (entry["s0"] != index["interpreter"] or not entry["passed"]
                or len(raw[name+"raw.jsonl"].splitlines()) != entry["calls"]
                or any(digest(raw[p]) != h for p,h in entry["sources"].items())):
            raise ValueError("reuse receipt mismatch")
        if entry["stage"] in ("open","resume") and (
                digest(raw[name+"result.json"]) != json.loads(raw[name+"identity.json"])["sha256"]):
            raise ValueError("reuse checkpoint mismatch")


def check_live(raw):
    # Preserve the exact original inputs of the previous clean build. Check the
    # active launchers against their own manifest before taking this projection.
    if {p:digest(raw[p]) for p in REPLACED_LAUNCHERS} != json.loads(raw[SEED])["entry_sha256"]:
        raise ValueError("live core launcher mismatch")
    raw = {**raw, **{p:raw[PRE_SEED + Path(p).name + ".txt"] for p in REPLACED_LAUNCHERS}}
    base = "docs/evidence/live/"
    index = json.loads(raw[LIVE])
    contract = json.loads(raw["experiments/live/contract.json"])
    report = json.loads(raw[base+"proof01.json"])
    sources = json.loads(raw[base+"sources.json"])["source_files"]
    required = {base+k for k in ("proof01.json","clean02.log","sources.json","live01.log",
                "desk01.log","core-test01.log","clean01.log")} | {"tools/core.ps1","tools/reference.py",
                "启动初知.cmd","启动CCL.cmd","experiments/live/verify.ps1","experiments/live/contract.json"}
    if (index["id"] != contract["id"] or index["scope"] != "local_public_engineering"
            or index["parent"] != RELAY or not index["rust_bootstrap"]
            or any(index[k] is not False for k in ("runtime_python","build_python","independent_build",
                                                   "autonomous_discovery","formal_freeze"))
            or not required <= index["sha256"].keys() or len(sources) != 59
            or not {"runtime/bound_input.rs","runtime/interpreter.rs","examples/chuzhi/main.rs",
                    "examples/chuzhi/live.cclng","examples/chuzhi/desk.cclng"} <= sources.keys()
            or any(digest(raw[p]) != h for group in (index["sha256"], sources) for p,h in group.items())):
        raise ValueError("live core identity or scope mismatch")
    calls = report["calls"]
    names = [c["case"] for c in calls]
    logs = raw[base+"clean02.log"].decode()
    counts = re.findall(r"test result: ok\. (\d+) passed; 0 failed",logs)
    limits = contract["limits"]
    if (not report["passed"] or report["environment"] != ["SystemRoot","PATH="]
            or report["images"] != index["images"] or not all(v.upper() in logs for v in report["images"].values())
            or sum(map(int,counts)) != 85 or names != ["first","repeat-denied","late-A","late-B",
                "revise","replay","truncated","teach","desk-resume","desk-revise","relay-1",
                "relay-2","relay-3","relay-4","direct-ccl"]
            or any(c["exit"] != int(c["case"]=="truncated") for c in calls)
            or [calls[k]["stdout"].split()[-3:] for k in (0,2,3)] !=
               [["0","-1","0"],["2","17","1"],["1","7","1"]]
            or any(calls[k+9]["stdout"].split() != raw[f"docs/evidence/relay/direct-01/{k}.ints"].decode().split()
                   for k in range(1,5))
            or len(calls)>limits["public_processes"] or report["elapsed_ms"]>1000*limits["public_wall_seconds"]
            or sum(len(data) for p,data in raw.items() if p.startswith(base))>limits["evidence_mib"]*2**20):
        raise ValueError("live core receipt mismatch")


def check_forge(raw):
    """Tie the recoverable root, the original application trial and its layout recheck together."""
    base = "docs/evidence/forge/"
    def load(path):
        return json.loads(raw[base + path + ".json"])

    idx, spec = load("index"), json.loads(raw["experiments/forge/contract.json"])
    prev = json.loads(raw[SEED])["image"]
    root, files = idx["root"], idx["sha256"]
    if (idx["id"] != spec["id"] or idx["parent"] != SEED or spec["parent"] != SEED
            or idx["scope"] != "local_public_integer_vector_subset" or idx["platform"] != "Windows x64"
            or idx["stage_zero_cpp"] is not True or idx["subset_self_hosted"] is not True
            or any(idx[k] is not False for k in ("native_rebuild_external_compiler", "full_self_hosted",
                   "default_switched", "autonomous_discovery", "formal_freeze"))
            or set(files) != set(probe_files(FORGE)) or any(digest(raw[p]) != h for p,h in files.items())
            or sum(len(b) for p,b in raw.items() if p.startswith(base)) > spec["limits"]["evidence_mib"]*2**20):
        raise ValueError("forge identity or scope drift")
    prime, run = load("p04/prime"), load("v01/result")
    image = bytes(map(int,load("p04/execution")["output"]))
    if (digest(image) != root or len(image) != idx["root_bytes"] or not prime["passed"]
            or prime["source"].lower() != digest(raw["forge/compiler.cclng"])
            or raw["forge/compiler.cclng"] != raw[base+"p04/compiler.cclng"]
            or prime["seed"].lower() != prev or prime["image"].lower() != root
            or load("p04/first-self")["hash"].lower() != root or load("p01/prime")["passed"]
            or load("p02/load")["load"] or load("r02/alias")["candidate_exit"] != 0):
        raise ValueError("forge root or counterexample mismatch")
    calls = {c["case"]:c for c in run["calls"]}
    codes = {f"abort-{i}":i for i in range(2,9)}
    codes["bad-input"] = 1
    codes.update(dict.fromkeys(("impossible-history","bad-checksum","truncated","too-many","join-missing",
                                "reject-bad-return","reject-borrow","reject-immutable","reject-syntax",
                                "reject-unbound","reject-wrong-type","overlap"),2))
    if (not run["passed"] or len(calls) != len(run["calls"]) or len(calls) != 80
            or run["reference"].lower() != prev or run["process_environment"] != ["SystemRoot","PATH="]
            or {k:v["exit"] for k,v in calls.items() if v["exit"]} != codes
            or any(c["exit"] != c["want"] or (c["exit"] and c["size"])
                   or ("text" in c and c["stdout"].lower() != digest(c["text"].encode())) for c in calls.values())):
        raise ValueError("forge execution mismatch")
    a,b,c,d,r = (calls["compile-"+k]["stdout"] for k in ("A","B","C","D","restored"))
    if (b != c or len({a,b,d,r}) != 4 or r.lower() != root
            or calls["compile-A"]["stdin"].lower() != digest(raw[base+"v01/variant.cclng"])
            or any(run["images"][p]["hash"].lower() != root for p in ("first.exe","forge.exe"))):
        raise ValueError("forge generation mismatch")
    refs = {k.removeprefix("reference-"):v for k,v in calls.items() if k.startswith("reference-")}
    for name,record in refs.items():
        words = json.loads(record["text"])["output"]
        if record["image"].lower() != prev or calls[name]["text"].splitlines() != list(map(str,words)):
            raise ValueError("forge interpreter mismatch")
    one = list(map(int,calls["continuous"]["text"].split()))
    turns = [list(map(int,calls[f"restart-{k}"]["text"].split())) for k in range(12)]
    if (len(refs) != 9 or one != [12]+[v for row in turns for v in row[1:11]]+turns[-1][11:]
            or calls["denied"]["text"].split()[11:] != list(map(str,turns[0][11:]))
            or calls["survivor"]["text"].split()[8:11] != ["2","17","2"]
            or any(calls[f"relay-{k}"]["stdout"] != calls[f"variant-relay-{k}"]["stdout"] for k in range(1,5))):
        raise ValueError("forge application mismatch")
    build, review = load("a01/result"), load("a02/result")
    if (build["passed"] or build["cold"]["exit"] or not review["passed"]
            or review["recheck"].lower() != digest(raw[base+"a01/result.json"])
            or review["zip"] != build["zip"] or review["zip"].lower() != idx["archive"]
            or build["files"] != review["files"] or review["files"]["forge.exe"].lower() != root
            or any(digest(raw[p]) != h.lower() for p,h in review["files"].items() if p != "forge.exe")
            or set(review["images"]) != set(run["images"]) | {"inspect.exe"}
            or any(v["layout"] != v["objdump"] for v in review["images"].values())
            or any(review["images"][p]["sha256"] != v["hash"] for p,v in run["images"].items())
            or review["demo"]["stdout"] != calls["demo"]["text"] or len(review["controls"]) != 11
            or any(v["response"]["exit"] != (0 if k=="different-fuel" else 2)
                   for k,v in review["controls"].items())):
        raise ValueError("forge layout or handoff mismatch")
    hand = load("h01/result")
    trials = hand["calls"]
    if (not hand["passed"] or hand["zip"].lower() != idx["handoff_archive"]
            or len(trials) != 23 or trials["build"]["exit"]
            or any(hand["files"].get(p) != h for p,h in review["files"].items())
            or any(trials[k]["stdout"] != calls[v]["text"] for k,v in
                   (("open","restart-0"),("before-write","restart-1"),("other-branch","rollback"),
                    ("corroborate","same-value"),("withdraw","survivor")))
            or trials["lost-before"]["stdout"] != trials["before-write"]["stdout"]):
        raise ValueError("forge continuation mismatch")
    for name, row in trials.items():
        if name == "build":
            continue
        wanted = row["expected"]
        if wanted == "invalid":
            if row["exit"] != 2 or row["stdout"]:
                raise ValueError("forge malformed frame")
            continue
        result = row["stdout"].split()
        if row["exit"] or (isinstance(wanted,str) and result != wanted.split()):
            raise ValueError("forge response mismatch")
        if isinstance(wanted,int):
            head = row["stdin"].split()
            p = 1+10*int(head[0])
            if int(result[2]) != wanted or result[11:] != head[p:p+1+int(head[p])]:
                raise ValueError("forge rejected request changed state")
    if any(trials[k]["expected"] != code for k,code in (("same-revision",3),("lost-after",9),
            ("no-resurrection",3),("lost-grant",4),("wrong-root",3),("trailing","invalid"))):
        raise ValueError("forge conditional control mismatch")


def check_cell(raw):
    """Check the physical heads and interrupted writers, not just a successful exit."""
    base = "docs/evidence/cell/"
    def load(name):
        return json.loads(raw[base+name+".json"])

    idx, spec = load("index"), json.loads(raw["experiments/cell/contract.json"])
    claims, usage, limit = idx["claims"], idx["usage"], spec["limits"]
    if (idx["id"] != spec["id"] or idx["parent"] != FORGE or spec["parent"] != FORGE
            or idx["scope"] != "isolated_local_simulator" or spec["scope"] != idx["scope"]
            or claims != dict(native_head_and_gate=True, cooperative_publication=True, rollback_detected=False,
                              power_loss_tested=False, native_file_io=False, independent_person_review=False,
                              full_self_hosted=False, default_switched=False, formal_freeze=False)
            or set(idx["sha256"]) != set(probe_files(CELL))
            or any(digest(raw[p]) != h for p,h in idx["sha256"].items())):
        raise ValueError("cell identity or scope drift")
    first, bad, kit, trial, clean = (load(k) for k in (
        "b01/build", "t01/result", "b02/build", "t02/result", "b03/build"))
    if (sum(x["wall_ms"] for x in (first,bad,kit,trial,clean)) != usage["measured_windows_ms"]
            or usage["measured_windows_ms"] > 1000*limit["wall_s"]
            or usage["scratch_bytes"] > limit["scratch_mib"]*2**20
            or sum(len(b) for p,b in raw.items() if p.startswith(base)) > limit["evidence_mib"]*2**20
            or usage["children_upper"] != 2*42+5+bad["max_children"]+trial["max_children"]
            or usage["children_upper"] > limit["children"]):
        raise ValueError("cell budget mismatch")
    prev = json.loads(raw["docs/evidence/forge/h01/result.json"])
    if (not all(row["passed"] for row in (first,kit,trial,clean)) or bad["passed"]
            or bad["calls"]["open"]["exit"] != 2 or first["archive"] != bad["archive"]
            or first["files"]["cell/step.cmd"] == kit["files"]["cell/step.cmd"]
            or kit["reused"].lower() != digest(raw[base+"b01/build.json"])
            or kit["archive"] != trial["archive"] or clean["archive"].lower() != idx["archive"]
            or clean["files"] != kit["files"] or not first["images"] == kit["images"] == clean["images"]
            or any(build["exit"] or build["parent"] != prev["zip"] for build in (first,clean))
            or any(clean["files"][p] != h for p,h in prev["files"].items())
            or any(clean["files"]["ready/"+k+".exe"] != v["sha256"] for k,v in clean["images"].items())
            or any(clean["files"]["ready/"+k] != clean["files"]["cell/"+k] for k in ("step.cmd","zero.ints"))
            or any(digest(raw["experiments/"+p if p=="cell/contract.json" else p]) != h.lower()
                   for p,h in clean["files"].items() if p.startswith("cell/"))):
        raise ValueError("cell cold build or adapter mismatch")

    calls, times, files = trial["calls"], trial["milestones"], load("t02/frames")
    def output(name):
        return list(map(int,calls[name]["stdout"].split()))
    rejected = "existing trailing no-authority wrong-request bad-prefix gap damage wrongslot".split()
    if (len(calls) != 26 or trial["environment"] != ["SystemRoot","PATH="]
            or {k:r["exit"] for k,r in calls.items() if r["exit"]}
            != {**dict.fromkeys(rejected,2),"interrupted":-1,"writer-a":-1,"writer-b":3}
            or any(r["exit"] and r["stdout"] for r in calls.values())
            or not all(calls[k]["forced_stop"] for k in ("interrupted","writer-a"))
            or not (times["stop-before"] <= calls["interrupted"]["end_ms"] < calls["writer-a"]["start_ms"]
                    and max(times["win-before"],times["race-before"]) <= times["win-after"]
                    <= calls["writer-b"]["end_ms"] <= calls["writer-a"]["end_ms"])
            or calls["writer-a"]["frame"] != calls["repeat"]["frame"]
            or calls["writer-b"]["frame"] != calls["stale"]["frame"]):
        raise ValueError("cell interruption evidence mismatch")
    # Reconstruct the actual durable prefix with the earlier pure trial as a separate control.
    keys = ("open","before-write","corroborate","withdraw")
    heads = [[0,0]] + [list(map(int,prev["calls"][key]["stdout"].split())) for key in keys]
    for i,head in enumerate(heads):
        path = f"world/v{i}/head.ints"
        if files[path] != trial["snapshots"][f"v{i}"] or list(map(int,files[path].split())) != head:
            raise ValueError("cell committed history mismatch")
    staged = sorted(v for k,v in files.items() if k.startswith("world/pending-") and k.endswith("/head.ints"))
    if (staged != sorted(prev["calls"][k]["stdout"] for k in ("before-write","other-branch"))
            or output("after-stop") != [0,*heads[1][11:]] or output("after-rename") != [0,*heads[2][11:]]
            or output("final") != [0,*heads[4][11:]] or output("read")[8:11] != [2,17,2]
            or output("suffix") != output("after-stop") or trial["rollback_detected"] is not False):
        raise ValueError("cell recovery or rollback mismatch")
    for name,n,code in (("denied",1,4),("repeat",2,9),("stale",2,3),("fork",2,3),("no-resurrection",4,3)):
        if output(name) != [1,n,code,*([-1]*8),*heads[n][11:]]:
            raise ValueError("cell refusal changed state")


def check_direct(raw):
    """Follow the native boot chain and reconstruct the retained event files without running them."""
    import base64
    import gzip
    import struct
    import zipfile

    base = "docs/evidence/direct/"
    idx = json.loads(raw[DIRECT])
    spec = json.loads(raw["experiments/direct/contract.json"])
    abi = json.loads(raw["experiments/direct/abi.json"])
    phases = "b01 v01 v02 v03 v04 v05 v06 b02".split()
    if (idx["id"] != spec["id"] or abi["id"] != spec["id"] or idx["parent"] != CELL
            or idx["scope"] != spec["scope"] or idx["phases"] != phases
            or idx["claims"] != dict(native_file_io=True, native_rebuild=True, relative_prefix=True,
                                     global_freshness=False, independent_person_review=False,
                                     power_loss_tested=False, default_switched=False,
                                     seedless=False, formal_freeze=False)
            or set(idx["sha256"]) != set(probe_files(DIRECT))
            or any(digest(raw[p]) != h for p,h in idx["sha256"].items())):
        raise ValueError("direct identity or scope drift")
    runs = {p:json.loads(raw[base+p+"/result.json"]) for p in phases}
    calls = [c for r in runs.values() for c in r["calls"].values()]
    usage, limit = idx["usage"], spec["limits"]
    if ({p for p,r in runs.items() if not r["ok"]} != set(idx["failures"]) or
            set(idx["failures"]) != {"v02","v03","v04"} or
            any(r["path"] or r["arch"] != "AMD64" for r in runs.values()) or
            any(c["timeout"] or c["stderr"] for c in calls) or
            len(calls) != usage["native_calls"] or usage["extra_manual_reads"] != 3 or
            sum(len(r.get("external", {})) for r in runs.values()) != usage["disassemblies"] or
            len(calls)+usage["disassemblies"]+3 > limit["processes"] or
            not sum(c["exe"] in ("build.exe","start.exe") for c in calls) == usage["build_calls"] <= limit["builds"] or
            sum(r["wall_ms"] for r in runs.values()) != usage["wall_ms"] or usage["wall_ms"]+10000 > 1000*limit["wall_s"] or
            sum(len(raw[p]) for p in idx["sha256"]) > limit["evidence_mib"]*1048576 or
            not sum(r["scratch_bytes"] for r in runs.values()) == usage["scratch_snapshot_bytes"] <= limit["scratch_mib"]*1048576):
        raise ValueError("direct measured limits or failure history")
    first, trial, edge, cold, again = (runs[p] for p in ("b01","v01","v05","v06","b02"))
    archive = raw[base+"v01/CCL-Direct-1.zip"]
    seed = idx["seed"].upper()
    if (idx["archive"] != base+"v01/CCL-Direct-1.zip" or digest(archive).upper() != trial["archive"]
            or trial["archive"] != cold["archive"] or seed != trial["sources"]["start.exe"]):
        raise ValueError("direct cold archive")
    rename = {"使用说明.txt":"native/使用说明.txt", "w/000":"cell/zero.ints"}
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        if len(z.namelist()) != 21 or set(z.namelist()) != trial["sources"].keys():
            raise ValueError("direct archive members")
        for name,h in trial["sources"].items():
            if digest(z.read(name)).upper() != h or (name!="start.exe" and digest(raw[rename.get(name,name)]).upper()!=h):
                raise ValueError("direct source bytes")
    products = first["products"]
    prior = json.loads(raw["docs/evidence/forge/a02/result.json"])["images"]
    if (set(products) != set(abi["builder"]["in_order"][16:]) or products["build.exe"]["sha"] != seed or
            any(table != products for table in (trial["first"],trial["second"],edge["products"],cold["products"],again["products"])) or
            any(trial["recheck"][k] != item["sha"] for k,item in products.items()) or
            any(products[k]["sha"] != prior[k]["sha256"] for k in abi["builder"]["in_order"][19:]) or
            any(r["calls"]["make"]["stdout_sha"] != seed or r["calls"]["prime"]["image"] != products["forge.exe"]["sha"]
                or r["calls"]["join-make"]["image"] != products["join.exe"]["sha"] for r in (first,again)) or
            any(trial[k]["before"] != trial[k]["after"] or trial["calls"][k]["exit"] != 2 for k in ("occupied","damaged"))):
        raise ValueError("direct generation mismatch")
    for role in ("build","view","observe"):
        out = edge["calls"]["decode-"+role]
        trace = gzip.decompress(raw[base+"v05/"+role+".bin.gz"])
        n, branches, imports = struct.unpack_from("<III",trace,len(trace)-12)
        if (len(trace)!=8*n+12 or out["stdout_sha"] != digest(trace).upper() or
                out["stdin_sha"] != products[role+".exe"]["sha"] or
                [n,branches,imports] != edge["external"][role+".exe"]["counts"] or
                any(edge["calls"][role+"-"+k]["exit"]!=2 for k in ("iat","api","slot","edge")) or
                edge["calls"][role+"-fuel"]["stdout_sha"] != out["stdout_sha"]):
            raise ValueError("direct layout or negative control")
    h = trial["calls"]
    old = json.loads(raw["docs/evidence/forge/h01/result.json"])["calls"]
    codes = {"retry":9,"stale":3,"denied":4,"no-witness":10,"equal":11,"extension":12,
             "rollback":13,"rollback-write":13,"fork":14,"fork-write":14}
    if (any(h[k]["exit"] or int(h[k]["stdout"].split()[2]) != v for k,v in codes.items()) or
            any(h[k]["stdout"] != old[j]["stdout"] for k,j in
                (("open","open"),("first","before-write"),("alt","other-branch"),
                 ("corroborate","corroborate"),("withdraw","withdraw"),("query","query"))) or
            sum(h[k]["stdout"].startswith("1\n2\n1\n") for k in ("left","right"))!=1 or
            any(h[k]["exit"] not in (2,9) or h[k]["stdout"] for k in ("gap","bad-stamp","malformed","oversize","absent")) or
            any(edge["calls"][k]["exit"]!=2 for k in ("full","impossible")) or
            not edge["calls"]["intact"]["stdout"].startswith("1\n240\n11\n") or
            any(cold["calls"][k]["exit"]!=9 for k in ("occupied-temp","broken-pipe")) or
            cold["calls"]["retry"]["stdout"]!=h["retry"]["stdout"] or cold["calls"]["after"]["stdout"]!=h["extension"]["stdout"]):
        raise ValueError("direct relative recovery mismatch")
    checksum = 0
    rows = []
    for i in range(1,5):
        data = base64.b64decode(trial["rows"][str(i)],validate=True)
        tag, serial, *event, stored = [x-1 for x in struct.unpack("<14I",data)]
        for value in [i,*event]:
            checksum = (checksum*257+value+2)%1000000007
        if ((tag,serial,stored)!=(421,i,checksum) or digest(data).upper()!=trial["final"][f"w/{i:03}"]):
            raise ValueError("direct binary record")
        rows.extend(event)
    if rows!=list(map(int,h["withdraw"]["stdout"].split()[15:-1])) or cold["written"]!=trial["final"]["w/002"]:
        raise ValueError("direct relative prefix or receipt")


def check_turn(raw):
    """Replay confirmations as a separate observer. Never execute a retained image."""
    import base64
    import zipfile

    base = "docs/evidence/turn/"
    idx, spec = json.loads(raw[TURN]), json.loads(raw["experiments/turn/contract.json"])
    if (idx["parent"] != DIRECT or idx["id"] != spec["id"] or idx["scope"] != spec["scope"]
            or idx["phases"] != ["t01","t02","t03"] or set(idx["sha256"]) != set(probe_files(TURN))
            or idx["claims"] != dict(native_rebuild=True, memory_only=True, confirmed_edit=True, profile_compatible=False,
                                     language_acquisition=False, independent_person_review=False, default_switched=False)
            or any(digest(raw[p])!=h for p,h in idx["sha256"].items())):
        raise ValueError("turn identity mismatch")
    runs = [json.loads(raw[base+p+"/result.json"]) for p in idx["phases"]]
    final = runs[-1]
    limits = spec["limits"]
    cases = [d for r in runs for d in r["dialogues"].values()]
    usage = dict(support_calls=sum(len(r["calls"]) for r in runs), sessions=len(cases),
                 inputs_including_repeats=sum(len(d["steps"]) for d in cases),
                 elapsed_ms=sum(r["wall_ms"] for r in runs), scratch_bytes=sum(r["scratch_bytes"] for r in runs))
    if (usage != idx["usage"] or usage["sessions"]+usage["support_calls"] > limits["processes"]
            or usage["elapsed_ms"] > 1000*limits["elapsed_s"] or usage["scratch_bytes"] > 1048576*limits["scratch_mib"]
            or sum(len(raw[p]) for p in idx["sha256"]) > 1048576*limits["evidence_mib"]):
        raise ValueError("turn resources mismatch")
    imports = ["KERNEL32.dll/"+n for n in ("GetStdHandle","ReadFile","WriteFile","ExitProcess","GetLastError")]
    app = idx["app"].upper()
    if (any(not r["ok"] or r["path"] or r["calls"]["emit"]["stdout_sha"]!=app
            or r["imports"]!=imports+["bcrypt.dll/BCryptGenRandom"] for r in runs)
            or final["files"]["turn.exe"]!=app or final["files"]["build.exe"]!=final["root"]["sha"]
            or final["calls"]["bootstrap"]["stdout_sha"]!=final["root"]["sha"]
            or final["calls"]["rebuild"]["image"]!=final["root"]["sha"]
            or any(c["exit"] or c["timeout"] for r in runs for c in r["calls"].values())):
        raise ValueError("turn generation mismatch")
    blob = raw[base+"t03/CCL-Turn-1.zip"]
    sources = {**final["sources"],"使用说明.txt":digest(raw["turn/使用说明.txt"]).upper(),"start.exe":final["root"]["sha"]}
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        if (digest(blob).upper()!=final["archive"] or len(z.namelist())!=11 or set(z.namelist())!=sources.keys()
                or any(digest(z.read(p)).upper()!=h for p,h in sources.items())
                or any(digest(raw[p]).upper()!=h for p,h in final["sources"].items())):
            raise ValueError("turn cold sources mismatch")
    for r in runs:
        for name,d in r["dialogues"].items():
            if (len(d["steps"])>limits["commands"] or d["greeting"]!="就绪" or d.get("interrupted")
                    or d["extra"] or d["error"] or d["exit"]!=int(name in {"truncated","oversize"})):
                raise ValueError("turn session or EOF mismatch")
            pending = None
            for s in d["steps"]:
                b = base64.b64decode(s["bytes"],validate=True)
                reply = s["reply"]
                try:
                    command = b.decode("utf8").removesuffix("\n").removesuffix("\r")
                except UnicodeDecodeError:
                    command = ""
                if s.get("text") is not None and b!=(s["text"]+"\n").encode():
                    raise ValueError("turn input mismatch")
                if not b.endswith(b"\n") or len(b)>1601 or command=="退出":
                    if reply is not None:
                        raise ValueError("turn stream boundary mismatch")
                elif not command or re.search(r"[\x00-\x1f\x7f-\x9f\u200b-\u200f\u2028-\u202e\u2060-\u206f\ufeff]",command):
                    if reply!="无效输入":
                        raise ValueError("turn invalid input")
                elif command.startswith("确认"):
                    wanted = "已修改 "+pending[0] if pending and command=="确认 "+pending[1] else "确认失效"
                    if reply!=wanted:
                        raise ValueError("turn confirmation mismatch")
                elif reply and reply.startswith("已修改"):
                    raise ValueError("turn unapproved edit")
                if command!="查看":
                    m = re.search(r"预览 (.+) 确认 ([a-f0-9]{16})$",reply or "")
                    pending = m.groups() if m else None
        if "scope" in r["dialogues"]:
            scope = r["dialogues"]["scope"]["steps"]
            for i,expected in ((1,-1),(6,2),(7,-2),(10,2),(11,-2),(12,3)):
                words = list(map(int,r["calls"][f"old-{i}"]["stdout"].split()))
                j = 2+7*words[1]
                basis = "".join("#"+str(k) for k in words[j+1:j+1+words[j]]) or "无"
                if words[j+1+words[j]]!=expected or "依据"+basis+" " not in scope[i]["reply"]:
                    raise ValueError("turn prior kernel mismatch")
            if (scope[24]["reply"].split(" 确认 ")[0]!="依据#7 预览 X甲X乙X柳Y"
                    or scope[26]["reply"].split(" 确认 ")[0]!="依据#8 预览 X甲X乙Y柳X"
                    or len(r["dialogues"]["limits"]["steps"])!=128):
                raise ValueError("turn scope mismatch")


def check_suite_origin(raw, logs, start):
    """Reconstruct the input and compare S0's actual output, without loading a PE."""
    rule = json.loads(raw["experiments/suite/origin.json"])
    limits = rule["limits"]
    def prefix(path, symbol="main"):
        src = raw[path+".cclng"]
        marker = b"\nfn "+symbol.encode()+b"("
        if src.count(marker)!=1:
            raise ValueError("suite ambiguous splice")
        return src.partition(marker)[0]+b"\n"

    head = prefix("forge/compiler")+raw["native/port.cclng"]
    emitter = prefix("suite/target")
    body = head+prefix("native/make","construct")+prefix("turn/stream")+emitter+raw["suite/build.cclng"]
    adapter = head+emitter+raw["experiments/suite/origin.cclng"]
    words = [-len(body)]+[int.from_bytes(body[i:i+7],"little") for i in range(0,len(body),7)]
    packed = b"".join(b"%d\n"%x for x in words)
    inputs = dict(adapter=digest(adapter).upper(), body=digest(body).upper(),
                  words=len(words), packed=digest(packed).upper())
    args = ["run","emit.cclng","--no-project","--locale","en","--input","body.ints",
            "--steps","40000000","--quota-bytes","16000000","--output-bytes","4194304","--json"]
    attempts = ("v04","v05")
    if (rule["id"]!="suite.origin@1" or len(attempts)>limits["runs"] or len(body)!=64743
            or inputs["body"]!=logs["b02"]["calls"]["body"]["stdout_sha"]
            or "CopyTo" not in logs["v04"]["failure"] or logs["v04"].get("generated")
            or sum(logs[k]["wall_ms"] for k in attempts)>limits["additional_wall_ms"]):
        raise ValueError("suite origin contract")
    for key in attempts:
        base = "docs/evidence/suite/"+key+"/"
        r = logs[key]
        receipt = raw[base+"execution.json"]
        result = json.loads(receipt)
        stats = result["stats"]
        call = r["calls"]["reference"]
        if (r["experiment"]!=rule["id"] or r["args"]!=args or r["input"]!=inputs
                or raw[base+"emit.cclng"]!=adapter or raw[base+"body.ints"]!=packed
                or set(r["calls"])!={"reference"} or r["dialogues"] or call["exit"]
                or call["image"].lower()!=json.loads(raw[SEED])["image"]
                or call["stdout_sha"]!=digest(receipt).upper() or call["size"]!=len(receipt)
                or result["fault"] is not None or stats["live_bytes"] or stats["live_buffers"]
                or not 0<stats["steps"]<=limits["steps_per_run"] or len(receipt)>limits["output_bytes"]
                or not 0<stats["peak_bytes"]<=limits["live_bytes"] or call["wall_ms"]>limits["per_call_ms"]
                or bytes(map(int,result["output"]))!=start):
            raise ValueError("suite origin transcript")
    def changed(buf, pos):
        return digest(buf[:pos]+bytes([buf[pos]^1])+buf[pos+1:]).upper()
    complete = logs["v05"]
    if (complete["generated"]!=dict(size=len(start),sha=digest(start).upper(),
                                    steps=stats["steps"],live_peak=stats["peak_bytes"])
            or complete["control"]!=dict(image=changed(start,512),source=changed(body,11))):
        raise ValueError("suite origin comparison")


def check_suite(raw):
    """Independent offline checks of boot inputs, physical rows and visible consequences."""
    import base64
    import struct
    import zipfile

    base = "docs/evidence/suite/"
    idx, spec = json.loads(raw[SUITE]), json.loads(raw["experiments/suite/contract.json"])
    phases = "b01 b02 v01 v02 v03 v04 v05".split()
    logs = {key:json.loads(raw[base+key+"/result.json"]) for key in phases}
    build, run, cold = (logs[k] for k in ("b02","v02","v03"))
    claims = dict(native_build=True, native_file_compiler=True, scoped_restart=True,
                  rollback_across_restart=False, power_loss_tested=False, compatibility_profile=False,
                  seedless=False, full_language=False, independent_person_review=False, default_switched=False)
    if (idx["claims"]!=claims or idx["parent"]!=TURN or idx["id"]!=spec["id"] or idx["scope"]!=spec["scope"]
            or idx["phases"]!=phases or set(idx["sha256"])!=set(probe_files(SUITE))
            or {k for k,r in logs.items() if not r["ok"]}!=set(idx["failures"]) or set(idx["failures"])!={"b01","v01","v04"}
            or logs["b01"]["calls"]["bridge"]["exit"]!=2 or "001" not in logs["v01"]["failure"]
            or any(digest(raw[p])!=h for p,h in idx["sha256"].items())):
        raise ValueError("suite identity or retained failures")
    limit = spec["limits"]
    calls = [c for r in logs.values() for c in r["calls"].values()]
    dialogs = [d for r in logs.values() for d in r["dialogues"].values()]
    use = dict(calls=len(calls), dialogues=len(dialogs), builds=sum(c["exe"] in ("start.exe","build.exe") for c in calls),
               elapsed_ms=sum(r["wall_ms"] for r in logs.values()), scratch_snapshot_bytes=sum(r["scratch_bytes"] for r in logs.values()))
    if (use!=idx["usage"] or use["builds"]>limit["builds"] or use["elapsed_ms"]>1000*limit["elapsed_s"]
            or use["scratch_snapshot_bytes"]>1048576*limit["scratch_mib"] or len(calls)+len(dialogs)>limit["runs"]
            or sum(len(raw[p]) for p in idx["sha256"])>1048576*limit["evidence_mib"]
            or any(r["path"] for r in logs.values()) or any(c["timeout"] or c["stderr"] for c in calls)
            or any(d["extra"] or d["error"] or d.get("interrupted") or d["greeting"]!="就绪" for d in dialogs)):
        raise ValueError("suite measurements or resources")
    blob = raw[base+"b02/CCL-Suite-1.zip"]
    sources = build["sources"]
    rename = {"使用说明.txt":"suite/使用说明.txt","Direct.txt":"native/使用说明.txt","p/000":"suite/zero","w/000":"cell/zero.ints"}
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        if (digest(blob).upper()!=build["archive"] or run["archive"]!=cold["archive"] or cold["archive"]!=build["archive"]
                or cold["initial"]!=sources or len(z.namelist())!=29 or set(z.namelist())!=sources.keys()
                or any(digest(z.read(k)).upper()!=v or (k!="start.exe" and digest(raw[rename.get(k,k)]).upper()!=v)
                       for k,v in sources.items())):
            raise ValueError("suite physical archive")
        check_suite_origin(raw, logs, z.read("start.exe"))
    products = build["products"]
    direct = json.loads(raw["docs/evidence/direct/v01/result.json"])["first"]
    files = {k:v["sha"] for k,v in products.items()}
    if (len(files)!=11 or any(table!=products for table in (run["products"],run["second"],cold["products"]))
            or cold["fresh"]!={**sources,**files} or files["build.exe"]!=sources["start.exe"]
            or build["calls"]["seed"]["stdout_sha"]!=sources["start.exe"]
            or any(files[k]!=v["sha"] for k,v in direct.items() if k!="build.exe")
            or files["turn.exe"].lower()!=json.loads(raw[TURN])["app"]
            or cold["only"]!={"compile.exe":files["compile.exe"],"program.cclng":digest(raw["forge/compiler.cclng"]).upper()}
            or cold["new_compiler"]["sha"]!=files["forge.exe"] or cold["calls"]["next"]["stdout_sha"]!=files["forge.exe"]
            or any(cold["calls"]["emit-"+n]["stdout_sha"]!=files[n+".exe"] for n in ("relay","forge","join","inspect"))
            or run["program"]["sha"]!=run["calls"]["same-source"]["stdout_sha"]):
        raise ValueError("suite rebuild or compiler mismatch")
    for i in range(5,11):
        case = run["calls"][f"task-{i}"]
        numbers = list(map(int,case["stdin"].split()))
        starts = [0]+[j for j in range(1,len(numbers)) if numbers[j]<=numbers[j-1]]+[len(numbers)]
        length, neg_first = max((b-a,-a) for a,b in zip(starts,starts[1:]))
        if case["exit"] or case["stdout"]!=f"{length}\n{-neg_first}\n" or case["image"]!=run["program"]["sha"]:
            raise ValueError("suite fresh task mismatch")
    # Rebuild all six files from the public Chinese trials. Scope IDs, original
    # text, authorization challenges and run-specific name order must not leak.
    def name(s):
        return [len(s),*map(ord,s)]+[0]*(16-len(s))
    prior = 0
    expected = dict(run["initial"])
    for i,(before,after,mode,kind,z,l,r) in enumerate((
        (0,1,2,0,1,2,2), (1,2,2,1,0,0,0), (2,3,4,2,1,0,0),
        (3,4,5,3,1,0,0), (4,5,2,1,3,0,0), (5,8,3,1,5,0,0)),1):
        row = [422,i,before,after,*name("小林" if i==5 else "访客"),*name("青羽"),1,mode,kind,z,l,r,prior]
        prior = 0
        for x in row:
            prior = (257*prior+x+2)%1000000007
        data = struct.pack("<46I",*row,prior)
        if data!=base64.b64decode(run["committed"][f"{i:03}"],validate=True):
            raise ValueError("suite incorrect scope or evidence")
        expected[f"p/{i:03}"] = digest(data).upper()
    def replies(tag):
        return [s["reply"] for s in run["dialogues"][tag]["steps"]]
    recovered = replies("recovered")
    if (expected!=run["final"] or recovered[:2]!=["原文 ","确认失效"] or recovered[6]!="已修改 XXY|X"
            or not replies("replay")[1].startswith("依据#8 预览 X|XY 确认 ")
            or not replies("replay")[-1].startswith("依据#5 预览 X|YX 确认 ")
            or not replies("blind")[-1].startswith("依据#1#2 预览 Y|XX 确认 ")
            or run["dialogues"]["stale"]["exit"]!=2 or set(run["race"])!={"000","001"}
            or any(run["calls"][key]["exit"] not in (2,9) or run["calls"][key]["size"] for key in
                   ("invalid","gap","truncated","badroot","unknown","impossible","unavailable","no-overwrite"))
            or cold["calls"]["illegal"]["exit"]!=2 or cold["calls"]["illegal"]["size"]
            or len(cold["max"])!=65 or "#63#64\n" not in cold["calls"]["restart"]["reply"]):
        raise ValueError("suite replay, effect boundary or negative control")


def check_boot_root(raw):
    """Cold input, two emitter paths and the precise effects of a manual change."""
    import zipfile

    base = "docs/evidence/root/"
    idx = json.loads(raw[BOOT_ROOT])
    spec = json.loads(raw["experiments/root/contract.json"])
    old = json.loads(raw["docs/evidence/suite/b02/result.json"])
    production, trial = (json.loads(raw[base+k+"/result.json"]) for k in ("b01","v01"))
    files, lim = idx["sha256"], spec["limits"]
    renewal = json.loads(raw[base+"v02/result.json"])
    batches = production, trial, renewal
    calls = production["calls"] | trial["calls"]
    claims = dict(smaller_image=True, manual_recipe_change=True, external_compiler_in_cold_build=False,
                  seedless=False, default_switched=False, self_modification=False, independent_person_review=False)
    usage = dict(runs=sum(len(r["calls"]) for r in batches), elapsed_ms=sum(r["wall_ms"] for r in batches),
                 scratch_snapshot_bytes=sum(r["scratch_bytes"] for r in batches))
    if (idx["id"]!=spec["id"] or idx["parent"]!=spec["parent"] or spec["parent"]!=SUITE
            or idx["claims"]!=claims or idx["platform"]!="Windows x64" or idx["scope"]!="isolated_private_windows_x64"
            or idx["usage"]!=usage or usage["runs"]>lim["runs"] or usage["elapsed_ms"]>lim["elapsed_ms"]
            or usage["scratch_snapshot_bytes"]>lim["scratch_mib"]*2**20
            or set(files)!=set(probe_files(BOOT_ROOT)) or any(digest(raw[p])!=h for p,h in files.items())
            or sum(len(raw[p]) for p in files)>lim["evidence_mib"]*2**20
            or any(not r["ok"] or r["path"] for r in batches)
            or any(c["timeout"] or c["stderr"] or c["wall_ms"]>lim["timeout_ms"]
                   for r in batches for c in r["calls"].values())):
        raise ValueError("boot root scope, identity or resources")

    def sha(data):
        return digest(data).upper()

    archive = raw[base+"b01/CCL-Root-1.zip"]
    inputs = old["sources"].copy()
    original = inputs.pop("start.exe")
    inputs.update({"root/"+p:sha(raw["root/"+p]) for p in ("emit.cclng","base.cclng","lift.cclng")})
    inputs["从这里开始.txt"] = sha(raw["root/使用说明.txt"])
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        seed = z.read("base.exe")
        inputs["base.exe"] = sha(seed)
        if (idx["archive"]!=base+"b01/CCL-Root-1.zip" or sha(archive)!=production["archive"]
                or trial["archive"]!=production["archive"] or len(z.namelist())!=len(inputs)
                or {p:sha(z.read(p)) for p in z.namelist()}!=inputs
                or any(r!=inputs for r in (production["sources"],trial["initial"],trial["mirror"]))):
            raise ValueError("boot root extra input or stale source")
    names = ["forge/compiler","native/port","native/make","turn/stream","suite/target","suite/build",
             "root/emit","root/base","root/lift"]
    names = [k.replace("/","\\")+".cclng" for k in names]+["base.exe"]+[""]*6+["mirror.exe","lift.exe"]
    if seed[-2048:]!=b"".join(k.encode().ljust(64,b"\0") for k in names).ljust(2048,b"\0"):
        raise ValueError("boot root slot mismatch")

    def cut(path, symbol, right=False):
        src = raw[path+".cclng"]
        pos = src.index(b"\nfn "+symbol.encode()+b"(")+1
        return src[pos:] if right else src[:pos]

    front = (cut("forge/compiler","finish")+cut("forge/compiler","output",True).split(b"fn main(")[0]
             +cut("native/port","assemble"))
    emitter = front+raw["root/emit.cclng"]
    body = front+cut("native/make","compose")+raw["root/emit.cclng"]+raw["root/base.cclng"]
    def adapter(k):
        return emitter+raw[k].replace(b"kitimage(a,n,mut w)",b"stem(a,n,mut w,false)")
    packed = [-len(body)]+[int.from_bytes(body[i:i+7],"little") for i in range(0,len(body),7)]
    receipt = raw[base+"b01/execution.json"]
    oracle = json.loads(receipt)
    s0, bridge, native = (calls[k] for k in ("s0","bridge","base"))
    if (set(production["calls"])!={"s0","bridge","base"} or any(c["exit"] for c in production["calls"].values())
            or len(body)>lim["max_source"] or len(seed)*5>4*old["products"]["build.exe"]["size"]
            or production["body"]!=sha(body) or list(map(int,raw[base+"b01/source.ints"].split()))!=packed
            or raw[base+"b01/emit.cclng"]!=adapter("experiments/suite/origin.cclng")
            or s0["image"].lower()!=json.loads(raw[SEED])["image"] or s0["stdout_sha"]!=sha(receipt)
            or oracle["fault"] is not None or oracle["stats"]["live_bytes"] or bytes(map(int,oracle["output"]))!=seed
            or not 0<oracle["stats"]["steps"]<=lim["steps_s0"] or oracle["stats"]["peak_bytes"]>lim["bytes_s0"]
            or bridge["image"].lower()!=json.loads(raw[FORGE])["root"]
            or bridge["stdin_sha"]!=sha(adapter("suite/prime.cclng")) or bridge["stdout_sha"]!=native["image"]
            or native["stdin_sha"]!=sha(body) or native["stdout_sha"]!=sha(seed)
            or production["initial"]["sha"]!=sha(seed) or production["initial"]["size"]!=len(seed)):
        raise ValueError("boot root emitter discrepancy")

    lift = trial["slots"]["first"]["sha"]
    alt = trial["builder"]["changed"]["sha"]
    changed = raw["suite/build.cclng"].replace(b"    for id in 21..32:\n        compile(id)",
                                              b"    compile(21)\n    for i in 0..10:\n        compile(31-i)")
    complete = inputs | {"mirror.exe":sha(seed),"lift.exe":lift,"start.exe":original}
    complete.update({k:v["sha"] for k,v in old["products"].items()})
    variant = complete | {"suite/build.cclng":sha(changed),"start.exe":alt,"build.exe":alt}
    if (alt==original or trial["complete"]!=complete or trial["second"]!=complete or trial["first"]!=old["products"]
            or raw[base+"v01/changed.cclng"]!=changed or trial["alternate"]!=variant
            or {k:v["sha"] for k,v in trial["changed"].items()}!={k:variant[k] for k in old["products"]}):
        raise ValueError("boot root changes outside the builder")
    refusal = {"different","occupied","read","print"}
    paths = {"first","second","changed","early","late"}
    expected = {k+"-base":sha(seed) for k in paths} | {k+"-lift":lift for k in paths}
    expected.update(dict.fromkeys(refusal,sha(seed)))
    expected.update(dict.fromkeys(("generate","validate","regenerate","early-stop"),original))
    expected.update(dict.fromkeys(("revised","recheck","late-stop"),alt))
    if (set(trial["calls"])!=set(expected) or set(trial["negative"])!=refusal
            or any(calls[k]["image"]!=v or calls[k]["size"] or calls[k]["stdin"]
                   or calls[k]["exit"]!=(2 if k in refusal or k.endswith("-stop") else 0) for k,v in expected.items())):
        raise ValueError("boot root process boundary")
    for key, case in trial["negative"].items():
        before = inputs.copy()
        after = {}
        if key=="occupied":
            before["mirror.exe"] = sha(bytes(len(seed)))
        elif key=="different":
            before["root/base.cclng"] = sha(raw["root/base.cclng"].replace(b"230192366",b"230192367"))
        else:
            extra = b"let unused = read_ints()" if key=="read" else b"if false:\n        print(1)"
            before["root/lift.cclng"] = sha(raw["root/lift.cclng"].replace(b"fn main():",b"fn main():\n    "+extra))
            after["mirror.exe"] = sha(seed)
        if case["before"]!=before or case["after"]!=before|after:
            raise ValueError("boot root refusal side effect")
    for key, src, keep in (("early",complete,set(old["products"])-{"keep.exe","compile.exe"}),
                           ("late",variant,{"build.exe","compile.exe"})):
        partial = {k:v for k,v in src.items() if k not in old["products"] or k in keep}
        partial["suite/profile.cclng"] = sha(b"fn main():\n    broken()\n")
        if trial["stopped"][key]!=partial:
            raise ValueError("boot root order witness")

    # A manually changed compiler must close the loop without a new binary input.
    recipe = raw["root/reuse.cclng"]
    revised = inputs | {"root/base.cclng":sha(recipe)}
    manual = {k:inputs[k] for k in ("base.exe","root/emit.cclng","root/base.cclng","native/port.cclng",
                                      "native/make.cclng","suite/target.cclng","forge/compiler.cclng")}
    manual.update({"suite/build.cclng":sha(recipe),"root/lift.cclng":sha(raw["root/emit.cclng"]+raw["root/renew.cclng"])})
    kit = {"old/"+k:v for k,v in manual.items()} | {"new/"+k:v for k,v in revised.items() if k!="base.exe"}
    kit["换代.txt"] = sha(raw["root/换代.txt"])
    archive = raw[base+"v02/CCL-Renew-1.zip"]
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        if (renewal["experiment"]!=json.loads(raw["experiments/root/renew.json"])["id"]
                or idx["renewal"]!=base+"v02/CCL-Renew-1.zip" or sha(archive)!=renewal["archive"]
                or len(z.namelist())!=len(kit) or {k:sha(z.read(k)) for k in z.namelist()}!=kit
                or renewal["inputs"]!=kit or renewal["wall_ms"]>60000 or renewal["scratch_bytes"]>10*2**20
                or sum(len(raw[p]) for p in files if p.startswith(base+"v02/"))>3*2**20):
            raise ValueError("boot root maintenance input")
    image = sha(raw[base+"v02/new.bin"])
    records = renewal["calls"]
    expected = {"compile":sha(seed),"produce":renewal["produced"]["lift.exe"],
                "translate":complete["forge.exe"],"reference":native["image"],
                "old-on-new":sha(seed),"new-on-old":image,"base":image,"lift":lift,"start":original,"build":original}
    if (image==sha(seed) or renewal["new"]["sha"]!=image or set(records)!=set(expected)
            or any(records[k]["image"]!=v or records[k]["exit"]!=(2 if "-on-" in k else 0) for k,v in expected.items())
            or records["translate"]["stdin_sha"]!=bridge["stdin_sha"]
            or records["translate"]["stdout_sha"]!=native["image"] or records["reference"]["stdout_sha"]!=image
            or records["reference"]["stdin_sha"]!=sha(body.removesuffix(raw["root/base.cclng"])+recipe)
            or renewal["produced"]!=manual|{"mirror.exe":sha(seed),"lift.exe":expected["produce"],"start.exe":image}
            or renewal["old-on-new"]!=revised or renewal["new-on-old"]!=inputs|{"base.exe":image}
            or renewal["final"]!=complete|{"base.exe":image,"mirror.exe":image,"root/base.cclng":sha(recipe)}):
        raise ValueError("boot root maintenance comparison")


def check_witness(raw):
    """Derive recovery decisions again from the snapshots, without running either tree."""
    import base64
    import zipfile

    here = "docs/evidence/witness/"
    idx = json.loads(raw[WITNESS])
    spec = json.loads(raw["experiments/witness/contract.json"])
    a,b,c = runs = [json.loads(raw[here+k+"/result.json"]) for k in ("v01","v02","v03")]
    members, limits = idx["sha256"], spec["limits"]
    calls = [x for r in runs for x in r["calls"].values()]
    use = dict(calls=len(calls), elapsed_ms=sum(r["wall_ms"] for r in runs),
               scratch_snapshot_bytes=sum(r["scratch_bytes"] for r in runs))
    if (idx["id"]!=spec["id"] or idx["parent"]!=BOOT_ROOT or spec["parent"]!=BOOT_ROOT
            or idx["scope"]!="independently_retained_quiescent_snapshot" or idx["platform"]!="Windows x64"
            or idx["claims"]!=dict(offline_equality=True,common_rollback_detection=False,semantic_validation=False,
                                  deployment=False,independent_person_review=False)
            or set(members)!=set(probe_files(WITNESS)) or any(digest(raw[p])!=h for p,h in members.items())
            or sum(len(raw[p]) for p in members)>limits["evidence_mib"]*2**20
            or use!=idx["usage"] or len(calls)>limits["calls"] or use["elapsed_ms"]>limits["elapsed_ms"]
            or use["scratch_snapshot_bytes"]>limits["scratch_mib"]*2**20
            or any(s["timeout"] or s["stderr"] or s["stdin"] or s["wall_ms"]>limits["timeout_ms"] for s in calls)
            or any(r["path"] or not r["untouched"] or r["calls"]["write"]["exit"]!=9
                   or r["calls"]["write"]["stdout"] for r in runs)
            or set(idx["failures"])!={"v01","v02"} or a["ok"] or b["ok"] or not c["ok"]
            or a["calls"]["identical"]["exit"]!=1 or "budget" not in b["failure"]
            or b["reader"]!=c["reader"] or "gap" in b["calls"] or "gap" not in b["cases"]):
        raise ValueError("witness bounds, refusal or failure record")
    root = json.loads(raw["docs/evidence/root/v01/result.json"])
    ledger = json.loads(raw["docs/evidence/suite/v02/result.json"])["committed"]
    domain = "base mirror lift start build view observe forge relay desk inspect join turn keep compile".split()
    names = [s+".exe" for s in domain]
    expected = {k:root["initial"][k] for k in ("base.exe","forge/compiler.cclng","native/port.cclng",
                "native/make.cclng","root/base.cclng","root/emit.cclng","suite/target.cclng")}
    for label, source in (("root/lift.cclng","emit.cclng"),("suite/build.cclng","main.cclng"),("先读.txt","使用说明.txt")):
        expected[label] = digest(raw["witness/"+source]).upper()
    zipname = here+"v03/CCL-Witness-1.zip"
    with zipfile.ZipFile(io.BytesIO(raw[zipname])) as z:
        if (idx["archive"]!=zipname or c["archive"]!=digest(raw[zipname]).upper()
                or c["inputs"]!=expected or len(z.namelist())!=len(expected)
                or {s:digest(z.read(s)).upper() for s in z.namelist()}!=expected):
            raise ValueError("witness input discrepancy")
    table = [f"{d}\\p\\{j:03}".encode()+b"\0" for d in "rt" for j in range(65)]
    table += [(side+"\\"+f).encode().ljust(24,b"\0") for f in names for side in "rt"]
    for role in ("reader","negative"):
        data = raw[here+"v03/"+role+".bin"]
        if (digest(data).upper()!=c[role]["sha"] or data[-2048:]!=b"".join(table).ljust(2048,b"\0")
                or c["calls"][role+"-base"]["image"]!=expected["base.exe"]
                or any(c["calls"][role+"-"+p]["exit"] for p in ("base","lift"))):
            raise ValueError("witness filename mapping")
    if c["calls"]["write"]["image"]!=c["negative"]["sha"]:
        raise ValueError("witness write control")
    # Source all unmodified files from the separate Root and Suite evidence.
    def sample(side, src, count):
        d = {side+"/"+p:src[p] for p in names if p in src}
        for i in range(count+1):
            key = f"{i:03}"
            d[side+"/p/"+key] = digest(base64.b64decode(ledger[key],validate=True)).upper()
        return d

    normal, alt = root["complete"], root["alternate"]
    early, late = (root["stopped"][s] for s in ("early","late"))
    matrix = {
        "identical":(normal,normal,6,6), "copied":(normal,normal,0,0), "changed":(normal,alt,6,6),
        "early":(normal,early,0,0), "late":(alt,late,0,0), "missing":(early,normal,0,0),
        "extra":(normal,normal,2,6), "truncated":(normal,normal,6,2), "bothold":(normal,normal,2,2),
        "diverged":(normal,normal,6,3), "marker":(normal,normal,0,0),
        "gap":(normal,normal,6,2), "size":(normal,normal,6,2),
    }
    matrix.update({f"image-{j}":(normal,normal,0,0) for j in range(1,16)})
    if set(c["cases"])!=set(matrix):
        raise ValueError("witness fixture coverage")
    for label,(x,y,m,n) in matrix.items():
        case, call = c["cases"][label], c["calls"][label]
        want = sample("r",x,m)|sample("t",y,n)
        if label.startswith("image-"):
            name = "t/"+names[int(label.split("-")[1])-1]
            if case["before"][name]==want[name]:
                raise ValueError("witness absent image change")
            want[name] = case["before"][name]
        if label=="gap":
            want["t/p/006"] = want["r/p/006"]
        if label=="size":
            want["t/p/003"] = digest(bytes(183)).upper()
        if label in ("marker","diverged"):
            key = "000" if label=="marker" else "002"
            changed = bytearray(base64.b64decode(ledger[key]))
            changed[-1] ^= 1
            want["t/p/"+key] = digest(changed).upper()
        answer = (0,m,n,0) if m==n else (1 if m<n else 2,m,n,min(m,n)+1)
        for pos, name in enumerate(names,1):
            left, right = want.get("r/"+name), want.get("t/"+name)
            if not left or not right or left!=right:
                answer = (5 if left and right else 4,0,0,pos)
                break
        answer = {"marker":(6,0,0,0),"gap":(6,5,2,6),"size":(6,2,2,3),"diverged":(3,6,3,2)}.get(label,answer)
        if (case["before"]!=want or case["after"]!=want or call["exit"] or call["image"]!=c["reader"]["sha"]
                or call["stdout"]!="".join(f"{v}\n" for v in answer)
                or digest(call["stdout"].encode()).upper()!=call["stdout_sha"]):
            raise ValueError("witness result or mutated state")


def check_bindkit(raw):
    """Check actual closed inputs, refusal paths and both histories without executing a PE."""
    import base64
    import zipfile

    here = "docs/evidence/bindkit/"
    idx = json.loads(raw[BINDKIT])
    spec = json.loads(raw["experiments/bindkit/contract.json"])
    batches = "b01 b02 b03 v01 v02 v03 v04 v05 v06".split()
    runs = {k:json.loads(raw[here+k+"/result.json"]) for k in batches}
    checks, prior, session, cold = (runs[k] for k in batches[-4:])
    members = idx["sha256"]
    calls = [x for r in runs.values() for x in r["calls"].values()]
    use = dict(calls=len(calls), elapsed_ms=sum(r["wall_ms"] for r in runs.values()),
               cpu_ms=sum(x["cpu_ms"] for x in calls),
               scratch_snapshot_bytes=sum(r["scratch_bytes"] for r in runs.values()))
    failures = {"b02":"first exit 2", "v02":"ascending exit 1", "v04":"profile replay"}
    if (idx["id"]!=spec["id"] or spec["parent"]!=BOOT_ROOT or idx["platform"]!="Windows x64"
            or set(members)!=set(probe_files(BINDKIT)) or any(digest(raw[p])!=h for p,h in members.items())
            or idx["usage"]!=use or len(calls)!=200 or use["elapsed_ms"]>spec["limits"]["elapsed_ms"]
            or len(calls)>spec["limits"]["calls"] or sum(len(raw[p]) for p in members)>spec["limits"]["evidence_mib"]*2**20
            or any(r["path"] for r in runs.values()) or any(c["timeout"] or c["stderr"] or
               c["wall_ms"]>spec["limits"]["timeout_ms"] for c in calls)
            or {k:r["failure"] for k,r in runs.items() if not r["ok"]}!=failures or idx["failures"]!=failures
            or idx["claims"]!=dict(bounded_self_build=True, retained_prefix=True, atomic_switch=False,
                shared_rollback_detection=False, independent_seed=False, legacy_replaced=False)):
        raise ValueError("bindkit evidence, failures or scope")
    root = json.loads(raw["docs/evidence/root/v01/result.json"])
    package = raw[here+"v05/CCL-Bind-1.zip"]
    with zipfile.ZipFile(io.BytesIO(package)) as z:
        files = {f:digest(z.read(f)).upper() for f in z.namelist()}
        if len(z.namelist())!=46 or len(files)!=46:
            raise ValueError("bindkit package size")
    mapping = {"suite/target.cclng":"kit.cclng","suite/build.cclng":"profiles.cclng",
               "root/lift.cclng":"lift.cclng","使用说明.txt":"使用说明.txt"}
    for name in ("save","check","restore"):
        mapping.update({name+"/a":"ledger.cclng",name+"/b":name+".cclng",name+"/plan":name+".plan"})
    for name in ("view","observe","keep"):
        mapping[name+"/plan"]=("keep" if name=="keep" else "task")+".plan"
        sources = ("examples/sensebook/main examples/chuzhi/desk turn/desk suite/profile" if name=="keep"
                   else f"examples/relay/main examples/chuzhi/live forge/{name} forge/batch forge/handoff cell/gate native/session")
        for letter, path in zip("abcdefg",sources.split()):
            if files[name+"/"+letter]!=root["initial"][path+".cclng"]:
                raise ValueError("bindkit original application source")
    for name,src in mapping.items():
        if files[name]!=digest(raw["bindkit/"+src]).upper():
            raise ValueError("bindkit module drift")
    modules = "forge/compiler.cclng native/port.cclng native/make.cclng turn/stream.cclng suite/target.cclng suite/build.cclng plan".split()
    tool, apps = checks["tool"], checks["apps"]
    if (files!=session["sources"] or files!=cold["sources"] or session["reused"]!="v04"
            or digest(package).upper()!=cold["archive"] or session["archive"]!=cold["archive"]
            or any(files[f]!=root["initial"][f] for f in modules[:4]+["root/base.cclng","root/emit.cclng","base.exe"])
            or checks["sources"]!={k:v for k,v in files.items() if k!="使用说明.txt"}
            or prior["sources"]!={**checks["sources"], "使用说明.txt":digest(raw[here+"v04/source/使用说明.txt"]).upper()}
            or checks["next"]!={**{f:files[f] for f in modules},"cc.exe":tool}
            or set(apps)!=set("save check restore view observe keep".split()) or prior["apps"]!=apps or session["apps"]!=apps
            or any(r["tool"]!=tool for r in (prior,session,cold)) or cold["reader"]!=apps["check"]["sha"]
            or cold["before"]!=cold["after"] or any(cold["after"][p]!=tool for p in ("linked.exe","start.exe"))
            or cold["calls"]["noAnchor"]["reply"]!="0\n" or any(x["exit"] for x in cold["calls"].values())):
        raise ValueError("bindkit independent inputs or rebuild")
    a, b = checks["calls"], session["calls"]
    reject = ("missing-product altered-product path reserved overlap order nowitness limit nosep decimal "
              "invalid empty unknown marker bare missingunit malformed nostream").split()
    denied = "occupied deny-1 deny0 deny1 deny510 deny512 repeat readonly1 readonly240 readonly241 readonly305 readonly306".split()
    if ({k:x["exit"] for k,x in a.items() if x["exit"]}!={**dict.fromkeys(reject,2),**dict.fromkeys(denied,9),"oneLine":1}
            or {k:x["exit"] for k,x in b.items() if x["exit"]}!={"conflict":9,"collide":2,"badAnchor":2,"corrupt":2,"gap":2,"lastBusy":2}
            or a["ascending"]["image"]!=checks["match"] or a["ascending"]["reply"]!="3\n1\n"
            or a["long"]["reply"]!="1\n" or len(a["long"]["request"].splitlines())!=10000
            or any(a["verify-"+name]["image"]!=tool for name in ["self",*apps])
            or b["materialize"]["image"]!=apps["restore"]["sha"] or b["materialize"]["reply"]!="2\n1\n"
            or b["oldRead"]["reply"]!=b["newRead"]["reply"] or "依据#1#2 依据冲突" not in b["reread"]["reply"]
            or any("依据#1 预览 Y|X" not in b[tag]["reply"] for tag in ("oldNote","newNote"))):
        raise ValueError("bindkit refusal, handoff or cross-read")
    for c in calls:
        if "reply" in c and (digest(c["reply"].encode()).upper()!=c["stdout_sha"] or
                             digest(c["request"].encode()).upper()!=c["stdin_sha"]):
            raise ValueError("bindkit transcript")
    # Reconstruct the expected raw prefix by slicing the independent file
    # capture. Compare per-file identities, not the CCL rolling checks.
    anchors = {k:base64.b64decode(v,validate=True) for k,v in session["anchors"].items()}
    keys = "afterConflict restored noClobber extendW extendBoth shortTask shortBoth blind forkTask forkBoth badAnchor zero".split()
    if (anchors["original"]!=anchors["reopened"] or set(session["cases"])!=set(keys)
            or b["missing"]["reply"]!="0\n" or b["shortBoth"]["reply"]!="3\n1\n2\n1\n3\n0\n1\n0\n"
            or b["blind"]["reply"]!="1\n1\n1\n1\n1\n0\n0\n0\n" or b["forkBoth"]["reply"]!="4\n2\n2\n1\n4\n1\n1\n0\n"):
        raise ValueError("bindkit common rollback or forks")
    for key, case in session["cases"].items():
        now = case["before"]
        if now!=case["after"] or b[key]["image"]!=apps["check"]["sha"]:
            raise ValueError("bindkit read mutated state")
        if key=="badAnchor":
            continue
        old = anchors[{"blind":"shorter","zero":"empty"}.get(key,"original")]
        if digest(old).upper()!=now["anchor"] or old[:4]!=b"WB1\n":
            raise ValueError("bindkit anchor")
        answer = []
        for folder,at,width,n in (("w",10,56,old[4]),("p",15+56*old[4],184,old[5])):
            if now[folder+"/000"]!=files["demo/"+folder+"/000"]:
                raise ValueError("bindkit marker")
            rows = [now[p] for p in sorted(now) if p.startswith(folder+"/") and p!=folder+"/000"]
            common = 0
            for i in range(min(len(rows),n)):
                if digest(old[at+i*width:at+(i+1)*width]).upper()!=rows[i]:
                    break
                common += 1
            status = 4 if common<min(len(rows),n) else 3 if len(rows)<n else 2 if len(rows)>n else 1
            answer.extend((status,len(rows),n,common))
        if b[key]["reply"]!="".join(f"{x}\n" for x in answer):
            raise ValueError("bindkit prefix mismatch")


def check_station(raw):
    """Recreate the byte container and read-only grant independently of the CCL reader."""
    import zipfile
    here = "docs/evidence/station/"
    idx = json.loads(raw[STATION])
    spec = json.loads(raw["experiments/station/contract.json"])
    hashes, limits = idx["sha256"], spec["limits"]
    runs = {k:json.loads(raw[here+k+"/result.json"]) for k in "b01 b02 b03 v01 v02 v03 v04 v05".split()}
    base, change, guard, cold = (runs[k] for k in ("b03","v03","v04","v05"))
    def sha(data):
        return digest(data).upper()

    def require(ok, reason):
        if not ok:
            raise ValueError("station "+reason)

    calls = [c for r in runs.values() for c in r["calls"].values()]
    use = dict(calls=len(calls), elapsed_ms=sum(r["wall_ms"] for r in runs.values()),
               cpu_ms=sum(c["cpu_ms"] for c in calls), scratch_snapshot_bytes=sum(r["scratch_bytes"] for r in runs.values()))
    require(spec["parent"]==BINDKIT and spec["id"]==idx["id"]=="station.win64@1" and idx["platform"]=="Windows x64"
            and set(hashes)==set(probe_files(STATION)) and all(digest(raw[p])==h for p,h in hashes.items())
            and idx["claims"]==dict(self_rebuild=True,separate_grant=True,manual_revision=True,automatic_promotion=False,
                                    directory_enumeration=False,independent_seed=False,legacy_replaced=False), "scope or seal")
    require(use==idx["usage"] and len(calls)<=limits["calls"] and use["elapsed_ms"]<=limits["elapsed_ms"]
            and use["scratch_snapshot_bytes"]<=limits["scratch_mib"]*2**20
            and sum(len(raw[p]) for p in hashes)<=limits["evidence_mib"]*2**20, "accounting")
    for key,r in runs.items():
        require(not r["path"], "child environment")
        for f,h in r["inputs"].items():
            paths = (here+key+"/source/"+f,"station/"+f,"experiments/station/"+f)
            require(sha(next((raw[p] for p in paths if p in raw),b""))==h, "source version")
    for c in calls:
        require(not c["timeout"] and not c["stderr"] and c["wall_ms"]<=limits["timeout_ms"]
                and sha(c["input"].encode())==c["stdin_sha"] and sha(c["output"].encode())==c["stdout_sha"]
                and len(c["output"].encode())==c["size"], "transcript")
    require({k:r["failure"].strip() for k,r in runs.items() if not r["ok"]}==idx["failures"] and
            set(idx["failures"])=={"b02","v01","v02"} and runs["b02"]["calls"]["build"]["exit"]==2
            and json.loads(raw[here+"b02/partial.json"])["files"]==runs["b02"]["initial"]
            and all(runs[k]["calls"][tag]["exit"]==2 and not runs[k]["calls"][tag]["output"]
                    for k,tag in (("v01","foreign"),("v02","swap-view.exe"))), "partial or failed batch")

    parent = json.loads(raw["docs/evidence/bindkit/v05/result.json"])
    package = raw[here+"v05/CCL-Station-1.zip"]
    with zipfile.ZipFile(io.BytesIO(package)) as z:
        files = {p:z.read(p) for p in z.namelist() if not p.endswith("/")}
        require(len(files)==sum(not p.endswith("/") for p in z.namelist())==13 and
                {p for p in files if p.endswith(".exe")}=={"station.exe"} and
                sha(package)==cold["archive"] and {k:sha(v) for k,v in files.items()}==cold["initial"], "package")
    with zipfile.ZipFile(io.BytesIO(raw["docs/evidence/bindkit/v05/CCL-Bind-1.zip"])) as z:
        order = json.loads(raw["station/units.json"])
        units = [raw["station/engine.cclng"] if k=="@engine.cclng" else z.read(k) for k in order]
    def bundle(parts):
        return b"CCS1"+b"".join(len(s).to_bytes(3,"little") for s in parts)+b"".join(parts)

    def identities(parts):
        return {f"{i:03}":sha(s) for i,s in enumerate(parts)}

    require(len(units)==28 and files["units.json"]==raw["station/units.json"] and files["source"]==bundle(units)
            and identities(units)==base["units"] and base["compiler"]==parent["tool"]
            and len(files["source"])<=limits["source_bytes"] and len(files["station.exe"])<=limits["image_bytes"]
            and {k:sha(files[k]) for k in ("station.exe","source")}==base["initial"], "source roundtrip")
    patchpoint = bytes.fromhex("48817c2418020000000f82")
    image = files["station.exe"]
    require(image.count(patchpoint)==1 and image.index(patchpoint)+5==guard["grant"]["site"], "grant ABI")
    audit = image.replace(patchpoint,bytes.fromhex("48817c24182b0000000f82"))
    expected = {**base["initial"], "audit.exe":sha(audit), "ccl.exe":parent["tool"], "ready":sha(b"ST1\n"),
                **{k+".exe":v["sha"] for k,v in parent["apps"].items()}}
    require(base["products"]==cold["first"]==cold["second"]==expected, "generation identity")
    seq = "3\n2\n4\n5\n6\n7\n8\n9\n10\n11\n12\n"
    cc = cold["calls"]
    images = dict(build="station",verify="station",rebuild="station",audit="audit",open="view",observe="observe",
                  note="keep",save="save",recover="restore",check="check",replay="view",recall="keep",compile="ccl")
    require(all(cc[k]["image"]==expected[app+".exe"] for k,app in images.items())
            and all(cc[k]["output"]==seq for k in ("build","verify","rebuild","audit"))
            and all(not c["exit"] for c in cc.values()) and cold["anchor"]==parent["anchors"]["original"]
            and cold["recovered"]==parent["cases"]["restored"]["before"] and cc["replay"]["output"]==parent["calls"]["oldRead"]["reply"]
            and cc["observe"]["input"]==cc["open"]["output"]+files["demo/late.ints"].decode()
            and "依据#1 预览 Y|X" in cc["recall"]["output"] and cc["result"]["input"]==cc["check"]["output"]=="1\n2\n2\n2\n1\n1\n1\n1\n"
            and cc["noEvidence"]["image"]==cc["result"]["image"]==cold["example"]
            and (cc["result"]["output"],cc["noEvidence"]["output"])==("3\n","-1\n"), "handoff")

    units[6] = units[6].replace(b"ensure(size>=88",b"ensure(len(offs)==29 and size>=88")
    units[9] = units[9].replace(b"return 0",b"return 0+0")
    new = change["new"]
    require(change["roundtrip"]==base["initial"] and identities(units)==change["revised"]
            and sha(bundle(units))==change["draft"]["source"]==new["source"]
            and change["cross"]==change["draft"]["station.exe"]==new["station.exe"]
            and new["view.exe"]==change["variant"] and set(new)==set(expected)
            and {k for k in expected if new[k]!=expected[k]}=={"station.exe","source","audit.exe","view.exe"}
            and change["calls"]["revise"]["output"]==change["calls"]["compareDraft"]["output"]=="106\n109\n41\n42\n"
            and change["calls"]["behavior"]["image"]==new["view.exe"]
            and change["calls"]["behavior"]["output"]==cc["open"]["output"], "revision attribution")
    for batch in (change,guard):
        for key,case in batch["reads"].items():
            require(case["before"]==case["after"] and (key in ("occupied","header") or
                    batch["calls"][key]["image"]==expected["audit.exe"]), "write or wrong verifier")
    rc = change["calls"]
    require(rc["localPass"]["output"]==seq and rc["refusePack"]["exit"]==9 and
            all(rc[k]["exit"]==2 and rc[k]["output"]=="" for k in ("foreign","swap-source","swap-view.exe")), "mixed release")
    wrong = set(expected)-{"source","view.exe"}
    gc = guard["calls"]
    require(set(gc)==wrong|{"noBuild","noExport","occupied","header","interrupted","extra"}
            and all(gc[k]["exit"]==(9 if k in ("noBuild","noExport") else 2) and not gc[k]["output"]
                    for k in gc if k!="extra") and gc["extra"]["output"]==seq and gc["extra"]["exit"]==0
            and "bin/unlisted" in guard["reads"]["extra"]["before"], "rejection or unlisted-file boundary")
    for key in wrong:
        observed = guard["reads"][key]["before"]
        require({k for k in expected if observed.get("bin/"+k)!=expected[k]}=={key}, "corruption isolation")


def check_seed(raw):
    base = "docs/evidence/seed/"
    def load(name):
        return json.loads(raw[base + name + ".json"])

    index = load("index")
    current = index["current"]
    build, clean = load(current["build"]), load(current["clean"])
    spec = json.loads(raw["experiments/seed/contract.json"])
    image, members = index["image"], index["sha256"]
    actual = {p:digest(raw[p]) for p in REPLACED_LAUNCHERS}
    if (index["id"] != spec["id"] or index["parent"] != LIVE or not index["cpp_seed"]
            or index["scope"] != "local_public_engineering" or index["entry_sha256"] != actual
            or any(index[k] is not False for k in ("build_rust","runtime_rust","build_python","runtime_python",
                   "self_hosted","independent_toolchain","formal_freeze","autonomous_discovery"))
            or any(digest(raw[p]) != h for p,h in members.items())
            or not 0 < index["measured_ms"] <= spec["limits"]["public_wall_s"] * 1000
            or sum(len(v) for p,v in raw.items() if p.startswith(base)) > spec["limits"]["evidence_mib"]*2**20):
        raise ValueError("seed identity or scope drift")
    expected = {"seed/" + n for n in "base.hpp model.hpp front.hpp run.hpp cli.hpp session.hpp main.cpp layout.cclng build.ps1".split()}
    expected.update({"locales/registry.json", "examples/relay/main.cclng", "examples/sensebook/main.cclng",
                     "examples/chuzhi/live.cclng", "examples/chuzhi/desk.cclng"})
    files = expected | REPLACED_LAUNCHERS | {"seed/check.ps1","examples/relay/start.ints"}
    package = load(current["package"])
    if (set(build["sources"]) != expected or set(clean["inputs"]) != files
            or any(digest(raw[p]) != h.lower() for m in (build["sources"], clean["inputs"]) for p,h in m.items())
            or build["target"] != "x86_64-w64-mingw32" or build["sha256"].lower() != image
            or not clean["passed"] or len(clean["builds"]) != 2 or not clean["invalid_source"]["exit"]
            or "layout bootstrap failed" not in clean["invalid_source"]["output"]
            or any(not b["cached"] or b["sha256"] != image or b["calls"] != 41 for b in clean["builds"])
            or clean["zip"] != package["source"] or not package["checked"]
            or any(package["files"][n] != image for n in ("ccl.exe","chuzhi.exe"))
            or load("clean01")["passed"] or load("clean02")["passed"]
            or load("check03")["passed"] or load("entry02")["passed"]
            or current["extractions"] != ["restore3","restore4"]):
        raise ValueError("seed build mismatch")
    layout = build["layout"]
    if (not layout["verified"] or not layout["bad_target_rejected"] or layout["first_fetch"] != "symbolic blocks"
            or layout["back_edge"] != [9,3,4,3,2,0,-1,0,-1,-1]
            or not layout["generation1"] or layout["generation1"] != layout["generation2"]):
        raise ValueError("seed layout mismatch")
    def checked(name, n):
        obj = load(name)
        if (not obj["passed"] or obj["environment"] != ["SystemRoot","PATH="] or len(obj["calls"]) != n
                or obj["images"] != {"ccl.exe":image,"chuzhi.exe":image}):
            raise ValueError("seed isolation mismatch")
        return obj

    for case in (*current["extractions"],current["check"],current["entry"]):
        calls = {c["case"]:c for c in checked(case,41)["calls"]}
        if (len(calls) != 41 or json.loads(calls["layout"]["stdout"]) != layout
                or json.loads(calls["repo-boundary"]["stdout"])["diagnostic"]["code"] != "E_LOCALE_MISSING"
                or json.loads(calls["explicit-project"]["stdout"])["output"] != ["42"]
                or calls["deny"]["stdout"].split()[1] != "4" or calls["stale"]["stdout"].split()[1] != "3"
                or not all(calls[k]["exit"] == 1 for k in ("corrupt","locked","collision","bad-schema"))):
            raise ValueError("seed negative control mismatch")
    before = json.loads(raw["docs/evidence/live/proof01.json"])
    after = checked(current["proof"],15)
    def public(c):
        # Confirmation tokens must be ephemeral. Keep the entire rest of the output.
        return c["case"], c["args"], c["exit"], re.sub(r"确认 [0-9a-f]{16}", "确认 ?", c["stdout"].replace("\r",""))
    resume = load(current["resume"])
    if (any(before[k] != after[k] for k in ("start","final","conventions"))
            or list(map(public,before["calls"])) != list(map(public,after["calls"]))
            or not resume["passed"] or resume["digest"].lower() != image
            or [c["before"] != c["after"] for c in resume["calls"]] != [False,True,False,True]):
        raise ValueError("seed continuity mismatch")
    report = load(current["differential"])
    rows = report["rows"]
    runs = [r["priorRun"] for r in rows if isinstance(r.get("priorRun"),dict)]
    if (report["reference"].lower() != before["images"]["ccl.exe"] or report["candidate"].lower() != image
            or len({r["path"] for r in rows}) != len(rows) or report["failures"]
            or any(not r["match"] or r["candidate"] != r["prior"] or r["prior"] == "reject:E_CLI"
                   or r.get("priorRun") != r.get("newRun") for r in rows)
            or len(rows) != 143 or sum(bool(re.fullmatch("[A-F0-9]{64}",r["prior"])) for r in rows) != 121
            or sum("priorRun" in r for r in rows) != 28 or len(runs) != 24
            or sum(v["fault"] == "E_DIV_ZERO" for v in runs) != 2 or any(v["live"] != 0 for v in runs)
            or index["claims"] != dict(isolated_builds=2,isolated_calls_per_build=41,live_comparison_calls=15,
                    old_state_calls=4,canonical_ir=121,matching_rejections=22,executions=24,
                    runtime_faults=2,early_rejections_in_run=4)):
        raise ValueError("seed comparison mismatch")


def check_relay(raw):
    base = "docs/evidence/relay/"
    index = json.loads(raw[RELAY])
    contract = json.loads(raw["experiments/relay/contract.json"])
    members = index["sha256"]
    if (index["scope"] != "PUBLIC_PROBE_ONLY" or index["id"] != contract["id"]
            or index["base"] != contract["base"] or index["goals"] != ["N06","N07","N13","N17"]
            or any(index[k] is not False for k in ("runtime_python","independent_build",
                                                    "autonomous_discovery","formal_freeze"))
            or index["rust_bootstrap"] is not True or len(members) != 19
            or any(digest(raw[p]) != h for p,h in members.items())):
        raise ValueError("relay evidence or scope mismatch")
    log = [json.loads(s) for s in raw[base+"usage.jsonl"].splitlines()]
    direct = json.loads(raw[base+"direct-01/direct.json"])["calls"]
    observations = dict(calls=sum(e["calls"] for e in log)+len(direct),cpu_s=sum(e["cpu"] for e in log+direct),
                        wall_s=sum(e["wall"] for e in log+direct),bench_peak_bytes=max(e["peak_commit"] for e in log),
                        direct_peak_bytes=None,bytes_excluding_index=sum(len(raw[p]) for p in members if p.startswith(base)))
    limits = contract["limits"]
    if ([(e["stage"], e["calls"], e["passed"]) for e in log] !=
            [("pre-01",1,False), ("pre-02",12,True), ("public-01",104,True), ("audit-01",0,True)]
            or len(direct)!=4 or any(c["code"]!=0 for c in direct)
            or index["s0"] != json.loads(raw[REUSE])["interpreter"]
            or any(e["s0"]!=index["s0"] for e in log)
            or any(digest(raw[p])!=h for e in log[1:] for p,h in e["source"].items())
            or index["observed"]!=observations or any(observations[k]>limits[k] for k in ("cpu_s","wall_s","calls"))
            or observations["bench_peak_bytes"]>limits["peak_mib"]*2**20
            or observations["bytes_excluding_index"]+len(raw[RELAY])>limits["output_mib"]*2**20):
        raise ValueError("relay run or budget mismatch")


def check_bootstrap(raw):
    path = "docs/evidence/b1/"
    batch = path + "public-01/"
    index = json.loads(raw[B1])
    required = {"examples/b1/seed.cclng", "examples/b1/self.txt", "experiments/b1/review.py",
                path + "review.json", path + "audit-meter.jsonl",
                *(batch + name for name in ("identity.json", "inputs.json", "rows.json",
                                            "processes.jsonl.gz", "self-frame.txt", "final.json"))}
    if (index["goals"] != ["N13"] or index["batch"] != "public-01"
            or index["decision"] != "limited-expression-only"
            or any(index[k] is not False for k in ("compiler_built", "independent_toolchain",
                                                   "self_hosted", "formal_freeze"))
            or not required <= set(index["sha256"]) == set(probe_files(B1))
            or any(digest(raw[p]) != h for p, h in index["sha256"].items())):
        raise ValueError("B1 evidence, scope or identity mismatch")
    for source, h in json.loads(raw[batch + "inputs.json"]).items():
        snapshot = batch + "snapshot/" + Path(source).name + ".txt"
        if index["sha256"].get(snapshot) != h or (source != "experiments/e1/v1/meter.py"
                                                  and index["sha256"].get(source) != h):
            raise ValueError("B1 source snapshot mismatch")
    review = json.loads(raw[path + "review.json"])
    final = json.loads(raw[batch + "final.json"])
    contract = json.loads(raw["experiments/b1/contract.json"])
    if (contract["id"] != index["version"] or contract["budget"] != index["limits"]
            or final["verdict"] != "public-complete"
            or index["observed"]["ccl_calls"] != final["ccl_calls"]
            or digest(raw[batch + "self-frame.txt"]) != index["self_frame"]
            or review["self_check"]["frame_sha256"] != index["self_frame"]
            or review["frames"] != 91 or review["groups"]["negative-control"] != 2
            or any(review[k] != v for k, v in index["counts"].items())):
        raise ValueError("B1 receipt mismatch")


def check_rebuild(raw):
    base = "docs/evidence/b2/"
    index = json.loads(raw[B2])
    members = index["sha256"]
    required = {base + p for p in ("public-01/raw.jsonl.gz", "public-01/g2.txt", "public-01/all.json",
                                  "public-01/sources.json", "review.json", "clean-01/inputs.json",
                                  "clean-01/damage/g3.status", "clean-01/padding/task.status",
                                  "clean-01/recovery/result.words", "clean-01/normal/result.words")}
    if (index["goal"] != "N13" or index["previous"] != B1 or index["id"] != "b2.ma-r6@1"
            or index["decision"] != "restricted-ma-rebuild" or index["self_assembling"] is not True
            or any(index[k] is not False for k in ("self_interpreter", "full_self_hosting",
                                                   "independent_toolchain", "formal_freeze"))
            or not required <= set(members) == set(probe_files(B2))
            or any(digest(raw[k]) != v for k, v in members.items())):
        raise ValueError("B2 evidence, scope or identity mismatch")
    for path, h in json.loads(raw[base + "public-01/sources.json"]).items():
        snapshot = base + "public-01/snapshot/" + path.replace("/", "_") + ".txt"
        if members.get(snapshot) != h or (path in raw and digest(raw[path]) != h):
            raise ValueError("B2 source snapshot mismatch")
    contract = json.loads(raw["experiments/b2/contract.json"])
    review = json.loads(raw[base + "review.json"])
    if (contract["id"] != index["id"] or contract["budget"] != index["limits"]
            or any(index["summary"].get(k) != review[k] for k in
                   ("image_words", "native_sha256", "ccl_calls", "negative_fixed_point", "generator_status"))
            or review["negative_fixed_point"] is not True or review["image_words"] != 344
            or review["native_sha256"] != members[base + "public-01/g2.txt"]
            or review["standalone"]["padding"]["task"] != [5, 65536, 28, 1]
            or members[base + "clean-01/normal/result.words"] != members[base + "clean-01/recovery/result.words"]):
        raise ValueError("B2 result mismatch")


def check_interpreter(raw):
    base = "docs/evidence/b2d/"
    index = json.loads(raw[B2D])
    members = index["sha256"]
    batches = ["public-01", "public-02", "public-03"]
    required = {base + name + "/" + file for name in batches for file in
                ("final.json", "identity.json", "raw.jsonl.gz", "rows.json", "snapshot.zip", "sources.json")}
    required.update(base + p for p in ("review.json", "public-01/vm.words", "public-01/table.words",
                                       "public-03/admission.json", "public-03/outer.words"))
    if (index["id"] != "b2d.ma8@1" or index["previous"] != B2 or index["goals"] != ["N13", "N15"]
            or index["decision"] != "bounded-interpreter-and-assembly" or index["batches"] != batches
            or any(index[k] is not False for k in ("full_self_hosting", "formal_freeze", "independent_toolchain"))
            or not required <= set(members) == set(probe_files(B2D))
            or any(digest(raw[k]) != h for k, h in members.items())):
        raise ValueError("B2d evidence, identity or scope mismatch")
    review = json.loads(raw[base + "review.json"])
    totals = [json.loads(raw[base + name + "/final.json"]) for name in batches]
    if (any(result["verdict"] != "complete" for result in totals)
            or [r["calls"] for r in totals] != review["calls"]
            or sum(review["calls"]) != index["observed"]["ccl_calls"]
            or index["limits"] != json.loads(raw["experiments/b2d/contract.json"])["limits"]
            or review["extra"] != ["max-labels", "jump-last"]
            or review["hosted"]["P-hosted"] != [5, 65536, 68]
            or review["hosted"]["T-hosted"] != [0, 24469, 100]
            or len(review["interpreted"]) != 15 or len(review["nested"]) != 4
            or review["untrusted"] != review["diagnostics"]["bound"][1]
            or review["diagnostics"]["overflow"] != [0, 0]
            or any(review[k] != v for k, v in index["evidence"].items())):
        raise ValueError("B2d outcome mismatch")


def check_binding(raw):
    base = "docs/evidence/b3/"
    index = json.loads(raw[B3])
    paths = index["sha256"]
    required = {base + "public-01/" + p for p in ("identity.json", "sources.json", "snapshot.zip",
                "controls.json", "raw.jsonl.gz", "rows.json", "final.json")}
    required.update(base + p for p in ("precheck.json", "review.json", "audit-meter.jsonl"))
    required.update("experiments/b3/" + p for p in ("contract.json", "cases.py", "precheck.py", "prepare.py",
                                                   "probe_binding.py", "review.py"))
    required.add("examples/b3/bound.cclng")
    if (index["id"] != "b3.binding@1" or index["goals"] != ["N13", "N15"]
            or index["batch"] != "public-01" or index["previous"] != B2D
            or index["decision"] != "bounded-read-only-alias"
            or any(index[k] is not False for k in ("full_self_hosting", "formal_freeze",
                                                    "independent_toolchain", "interactive_runtime"))
            or set(paths) != required or any(digest(raw[p]) != h for p, h in paths.items())):
        raise ValueError("B3 evidence or scope mismatch")
    pre, final, review = [json.loads(raw[base+p]) for p in
                          ("precheck.json", "public-01/final.json", "review.json")]
    samples = [pre, final, *(json.loads(line) for line in raw[base+"audit-meter.jsonl"].splitlines())]
    totals = dict(ccl_calls=sum(t.get("calls", 0) for t in samples),
                  cpu_s=sum(t["cpu"] for t in samples), wall_s=sum(t["wall"] for t in samples),
                  peak_commit_bytes=max(t["peak_commit"] for t in samples),
                  evidence_bytes_excluding_index=sum(len(raw[p]) for p in paths if p.startswith(base)))
    limits = json.loads(raw["experiments/b3/contract.json"])["limits"]
    if (final["verdict"] != "complete" or index["limits"] != limits or totals != index["observed"]
            or totals["ccl_calls"] != review["calls"] or review != index["review"]
            or review["boundary"]["385"] != ["shared"] or review["boundary"]["577"] != []
            or review["counts"]["failed_after_stage"] != 27 or review["terminal_rebuild_tested"] is not False
            or index["table"] != dict(required_words=pre["table_frame"], physical_limit=1112,
                                      min_dispatch_steps=pre["dispatch_lower_bound"], steps_limit=65536,
                                      executed_nested=False)):
        raise ValueError("B3 result mismatch")


def check_translation(raw):
    base = "docs/evidence/b4/"
    index = json.loads(raw[B4])
    required = {"examples/b4/verify_run.cclng"}
    required.update("experiments/b4/" + p for p in ("contract.json", "cases.py", "probe_b4.py",
                                                    "prepare.py", "review.py", "association.py",
                                                    "link.py", "check_link.py", "link.json"))
    required.update(base + p for p in ("review.json", "association.json", "link-review.json",
                                       "audit-correction.json", "audit-meter.jsonl"))
    required.update({base + "public-01/failure.json", base + "public-02/policy.json"})
    for batch in ("public-01", "public-02", "link-01"):
        required.update(base + batch + "/" + p for p in ("identity.json", "sources.json", "snapshot.zip",
                        "raw.jsonl.gz", "rows.json", "final.json"))
    paths = index["sha256"]
    if (index["id"] != "b4.translation@1" or index["goals"] != ["N13", "N15"]
            or index["previous"] != B3 or index["batch"] != "public-02" or index["failed"] != ["public-01"]
            or index["decision"] != "bounded-checked-handoff"
            or any(index[k] is not False for k in ("formal_freeze", "independent_toolchain",
                                                    "full_self_hosting", "concurrent_runtime"))
            or set(paths) != required or any(digest(raw[p]) != h for p, h in paths.items())):
        raise ValueError("B4 evidence or scope mismatch")
    failed, final, review, association = [json.loads(raw[base+p]) for p in
        ("public-01/final.json", "public-02/final.json", "review.json", "association.json")]
    correction = json.loads(raw[base+"audit-correction.json"])
    initial = json.loads(raw[base+"link-01/sources.json"])
    readers = ("experiments/b4/check_link.py", "experiments/b4/review.py")
    if (correction["differing_keys"] != ["edges"] or correction["json_roundtrip_same"] is not True
            or correction["readers"] != {k: dict(snapshot=initial[k], current=paths[k]) for k in readers}):
        raise ValueError("B4 audit correction mismatch")
    link = json.loads(raw[base+"link-review.json"])
    more = json.loads(raw[base+"link-01/final.json"])
    samples = [failed, final, more, *(json.loads(line) for line in raw[base+"audit-meter.jsonl"].splitlines())]
    totals = dict(ccl_calls=sum(t.get("calls", 0) for t in samples),
                  cpu_s=sum(t["cpu"] for t in samples), wall_s=sum(t["wall"] for t in samples),
                  peak_commit_bytes=max(t["peak_commit"] for t in samples),
                  evidence_bytes_excluding_index=sum(len(raw[p]) for p in paths if p.startswith(base)))
    limits = json.loads(raw["experiments/b4/contract.json"])["limits"]
    if (totals != index["observed"] or limits != index["limits"]
            or any(totals[k] > limits[k] for k in ("cpu_s", "wall_s", "ccl_calls"))
            or totals["peak_commit_bytes"] > limits["commit_mib"] * 1024**2
            or totals["evidence_bytes_excluding_index"] + len(raw[B4]) > limits["output_mib"] * 1024**2
            or failed["verdict"] != "failed" or failed["calls"] != 2 or final["verdict"] != "complete"
            or final["calls"] != review["calls"] or final["calls"] != 94
            or index["review"] != {k:v for k,v in review.items() if k not in ("build","controls","costs","cost_fields")}
            or review["source_runs"] != 19 or review["before_fetch_rejections"] != 38
            or review["failed_after_stage"] != 7 or review["wrong_word"] != [27, 1, 7]
            or review["chain"] != [388, 36, 24] or association != index["association"]
            or association["detached"] != [-8, 7] or association["expected"] != [11, 7]
            or association["kind"] != "saved-receipts-only" or association["calls"] != 0
            or association["trusted_capture_required"] is not True or index["link"] != link
            or more["verdict"] != "complete" or more["calls"] != 11 or len(link["edges"]) != 6
            or link["checked"]["read-z"] != [9,0,0,0] or link["checked"]["swap"] != [9,0,0,0]
            or link["direct"]["read-z"] != [0,2,0,0] or link["direct"]["read-a"] != [0,4,1,0,37]):
        raise ValueError("B4 result mismatch")


def check_handoff(raw):
    base = "docs/evidence/b5/"
    index = json.loads(raw[B5])
    files = index["sha256"]
    requirements = {
        "examples/b5/": "chain.cclng events.txt",
        "experiments/b5/": "contract.json budget.py cases.py isolation.py precheck.py prepare.py review.py runner.py semantics.py",
        base: "usage.jsonl precheck/inputs.json precheck/predictions.json review/results.json",
        base+"minimal/": "demo.json P-P.json P-T.json T-P.json during-build.json during-output.json restart.json sources.json summary.json",
        base+"public-01/": "environment.json policy.json raw.jsonl.gz rows.json snapshot.zip sources.json",
    }
    required = {folder+name for folder,names in requirements.items() for name in names.split()}
    if (index["id"] != "b5.in-process@1" or index["goals"] != ["N13", "N15"]
            or index["previous"] != B4 or index["decision"] != "local-verified-chain"
            or any(index[k] is not False for k in ("formal_freeze", "full_self_hosting", "independent_toolchain",
                                                    "concurrent_runtime", "no_bootstrap_required"))
            or set(files) != required or any(digest(raw[k]) != h for k,h in files.items())):
        raise ValueError("B5 evidence or scope mismatch")
    samples = [json.loads(line) for line in raw[base+"usage.jsonl"].splitlines()]
    totals = dict(ccl_calls=sum(t["calls"] for t in samples),
                  cpu_s=sum(t["cpu"] for t in samples), wall_s=sum(t["wall"] for t in samples),
                  peak_commit_bytes=max(t["peak_commit"] for t in samples),
                  evidence_bytes_excluding_index=sum(len(raw[p]) for p in files if p.startswith(base)))
    limits = json.loads(raw["experiments/b5/contract.json"])["limits"]
    result = json.loads(raw[base+"review/results.json"])
    simple = result["totals"]
    logs = json.loads(raw[base+"minimal/summary.json"])
    late = logs["during-output"]
    if (totals != index["observed"] or limits != index["limits"]
            or any(totals[k] > limits[k] for k in ("cpu_s", "wall_s", "ccl_calls"))
            or totals["peak_commit_bytes"] > limits["commit_mib"] * 1024**2
            or totals["evidence_bytes_excluding_index"] + len(raw[B5]) > limits["output_mib"] * 1024**2
            or not all(t["passed"] for t in samples)
            or [(t["action"],t["calls"]) for t in samples] !=
               [("precheck",0), ("public-01",87), ("minimal",7), ("review",0)]
            or index["review"] != {k:v for k,v in result.items() if k!="matrix"}
            or result["fused"] != 57 or result["statuses"]["0"] != 22 or result["paired"] != 6
            or result["calls"]+result["minimal"]["calls"] != totals["ccl_calls"]
            or any(simple[k]["intermediate_words"] for k in ("2","3","4","5"))
            or simple["split3"]["intermediate_words"] != 2828 or simple["split2"]["intermediate_words"] != 500
            or result["minimal"]["late_fault_same_output"] is not True
            or late["observed"] != logs["demo"]["observed"] or late["fault"]["code"] != "E_STEPS"
            or late["accepted"] is not None or logs["restart"]["accepted"] != [1,1,2,1,1,0,1]):
        raise ValueError("B5 result mismatch")


def check_b6(raw):
    """A valid archive of an interrupted preflight must stay interrupted."""
    base = 'docs/evidence/b6/'
    index = json.loads(raw[B6])
    members = index['sha256']
    required = {
        'examples/b6/': 'expand.ma loop.ma manual.ma',
        'experiments/b6/': 'contract.json cases.json probe.py binding.py review.py audit.py countercheck.py',
        base: 'usage.jsonl precheck/predictions.json precheck/sources.json countercheck/results.json countercheck/probe.py.txt',
        base+'run/': 'calls.json environment.json error.json raw.jsonl.gz probe.py.txt binding.py.txt',
        base+'audit/': 'independent.json costs.json sources.json',
    }
    if (set(members) != {p+f for p,names in required.items() for f in names.split()}
            or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b6.local-binding@1" or index["previous"] != B5
            or index["goals"] != ["N13","N15"] or index["decision"] != "incomplete"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","complete"))):
        raise ValueError("B6 archive or scope mismatch")
    for stage in ("precheck", "audit"):
        for path, h in json.loads(raw[base+stage+"/sources.json"]).items():
            # The live trial runner has a corrected schedule. Retain the exact failed version.
            source = (base+"run/"+Path(path).name+".txt"
                      if path in ("experiments/b6/probe.py", "experiments/b6/binding.py") else path)
            if source not in raw or digest(raw[source]) != h:
                raise ValueError(f"B6 input drift: {source}")
    usage = [json.loads(line) for line in raw[base+"usage.jsonl"].splitlines()]
    totals = dict(ccl_calls=sum(t["calls"] for t in usage), cpu_s=sum(t["cpu"] for t in usage),
                  wall_s=sum(t["wall"] for t in usage), peak_commit_bytes=max(t["peak_commit"] for t in usage),
                  evidence_bytes_excluding_index=sum(len(raw[p]) for p in members if p.startswith(base)))
    check = json.loads(raw[base+"audit/independent.json"])
    limits = json.loads(raw["experiments/b6/contract.json"])["limits"]
    post = json.loads(raw[base+"countercheck/results.json"])
    if (index["observed"] != totals or index["planned"] != 84 or index["missing"] != ["fault/last/gen"]
            or check["status"] != "incomplete" or check["missing"] != index["missing"]
            or check["expected_calls"] != 84 or check["calls"] != 83
            or len(post["schedule"]) != 84 or post["schedule"][-1:] != index["missing"]
            or post["completed"] is not False or set(check["offline_faults"]) != {"first"}
            or [(t["action"],t["calls"],t["passed"]) for t in usage] !=
               [("precheck",0,True),("run",83,False),("audit",0,True),("countercheck",0,True)]
            or any(totals[k] > limits[k] for k in ("cpu_s","wall_s","ccl_calls"))
            or totals["peak_commit_bytes"] > limits["commit_mib"] * 1024**2
            or totals["evidence_bytes_excluding_index"] + len(raw[B6]) > limits["output_mib"] * 1024**2):
        raise ValueError("B6 interruption or budget mismatch")


def check_probe_usage(raw, manifest, expected):
    base = manifest.rsplit("/", 1)[0]+"/"
    index = json.loads(raw[manifest])
    limits = json.loads(raw["experiments/"+Path(base).name+"/contract.json"])["limits"]
    usage = [json.loads(line) for line in raw[base+"usage.jsonl"].splitlines()]
    totals = dict(ccl_calls=sum(t["calls"] for t in usage), cpu_s=sum(t["cpu"] for t in usage),
                  wall_s=sum(t["wall"] for t in usage), peak_commit_bytes=max(t["peak_commit"] for t in usage),
                  evidence_bytes_excluding_index=sum(len(raw[p]) for p in index["sha256"] if p.startswith(base)))
    if (index["observed"] != totals or [(t["action"], t["calls"], t["passed"]) for t in usage] != expected
            or any(totals[k] > limits[k] for k in ("cpu_s","wall_s","ccl_calls"))
            or totals["peak_commit_bytes"] > limits["commit_mib"] * 1024**2
            or totals["evidence_bytes_excluding_index"] + len(raw[manifest]) > limits["output_mib"] * 1024**2):
        raise ValueError(f"{Path(base).name.capitalize()} usage mismatch")


def check_b6b(raw):
    """Keep the failed development check and the one independent comparison distinct."""
    base = "docs/evidence/b6b/"
    index = json.loads(raw[B6B])
    members = index["sha256"]
    required = {
        "examples/b6b/": "a.ma b.ma window.cclng",
        "experiments/b6b/": "contract.json protocol.py run_probe.py review.py",
        base: "usage.jsonl",
        base+"precheck/": "sources.json error.json run_probe.py.txt protocol.py.txt",
        base+"precheck-02/": "sources.json predictions.json syntax.json",
        base+"run/": "sources.json environment.json gates.json cost.json raw.jsonl.gz batch.cclng",
        base+"review/": "independent.json source.json",
    }
    if (set(members) != {p+f for p,names in required.items() for f in names.split()}
            or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b6b.direct-reuse@1" or index["previous"] != B6
            or index["scope"] != "PROBE_ONLY" or index["goals"] != ["N13","N15"]
            or index["decision"] != "fixed_default_expansion_conditional"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain"))):
        raise ValueError("B6b evidence or scope mismatch")
    load = lambda name: json.loads(raw[base+name+".json"])
    if load("precheck-02/sources") != load("run/sources"):
        raise ValueError("B6b sources changed")
    for stage in ("precheck/sources", "run/sources", "review/source"):
        for path, h in load(stage).items():
            source = base+"run/"+path if path == "batch.cclng" else path
            if stage.startswith("precheck/") and path in ("experiments/b6b/protocol.py","experiments/b6b/run_probe.py"):
                source = base+"precheck/"+Path(path).name+".txt"
            if source not in raw or digest(raw[source]) != h:
                raise ValueError(f"B6b input drift: {source}")
    check_probe_usage(raw, B6B, [("precheck",0,False),("precheck-02",1,True),("run",96,True),("review",0,True)])
    review = load("review/independent")
    costs, plan = load("run/cost"), load("precheck-02/predictions")
    gates = load("run/gates")
    if (load("precheck-02/syntax")["code"] != 0 or list(costs) != plan["schedule"]
            or not (review["calls"] == len(costs) == index["planned"] == 96)
            or not (review["sessions"] == index["sessions"] == 8224)
            or review["s0_steps"] != sum(c["steps"] for c in costs.values())
            or review["ma8_fetches"] != sum(c["fetch"] for c in costs.values())
            or review["batch_sha256"] != members[base+"run/batch.cclng"]):
        raise ValueError("B6b result or budget mismatch")
    if (len(gates) != 118 or len(plan["controls"]) != len(gates)
            or {g["name"]:g["status"] for g in gates} != plan["controls"]
            or Counter(g["status"] for g in gates) != index["controls"]
            or index["controls"] != {"wrong":12,"unknown":4,"stale":6,"invalid":4,"revoked":4,"pass":88}
            or [g["name"] for g in gates if g["status"] == "pass"] !=
               [name for name in costs if not name.endswith("/build")]):
        raise ValueError("B6b release mismatch")
    cold = review["cold_s0_steps"]
    if set(cold) != {"A2","B2","A4","B4"} or any(
            set(w) != {"one","s16","s128","s512","reload"} or
            not (w["s512"]["G"] < w["s512"]["F"] and w["s128"]["G"] > w["s128"]["F"])
            for w in cold.values()):
        raise ValueError("B6b comparison scope mismatch")
    for group, windows in cold.items():
        for window, counts in windows.items():
            for route in "FGH":
                build = 0 if route == "F" else costs[f"{group}/{route}/build"]["steps"]
                if counts[route] != build + costs[f"{group}/{route}/{window}"]["steps"]:
                    raise ValueError("B6b generation cost missing")


def check_b7(raw):
    """The post-review witness is outside the original comparison."""
    base = "docs/evidence/b7/"
    index = json.loads(raw[B7])
    members = index["sha256"]
    required = {
        "examples/b7/": "verify.ma",
        "experiments/b7/": "contract.json workload.py run_probe.py preflight.py review.py edge.py",
        base: "usage.jsonl",
        base+"precheck/": "error.json run_probe.py.txt sources.json workload.py.txt",
        base+"precheck-02/": "predictions.json sources.json",
        base+"run/": "cost.json environment.json gates.json raw.jsonl.gz sources.json",
        base+"review/": "independent.json sources.json",
        base+"countercheck/": "cost.json edge.py.txt finding.json initial-index.json plan.json raw.jsonl.gz review.py.txt workload.py.txt",
    }
    if (set(members) != {p+f for p,names in required.items() for f in names.split()}
            or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b7.guest-validation@1" or index["goals"] != ["N13","N15"]
            or index["previous"] != B6B or index["scope"] != "PROBE_ONLY" or index["decision"] != "retain_b4"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","self_validation"))
            or index["revision"] != "offline_only" or index["post_review_finding"] != "unclassified"):
        raise ValueError("B7 archive or scope mismatch")
    check_probe_usage(raw, B7, [("precheck",0,False),("precheck-02",0,True),("run",77,True),
                                ("review",0,True),("countercheck",3,True)])
    def load(path):
        return json.loads(raw[base+path+".json"])

    def historical(path):
        if path in ("experiments/b7/workload.py", "experiments/b7/review.py"):
            return base+"countercheck/"+Path(path).name+".txt"
        return path

    for k,h in load("countercheck/initial-index")["sha256"].items():
        # The last line accounts for the post-review challenge.
        data = raw[historical(k)]
        if k == base+"usage.jsonl":
            data = b"".join(data.splitlines(keepends=True)[:-1])
        if digest(data) != h:
            raise ValueError(f"B7 original input drift: {k}")
    for phase in ("precheck","precheck-02","run","review"):
        sources = load(phase+"/sources")
        if phase != "precheck" and sources != load("run/sources"):
            raise ValueError("B7 source change")
        for path,h in sources.items():
            k = historical(path)
            if phase == "precheck" and path in ("experiments/b7/workload.py","experiments/b7/run_probe.py"):
                k = base+"precheck/"+Path(path).name+".txt"
            if k not in raw or digest(raw[k]) != h:
                raise ValueError(f"B7 source identity: {k}")

    costs, plan, review = load("run/cost"), load("precheck-02/predictions"), load("review/independent")
    edge = load("countercheck/finding")
    events = load("run/gates")
    if (list(costs) != plan["jobs"] or not (index["original_calls"] == review["calls"] == len(costs) == 77)
            or not (index["post_review_calls"] == len(load("countercheck/cost")) == 3)
            or review["s0_steps"] != sum(t["steps"] for t in costs.values())
            or [review[k] for k in ("cases","accepted","rejected","unresolved","applications","builds")]
               != [30,10,18,2,10,4]
            or Counter(e["status"] for e in events) != {"grant":10, "reject":18, "unresolved":2}
            or [e["name"]+"/app" for e in events if e["status"]=="grant"] !=
               [k for k in costs if k.endswith("/app")]
            or load("countercheck/plan")["raw"] != members[base+"run/raw.jsonl.gz"]
            or load("countercheck/plan")["script"] != members[base+"countercheck/edge.py.txt"]
            or edge["validator"] != [5,65536,1,0] or edge["baseline"] != [0,1,0,0]
            or edge["application_calls"] != 0 or edge["observed"] != "unclassified"
            or edge["expected"] != "unresolved"):
        raise ValueError("B7 comparison or counterexample mismatch")


def check_b8(raw):
    """Separate static code data and compiled controls from execution evidence."""
    base = "docs/evidence/b8/"
    index = json.loads(raw[B8])
    members = index["sha256"]
    required = {
        "examples/b8/": "direct.cclng emit.cclng",
        "experiments/b8/": "cases.json contract.json review.py audit.py modes.py run_probe.py leaf.c",
        base: "usage.jsonl",
        base+"precheck/": "environment.json plan.json raw.jsonl.gz sources.json",
        base+"run/": "environment.json raw.jsonl.gz sources.json",
        base+"review/": "report.json sources.json",
    }
    if (set(members) != {p+f for p,names in required.items() for f in names.split()}
            or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b8.static-leaf@1" or index["goals"] != ["N13","N14","N20"]
            or index["previous"] != B7 or index["scope"] != "PROBE_ONLY"
            or index["decision"] != "bounded_static_encoding"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain",
                                                  "native_execution","candidate_object_file"))):
        raise ValueError("B8 evidence or scope mismatch")
    check_probe_usage(raw, B8, [("precheck",3,True),("run",64,True),("review",0,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    sources = load("run/sources")
    s0 = json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]
    if (sources != load("precheck/sources") or sources != load("review/sources")
            or any(path not in raw or digest(raw[path]) != h for path,h in sources.items())
            or load("precheck/environment") != load("run/environment")
            or s0 not in load("run/environment")["tools"].values()):
        raise ValueError("B8 source or tool identity mismatch")
    plan, report = load("precheck/plan"), load("review/report")
    if (len(set(plan["jobs"])) != 64 or plan["target"] != "x86_64-w64-mingw32"
            or [report[k] for k in ("programs","pairs","images","invalid","comparisons")] !=
               [16,196,32,16,6272] or len(report["controls"]) != 14
            or report["sizes"] != {"0":355,"1":313} or len(report["images_by_case"]) != 32
            or index["post_review"] != dict(distinct=24, swapped_baseline="rejected",
                unreachable_retarget="rejected", modes=[dict(register=8,wide=15),
                                                      dict(register=8,wide=5,short=8,skip=2)])):
        raise ValueError("B8 coverage or mode mismatch")


def check_b9(raw):
    """Bind the failed prefix, unchanged writer, later offline review and separate frame checks."""
    raw = {**raw, "runtime/bound_input.rs": raw[PRE_LIVE+"bound_input.rs.txt"]}
    base = "docs/evidence/b9/"
    index = json.loads(raw[B9])
    members = index["sha256"]
    common = "environment.json raw.jsonl.gz sources.json"
    snapshots = "audit.py cases.json coff.cclng common.py contract.json hand.py review.py run_probe.py"
    required = {
        "examples/b9/": "coff.cclng",
        "experiments/b9/": "audit.py cases.json common.py contract.json hand.py recover.py review.py run_probe.py",
        base: "usage.jsonl",
        base+"hand/": common+" result.json",
        base+"precheck-01/": common+" plan.json",
        base+"run/": common+" error.json objects.zip "+" ".join(n+".txt" for n in snapshots.split()),
        base+"review/": "report.json sources.json",
        base+"boundary/": common,
    }
    if (set(members) != {p+f for p,names in required.items() for f in names.split()}
            or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b9.static-coff@1" or index["goals"] != ["N13","N14","N20"]
            or index["previous"] != B8 or index["scope"] != "PROBE_ONLY"
            or index["decision"] != "interrupted_at_empty_input" or index["candidate_object_file"] is not True
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain",
                                                  "native_execution","linked","main_complete"))):
        raise ValueError("B9 evidence or scope mismatch")
    check_probe_usage(raw, B9, [("hand",1,True),("precheck-01",0,True),("run",14,False),
                               ("review",0,True),("boundary",11,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    initial, before, after = (load(k+"/sources") for k in ("hand","run","review"))
    probe = "experiments/b9/"
    changes = {probe+"audit.py",probe+"run_probe.py"}
    if (len(initial) != 16 or set(initial) | changes != set(before)
            or before != load("precheck-01/sources") or after != load("boundary/sources")
            or set(after) != set(before) | {probe+"recover.py","runtime/bound_input.rs"}
            or {k:v for k,v in before.items() if k not in changes} != initial
            or any(path not in raw or digest(raw[path]) != h for group in (initial,after)
                   for path,h in group.items())
            or any(digest(raw[base+"run/"+Path(p).name+".txt"]) != h for p,h in before.items()
                   if p.startswith((probe,"examples/b9/")))
            or any(load(k+"/environment") != load("hand/environment") for k in ("precheck-01","run","boundary"))
            or json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]
               not in load("run/environment")["tools"].values()):
        raise ValueError("B9 snapshot or environment mismatch")
    plan, report = load("precheck-01/plan"), load("review/report")
    if (plan["calls"] != 25 or plan["tool_calls"] != 33 or len(report["cases"]) != 11
            or list(report["cases"]) != plan["labels"] or report["interrupted"] is not True
            or report["input_fault"] != "E_INPUT_EMPTY" or report["invalid"] != []
            or "invalid/empty" not in load("run/error")["traceback"] or len(set(report["unrun"])) != 11
            or report["distinct"] != 10 or report["template"] != 5 or len(report["controls"]) != 10
            or index["separate_boundary"] != dict(cases=11,expected_output=[-1],steps=8868)):
        raise ValueError("B9 interruption or supplementary coverage mismatch")


def check_b10(raw):
    """One static reference, under an explicit provenance ledger. No linked address."""
    base = "docs/evidence/b10/"
    index = json.loads(raw[B10])
    common = "environment.json sources.json raw.jsonl.gz"
    required = {
        "examples/b10/": "resolve.cclng",
        "experiments/b10/": "capture.py cases.json contract.json probe.py protocol.py review.py",
        base: "usage.jsonl", base+"dry/": common, base+"precheck-01/": common+" plan.json",
        base+"run/": common+" results.json", base+"review/": "sources.json report.json",
    }
    members = index["sha256"]
    if (set(members) != {p+f for p,names in required.items() for f in names.split()}
            or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b10.static-reference@1" or index["goals"] != ["N13","N14","N20"]
            or index["previous"] != B9 or index["scope"] != "PROBE_ONLY"
            or index["decision"] != "bounded_static_correspondence"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain",
                     "native_execution","linked","address_written","source_identity_from_bytes"))):
        raise ValueError("B10 evidence or scope mismatch")
    check_probe_usage(raw, B10, [("dry",0,True),("precheck-01",3,True),("run",28,True),("review",0,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    before, sources = load("dry/sources"), load("run/sources")
    if (len(before) != 12 or len(sources) != 27 or B9 not in before
            or not before.items() <= sources.items() or sources != load("precheck-01/sources")
            or sources != load("review/sources") or any(p not in raw or digest(raw[p]) != h
                                                        for p,h in sources.items())
            or not load("dry/environment") == load("precheck-01/environment") == load("run/environment")
            or load("run/environment")["tools"]["s0"] != json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]):
        raise ValueError("B10 input or environment drift")
    report, plan, results = load("review/report"), load("precheck-01/plan"), load("run/results")
    labels = [r[0] for r in json.loads(raw["experiments/b10/cases.json"])["cases"]]
    rows = report["cases"]
    if (len(rows) != plan["planned"] or len(rows) != 28 or plan["tools"] != 12
            or list(rows) != labels or list(results) != labels
            or any(not results[k].items() <= rows[k].items() for k in rows)
            or Counter(str(r["receipt"][0]) for r in rows.values()) != report["counts"]
            or report["counts"] != {"0":13,"-1":5,"1":2,"2":2,"3":2,"4":2,"5":2}
            or rows["other-mode"]["receipt"] != [5] or rows["mode-unknown"]["receipt"] != [4]
            or rows["changed-offset"]["receipt"] != [0,0,32] or rows["second-owner"]["receipt"] != [0,1,0]
            or report["direct"]["same"] != 21 or report["by_name"]["same"] != 24):
        raise ValueError("B10 case drift")


def check_b11(raw):
    """CCL generation, a failed comparison prefix and a disjoint supplement."""
    base = "docs/evidence/b11/"
    index = json.loads(raw[B11])
    common = "environment.json sources.json raw.jsonl.gz"
    source = "cases.json compare.py contract.json probe.py record.py review.py"
    entries = "emit.cclng resolve.cclng"
    copies = " ".join(s+".txt" for s in (source+" "+entries).split())
    required = {
        "examples/b11/": entries, "experiments/b11/": source,
        base: "usage.jsonl", base+"precheck-01/": common+" plan.json",
        base+"generate/": common+" objects.zip", base+"compare/": common+" error.json "+copies,
        base+"review/": "sources.json report.json", base+"supplement/": common+" results.json",
    }
    members = index["sha256"]
    if (set(members) != {p+f for p,names in required.items() for f in names.split()}
            or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b11.readonly-emission@1" or index["goals"] != ["N13","N14","N20"]
            or index["previous"] != B10 or index["scope"] != "PROBE_ONLY"
            or index["decision"] != "generated_without_as_comparison_interrupted"
            or index["generation_tools"] != ["s0"]
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain",
                     "native_execution","linked","address_written","comparison_complete"))):
        raise ValueError("B11 evidence or scope mismatch")
    check_probe_usage(raw, B11, [("precheck-01",4,True),("generate",22,True),("compare",33,False),
                               ("review",0,True),("supplement",5,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    before, after = load("generate/sources"), load("review/sources")
    env = load("generate/environment")
    s0 = json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]
    if (len(before) != 36 or set(before) != set(after) or B10 not in before
            or not load("precheck-01/sources") == before == load("compare/sources")
            or after != load("supplement/sources")
            or {p for p in before if before[p]!=after[p]} !=
               {"experiments/b11/"+p+".py" for p in ("record","probe","compare")}
            or any(p not in raw or digest(raw[p]) != h for p,h in after.items())
            or any(digest(raw[base+"compare/"+Path(p).name+".txt"]) != h
                   for p,h in before.items() if "/b11/" in p)
            or env["s0_path"] or env["tools"] != {"s0":s0} or env["entries"] != ["examples/b11/emit.cclng"]
            or any(load(k+"/environment")["tools"]["s0"] != s0 for k in ("precheck-01","compare","supplement"))):
        raise ValueError("B11 source or tool mismatch")

    report = load("review/report")
    controls = report["reconstructed"]["controls"]
    rest = load("supplement/results")
    expected = json.loads(raw["experiments/b11/cases.json"])["controls"]
    if (report["interrupted"] is not True or "withdraw-neighbor" not in load("compare/error")["traceback"]
            or load("precheck-01/plan")["compare"] != 38 or report["controls"] != 8
            or list(controls) != expected[:8] or list(rest) != report["unrun"] or list(rest) != expected[8:]
            or [report[k] for k in ("count","matched","fixed","invalid","size","gnu")] != [12,10,7,10,1598,5222]
            or report["counterexample"] != {"shared":[4],"isolated":[0,0,0]}
            or controls["withdraw-used"]["reference"] != [4] or rest["withdraw-neighbor"]["reference"] != [0,0,0]
            or any(controls[k]["full_object"] or controls[k]["reference"][0] != 0 for k in ("literal","export"))):
        raise ValueError("B11 comparison or supplement mismatch")


def check_b12(raw):
    """Static pair generation. Local binding, declaration and receipt identity are distinct."""
    base = "docs/evidence/b12/"
    index = json.loads(raw[B12])
    common = "environment.json sources.json raw.jsonl.gz"
    required = {
        "examples/b12/": "pair.cclng",
        "experiments/b12/": "cases.json contract-cases.json contract.json probe.py protocol.py delivery.py review.py",
        base: "usage.jsonl", base+"precheck-01/": common+" plan.json",
        base+"run/": common+" results.json objects.zip", base+"review/": "sources.json report.json",
    }
    members = index["sha256"]
    if (set(members) != {p+f for p,names in required.items() for f in names.split()}
            or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b12.declared-pair@1" or index["goals"] != ["N11","N13","N14","N20"]
            or index["previous"] != B11 or index["scope"] != "PROBE_ONLY"
            or index["decision"] != "bounded_pair_generation"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain",
                     "native_execution","linked","address_written","actual_delivery","cache_measured"))):
        raise ValueError("B12 evidence or scope mismatch")
    check_probe_usage(raw, B12, [("precheck-01",7,True),("run",60,True),("review",0,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    sources, env = load("run/sources"), load("run/environment")
    if (len(sources) != 24 or not {B8,B9,B10,B11} <= sources.keys()
            or not load("precheck-01/sources") == sources == load("review/sources")
            or any(p not in raw or digest(raw[p]) != h for p,h in sources.items())
            or load("precheck-01/environment") != env or env["path"] != ""
            or env["sha256"] != json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]):
        raise ValueError("B12 input or environment drift")
    report, cases = load("review/report"), json.loads(raw["experiments/b12/cases.json"])
    trials = report["trials"]
    costs = report["costs"]
    if (load("precheck-01/plan")["planned"] != 60 or list(load("run/results")) != list(cases["requests"])
            or list(report["tickets"]) != list(cases["requests"]) or list(trials) != cases["checks"]
            or [report[k] for k in ("count","distinct","bytes")] != [10,8,2846]
            or [costs[k]["calls"] for k in ("joint","split","invalid")] != [10,40,10]
            or [sum(t[k] for t in trials.values()) for k in ("local_match","whole","byte_match")] != [13,11,10]
            or [k for k,t in trials.items() if t["eligibility"]=="eligible"] != ["clean","unrelated","restore"]
            or any(trials[k]["eligibility"]!="other-call" for k in ("other-mode","repeat","mixed","split"))):
        raise ValueError("B12 handoff or coverage mismatch")


def check_b13(raw):
    """In-call reuse of two bounded buffers. No target execution or persistent cache."""
    base = "docs/evidence/b13/"
    index = json.loads(raw[B13])
    common = "environment.json sources.json raw.jsonl.gz"
    required = {
        "examples/b13/": "edits.cclng",
        "experiments/b13/": "cases.json contract.json probe.py series.py review.py",
        base: "usage.jsonl", base+"precheck-01/": common+" plan.json",
        base+"run/": common+" results.json timings.json", base+"review/": "sources.json report.json",
    }
    members = index["sha256"]
    if (set(members) != {p+f for p,names in required.items() for f in names.split()}
            or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b13.edit-series@1" or index["goals"] != ["N02","N05","N11","N13","N19","N20"]
            or index["previous"] != B12 or index["scope"] != "PROBE_ONLY"
            or index["decision"] != "bounded_reuse_steps_only"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","native_execution",
                   "linked","actual_delivery","streaming","persistent_cache","wall_time_advantage"))):
        raise ValueError("B13 evidence or scope mismatch")
    check_probe_usage(raw, B13, [("precheck-01",9,True),("run",122,True),("review",0,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    sources, env = load("run/sources"), load("run/environment")
    prefix, _ = raw["examples/b12/pair.cclng"].split(b"fn main():")
    if (len(sources) != 24 or not {B12, "examples/b13/edits.cclng", "experiments/b13/review.py"} <= sources.keys()
            or not load("precheck-01/sources") == sources == load("review/sources")
            or any(p not in raw or digest(raw[p]) != h for p,h in sources.items())
            or load("precheck-01/environment") != env or env["path"] != ""
            or env["driver_sha256"] != digest(prefix + raw["examples/b13/edits.cclng"])
            or env["sha256"] != json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]):
        raise ValueError("B13 input or environment drift")
    plan, results, report = load("precheck-01/plan"), load("run/results"), load("review/report")
    cases = json.loads(raw["experiments/b13/cases.json"])
    lanes = ("full","whole","part")
    totals = report["totals"]
    savings = {key:min(report["costs"][key+"/"+m]["steps"] for m in lanes[:2])
                   - report["costs"][key+"/part"]["steps"] for key in cases}
    if (not plan["forged_origin_rejected"] or plan["planned"] != 122 or report["versions"] != 25
            or list(results) != list(cases) or list(cases) != ["data","layout","repeat","cold","fence"]
            or any(set(results[key]) != set(lanes) or len(cases[key]) != 5 or
                   any(len(results[key][m]) != 5 for m in lanes) for key in cases)
            or [totals[m]["calls"] for m in (*lanes,"single","split","prefix")] != [5,5,5,25,80,2]
            or [totals[m]["reused"] for m in lanes] != [0,4,12]
            or any(totals[m]["rejected"] != 2 for m in lanes)
            or [v["offset"] for v in results["layout"]["part"]] != [16,32,32,32,16]
            or [v.get("origins") for v in results["fence"]["part"]] != [[1,1],None,[3,3],None,[5,5]]
            or report["steps_saved_vs_better_simple"] != savings
            or report["keep_local"] is not (savings["data"] > 0 and savings["layout"] > 0)
            or totals["part"]["checked_ns"] <= totals["full"]["checked_ns"]):
        raise ValueError("B13 revision or cost mismatch")


def check_b14(raw):
    """B8 ordered contract, with behavior and origin claims kept separate."""
    base = "docs/evidence/b14/"
    index = json.loads(raw[B14])
    common = "environment.json sources.json raw.jsonl.gz"
    required = {
        "examples/b14/": "check.cclng",
        "experiments/b14/": "cases.json contract.json independent.json probe.py protocol.py",
        base: "usage.jsonl", base+"precheck-01/": common+" plan.json",
        base+"run/": common+" results.json", base+"review/": "sources.json report.json",
    }
    members = index["sha256"]
    if (set(members) != {p+f for p,names in required.items() for f in names.split()}
            or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b14.static-translation-check@1" or index["goals"] != ["N11","N13","N14","N20"]
            or index["previous"] != B13 or index["scope"] != "PROBE_ONLY"
            or index["decision"] != "bounded_ordered_check"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","native_execution",
                                                  "linked","general_equivalence","origin_verified"))):
        raise ValueError("B14 evidence or scope mismatch")
    check_probe_usage(raw, B14, [("precheck-01",9,True),("run",63,True),("review",0,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    sources, env = load("run/sources"), load("run/environment")
    if (len(sources) != 17 or not {B8,B13,"docs/evidence/b13/run/raw.jsonl.gz","experiments/b8/review.py",
                                   "examples/b14/check.cclng","experiments/b14/independent.json"} <= sources.keys()
            or not load("precheck-01/sources") == sources == load("review/sources")
            or any(p not in raw or digest(raw[p]) != h for p,h in sources.items())
            or load("precheck-01/environment") != env or env["path"] != ""
            or env["sha256"] != json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]):
        raise ValueError("B14 input or environment drift")
    results, report = load("run/results"), load("review/report")
    separate = json.loads(raw["experiments/b14/independent.json"])
    labels = [r["trace"][0] for r in results.values()]
    counts = {str(i):labels.count(i) for i in range(4)}
    gaps = [k for k,r in results.items() if r["trace"][0] == 2 and not r["sample"]["differences"]]
    if (load("precheck-01/plan")["planned"] != 63 or len(results) != 47 or len(separate) != 9
            or any(results["independent/"+r["name"]]["trace"][0] != r["expect"] for r in separate)
            or counts != {"0":1,"1":32,"2":9,"3":5} or counts != report["counts"]
            or any(r["sample"]["differences"] for r in results.values() if r["trace"][0] == 1)
            or gaps != ["paired/dead/counter","paired/commute/counter"] or gaps != report["no_witness"]
            or report["paired"] != 32 or report["positive"] != 24
            or report["baselines"] != {"fixed_match":{"matched":9,"false_matches":0},
                                       "either_match":{"matched":16,"false_matches":0}}
            or report["costs"]["generate"]["calls"] != 16
            or sum(v["calls"] for v in report["costs"].values()) != 63):
        raise ValueError("B14 coverage or claim mismatch")


def check_b15(raw):
    """Static whole-object inputs. A reference, a declaration and an origin differ."""
    base = "docs/evidence/b15/"
    index = json.loads(raw[B15])
    common = "environment.json sources.json raw.jsonl.gz"
    required = {
        "examples/b15/": "objects.cclng",
        "experiments/b15/": "cases.json contract.json review.py probe.py protocol.py",
        base: "usage.jsonl", base+"precheck-02/": common+" plan.json",
        base+"run/": common+" results.json", base+"review/": "sources.json report.json",
    }
    snapshot = [path+f for path,names in required.items() if not path.startswith(base) for f in names.split()]
    failed = base+"precheck-01/"
    required[failed] = common+" error.json "+" ".join(Path(p).name+".txt" for p in snapshot)
    members = index["sha256"]
    if (set(members) != {p+f for p,names in required.items() for f in names.split()}
            or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b15.object-check@1" or index["goals"] != ["N11","N13","N14","N20"]
            or index["previous"] != B14 or index["scope"] != "PROBE_ONLY"
            or index["decision"] != "bounded_object_check"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","native_execution",
                                                  "linked","address_written","actual_delivery","origin_from_bytes"))):
        raise ValueError("B15 evidence or scope mismatch")
    check_probe_usage(raw, B15, [("precheck-01",3,False),("precheck-02",11,True),("run",57,True),("review",0,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    sources, env = load("run/sources"), load("run/environment")
    before = load("precheck-01/sources")
    prefix, _ = raw["examples/b14/check.cclng"].split(b"fn main():")
    if (len(sources) != 28 or not {B8,B9,B11,B12,B14,*snapshot} <= sources.keys()
            or not load("precheck-02/sources") == sources == load("review/sources")
            or any(p not in raw or digest(raw[p]) != h for p,h in sources.items())
            or before.keys() != sources.keys()
            or [p for p in before if before[p] != sources[p]] != ["examples/b15/objects.cclng"]
            or any(before[p] != digest(raw[failed+Path(p).name+".txt"]) for p in snapshot)
            or b"E_NAME" not in raw[failed+"error.json"]
            or load("precheck-01/environment")["driver_sha256"] != digest(prefix+raw[failed+"objects.cclng.txt"])
            or load("precheck-02/environment") != env or env["path"] != ""
            or env["driver_sha256"] != digest(prefix+raw["examples/b15/objects.cclng"])
            or env["sha256"] != json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]):
        raise ValueError("B15 failure or dependency drift")
    cases = json.loads(raw["experiments/b15/cases.json"])
    results, report = load("run/results"), load("review/report")
    fields = ("local","whole","byte_match","original_pair")
    if (load("precheck-02/plan")["planned"] != 57 or report["trials"] != 38 or len(results) != 38
            or list(results) != [k+"/"+v for k,group in cases["controls"].items() for v in group]
            or [report["costs"][k]["calls"] for k in ("original","direct","rebuild","inspect")] != [6,7,6,38]
            or report["totals"] != {f:sum(r[f] for r in results.values()) for f in fields}
            or [report["totals"][f] for f in fields] != [22,16,11,7]
            or results["base/low_tag"]["reply"][8:] != [1,2,9,-2147483648,0]
            or results["base/normal_zero"]["reply"][8:] != [0,-1,-1,0,0]
            or [results[k+"/clean"]["reply"][3] for k in ("base","moved")] != [16,32]):
        raise ValueError("B15 scope or coverage mismatch")


def check_b16(raw):
    """Pin interrupted stages, transport change and limited joint coverage separately."""
    base = "docs/evidence/b16/"
    index = json.loads(raw[B16])
    common = "environment.json sources.json raw.jsonl.gz"
    originals = ["examples/b16/"+f for f in ("apply.cclng","lower.cclng")]
    originals += ["experiments/b16/"+f for f in ("cases.json","contract.json","probe.py","protocol.py","review.py")]
    added = {"examples/b16/unpack.cclng","experiments/b16/transport.json"}
    failed = common+" error.json "+" ".join(Path(p).name+".txt" for p in originals)
    groups = {"":"usage.jsonl","precheck-01/":common+" plan.json","run/":failed,"supplement/":failed,
              "transport/":common+" results.json","review/":"sources.json report.json"}
    expected = {base+p+f for p,files in groups.items() for f in files.split()} | added | set(originals)
    members = index["sha256"]
    if (members.keys() != expected or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b16.word-lowering@1" or index["goals"] != ["N01","N11","N13","N15","N20"]
            or index["previous"] != B15 or index["scope"] != "PROBE_ONLY"
            or index["decision"] != "interrupted_with_separate_transport_check"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","native_execution",
                                                  "self_hosted","uninterrupted_run"))):
        raise ValueError("B16 evidence or scope mismatch")
    check_probe_usage(raw, B16, [("precheck-01",10,True),("run",0,False),("supplement",43,False),
                               ("transport",59,True),("review",0,True)])

    def load(name):
        return json.loads(raw[base+name+".json"])

    first, second, final = (load(k+"/sources") for k in ("run","supplement","transport"))
    env, after = load("run/environment"), load("transport/environment")
    packed = raw["examples/b16/lower.cclng"].replace(b"    let d = read_ints()\n",raw["examples/b16/unpack.cclng"])
    if (len(final) != 20 or not {B10,B14,B15,*originals,*added} <= final.keys()
            or first != load("precheck-01/sources") or final != load("review/sources")
            or first.keys() != second.keys() or final.keys()-added != first.keys()
            or {k for k in first if first[k]!=second[k]} != {"experiments/b16/probe.py","experiments/b16/protocol.py"}
            or [k for k in second if second[k]!=final[k]] != ["experiments/b16/probe.py"]
            or any(digest(raw[k]) != h for k,h in final.items())
            or any(digest(raw[base+stage+"/"+Path(p).name+".txt"]) != src[p]
                   for stage,src in (("run",first),("supplement",second)) for p in originals)
            or b"not enough values to unpack" not in raw[base+"run/error.json"]
            or b"E_INPUT_ELEMENTS" not in raw[base+"supplement/error.json"]
            or not env == load("precheck-01/environment") == load("supplement/environment")
            or env["sha256"] != json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]
            or after != {**env,"programs":{**env["programs"],"packed":digest(packed)}}):
        raise ValueError("B16 snapshot, dependency or transport drift")
    merged, report = load("transport/results"), load("review/report")
    results, tables = merged["results"], merged["tables"]
    if (load("precheck-01/plan")["planned"] != 101 or len(tables) != report["tables"] or len(tables) != 8
            or len({tuple(t) for t in tables.values()}) != 6 or len(results) != report["trials"] or len(results) != 40
            or len(merged["rejected"]) != report["rejected"] or report["rejected"] != 13
            or Counter(r["status"] for r in results.values()) != report["outcomes"]
            or report["outcomes"] != {"OK":21,"E_BOUNDS":10,"E_OVERFLOW":9}
            or report["template"] != {"match":23,"outside":10,"different":7}
            or report["packed"] != {"lower/driver":[13809,3454],"reject/dupe":[11165,2793]}
            or [sum(v["calls"] for v in report[k].values()) for k in ("prefix_costs","costs")] != [42,59]):
        raise ValueError("B16 joint coverage mismatch")


def check_b17(raw):
    """A measured prefix is not a whole function or a lossless source map."""
    base = "docs/evidence/b17/"
    index = json.loads(raw[B17])
    common = "environment.json sources.json raw.jsonl.gz"
    groups = {"examples/b17/":"derive.cclng execute.cclng",
              "experiments/b17/":"contract.json cases.json review.py protocol.py probe.py",
              base:"usage.jsonl",base+"precheck-01/":common+" plan.json",
              base+"run/":common+" results.json",base+"review/":"sources.json report.json"}
    members = index["sha256"]
    if (members.keys() != {p+f for p,names in groups.items() for f in names.split()}
            or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b17.guarded-reads@1" or index["goals"] != ["N01","N08","N11","N13","N20"]
            or index["previous"] != B16 or index["scope"] != "PROBE_ONLY" or index["decision"] != "guard_prefix_only"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","native_execution",
                                                  "self_hosted","whole_function","source_grouping_preserved"))):
        raise ValueError("B17 evidence or scope mismatch")
    check_probe_usage(raw,B17,[("precheck-01",14,True),("run",120,True),("review",0,True)])

    def load(name):
        return json.loads(raw[base+name+".json"])

    sources,env = load("run/sources"),load("run/environment")
    programs = env["programs"]
    derive = raw["examples/b16/lower.cclng"].split(b"fn main():")[0]+raw["examples/b17/derive.cclng"].replace(
        b"    # Insert B16 unpack here.\n",raw["examples/b16/unpack.cclng"])
    execute = raw["examples/b16/apply.cclng"].split(b"fn main():")[0]+raw["examples/b17/execute.cclng"]
    if (len(sources) != 21 or not {B14,B15,B16,*(p for p in members if not p.startswith(base))} <= sources.keys()
            or any(digest(raw[k]) != h for k,h in sources.items())
            or not load("precheck-01/sources") == sources == load("review/sources")
            or load("precheck-01/environment") != env or env["path"] != ""
            or env["sha256"] != json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]
            or programs["derive"] != digest(derive) or programs["execute"] != digest(execute)):
        raise ValueError("B17 dependency drift")
    cases = json.loads(raw["experiments/b17/cases.json"])
    results,report = load("run/results"),load("review/report")
    rows,tables = results["results"],results["tables"]
    if (load("precheck-01/plan")["planned"] != 120 or list(tables) != list(cases["groups"])
            or list(rows) != [k+"/"+v for k,labels in cases["groups"].items() for v in labels]
            or not len(tables) == report["tables"] == 8 or not len(rows) == report["trials"] == 34
            or not len({tuple(t) for t in tables.values()}) == report["distinct"] == 6
            or not tables["origin"] == tables["split"] == tables["rename"]
            or results["rejected"] != {k:[-1] for k in cases["invalid"]+cases["bad_tables"]}
            or not len(results["rejected"]) == report["rejected"] == 10
            or not Counter(r["prefix"] for r in rows.values()) == report["outcomes"] == {"PASS":15,"REJECT":17,"E_BOUNDS":2}
            or not sum(len(r["attempts"]) for r in rows.values()) == report["attempted_bytes"] == 1221
            or not [k for k,r in rows.items() if r["prefix"]=="PASS" and r["full"]==0] == report["later_reject"]
            or len(report["later_reject"]) != 5
            or [report["costs"][k]["calls"] for k in ("derive","execute","plain","traced","reject")] != [8,34,34,34,10]):
        raise ValueError("B17 coverage mismatch")
    for mode,counts in (("fixed",(9,3)),("eager",(4,6))):
        changed = [k for k,r in rows.items() if r[mode][0] != r["prefix"]]
        trace = [k for k,r in rows.items() if r[mode][0] == r["prefix"] and r[mode][1] != r["attempts"]]
        if ((len(changed),len(trace)) != counts or report["offline"][mode] !=
                dict(status_change=changed,trace_only=trace,attempted_bytes=sum(len(r[mode][1]) for r in rows.values()))):
            raise ValueError("B17 offline control mismatch")


def check_b18_bindings(cases,run):
    """Post-run check against the task list, separate from Batch.use's receipt-derived source."""
    expected = {}
    for label in cases["direct"]:
        src = label if label in cases["builds"] else "exact"
        expected["unit/"+label] = (src,src)
    for src,labels in cases["next"].items():
        for label in labels:
            expected[f"next/{src}/{label}"] = (src,src)
            if src=="exact":
                expected["bare/exact/"+label] = (src,src)
    for src in cases["regenerate"]:
        expected["rebuild/"+src] = ("exact","exact")
        expected["verify/"+src] = (src,"again_"+src)
    expected["next/again_reverse/second"] = ("reverse","again_reverse")
    gates = run["gates"]
    actual = {k:(g["source"],g["receipt"]) for k,g in gates.items() if g["identity"] and g["semantic"]}
    if actual != expected or any(gates[k]["tape"]!=run["tapes"][receipt] for k,(_,receipt) in expected.items()):
        raise ValueError("B18 task to receipt mismatch")


def check_b18(raw):
    """Pin source, product, execution boundary and evidence for the second extraction."""
    base = "docs/evidence/b18/"
    index = json.loads(raw[B18])
    common = "environment.json sources.json raw.jsonl.gz"
    groups = {"examples/b18/":"build.cclng compact.cclng machine.cclng",
              "experiments/b18/":"contract.json cases.json link.py review.py protocol.py probe.py",
              base:"usage.jsonl",base+"precheck-01/":common+" plan.json",
              base+"run/":common+" results.json",base+"review/":"sources.json report.json"}
    members = index["sha256"]
    if (members.keys() != {p+f for p,names in groups.items() for f in names.split()}
            or any(digest(raw[k]) != h for k,h in members.items())
            or index["id"] != "b18.prefix-transfer@1" or index["goals"] != ["N01","N08","N11","N13","N15"]
            or index["previous"] != B17 or index["scope"] != "PROBE_ONLY"
            or index["decision"] != "limited_prefix_transfer_keep_direct"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","native_execution",
                                                  "self_hosted","host_wiring_removed","speedup"))):
        raise ValueError("B18 evidence or scope mismatch")
    check_probe_usage(raw,B18,[("precheck-01",14,True),("run",98,True),("review",0,True)])

    def load(name):
        return json.loads(raw[base+name+".json"])

    sources,env = load("run/sources"),load("run/environment")
    if (len(sources)!=19 or not {B10,B14,B16,*(p for p in members if not p.startswith(base))} <= sources.keys()
            or any(digest(raw[k])!=h for k,h in sources.items())
            or not load("precheck-01/sources")==sources==load("review/sources")
            or load("precheck-01/environment")!=env or env["path"]!=""
            or env["sha256"]!=json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]):
        raise ValueError("B18 dependency drift")
    cases = json.loads(raw["experiments/b18/cases.json"])
    pre,run,report = load("precheck-01/plan"),load("run/results"),load("review/report")
    check_b18_bindings(cases,run)
    gates,tapes,rows = run["gates"],run["tapes"],run["downstream"]
    approved = [k for k,g in gates.items() if g["identity"] and g["semantic"]]
    denied = [k for k in gates if k not in approved]
    if (pre["planned"]!=98 or not len(gates)==report["checked"]==49 or not len(approved)==report["approved"]==42
            or not denied==report["refused"]==["deny/"+k for k in cases["denials"]]
            or not gates["deny/same_words_other_record"]["semantic"] or not gates["deny/no_progress"]["identity"]
            or any(gates[k]["tape"]!=tapes[gates[k]["receipt"]] for k in approved)
            or not len({tuple(gates[k]["tape"]) for k in approved})==report["distinct_approved"]==6
            or any(tapes["again_"+k]!=tapes[k] for k in cases["regenerate"])
            or report["again"]!=run["again"] or run["reused"]["result"]!=rows["exact/second"]["result"]
            or run["verification_ns"].keys()!=gates.keys() or sum(run["verification_ns"].values())!=report["verification_ns"]
            or sum(pre["verification_ns"].values())!=report["precheck_ns"]):
        raise ValueError("B18 handoff mismatch")
    if (not len(run["probes"])==report["probes"]==11 or not len(rows)==report["downstream"]==18
            or {k:r["result"][0] for k,r in rows.items()}!={k+"/"+t:v for k,m in cases["next"].items() for t,v in m.items()}
            or not sum(r["invocations"] for r in rows.values())==report["predicates"]==611
            or not sum(r["reads"] for r in rows.values())==report["comparisons"]==1356
            or rows["exact/real"]["sha256"]==rows["reverse/real"]["sha256"]
            or rows["exact/real"]["result"]!=rows["reverse/real"]["result"]
            or rows["exact/fake"]["result"]==rows["skip/fake"]["result"]
            or not run["restored"]==report["restored"]==cases["recover"]
            or [report["costs"][k]["calls"] for k in
                ("seed","unit","unit_direct","next","direct","bare","plain","fixed","rebuild","observed_seed","absent","recovery")]
                !=[8,11,11,19,19,8,8,8,2,2,1,1]):
        raise ValueError("B18 coverage mismatch")


def check_b19(raw):
    """Keep the interrupted prefix as evidence, never count it twice."""
    base = "docs/evidence/b19/"
    index = json.loads(raw[B19])
    local = "contract.json cases.json permit.py protocol.py probe.py"
    snapshots = " ".join(f+".txt" for f in ("select.cclng "+local).split())
    common = "environment.json sources.json raw.jsonl.gz "
    groups = {"examples/b19/":"select.cclng","experiments/b19/":local,
              base:"usage.jsonl",base+"precheck-01/":common+"results.json",
              base+"run/":common+"error.json "+snapshots,base+"complete/":common+"results.json",
              base+"review/":"sources.json report.json"}
    members = index["sha256"]
    if (members.keys() != {p+f for p,names in groups.items() for f in names.split()}
            or any(digest(raw[k])!=v for k,v in members.items())
            or index["id"]!="b19.caller-binding@1" or index["previous"]!=B18
            or index["goals"]!=["N01","N11","N13","N15","N20"] or index["scope"]!="PROBE_ONLY"
            or index["decision"]!="finite_caller_binding_keep_simple_registry"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","native_execution",
                                                  "self_hosted","host_wiring_removed","speedup","uninterrupted"))):
        raise ValueError("B19 scope or member mismatch")
    check_probe_usage(raw,B19,[("precheck-01",13,True),("run",4,False),("complete",69,True),("review",0,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    old,new = load("run/sources"),load("complete/sources")
    env = load("complete/environment")
    if (not old==load("precheck-01/sources") or not new==load("review/sources")
            or len(new)!=27 or old.keys()!=new.keys()
            or not {B18,"docs/evidence/b18/run/raw.jsonl.gz",*(k for k in members if not k.startswith(base))}<=new.keys()
            or any(digest(raw[k])!=h for k,h in new.items())
            or {k for k in old if old[k]!=new[k]}!={"experiments/b19/protocol.py","experiments/b19/probe.py"}
            or any(digest(raw[base+"run/"+Path(k).name+".txt"])!=old[k] for k in members if not k.startswith(base))
            or raw[base+"run/protocol.py.txt"].replace(b"C[group+'_faults']",b"C['pre_faults' if pre else 'faults']")
               != raw["experiments/b19/protocol.py"]
            or "KeyError: 'main_faults'" not in load("run/error")["traceback"]
            or not env==load("run/environment")==load("precheck-01/environment") or env["path"]!=""
            or env["sha256"]!=json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]
            or env["programs"]["select"]!=digest(raw["examples/b19/select.cclng"])):
        raise ValueError("B19 interruption or dependency mismatch")
    rows = load("complete/results")["rows"]
    report = load("review/report")["main"]
    cases = json.loads(raw["experiments/b19/cases.json"])
    denials = {r["gate"] for k,r in rows.items() if k.startswith("fault/")}
    if (set(rows)!={m+"/"+r[0] for m in ["fixed","inspect"] for r in cases["main"]} |
                     {"fault/"+r[0] for r in cases["faults"]}
            or len(rows)!=55 or denials!={"behavior","source","delivery","request","membership"}
            or Counter(r["gate"] for k,r in rows.items() if k.startswith("fault/"))!=report["denied"]
            or set(report["replayed_gate_ns"])!={"fixed/forward","inspect/forward"}
            or report["additional"]!=["cosmetic","differentorder","rightonly"]
            or [report["costs"][k]["calls"] for k in ("fixed","inspect","use_fixed","use_inspect")]!=[23,23,12,15]
            or [rows["inspect/"+k].get("seq") for k in ("forward","backward","pinned","lost","restored","sameorigin")]
               !=[7,2,1,None,1,91]
            or any(rows["inspect/"+k]["proposal"]!=[-1] for k in ("mixed","comment","unbound","ambiguous"))):
        raise ValueError("B19 coverage mismatch")
    for method,ok in (("fixed",9),("inspect",12)):
        status = Counter(str(r["result"][0]) for k,r in rows.items() if k.startswith(method+"/") and "result" in r)
        if not status==report["results"][method]=={"1":ok,"-2":2,"-4":1}:
            raise ValueError("B19 execution mismatch")


def check_b20(raw):
    """Bind both scanner versions, authorized image history and limited decisions."""
    base = "docs/evidence/b20/"
    index = json.loads(raw[B20])
    local = "cases.json contract.json probe.py protocol.py verify.py workload.py"
    snapshots = " ".join(f+".txt" for f in ("thread.cclng "+local).split())
    common = "environment.json sources.json raw.jsonl.gz "
    groups = {"examples/b20/":"thread.cclng","experiments/b20/":local,base:"usage.jsonl",
              base+"precheck-01/":common+"error.json "+snapshots,base+"precheck-02/":common+"results.json",
              base+"run/":common+"results.json",base+"review/":"sources.json report.json"}
    members = index["sha256"]
    if (members.keys()!={p+f for p,names in groups.items() for f in names.split()}
            or any(digest(raw[k])!=v for k,v in members.items())
            or index["id"]!="b20.thread-argument@1" or index["previous"]!=B19
            or index["goals"]!=["N01","N05","N11","N13","N15"] or index["scope"]!="PROBE_ONLY"
            or index["decision"]!="limited_threading_keep_independent_gate"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","native_execution",
                                                  "self_hosted","host_assembly_removed","speedup","universal_minimum"))):
        raise ValueError("B20 scope or member mismatch")
    check_probe_usage(raw,B20,[("precheck-01",1,False),("precheck-02",12,True),("run",58,True),("review",0,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    initial,src = load("precheck-01/sources"),load("run/sources")
    env = load("run/environment")
    if (len(src)!=30 or not initial.keys()==src.keys() or not src==load("precheck-02/sources")==load("review/sources")
            or not {B18,B19,"docs/evidence/b18/run/raw.jsonl.gz","experiments/b19/permit.py",
                    *(k for k in members if not k.startswith(base))}<=src.keys()
            or any(digest(raw[k])!=v for k,v in src.items())
            or {k for k in initial if initial[k]!=src[k]}!={"examples/b20/thread.cclng"}
            or any(digest(raw[base+"precheck-01/"+Path(k).name+".txt"])!=initial[k]
                   for k in members if not k.startswith(base))
            or "ValueError: ('scan',)" not in load("precheck-01/error")["traceback"]
            or not env==load("precheck-01/environment")==load("precheck-02/environment") or env["path"]!=""
            or env["sha256"]!=json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]):
        raise ValueError("B20 dependency or failed scanner snapshot mismatch")
    report = load("review/report")
    rows = load("run/results")["rows"]
    if (report["precheck"]["processes"]!=12 or report["main"]["processes"]!=58
            or report["main"]["injections"]!={"source":1,"words":1,"input":2,"program":2,"patch":3}
            or len(rows)!=56 or rows["need/original"]!=rows["need/restore"]
            or rows["need/firstpath"]["edits"]==rows["need/otherpath"]["edits"]
            or rows["all/unrelated"]["gate"]!="refused" or rows["need/unrelated"]["result"]!=[-4]
            or any("result" in r for k,r in rows.items() if k.startswith("reject/"))):
        raise ValueError("B20 coverage mismatch")
    for method,expected in (("need",(11,133,29,1408,2349)),("all",(10,294,61,1404,2340)),
                            ("fixed",(5,58,11,628,949))):
        group = [v for k,v in rows.items() if k.startswith(method+"/")]
        used = [r for r in group if r["gate"]=="allow"]
        totals = dict(edits=sum(r["edits"][1] for r in used),definitions=sum(r["edits"][3::2].count(1) for r in used),
                      calls=sum(r["calls"] for r in used),reads=sum(r["reads"] for r in used))
        if (len(group)!=15 or (len(used),*totals.values())!=expected or report["main"]["methods"][method]!=
                dict(decisions=Counter(r["gate"] for r in group),**totals)):
            raise ValueError("B20 execution mismatch")


def check_b21(raw):
    """Keep source, handoff, image and execution evidence distinct."""
    base = "docs/evidence/b21/"
    index = json.loads(raw[B21])
    batch = "environment.json sources.json raw.jsonl.gz results.json"
    groups = {"examples/b21/":"separate.cclng assemble.cclng",
              "experiments/b21/":"contract.json cases.json authority.py protocol.py probe.py",
              base:"usage.jsonl",base+"precheck-01/":batch,base+"run/":batch,
              base+"review/":"sources.json report.json"}
    members = index["sha256"]
    if (members.keys()!={p+f for p,names in groups.items() for f in names.split()}
            or any(digest(raw[k])!=v for k,v in members.items())
            or index["id"]!="b21.consumer-image@1" or index["previous"]!=B20
            or index["goals"]!=["N01","N05","N11","N13","N15","N20"] or index["scope"]!="PROBE_ONLY"
            or index["decision"]!="limited_static_assembly_keep_dynamic_alternative"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","native_execution",
                                      "self_hosted","host_transport_removed","whole_pipeline_speedup","general_specializer"))):
        raise ValueError("B21 scope or member mismatch")
    check_probe_usage(raw,B21,[("precheck-01",12,True),("run",50,True),("review",0,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    src,env = load("run/sources"),load("run/environment")
    if (len(src)!=38 or not src==load("precheck-01/sources")==load("review/sources")
            or not {B20,"examples/b16/lower.cclng","examples/b18/machine.cclng","examples/b20/thread.cclng",
                    "docs/evidence/b18/run/raw.jsonl.gz",*(k for k in members if not k.startswith(base))}<=src.keys()
            or any(digest(raw[k])!=v for k,v in src.items()) or env!=load("precheck-01/environment")
            or env["path"]!="" or env["sha256"]!=json.loads(raw["docs/evidence/b5/public-01/environment.json"])["s0"]):
        raise ValueError("B21 dependency mismatch")
    rows = load("run/results")["rows"]
    main = load("review/report")["main"]
    first,other = rows["original"],rows["opposite"]
    valid = [row for row in rows.values() if "static" in row]
    faults = [r for row in rows.values() for r in row["faults"].values()]
    if (len(rows)!=12 or len(valid)!=8 or main["processes"]!=50
            or [rows[k]["split"] for k in ("missing","duplicate","altered")]!=["definition","definition","body"]
            or rows["collision"]["edits"]!=[-1] or [first["offset"],rows["moved"]["offset"]]!=[429,4937]
            or first["source"]!=digest(raw["examples/b16/lower.cclng"]) or first["source"]!=other["source"]
            or first["static"]!=rows["restore"]["static"] or first["static"]["program"]==other["static"]["program"]
            or first["dynamic"]["program"]!=other["dynamic"]["program"] or first["static"]["size"]!=7127
            or [r["static"]["pairs"] for r in (first,other)]!=[246,422]
            or not Counter(r["gate"] for r in faults)==main["faults"]==
                    {"boundary":1,"receipt":2,"image":6,"input":1}
            or any("result" in r for r in faults)
            or any(r["static"]["result"]!=r["dynamic"]["result"] or r["static"]["gate"]!="allow"
                   or r["dynamic"]["gate"]!="allow" for r in valid)
            or {k for k,r in rows.items() if "fixed" in r and r["fixed"]["gate"]!="allow"}
               !={"relay","renamed","combined"}):
        raise ValueError("B21 assembly or handoff mismatch")


def check_b22(raw):
    """The equal output of two distinct original definitions cannot certify the source."""
    base = "docs/evidence/b22/"
    index = json.loads(raw[B22])
    batch = "environment.json sources.json raw.jsonl.gz results.json"
    groups = {"examples/b22/":"generate.cclng",
              "experiments/b22/":"contract.json cases.json compare.py protocol.py probe.py",
              base:"usage.jsonl",base+"precheck-01/":batch,base+"run/":batch,
              base+"review/":"sources.json report.json"}
    members = index["sha256"]
    if (members.keys()!={p+f for p,names in groups.items() for f in names.split()}
            or any(digest(raw[k])!=v for k,v in members.items())
            or index["id"]!="b22.single-build@1" or index["previous"]!=B21
            or index["goals"]!=["N01","N02","N11","N13","N15","N20"] or index["scope"]!="PROBE_ONLY"
            or index["decision"]!="single_build_keep_staged_for_early_checks"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","native_execution",
                        "self_hosted","host_authorization_removed","whole_pipeline_speedup","original_recoverable_from_output"))):
        raise ValueError("B22 scope or member mismatch")
    check_probe_usage(raw,B22,[("precheck-01",6,True),("run",24,True),("review",0,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    src,env = load("run/sources"),load("run/environment")
    if (len(src)!=47 or not src==load("precheck-01/sources")==load("review/sources")
            or not {B21,"examples/b16/lower.cclng","examples/b18/machine.cclng","experiments/b21/authority.py",
                    "docs/evidence/b21/run/raw.jsonl.gz","docs/evidence/b21/precheck-01/raw.jsonl.gz",
                    *(k for k in members if not k.startswith(base))}<=src.keys()
            or any(digest(raw[k])!=v for k,v in src.items()) or env!=load("precheck-01/environment")
            or env!=json.loads(raw["docs/evidence/b21/run/environment.json"])):
        raise ValueError("B22 historical dependencies or platform mismatch")
    rows = load("run/results")["rows"]
    report = load("review/report")
    main,paired = report["main"],report["paired"]
    used = {k for k,v in rows.items() if v.get("gate")=="allow"}
    faults = Counter(f["gate"] for v in rows.values() for f in v["faults"].values())
    if (len(rows)!=15 or main["processes"]!=24 or report["precheck"]["processes"]!=6
            or not used==set(paired["paired"])|{"between"} or len(used)!=9
            or not faults==main["faults"]=={"boundary":3,"plan":1,"image":3,"receipt":2,"input":1,"frame":1}
            or {k:v["stage"] for k,v in rows.items() if v["stage"]!=1}!=
               {"badframe":-1,"missing":-2,"duplicate":-2,"collision":-3,"badvm":-4}
            or rows["altered"]["gate"]!="definition" or "image" in rows["altered"]
            or not rows["original"]["image"]==rows["between"]["image"]==rows["restore"]["image"]
            or (rows["original"]["start"],rows["between"]["start"])!=(429,1089)
            or [paired[k]["processes"] for k in ("old","single","old_rejected","single_rejected")]!=[24,8,5,4]
            or main["results"]!={"1":7,"-2":1,"-4":1} or main["matches"]!=1132 or main["pairs"]!=1675):
        raise ValueError("B22 scope of comparison or rejection mismatch")


def check_b23(raw):
    """Translation, replacement policy and execution are separate obligations."""
    base = "docs/evidence/b23/"
    index = json.loads(raw[B23])
    batch = "environment.json sources.json raw.jsonl.gz results.json"
    groups = {"examples/b23/":"generate.cclng",
              "experiments/b23/":"contract.json cases.json authority.py compare.py protocol.py probe.py",
              base:"usage.jsonl",base+"precheck-01/":batch,base+"run/":batch,
              base+"review/":"sources.json report.json"}
    members = index["sha256"]
    if (members.keys()!={p+f for p,names in groups.items() for f in names.split()}
            or any(digest(raw[k])!=v for k,v in members.items())
            or index["id"]!="b23.source-tape@1" or index["previous"]!=B22
            or index["goals"]!=["N01","N02","N11","N13","N15","N20"] or index["scope"]!="PROBE_ONLY"
            or index["decision"]!="source_tape_keep_direct_and_early_gate"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","native_execution",
                        "self_hosted","host_authorization_removed","whole_pipeline_speedup","host_supplied_candidate_tape"))):
        raise ValueError("B23 scope or member mismatch")
    check_probe_usage(raw,B23,[("precheck-01",15,True),("run",63,True),("review",0,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    src,env = load("run/sources"),load("run/environment")
    if (len(src)!=55 or not src==load("precheck-01/sources")==load("review/sources")
            or not {B22,"examples/b16/lower.cclng","examples/b18/machine.cclng","examples/b18/build.cclng",
                    "experiments/b18/review.py","examples/b22/generate.cclng","experiments/b20/verify.py",
                    *(k for k in members if not k.startswith(base))}<=src.keys()
            or any(digest(raw[k])!=v for k,v in src.items()) or env!=load("precheck-01/environment")
            or env!=json.loads(raw["docs/evidence/b22/run/environment.json"])):
        raise ValueError("B23 historical dependencies or platform mismatch")
    rows,report = load("run/results")["rows"],load("review/report")
    main,paired = report["main"],report["paired"]
    used = {k for k,v in rows.items() if v.get("gate")=="allow"}
    if (len(rows)!=17 or main["processes"]!=63 or report["precheck"]["processes"]!=15
            or used!={"original","backward","alias","operands","combined","hop","edge","restore"}
            or {k:v["stage"] for k,v in rows.items() if v["stage"]!=1}!={"syntax":-5,"extra":-5,"missing":-2}
            or any("image" in v for k,v in rows.items() if k not in used)
            or main["gates"]!={"allow":8,"coverage":3,"order":2,"translation":1}
            or main["faults"]!={"translation":2,"boundary":1,"plan":1,"image":2,"input":1,"frame":2,"contract":1}
            or any(rows[a]["source"]!=rows[b]["source"] or rows[a]["tape"]!=rows[b]["tape"]
                   or rows[b]["gate"]!="order" for a,b in (("backward","pinned"),("operands","wrongfirst")))
            or not rows["original"]["image"]==rows["alias"]["image"]==rows["restore"]["image"]
            or rows["original"]["source"]==rows["alias"]["source"]
            or [paired[k]["steps"] for k in ("single","two","late","early")]!=[8084100,10949947,6028289,2200577]
            or [paired[k]["steps"] for k in ("all_single","all_two")]!=[14112389,13150524]
            or main["matches"]!=1171 or main["pairs"]!=1843):
        raise ValueError("B23 comparison or authorization mismatch")


def check_b24(raw):
    """A local correspondence or a cached verdict cannot authorize an entire consumer."""
    base = "docs/evidence/b24/"
    index = json.loads(raw[B24])
    batch = "environment.json sources.json raw.jsonl.gz results.json"
    groups = {"examples/b24/":"check.cclng",
              "experiments/b24/":"contract.json cases.json review.py protocol.py probe.py",
              base:"usage.jsonl",base+"precheck-01/":batch,base+"run/":batch,
              base+"review/":"sources.json report.json"}
    members = index["sha256"]
    if (members.keys()!={p+f for p,names in groups.items() for f in names.split()}
            or any(digest(raw[k])!=v for k,v in members.items())
            or index["id"]!="b24.reverse-check@1" or index["previous"]!=B23
            or index["goals"]!=["N01","N02","N11","N13","N15","N20"] or index["scope"]!="PROBE_ONLY"
            or index["decision"]!="local_correspondence_keep_outer_close_prefix"
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","native_execution",
                        "self_hosted","host_authorization_removed","whole_program_verified",
                        "general_equivalence","subject_execution"))):
        raise ValueError("B24 scope or member mismatch")
    check_probe_usage(raw,B24,[("precheck-01",8,True),("run",52,True),("review",0,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    src,env = load("run/sources"),load("run/environment")
    if (len(src)!=63 or not src==load("precheck-01/sources")==load("review/sources")
            or not {B23,"docs/evidence/b23/run/raw.jsonl.gz","experiments/b23/authority.py",
                    "experiments/b18/review.py",*(k for k in members if not k.startswith(base))}<=src.keys()
            or any(digest(raw[k])!=v for k,v in src.items()) or env!=load("precheck-01/environment")
            or env!=json.loads(raw["docs/evidence/b23/run/environment.json"])):
        raise ValueError("B24 historical dependencies or platform mismatch")
    rows,report = load("run/results")["rows"],load("review/report")
    main = report["main"]
    if (len(rows)!=52 or main["processes"]!=52 or report["precheck"]["processes"]!=8
            or set(main["costs"])!={"check"} or main["max_words"]!=3211
            or not Counter(r["status"] for r in rows.values())==main["status"]==
               {"ok":12,"coverage":5,"order":3,"different":15,"unfinished":4,"invalid":4,"source":4,"image":5}
            or sum(main["unlisted"].values())!=32
            or any(rows[k]["status"]!="ok" or rows[k]["outer"]!="image" for k in ("other_vm","no_call"))
            or any(rows[k]["reply"][1]!=0 for k in rows if rows[k]["status"] in ("unfinished","different"))
            or [rows[k]["status"] for k in ("exit_hidden","exit_seen","combined","combined_forward")]!=
               ["unfinished","different","ok","order"]):
        raise ValueError("B24 limited verification mismatch")


def check_b25(raw):
    """Keep the interrupted prefix, its distinct continuation and two consumers together."""
    base = "docs/evidence/b25/"
    index = json.loads(raw[B25])
    batch = "environment.json sources.json raw.jsonl.gz results.json"
    groups = {"examples/b25/":"header.cclng lower.cclng check.cclng apply.cclng reader.cclng link.cclng",
              "experiments/b25/":"contract.json cases.json external.json integration.py review.py protocol.py probe.py resume.py",
              base:"usage.jsonl",base+"review/":"sources.json report.json",
              base+"translation/":"environment.json sources.json raw.jsonl.gz error.json",
              **{base+stage+"/":batch for stage in ("precheck-01","suffix","transfer","integration")}}
    members = index["sha256"]
    expected = {p+f for p,names in groups.items() for f in names.split()}
    saved = {k:base+"translation/"+Path(k).name+".txt" for k in expected
             if not k.startswith(base) and not k.endswith("/resume.py")}
    if (members.keys()!=expected|set(saved.values()) or any(digest(raw[k])!=v for k,v in members.items())
            or any(raw[k]!=raw[snapshot] for k,snapshot in saved.items())
            or index["id"]!="b25.read-bridge@1" or index["previous"]!=B24
            or index["goals"]!=["N01","N02","N11","N13","N15","N20"] or index["scope"]!="PROBE_ONLY"
            or index["stages"]!=["B25","B26","B27"] or index["decision"]!="shared_reader_keep_direct"
            or index["translation_interrupted"] is not True
            or index["continuation"]!={"prefix":23,"suffix":4,"logical":10497,"packed":2626,"rerun_calls":0}
            or any(index[k] is not False for k in ("formal_freeze","independent_toolchain","native_execution",
                        "self_hosted","host_authorization_removed","whole_pipeline_speedup","new_cognitive_result"))):
        raise ValueError("B25 scope, interruption or member mismatch")
    check_probe_usage(raw,B25,[("precheck-01",16,True),("translation",23,False),("suffix",4,True),
                               ("transfer",54,True),("integration",44,True),("review",0,True)])

    def load(path):
        return json.loads(raw[base+path+".json"])

    old,src = load("translation/sources"),load("suffix/sources")
    env = load("translation/environment")
    if (len(old)!=28 or old!=load("precheck-01/sources")
            or not src==load("transfer/sources")==load("integration/sources")==load("review/sources")
            or src.keys()!=old.keys()|{"experiments/b25/resume.py","examples/b16/unpack.cclng"}
            or not {B24,"examples/e1/lineage.cclng","examples/b10/resolve.cclng","examples/b14/check.cclng",
                    "examples/b16/lower.cclng",*saved}<=old.keys() or any(src[k]!=v for k,v in old.items())
            or any(digest(raw[k])!=v for k,v in src.items())
            or any(load(k+"/environment")!=env for k in ("precheck-01","suffix","transfer","integration"))
            or env!=json.loads(raw["docs/evidence/b24/run/environment.json"])
            or "('limit', 'reject/duplicate')" not in load("translation/error")["traceback"]):
        raise ValueError("B25 historical dependencies or interruption mismatch")
    report = load("review/report")
    rows = load("suffix/results")["rows"]
    data = load("transfer/results")["rows"]
    apps = load("integration/results")["rows"]
    if (rows["reject/duplicate"]!=-3 or rows["reject/depth"]!=-5
            or rows["col"]["table"]!=rows["same"]["table"] or rows["alias"]["gate"]!="source"
            or report["interrupted"]["calls"]!=23 or report["translation"]["calls"]!=4
            or report["transfer"]["outcomes"]!={"OK":10,"E_OVERFLOW":4,"E_BOUNDS":10}
            or any(data["new"+n]["known_table"] for n in ("0","1"))
            or data["use/col/1"]["reads"]==data["use/swap/1"]["reads"]
            or [data["use/new"+n+"/2"]["result"] for n in ("0","1")]!=["E_OVERFLOW","E_BOUNDS"]
            or sum(k.startswith("app/") for k in apps)!=10
            or sum(v["calls"] for k,v in apps.items() if k.startswith("app/"))!=318
            or Counter(v for k,v in apps.items() if k.startswith("fault/"))!={"source":2,"outer":4,"binding":2}
            or [report["integration"]["costs"][k]["steps"] for k in ("original","silent")]!=[24325,297830]):
        raise ValueError("B25–B27 transfer or adoption mismatch")


# Keep the per-batch semantic checks independent. Use the same closed list for
# membership, reference projection and verification. No local directory scans.
BOOTSTRAP = {
    B1: check_bootstrap, B2: check_rebuild, B2D: check_interpreter, B3: check_binding,
    B4: check_translation, B5: check_handoff, B6: check_b6, B6B: check_b6b,
    B7: check_b7, B8: check_b8, B9: check_b9, B10: check_b10, B11: check_b11,
    B12: check_b12, B13: check_b13, B14: check_b14, B15: check_b15, B16: check_b16,
    B17: check_b17, B18: check_b18, B19: check_b19, B20: check_b20, B21: check_b21,
    B22: check_b22, B23: check_b23, B24: check_b24, B25: check_b25,
}
RECORDS = tuple("docs/history/" + name + ".md" for name in
                "m0 b01-03 b04-05 b06-07 b08-12 b13-15 b16-19 b20-24 b25-27".split())
# M0, B and fidelity sections from 267faebc1, including the separating blank lines.
RECORD_DIGEST = "c8c66a12ec08796b65469497909d4b0cf430017f54bc6df0e1aa0d4813549b0c"


def check_records(raw):
    chunks = []
    for path in (*RECORDS, COUNTEREXAMPLES):
        header, marker, body = raw[path].partition(b"\n## ")
        if b"**ARCHIVE_ONLY**" not in header or not marker:
            raise ValueError(f"missing historical boundary: {path}")
        original = body.replace(b"](../research/fidelity.md", b"](fidelity.md")
        original = original.replace(b"](b06-07.md#b6-", b"](#b6-")
        if path == COUNTEREXAMPLES:
            original = re.sub(rb"\]\(\.\./history/b[0-9]+-[0-9]+\.md#b", b"](bootstrap.md#b", original)
            original = original.replace(b"](bootstrap.md#b8-", b"](../research/bootstrap.md#b8-")
        else:
            original += b"\n"
        chunks.append(b"## " + original)
    if digest(b"".join(chunks)) != RECORD_DIGEST:
        raise ValueError("historical M0/B1-B27 record drift")


def sections(path, data):
    lines = data.decode("utf-8").splitlines()
    # Plans can nest a candidate under its first probe. Historical subheadings
    # stay within the record whose scope and limitations they describe.
    pattern = r"###? ([A-Z]\d+[a-z]?) (.+)" if path == PLAN else r"## ([A-Z]\d+[a-z]?) (.+)"
    for i, line in enumerate(lines):
        match = re.fullmatch(pattern, line)
        if match:
            end = next((j for j in range(i+1, len(lines)) if lines[j].startswith("## ")), len(lines))
            yield match[1].upper(), dict(file=path, lines_inclusive=[i+1, end], title=match[2])


def navigation(raw, rows, spans, decisions):
    # Each route has one home. Archived stages may share an actual evidence batch.
    routes = {r["id"]: dict(file=SPEC, lines_inclusive=spans[r["id"]], title=r["goal"],
                            decision=decisions[r["decision"]], probe=r["probe"],
                            status=r["status"]) for r in rows}
    for key, location in sections(PLAN, raw[PLAN]):
        if key in routes:
            raise ValueError("duplicate plan route: " + key)
        routes[key] = dict(**location, kind="plan")
    # A finite precheck is discoverable without assigning it the full probe's evidence slot.
    routes["N20"]["precheck"] = Q1
    routes["Q1"].update(precheck=Q1, contract="experiments/q1/contract.json")
    for key in ("N05", "N07", "N19", "N20", "C1", "I1", "Q1"):
        routes[key]["shared_probe"] = REUSE
    for key in ("N06", "N07", "N13", "N17", "C1", "L1"):
        routes[key]["runtime_probe"] = RELAY
        routes[key]["live_core"] = LIVE
        routes[key]["seed_core"] = SEED
        routes[key]["native_core"] = FORGE
    for key in ("N06", "N07", "N11", "N13", "N19", "C1"):
        routes[key]["conditional_session"] = CELL
        routes[key]["direct_core"] = DIRECT
        routes[key]["stream_core"] = TURN
        routes[key]["standalone_core"] = SUITE
    for key in ("N11", "N13", "N15"):
        routes[key]["bootstrap_root"] = BOOT_ROOT
    for key in ("N06", "N11", "N13", "N20", "C1"):
        routes[key]["recovery_observer"] = WITNESS
        routes[key]["bound_compiler"] = BINDKIT
    for key in ("N06", "N11", "N13", "N14", "N15", "N20", "C1"):
        routes[key]["station"] = STATION
    for key in ("N06", "N07", "N11", "N13", "N14", "N20", "C1"):
        routes[key]["pulse"] = PULSE
        routes[key]["tally"] = TALLY
        routes[key]["stride"] = STRIDE
        routes[key]["weave"] = WEAVE
        routes[key]["proofpath"] = PROOFPATH
        routes[key]["latch"] = LATCH
    for key in ("N05", "N11", "N13", "N14", "N20"):
        routes[key]["splice"] = SPLICE
    for key in ("N05", "N07", "N08", "N11", "N13", "N20", "C1"):
        routes[key]["triage"] = TRIAGE
    for key in ("N07", "N08", "N11", "N13", "N19", "N20", "C1"):
        routes[key]["firstcut"] = FIRSTCUT
    for key in ("N06", "N07", "N08", "N11", "N13", "N20", "C1", "Q1"):
        routes[key]["footprint"] = FOOTPRINT
        routes[key]["crosscheck"] = CROSSCHECK
    for key in ("N05", "N08", "N11", "N13", "N19", "N20", "I1", "Q1"):
        routes[key]["rebind"] = REBIND
    for key in ("N02", "N05", "N11", "N13", "N19", "N20", "I1", "Q1"):
        routes[key]["batchlink"] = BATCHLINK
    for key in ("N02", "N07", "N11", "N13", "N14", "N20", "C1", "Q1"):
        routes[key]["custody"] = CUSTODY
    for key in ("N06", "N07", "N08", "N11", "N13", "N20", "C1", "Q1"):
        routes[key]["pairstep"] = PAIRSTEP
    for key in ("N07", "N11", "N13", "N14", "N20", "C1", "Q1"):
        routes[key]["shutter"] = SHUTTER
    for key in ("N01", "N06", "N07", "N11", "N13", "N14", "N20", "C1", "Q1"):
        routes[key]["ground"] = GROUND
    for key in ("N01", "N02", "N06", "N07", "N11", "N13", "N14", "N19", "N20", "C1", "I1", "Q1"):
        routes[key]["pivot"] = PIVOT
    for key in ("N01", "N02", "N06", "N07", "N11", "N13", "N14", "N17", "N19", "N20", "C1", "I1", "Q1", "L1"):
        routes[key]["fetch"] = FETCH
    for key in ("N06", "N07", "N11", "N13", "N16", "N17", "N20", "C1", "L1", "Q1"):
        routes[key]["duet"] = DUET
    for key in ("N07", "N11", "N13", "N16", "N20", "C1", "L1", "Q1", "P1"):
        routes[key]["prism"] = PRISM
    manifests = {Path(p).parent.name.upper(): p for p in (M0, *BOOTSTRAP)}
    followups = {}
    for key, manifest in manifests.items():
        index = json.loads(raw[manifest])
        if key not in PROBE_LOGS:
            for goal in index.get("goals") or [index["goal"]]:
                followups.setdefault(goal, []).append(manifest)
    shared = {"B26": "B25", "B27": "B25"}
    for path in RECORDS:
        for key, location in sections(path, raw[path]):
            batch = shared.get(key, key)
            manifest = manifests[batch]
            routes[key] = dict(**location, kind="archive", batch=batch, evidence=manifest,
                               contract=f"experiments/{batch.lower()}/contract.json")
    for key, location in sections(COUNTEREXAMPLES, raw[COUNTEREXAMPLES]):
        routes[key]["counterexample"] = location
    for batch, aliases in (("B2", ("B2A", "B2B", "B2C")), ("B2D", ("B2E", "B2F"))):
        for key in aliases:
            routes[key] = routes[batch]
    return routes, followups


def lookup(key, root=ROOT):
    mapping = json.loads((root / MATRIX / "source-map.json").read_bytes())
    location = mapping["locations"][key.upper()]
    return dict(key=key.upper(), **location, sha256=mapping["sha256"][location["file"]])


def render(root):
    raw = {p: (root / p).read_bytes() for p in input_files()}
    spec = raw[SPEC].decode("utf-8")
    table = raw["docs/traceability/requirements.csv"].decode("utf-8")
    plan = raw[PLAN].decode("utf-8")
    decisions = {"0015": DECISION, "0016": KNOWLEDGE, "0017": FEEDBACK, "0018": FIDELITY}
    if (not spec.startswith(f"# CCL 第二代技术规范 v{VERSION}\n")
            or any(not raw[path].startswith(f"# ADR {number} ".encode())
                   for number, path in decisions.items())):
        raise ValueError("unexpected specification or decision version")
    related = {}
    for key, expected in (("N19", ["N05", "N08", "N11", "N14", "N17"]),
                          ("N20", ["N02", "N06", "N08", "N09", "N11", "N17", "N19"])):
        decision = decisions[GOAL_ROUTES[key][0]]
        related[key] = re.findall(r"^\|(N\d+) ", raw[decision].decode("utf-8"), re.M)
        if sorted(related[key]) != expected:
            raise ValueError(f"{key} cross-goal mapping mismatch")
    check_reference(raw, root)
    rows, spans = parse(spec, table)
    for verify in BOOTSTRAP.values():
        verify(raw)
    check_records(raw)
    check_q1(raw)
    check_reuse(raw)
    check_relay(raw)
    check_live(raw)
    check_seed(raw)
    check_forge(raw)
    check_cell(raw)
    check_direct(raw)
    check_turn(raw)
    check_suite(raw)
    check_boot_root(raw)
    check_witness(raw)
    check_bindkit(raw)
    check_station(raw)
    if set(json.loads(raw[PULSE])["sha256"]) != set(probe_files(PULSE)):
        raise ValueError("pulse inventory")
    pulse_audit.check(raw)
    tally_audit.check(raw)
    stride_audit.check(raw)
    weave_audit.check(raw)
    proofpath_audit.check(raw)
    latch_audit.check(raw)
    splice_audit.check(raw)
    triage_audit.check(raw)
    firstcut_audit.check(raw)
    footprint_audit.check(raw)
    crosscheck_audit.check(raw)
    rebind_audit.check(raw)
    batchlink_audit.check(raw)
    custody_audit.check(raw)
    pairstep_audit.check(raw)
    shutter_audit.check(raw)
    ground_audit.check(raw)
    pivot_audit.check(raw)
    fetch_audit.check(raw)
    duet_audit.check(raw)
    prism_audit.check(raw)
    probe = json.loads(raw[M0])
    if (probe["goals"] != [r["id"] for r in rows if r["probe"] == "M0"]
            or probe["expand"] is not False or probe["study_units"] != 24
            or set(probe["sha256"]) != set(probe_files())
            or any(digest(raw[path]) != expected for path, expected in probe["sha256"].items())):
        raise ValueError("M0 evidence, scope or identity mismatch")
    probes = re.findall(r"^## ([A-Z]\d+) ", plan, re.M)
    if len(set(probes)) != len(probes) or set(probes) != {r["probe"] for r in rows}:
        raise ValueError("probe/plan mismatch")
    md = [f"# CCL 第二代需求追踪 v{VERSION}", "",
          "[规范](../../SPEC.md) · [原表](requirements.csv) · "
          + " · ".join(f"[ADR {n}](../adr/{Path(p).name})" for n, p in decisions.items())
          + " · [验证路线](../planning/m0.md) · [原文行号与哈希](source-map.json)",
          "", "全部为开放目标。首个探针用于定位，局部观测不关闭目标。"
          "[M0](../history/m0.md) 与 [B1–B27](../research/bootstrap.md) 的原判和失败按批保留。"
          "按编号查询 [来源与证据](../research/reading-guide.md)，共用批次只算一次。", "",
          "[渐进独立](../research/bootstrap.md#哪些依赖需要优先撤去)按职责检查。"
          "[队列](../evidence/relay/index.json)与[旧入口](../evidence/live/index.json)保留原判。"
          "[默认入口](../evidence/seed/index.json)仍用 C++ 引导。[原生子集](../evidence/forge/index.json)已从给定镜像重建自身，"
          "[隔离会话](../evidence/cell/index.json)已检查并发提交与进程中断。"
          "[直接构建与落盘](../evidence/direct/index.json)已检查独立前缀及失去回复。"
          "[中文流会话](../evidence/turn/index.json)已检查进程内指认与确认失效。"
          "[独立试验包](../evidence/suite/index.json)已复核文件编译和跨进程恢复，[缩减引导](../evidence/root/index.json)核对了两代净重建和手工换代。"
          "[恢复比对](../evidence/witness/index.json)只认相对差异。N06、N11、N13 仍开放。", "",
          "N19 关联 " + "、".join(related["N19"]) + "。[跨计算与记忆的局部试验](../research/interactive-feedback.md#新增项与旧依据)已运行，I1 的实时反馈仍待验证。", "",
          "N20 关联 " + "、".join(related["N20"]) + "。[Q1 有限预检](../evidence/q1/index.json)只检验[两类问题的信息边界](../research/fidelity.md#同值换源的有限预检)。N17 的自主诊断按 L1 另验。", "",
          "|编号|目标|首个探针|量度|反证或停止信号|状态|", "|---|---|---|---|---|---|"]
    for r in rows:
        md.append("|" + "|".join(r[k].replace("|", r"\|") for k in
                                 "id goal probe measure falsifier status".split()) + "|")

    def encode(obj):
        return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"

    locations, followups = navigation(raw, rows, spans, decisions)
    return {"requirements.md": "\n".join(md) + "\n",
            "matrix-summary.json": encode(dict(version=VERSION, requirements=len(rows),
                                               open=len(rows), validated=0)),
            "source-map.json": encode(dict(source=SPEC, lines_inclusive=spans, related=related,
                                           followups=followups, locations=locations,
                                           sha256={p: digest(data) for p, data in raw.items()}))}


def check(root=ROOT, write=False):
    stale = []
    for name, text in render(root).items():
        path = root / MATRIX / name
        data = text.encode("utf-8")
        if write:
            path.write_bytes(data)
        elif not path.is_file() or path.read_bytes() != data:
            stale.append(name)
    if stale:
        raise ValueError("stale v2 projections: " + ", ".join(stale))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="regenerate just the three v2 projections")
    mode.add_argument("--lookup", metavar="ID", help="read one location from the generated source map")
    args = parser.parse_args()
    if args.lookup is not None:
        try:
            print(json.dumps(lookup(args.lookup), ensure_ascii=False, indent=2))
        except KeyError:
            parser.error("unknown identifier or stale map: " + args.lookup)
    else:
        check(write=args.write)
        print(f"CCL v{VERSION} N01–N20 open, 0 validated")
