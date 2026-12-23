"""Project v2 goals to review files. No v1 generator or evidence writer is invoked."""
import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path

import reference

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
RECEIPT = "docs/reference/receipts/s0-sum-01.json"
S0_CATALOG = "docs/reference/receipts/s0-catalog-01.json"
M0 = "docs/evidence/m0/index.json"
B1 = "docs/evidence/b1/index.json"
B2 = "docs/evidence/b2/index.json"
B2D = "docs/evidence/b2d/index.json"
B3 = "docs/evidence/b3/index.json"
B4 = "docs/evidence/b4/index.json"
B5 = "docs/evidence/b5/index.json"
PROBE_LOGS = {"M0": M0, "B1": B1}


def probe_files(manifest=M0):
    # Only explicit batches and their implementations. Never sweep other local experiments.
    prefixes = {M0: ("docs/evidence/m0/", "experiments/m0/"),
                B1: ("docs/evidence/b1/", "experiments/b1/", "examples/b1/"),
                B2: ("docs/evidence/b2/", "experiments/b2/", "examples/b2/"),
                B2D: ("docs/evidence/b2d/", "experiments/b2d/", "examples/b2d/"),
                B3: ("docs/evidence/b3/", "experiments/b3/", "examples/b3/"),
                B4: ("docs/evidence/b4/", "experiments/b4/", "examples/b4/"),
                B5: ("docs/evidence/b5/", "experiments/b5/", "examples/b5/")}[manifest]
    members = json.loads((ROOT / manifest).read_bytes())["sha256"]
    if not all(p.startswith(prefixes) and p != manifest
               and ".." not in Path(p).parts and Path(p).as_posix() == p for p in members):
        raise ValueError(f"unexpected manifest path for {manifest}")
    return tuple(members)


INPUTS = (SPEC, (MATRIX / "requirements.csv").as_posix(), DECISION, PLAN, KNOWLEDGE,
          FEEDBACK, FEEDBACK_STUDY, FIDELITY, FIDELITY_STUDY,
          "docs/research/knowledge.md", "docs/research/machine-native.md",
          "docs/research/bootstrap.md", reference.CATALOG, "tools/reference.py", RECEIPT,
          S0_CATALOG, M0, *probe_files(), B1, *probe_files(B1), B2, *probe_files(B2),
          B2D, *probe_files(B2D), B3, *probe_files(B3), B4, *probe_files(B4), B5, *probe_files(B5))
ADDITIONS = {"N16": ("0016", "L1"), "N17": ("0016", "L1"), "N18": ("0016", "D1"),
             "N19": ("0017", "I1"), "N20": ("0018", "Q1")}
RESERVED_PROBES = {probe for _, probe in ADDITIONS.values()}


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
        decision, probe = ADDITIONS.get(key, ("0015", None))
        if row["goal"] != title or row["decision"] != decision:
            raise ValueError(f"{key}: wrong title or decision")
        if (probe and row["probe"] != probe) or (not probe and row["probe"] in RESERVED_PROBES):
            raise ValueError(f"{key}: incorrect probe")
        # Probe records are scoped observations, not completed language goals.
        probe_log = PROBE_LOGS.get(row["probe"], "-")
        if (key == "N13") != (row["probe"] == "B1"):
            raise ValueError(f"{key}: incorrect bootstrap probe")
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
    if data != json.loads(raw[S0_CATALOG]):
        raise ValueError("S0 catalog projection drift")
    expected = []
    for folder, manifest in (("b1", B1), ("b2", B2), ("b2d", B2D), ("b3", B3), ("b4", B4), ("b5", B5)):
        path = f"experiments/{folder}/contract.json"
        spec = json.loads(raw[path])
        key = spec["machine_reference"]["id"] if folder == "b1" else spec["id"]
        expected.append(dict(id=key, scope="PROBE_ONLY", goal="N13", contract=path, evidence=manifest))
    if proposals != expected:
        raise ValueError("experimental reference drift")
    item = reference.check(data, root)
    receipt = json.loads(raw[RECEIPT])
    if (receipt["catalog_sha256"] != digest(raw[S0_CATALOG])
            or receipt["checker_sha256"] != digest(raw["tools/reference.py"])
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


def render(root):
    raw = {p: (root / p).read_bytes() for p in INPUTS}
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
        decision = decisions[ADDITIONS[key][0]]
        related[key] = re.findall(r"^\|(N\d+) ", raw[decision].decode("utf-8"), re.M)
        if sorted(related[key]) != expected:
            raise ValueError(f"{key} cross-goal mapping mismatch")
    check_reference(raw, root)
    rows, spans = parse(spec, table)
    check_bootstrap(raw)
    check_rebuild(raw)
    check_interpreter(raw)
    check_binding(raw)
    check_translation(raw)
    check_handoff(raw)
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
          "", "全部为开放目标。[M0](../evidence/m0/index.json)、[B1](../evidence/b1/index.json)、[B2](../evidence/b2/index.json) 与 N13、N15 的 [B2d](../evidence/b2d/index.json)、[B3](../evidence/b3/index.json)、[B4](../evidence/b4/index.json)、[B5](../evidence/b5/index.json) 仅检验局部命题，尚无第二代验收。", "",
          "N19 关联 " + "、".join(related["N19"]) + "。[交互反馈研究](../research/interactive-feedback.md)提出的 I1 尚未实施。", "",
          "N20 关联 " + "、".join(related["N20"]) + "。[保真研究](../research/fidelity.md)提出的 Q1 尚未实施。N17 的自主诊断按 L1 另验。", "",
          "|编号|目标|首个探针|量度|反证或停止信号|状态|", "|---|---|---|---|---|---|"]
    for r in rows:
        md.append("|" + "|".join(r[k].replace("|", r"\|") for k in
                                 "id goal probe measure falsifier status".split()) + "|")

    def encode(obj):
        return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"

    return {"requirements.md": "\n".join(md) + "\n",
            "matrix-summary.json": encode(dict(version=VERSION, requirements=len(rows),
                                               open=len(rows), validated=0)),
            "source-map.json": encode(dict(source=SPEC, lines_inclusive=spans, related=related,
                                           followups={"N13": [B2, B2D, B3, B4, B5], "N15": [B2D, B3, B4, B5]},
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
    parser.add_argument("--write", action="store_true", help="regenerate just the three v2 projections")
    check(write=parser.parse_args().write)
    print(f"CCL v{VERSION} {IDS[0]}–{IDS[-1]} open, 0 validated")
