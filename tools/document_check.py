"""Check source identity, preserved IDs, scoped evidence and review dependencies."""
from pathlib import Path
import csv
import hashlib
import json
import re
import naming_requirements

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs/traceability"
BASE = ROOT / "CCL_语言与编译器技术规范_v0.1.md"
EXPECTED = "A5F66CF2122D8DE0D251475B94C3B9ACF31B426A1BEE11F44E8F035EC5FCE3C9"
checks = []


def check(name, passed, details=""):
    checks.append(dict(check=name, passed=bool(passed), details=details))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


rows = list(csv.DictReader((OUT / "requirements.csv").open(encoding="utf-8-sig")))
mapping = json.loads((OUT / "source-map.json").read_text(encoding="utf-8"))
original = [r for r in rows if r["source_file"] == BASE.name]
prior = json.loads((OUT / "history/initial-baseline.json").read_text(encoding="utf-8"))
check("原始规范哈希不变", sha(BASE) == EXPECTED, sha(BASE))
coverage = [n for u in mapping["units"] for n in range(u["start"], u["end"] + 1)]
check("原规范1460行来源覆盖无重叠", coverage == list(range(1, 1461)))
check("704旧ID及原文身份保留", len(original) == 704 and {r["id"] for r in original} == {r["id"] for r in prior["rows"]})
old = {r["id"]: r for r in prior["rows"]}
check("原文条款未改写", all(hashlib.sha256(r["requirement"].encode()).hexdigest() == old[r["id"]]["requirement_sha256"] for r in original))
check("全部需求ID唯一", len({r["id"] for r in rows}) == len(rows), len(rows))
source_errors = []
for r in rows:
    path = ROOT / r["source_file"]
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    expected = " ".join("\n".join(lines[int(r["source_start"])-1:int(r["source_end"])]).split())
    if expected != r["requirement"] or sha(path) != r["source_sha256"]:
        source_errors.append(r["id"])
check("所有条款与各自来源及哈希一致", not source_errors, source_errors)
source_ids = {u["requirement_id"] for u in mapping["units"] if u["classification"] == "tracked"}
source_ids.update(u["requirement_id"] for u in mapping["supplements"])
check("来源索引和矩阵ID一致", source_ids == {r["id"] for r in rows})
fields = ["spec_phase", "subset_phase", "full_phase", "owner", "subset_status", "experiment_status", "goal_validation_status", "current_module", "test_ids", "evidence_paths"]
missing = [r["id"]+":"+f for r in rows for f in fields if not r[f]]
check("阶段责任和实验目标分栏齐全", not missing, missing)
check("12目标与15研究问题保留", all(f"G-{n:02}" in {r["id"] for r in rows} for n in range(1, 13)) and all(any(r["task_ids"] == f"Q{n:02}" for r in rows) for n in range(1, 16)))
check("长期目标未被原型或失败实验关闭", all(r["status"] != "已实现" and "未" in r["goal_validation_status"] for r in rows if r["id"].startswith("G-")))
cognition = [r for r in original if r["section"].split(".")[0] in ("12", "13")]
check("D09与P6持久认知状态不误计S0", all(r["decision_ids"] == "D09" and r["full_phase"] == "P6" and r["subset_status"] == "未实现" for r in cognition))
proposal = (ROOT / "docs/design/technical-proposal.md").read_text(encoding="utf-8")
catalog = (ROOT / "docs/planning/validation-catalog.md").read_text(encoding="utf-8")
decisions = set(re.findall(r"^## (D\d+) ", proposal, re.M))
validations = set(re.findall(r"\| (V-[A-Z]+) \|", catalog))
reference_errors = []
for r in rows:
    if set(r["decision_ids"].split("/")) - decisions:
        reference_errors.append(r["id"]+" decision")
    if set(r["validation_ids"].split("/")) - validations:
        reference_errors.append(r["id"]+" validation")
    for name in r["evidence_paths"].split(";"):
        name = name.strip()
        if name != "无" and not (ROOT / name).is_file():
            reference_errors.append(r["id"]+" evidence:"+name)
check("设计验证与证据引用存在", not reference_errors, reference_errors)
links, link_errors = 0, []
for p in ROOT.rglob("*.md"):
    if any(part in (".tools", "target", ".git") for part in p.parts) or p == BASE:
        continue
    text = p.read_text(encoding="utf-8-sig")
    for target in re.findall(r"\]\(([^)]+)\)", text):
        if "://" in target or target.startswith("#"):
            continue
        target = target.split("#")[0].strip("<>")
        links += 1
        if not (p.parent / target).exists():
            link_errors.append(str(p.relative_to(ROOT))+":"+target)
check("本地评审链接可解析", not link_errors, dict(links=links, errors=link_errors))
summary = json.loads((OUT / "matrix-summary.json").read_text(encoding="utf-8"))
check("矩阵统计与CSV一致", summary["requirements"] == len(rows) and all(sum(r["status"] == s for r in rows) == n for s,n in summary["all_status_counts"].items()))
execution = json.loads((ROOT / "docs/evidence/s0/verification.json").read_text(encoding="utf-8"))
check("真实命令与断言通过", execution["passed"] and all(r["passed"] for r in execution["records"]) and all(a["passed"] for a in execution["assertions"]), dict(commands=len(execution["records"]), assertions=len(execution["assertions"])))
manifest = json.loads((ROOT / "docs/evidence/s0/source-manifest.json").read_text(encoding="utf-8"))
changed = [name for name,h in manifest.items() if sha(ROOT / name).lower() != h.lower()]
check("交付Rust代码与测试时哈希一致", not changed, changed)
check("真实用户证据未伪造", execution["human_participants"] == 0 and execution["learnability_validated"] is False)
native = json.loads((ROOT / "docs/evidence/s0/native-probe.json").read_text())
check("手工native不冒称完整编译链", native["result"]["manual_ir"] is True and native["semantic_configuration"]["ccl_native_codegen_implemented"] is False)
bench = json.loads((ROOT / "docs/evidence/s0/benchmark.json").read_text(encoding="utf-8"))
check("基准配置与样本完整", len(bench["records"]) == 9 and sum(len(r["samples_ms"]) for r in bench["records"]) == 180 and bench["overflow_checks"] and bench["bounds_checks"] and all(sha(ROOT/r["source"]).lower() == r["input_sha256"].lower() for r in bench["records"]))
check("关联交付材料齐全", all((ROOT / p).is_file() for p in ["docs/traceability/requirements.csv", "docs/traceability/source-map.json", "docs/traceability/matrix-summary.json", "docs/planning/validation-catalog.md", "docs/planning/risks-and-research.md", "docs/audit/document-verification.json", "docs/spec/25-differentiation-v1.md"]))
naming_path = ROOT / naming_requirements.NAME
check("文件命名规范原文及哈希保留", sha(naming_path) == naming_requirements.HASH and len(naming_path.read_text(encoding="utf-8-sig").splitlines()) == 455)
naming_index = mapping["naming_spec"]
naming_coverage = [n for u in naming_index["units"] for n in range(u["start"],u["end"]+1)]
check("文件命名规范455行来源完整覆盖", naming_coverage == list(range(1,456)) and {u["requirement_id"] for u in naming_index["units"] if u["classification"] == "tracked"} == {r["id"] for r in rows if r["id"].startswith("FN-")})
prior_d13 = json.loads((ROOT/"docs/evidence/d13/prior-traceability-identity.json").read_text(encoding="utf-8"))
unchanged = [r for r in rows if r["id"] in set(prior_d13["ids"])]
clause_digest = hashlib.sha256(json.dumps(sorted((r["id"],r["source_start"],r["source_end"],r["requirement"]) for r in unchanged),ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
check("本轮前723条ID及条文身份保留", len(unchanged)==prior_d13["count"]==723 and clause_digest==prior_d13["canonical_clause_identity_sha256"])
d13 = json.loads((ROOT/"docs/planning/d13-acceptance.json").read_text(encoding="utf-8"))
check("D13保持推荐且不声明全球唯一", d13["accepted"] is False and d13["status"]=="Recommended baseline" and d13["globally_unique"] is None and summary["d13_accepted"] is False and all("not Accepted" in r["decision_status"] for r in rows if r["id"].startswith("FN-") or r["id"]=="USR-20261203-15"))
gate_ids={g["id"] for g in d13["gates"]}
check("D13十项接受门关联并保留未完成项", gate_ids=={f"P0-D13-{i:02}" for i in range(1,11)} and any(g["status"]=="pending" for g in d13["gates"]) and all(f"FN-{g['source_line']:04}" in {r["id"] for r in rows} for g in d13["gates"]))
policy=json.loads((ROOT/"docs/evidence/d13/policy-probe.json").read_text(encoding="utf-8"))
policy_assertions=policy["candidate_policy_cases"]+policy["production_assertions"]
check("D13候选验证不冒称生产集成", policy["harness_passed"] and all(c["passed"] for c in policy_assertions) and policy["assertion_count"]==len(policy_assertions) and all(o["observation_verified"] for o in policy["production_observations"]) and not policy["d13_ready_for_acceptance"] and not policy["compiler_source_changed"] and not policy["manifest_lock_integration_implemented"] and any(o["classification"]=="production-gap" for o in policy["production_observations"]) and sha(ROOT/"experiments/file-types/v1/policy_probe.py").lower()==policy["candidate_policy_sha256"].lower(),dict(candidate_cases=len(policy["candidate_policy_cases"]),production_assertions=len(policy["production_assertions"]),observations=len(policy["production_observations"]),gaps=sum(o["classification"]=="production-gap" for o in policy["production_observations"])))
ecosystem=json.loads((ROOT/"docs/evidence/d13/ecosystem-snapshot.json").read_text(encoding="utf-8"))
check("D13冲突记录保留检索边界", ecosystem["globally_unique"] is None and ecosystem["decision_status"]=="Recommended baseline; not Accepted" and "registry_snapshots" in ecosystem and "selected_marketplace_manifests" in ecosystem)
report = dict(client_date="2026-12-03", scope="原规范/需求/当前代码证据/文档结构核验；不代表所有语言或研究目标通过", passed=all(c["passed"] for c in checks), checks=checks)
path=ROOT / "docs/audit/document-verification.json"
archive=path.with_name("initial-document-verification.json")
if not archive.exists():
    archive.write_bytes(path.read_bytes())
path.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
print(json.dumps({"passed":report["passed"], "checks":len(checks), "failures":[c for c in checks if not c["passed"]]},ensure_ascii=False,indent=2))
raise SystemExit(0 if report["passed"] else 1)
