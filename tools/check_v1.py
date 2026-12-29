"""Read-only v1 audit. Historical assertions never enter v2 goal evaluation."""
from pathlib import Path
import csv
import hashlib
import json
import re
import naming_requirements
import subprocess

ROOT = Path(__file__).resolve().parents[1]
V1 = ROOT / "docs/history/v1/raw"
OUT = V1 / "docs/traceability"
BASE = V1 / "CCL_语言与编译器技术规范_v0.1.md.txt"
EXPECTED = "A5F66CF2122D8DE0D251475B94C3B9ACF31B426A1BEE11F44E8F035EC5FCE3C9"
checks = []


def check(name, passed, details=""):
    checks.append(dict(check=name, passed=bool(passed), details=details))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


rows = list(csv.DictReader((OUT / "requirements.csv").open(encoding="utf-8-sig")))
mapping = json.loads((OUT / "source-map.json").read_text(encoding="utf-8"))
original = [r for r in rows if r["source_file"] == BASE.name.removesuffix(".txt")]
prior = json.loads((ROOT / "docs/traceability/history/initial-baseline.json").read_text(encoding="utf-8"))
check("原始规范哈希不变", sha(BASE) == EXPECTED, sha(BASE))
coverage = [n for u in mapping["units"] for n in range(u["start"], u["end"] + 1)]
check("原规范1460行来源覆盖无重叠", coverage == list(range(1, 1461)))
check("704旧ID及原文身份保留", len(original) == 704 and {r["id"] for r in original} == {r["id"] for r in prior["rows"]})
old = {r["id"]: r for r in prior["rows"]}
check("原文条款未改写", all(hashlib.sha256(r["requirement"].encode()).hexdigest() == old[r["id"]]["requirement_sha256"] for r in original))
check("全部需求ID唯一", len({r["id"] for r in rows}) == len(rows), len(rows))
source_errors = []
for r in rows:
    path = V1 / (r["source_file"] + ".txt")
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
check("D09/P6完整认知阶段和持久状态不误计有限应用实验", all(r["decision_ids"] == "D09" and r["full_phase"] == "P6" for r in cognition) and all(r["subset_status"].startswith("未实现") for r in cognition if r["section"].split(".")[0] == "13"))
proposal = (V1 / "docs/design/technical-proposal.md.txt").read_text(encoding="utf-8")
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
# Byte-preserved review snapshots retain the links of their original location.
# Resolve those links there; do not rewrite archives or skip their links.
review_snapshots = [ROOT / "docs/evidence/experience-recovery/eol-review-01/before",
                    ROOT / "docs/evidence/experience-attribution/prior-review-source"]
for name in subprocess.check_output(["git", "ls-files", "-z", "--", "docs/evidence/*.md"], cwd=ROOT).decode().split("\0"):
    if not name:
        continue
    p = ROOT / name
    if any(part in (".tools", "target", ".git") for part in p.parts) or p == BASE:
        continue
    text = p.read_text(encoding="utf-8-sig")
    origin = next((ROOT / p.relative_to(base) for base in review_snapshots if p.is_relative_to(base)), p)
    # These frozen copies keep the original docs/cognition relative paths.
    if "/snapshot/docs/cognition/" in name or "/freeze/inputs/docs/cognition/" in name:
        origin = ROOT / "docs/cognition" / p.name
    for target in re.findall(r"\]\(([^)]+)\)", text):
        if "://" in target or target.startswith("#"):
            continue
        target = target.split("#")[0].strip("<>")
        links += 1
        if not (origin.parent / target).exists():
            link_errors.append(str(p.relative_to(ROOT))+":"+target)
check("本地评审链接可解析", not link_errors, dict(links=links, errors=link_errors))
summary = json.loads((OUT / "matrix-summary.json").read_text(encoding="utf-8"))
check("矩阵统计与CSV一致", summary["requirements"] == len(rows) and all(sum(r["status"] == s for r in rows) == n for s,n in summary["all_status_counts"].items()))
execution = json.loads((ROOT / "docs/evidence/s0/verification.json").read_text(encoding="utf-8"))
check("真实命令与断言通过", execution["passed"] and all(r["passed"] for r in execution["records"]) and all(a["passed"] for a in execution["assertions"]), dict(commands=len(execution["records"]), assertions=len(execution["assertions"])))
manifest = json.loads((ROOT / "docs/evidence/s0/source-manifest.json").read_text(encoding="utf-8"))
historical_root=ROOT/"docs/evidence/s1/historical-s0-source"
changed = [name for name,h in manifest.items() if not (historical_root/name).is_file() or sha(historical_root/name).lower() != h.lower()]
check("历史S0测试代码字节与原哈希一致", not changed, changed)
check("历史S0无人类试验记录保持原样", execution["human_participants"] == 0 and execution["learnability_validated"] is False)
native = json.loads((ROOT / "docs/evidence/s0/native-probe.json").read_text())
check("手工native不冒称完整编译链", native["result"]["manual_ir"] is True and native["semantic_configuration"]["ccl_native_codegen_implemented"] is False)
bench = json.loads((ROOT / "docs/evidence/s0/benchmark.json").read_text(encoding="utf-8"))
check("基准配置与样本完整", len(bench["records"]) == 9 and sum(len(r["samples_ms"]) for r in bench["records"]) == 180 and bench["overflow_checks"] and bench["bounds_checks"] and all(sha(ROOT/r["source"]).lower() == r["input_sha256"].lower() for r in bench["records"]))
check("关联交付材料齐全", all((ROOT / p).is_file() for p in ["docs/traceability/requirements.csv", "docs/traceability/source-map.json", "docs/traceability/matrix-summary.json", "docs/planning/validation-catalog.md", "docs/planning/risks-and-research.md", "docs/audit/document-verification.json", "docs/spec/25-differentiation-v1.md"]))
naming_path = V1 / (naming_requirements.NAME + ".txt")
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
check("D13十项接受门关联并保留未完成项", gate_ids=={f"P0-D13-{i:02}" for i in range(1,11)} and any(g["status"] in {"pending","partial"} for g in d13["gates"]) and all(f"FN-{g['source_line']:04}" in {r["id"] for r in rows} for g in d13["gates"]))
policy=json.loads((ROOT/"docs/evidence/d13/policy-probe.json").read_text(encoding="utf-8"))
policy_assertions=policy["candidate_policy_cases"]+policy["production_assertions"]
check("D13候选验证不冒称生产集成", policy["harness_passed"] and all(c["passed"] for c in policy_assertions) and policy["assertion_count"]==len(policy_assertions) and all(o["observation_verified"] for o in policy["production_observations"]) and not policy["d13_ready_for_acceptance"] and not policy["compiler_source_changed"] and not policy["manifest_lock_integration_implemented"] and any(o["classification"]=="production-gap" for o in policy["production_observations"]) and sha(ROOT/"experiments/file-types/v1/policy_probe.py").lower()==policy["candidate_policy_sha256"].lower(),dict(candidate_cases=len(policy["candidate_policy_cases"]),production_assertions=len(policy["production_assertions"]),observations=len(policy["production_observations"]),gaps=sum(o["classification"]=="production-gap" for o in policy["production_observations"])))
ecosystem=json.loads((ROOT/"docs/evidence/d13/ecosystem-snapshot.json").read_text(encoding="utf-8"))
check("D13冲突记录保留检索边界", ecosystem["globally_unique"] is None and ecosystem["decision_status"]=="Recommended baseline; not Accepted" and "registry_snapshots" in ecosystem and "selected_marketplace_manifests" in ecosystem)
prior_s1=json.loads((ROOT/"docs/evidence/s1/prior-traceability-identity.json").read_text(encoding="utf-8"))
prior_rows=[r for r in rows if r["id"] in set(prior_s1["ids"])]
identity=hashlib.sha256(json.dumps(sorted((r["id"],r["source_start"],r["source_end"],r["requirement"]) for r in prior_rows),ensure_ascii=False,separators=(",",":")).encode()).hexdigest()
check("本轮前878条ID及条文身份保留",len(prior_rows)==prior_s1["count"]==878 and identity==prior_s1["canonical_clause_identity_sha256"])
current=json.loads((ROOT/"docs/evidence/s1/verification.json").read_text(encoding="utf-8"))
current_manifest=json.loads((ROOT/"docs/evidence/s1/source-manifest.json").read_text(encoding="utf-8"))
s1_archive=ROOT/'docs/evidence/s2/historical-s1-source'
current_changed=[name for name,h in current_manifest.items() if not (s1_archive/name).is_file() or sha(s1_archive/name).lower()!=h.lower()]
check("历史S1交付代码快照与实际测试哈希一致",not current_changed and current["source_manifest"]==current_manifest,current_changed)
check("历史S1 Debug Release及研究工具回归实际通过",current["passed"] and current["rust_integration_tests_per_configuration"]==65 and current["python_study_regressions"]==3 and all(r["passed"] for r in current["commands"]) and all(r["passed"] for r in current["assertions"]),dict(commands=len(current["commands"]),assertions=len(current["assertions"])))
before=json.loads((ROOT/"docs/evidence/s1/robustness-before/results.json").read_text(encoding="utf-8"))
after=[json.loads((ROOT/f"docs/evidence/s1/robustness-after-{config}/results.json").read_text(encoding="utf-8")) for config in ["debug","release"]]
check("深度失败保留且两构建独立进程回归",before["crashes"]==4 and all(a["all_after_repair_expectations_pass"] and a["crashes"]==0 and len(a["records"])==17 and a["independent_processes"] for a in after))
automatic=json.loads((ROOT/"docs/evidence/s1/native/differential-02/results.json").read_text(encoding="utf-8"))
comparison=json.loads((ROOT/"docs/evidence/s1/native/benchmark-03/benchmark.json").read_text(encoding="utf-8"))
cross=json.loads((ROOT/"docs/evidence/s1/native/benchmark-03/cross-semantics.json").read_text(encoding="utf-8"))
check("自动native仅声明已验证子集且差分通过",automatic["automatic_core_ir_subset_codegen"] and not automatic["full_native_backend"] and not automatic["manual_ir"] and automatic["passed"] and len(automatic["records"])==18 and all(r["passed"] for r in automatic["records"]) and automatic["source_compiler_sha256"]==current["compiler_binary_sha256"]["release"])
check("同任务数值与错误跨路径实跑通过",len(cross)==28 and all(r["passed"] for r in cross))
check("native真实样本 配置与当前镜像一致",comparison["passed"] and len(comparison["records"])==36 and sum(len(r["samples"]) for r in comparison["records"])==720 and comparison["profiles_are_not_interchangeable"] and comparison["ranking_claim"] is None and comparison["compiler_binary_sha256"]==current["compiler_binary_sha256"]["release"] and all(sha(ROOT/p).lower()==h.lower() for p,h in comparison["experiment_source_sha256"].items()))
failed=json.loads((ROOT/"docs/evidence/s1/native/benchmark-01/benchmark.json").read_text(encoding="utf-8"))
check("失败本机实验未删除或冒充通过",failed["passed"] is False and bool(failed["errors"]) and (ROOT/"docs/evidence/s1/native/benchmark-01/failed-reference.cpp").is_file())
ux=json.loads((ROOT/"docs/evidence/s1/learnability/results.json").read_text(encoding="utf-8"))
check("真实用户试点不高估目标或T4误判",ux["human_participants"]==summary["human_participants"]==1 and ux["attempts"]==27 and ux["diagnostic_attempts"]==8 and ux["learnability_goal_validated"] is False and summary["learnability_validated"] is False and all(not r["task_requirement_met"] for r in ux["actual_tasks"] if r["task"] in {"T4","T7"}) and all(sha(ROOT/"docs/evidence/s1/learnability"/p).lower()==h.lower() for p,h in ux["frozen_study_code_sha256"].items()))
representations=json.loads((ROOT/"docs/evidence/s1/hash-representation.json").read_text(encoding="utf-8"))
hash_errors=[]
for item in representations["records"]:
    raw=(ROOT/item["path"]).read_bytes()
    logical=raw.decode("utf-8").replace("\r\n","\n").encode("utf-8")
    if hashlib.sha256(raw).hexdigest()!=item["raw_file_sha256"] or hashlib.sha256(logical).hexdigest()!=item["recorded_sha256"]:
        hash_errors.append(item["path"])
check("研究文本哈希与文件字节哈希明确绑定",not hash_errors and not representations["measurement_values_changed"],dict(records=len(representations["records"]),errors=hash_errors))
history_integrity=json.loads((ROOT/"docs/evidence/s1/history-integrity.json").read_text(encoding="utf-8"))
check("232份历史S0及D13证据字节保留",history_integrity["unchanged"] and history_integrity["historical_files_checked"]==232 and not history_integrity["changed"])
logging_fix=json.loads((ROOT/"docs/evidence/s1/logging-representation.json").read_text(encoding="utf-8"))
check("日志表示保留且新写入器字节检查通过",logging_fix["passed"] and logging_fix["old_logs_preserved"] and not logging_fix["measurement_values_changed"] and all(c["passed"] for c in logging_fix["byte_preservation_checks"]) and sha(ROOT/"tools/probe_support.py").lower()==logging_fix["current_writer_sha256"])
prior_s2=json.loads((ROOT/'docs/evidence/s2/prior-traceability-identity.json').read_text('utf-8'))
prior_rows=[r for r in rows if r['id'] in set(prior_s2['ids'])]
identity=hashlib.sha256(json.dumps(sorted((r['id'],r['source_start'],r['source_end'],r['requirement']) for r in prior_rows),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
check('S2前884条ID及条文身份保留',len(prior_rows)==prior_s2['count']==884 and identity==prior_s2['canonical_clause_identity_sha256'])
historical=json.loads((ROOT/'docs/evidence/s2/historical-evidence-manifest.json').read_text('utf-8'))
changed=[p for p,h in historical['files'].items() if not (ROOT/p).is_file() or sha(ROOT/p).lower()!=h]
check('全部既有S0/D13/S1原始证据字节保留',not changed,dict(files=len(historical['files']),changed=changed))
active=json.loads((ROOT/'docs/evidence/s2/verification/final-04/report.json').read_text('utf-8'))
s2_archive=ROOT/'docs/evidence/s3/historical-s2-source'
changed=[p for p,h in active['source_manifest'].items() if not (s2_archive/p).is_file() or sha(s2_archive/p).lower()!=h]
check('历史S2代码快照与实测哈希及回归一致',active['passed'] and not changed and active['rust_integration_tests_per_configuration']==65 and active['python_tests']==15 and all(r['passed'] for r in active['commands']+active['assertions']),changed)
robust=[json.loads((ROOT/f'docs/evidence/s2/robustness/final-04-{c}/results.json').read_text('utf-8')) for c in ['debug','release']]
check('S2独立进程19例且三种IR路径不混称',all(r['all_after_repair_expectations_pass'] and r['crashes']==0 and len(r['records'])==19 and all(not x['timed_out'] for x in r['records']) and sum(x['generic_parser_probe'] for x in r['records'])==1 for r in robust))
fn=json.loads((ROOT/'docs/evidence/s2/native/functions-final-01/results.json').read_text('utf-8'))
check('历史有限普通函数及全部故障清理边界差分',fn['passed'] and not fn['full_native_backend'] and not fn['manual_ir'] and len(fn['records'])==42 and len(fn['budget_sweeps'])==329 and len(fn['failure_sweeps'])==65 and all(x['passed'] for x in fn['records']+fn['budget_sweeps']+fn['failure_sweeps']) and all(sha(ROOT/'docs/evidence/s4/historical-s3-source'/p).lower()==h for p,h in fn['experiment_source_sha256'].items()) and fn['compiler_binary_sha256']==active['compiler_binary_sha256']['release'])
perf=json.loads((ROOT/'docs/evidence/s2/performance/span-ab-01/results.json').read_text('utf-8'))
frozen_root=ROOT/'docs/evidence/s2/performance/span-ab-01/inputs'
check('同一MFR实验原始样本及负收益保留',perf['passed'] and len(perf['records'])==8 and all(r['measured_samples']==20 and r['warmups']==5 and len(r['samples'])==25 for r in perf['records']) and all(sha(frozen_root/p).lower()==h for p,h in perf['source_sha256'].items()) and perf['ranking_claim'] is None and summary['performance_optimization_adopted'] is False)
failed=json.loads((ROOT/'docs/evidence/s2/native/functions-eager-01/results.json').read_text('utf-8'))
check('S2首批编译失败完整保留',not failed['passed'] and len(failed['records'])==42 and all(not x['passed'] for x in failed['records']) and (ROOT/'docs/evidence/s2/native/functions-eager-01/lowerer-emit_c.py').is_file())
check('正常入口不冒称参与者复测或认知自改',active['new_participant_tests']==summary['new_human_tests']==0 and not active['learnability_validated'] and (ROOT/'tools/playground.py').is_file() and 'import learnability' not in (ROOT/'tools/playground.py').read_text('utf-8'))
prior_s3=json.loads((ROOT/'docs/evidence/s3/prior-traceability-identity.json').read_text('utf-8'))
prior_rows=[r for r in rows if r['id'] in set(prior_s3['ids'])]
identity=hashlib.sha256(json.dumps(sorted((r['id'],r['source_start'],r['source_end'],r['requirement']) for r in prior_rows),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
check('S3前890条ID及条文身份保留',len(prior_rows)==prior_s3['count']==890 and identity==prior_s3['canonical_clause_identity_sha256'])
historical=json.loads((ROOT/'docs/evidence/s3/historical-evidence-manifest.json').read_text('utf-8'))
changed=[p for p,h in historical['files'].items() if not (ROOT/p).is_file() or sha(ROOT/p).lower()!=h]
check('全部9136份既有证据保留',not changed and len(historical['files'])==9136,changed)
s3=json.loads((ROOT/'docs/evidence/s3/verification/final-02/results.json').read_text('utf-8'))
changed=[p for p,h in s3['source_manifest'].items() if sha(ROOT/'docs/evidence/s4/historical-s3-source'/p).lower()!=h]
check('历史S3实际测试及源码快照哈希一致',s3['passed'] and not changed and s3['python_tests']==24 and not s3['product_changed'] and not s3['eager_default_changed'] and not s3['checks_removed'],changed)
assembly=json.loads((ROOT/'docs/evidence/s3/assembly-01/results.json').read_text('utf-8'))
batch=json.loads((ROOT/'docs/evidence/s3/batch-01/results.json').read_text('utf-8'))
check('真实机器码与测量驱动边界核验',assembly['passed'] and batch['passed'] and all(b['debug_text_identical'] for b in assembly['builds']) and all(b['coff_text_identical'] for b in batch['builds']) and batch['manual_measurement_driver'] and not batch['manual_ir'])
for name in ['sampling-01','sampling-batch-01','sampling-lowrate-01']:
    r=json.loads((ROOT/f'docs/evidence/s3/{name}/results.json').read_text('utf-8'))
    check('原始采样记录及全部检查保留-'+name,r['passed'] and r['records'] and all(x['passed'] for x in r['records']) and not r['hardware_sampling'] and not r['code_instrumentation'] and not r['checks_removed'])
    frozen=ROOT/f'docs/evidence/s3/{name}/inputs'
    check('实际执行的采样器源文件版本-'+name,all(sha(frozen/p).lower()==h for p,h in r['source_manifest'].items()))
prior_s4=json.loads((ROOT/'docs/evidence/s4/prior-traceability-identity.json').read_text('utf-8'))
prior_rows=[r for r in rows if r['id'] in set(prior_s4['ids'])]
identity=hashlib.sha256(json.dumps(sorted((r['id'],r['source_start'],r['source_end'],r['requirement']) for r in prior_rows),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
check('S4前891条ID及条文身份保留',len(prior_rows)==prior_s4['count']==891 and identity==prior_s4['canonical_clause_identity_sha256'])
old_s4=json.loads((ROOT/'docs/evidence/s4/historical-evidence-manifest.json').read_text('utf-8'))
changed=[p for p,h in old_s4['files'].items() if not (ROOT/p).is_file() or sha(ROOT/p).lower()!=h]
check('全部19584份旧证据字节不变',not changed and len(old_s4['files'])==19584,changed)
s4=json.loads((ROOT/'docs/evidence/s4/verification/final-01/results.json').read_text('utf-8'))
changed=[p for p,h in s4['source_manifest'].items() if sha(ROOT/'docs/evidence/s5/historical-s4-source'/p).lower()!=h]
check('历史S4功能测试与源码快照绑定',s4['passed'] and not changed and s4['sampler_tests']==3 and s4['integration_tests']==10 and not s4['long_benchmarks_rerun'] and not s4['new_pmu_or_layout_or_tick_experiments'],changed)
identity_c=json.loads((ROOT/'docs/evidence/s4/verification/final-01/codegen-identity.json').read_text('utf-8'))
check('84个已支持C产物字节不变且默认eager',len(identity_c)==84 and all(x['matched'] and x['current_sha256']==x['old_sha256'] for x in identity_c) and not s4['eager_default_changed'] and s4['cold_candidate'].startswith('not adopted'))
integration=json.loads((ROOT/'docs/evidence/s4/integration-01/results.json').read_text('utf-8'))
check('统一入口相关回归及非测验边界',integration['passed'] and all(x['passed'] for x in integration['commands']) and integration['human_retests']==0 and not integration['long_benchmarks_rerun'])
prior_s5=json.loads((ROOT/'docs/evidence/s5/prior-traceability-identity.json').read_text('utf-8'))
prior_rows=[r for r in rows if r['id'] in set(prior_s5['ids'])]
identity=hashlib.sha256(json.dumps(sorted((r['id'],r['source_start'],r['source_end'],r['requirement']) for r in prior_rows),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
check('S5前894条ID及条文身份保留',len(prior_rows)==prior_s5['count']==894 and identity==prior_s5['canonical_clause_identity_sha256'])
history_s5=json.loads((ROOT/'docs/evidence/s5/historical-evidence-manifest.json').read_text('utf-8'))
changed=[p for p,h in history_s5['files'].items() if not (ROOT/p).is_file() or sha(ROOT/p).lower()!=h]
check('全部19819份已发布旧证据不变',not changed and len(history_s5['files'])==19819,changed)
s5=json.loads((ROOT/'docs/evidence/s5/repaired-02/results.json').read_text('utf-8'))
changed=[p for p,h in s5['source_manifest'].items() if sha(ROOT/'docs/evidence/s6/historical-s5-source'/p).lower()!=h]
check('历史S5实际测试与源码快照绑定',s5['passed'] and not changed and s5['total_tests']==32 and all(x['passed'] and not x['timed_out'] for x in s5['commands']) and s5['hidden_gui_smoke'],changed)
failed_s5=json.loads((ROOT/'docs/evidence/s5/baseline-02/results.json').read_text('utf-8'))
frozen_s5=ROOT/'docs/evidence/s5/baseline-02/inputs'
check('S5修改前失败按真实源版本保留',not failed_s5['passed'] and failed_s5['total_tests']==13 and all(sha(frozen_s5/p).lower()==h for p,h in failed_s5['source_manifest'].items()) and failed_s5['source_manifest']['tests/test_playground_review.py']==s5['source_manifest']['tests/test_playground_review.py'] and all(not c['timed_out'] and c['exit_code']==1 for c in failed_s5['commands']))
invalid_s5=json.loads((ROOT/'docs/evidence/s5/baseline-01/assessment.json').read_text('utf-8'))
check('无效Text注解输入不冒称产品缺陷',bool(invalid_s5['invalid_test_case']) and invalid_s5['original_test_and_product_sources_retained'] and not json.loads((ROOT/'docs/evidence/s5/baseline-01/results.json').read_text('utf-8'))['passed'])
response_s5=json.loads((ROOT/'docs/evidence/s5/response-failure-01/results.json').read_text('utf-8'))
check('结构化响应丢失详情的真实失败保留',not response_s5['passed'] and response_s5['command']['exit_code']==1 and not response_s5['command']['timed_out'] and all(sha(ROOT/'docs/evidence/s5/response-failure-01/inputs'/p).lower()==h for p,h in response_s5['source_manifest'].items()) and response_s5['source_manifest']['tests/test_playground_response.py']==s5['source_manifest']['tests/test_playground_response.py'])
dependencies_s5=json.loads((ROOT/'docs/evidence/s5/dependency-identity.json').read_text('utf-8'))
def historical_dependency(path):
    for archive in ['docs/evidence/s6/historical-s5-source','docs/evidence/bound-input/historical-s6-source']:
        if (ROOT/archive/path).is_file():return ROOT/archive/path
    return ROOT/path
check('历史S5辅助依赖及实际编译器身份',all(sha(historical_dependency(r['path'])).lower()==sha(ROOT/'docs/evidence/s5/dependencies'/r['path']).lower()==r['sha256'] and r['byte_identical_to_baseline'] for r in dependencies_s5['dependencies']) and s5['compiler_binary_sha256']==active['compiler_binary_sha256']['debug'])
check('S5保持eager和语义边界无新性能实验',not s5['eager_default_changed'] and not s5['performance_experiments'] and not s5['long_benchmarks_rerun'] and all(c['passed'] for c in s5['checks']) and not summary['performance_optimization_adopted'] and s5['d13_status']=='Recommended; not Accepted')
check('S5无参与者新测验且长期目标未升级',s5['human_retests']==summary['new_human_tests']==0 and not s5['learnability_validated'] and not summary['learnability_validated'] and (ROOT/'docs/planning/s6-plan.md').is_file())
prior_s6=json.loads((ROOT/'docs/evidence/s6/prior-traceability-identity.json').read_text('utf-8'))
prior_rows=[r for r in rows if r['id'] in set(prior_s6['ids'])]
identity=hashlib.sha256(json.dumps(sorted((r['id'],r['source_start'],r['source_end'],r['requirement']) for r in prior_rows),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
check('S6前895条ID及条文身份保留',len(prior_rows)==prior_s6['count']==895 and identity==prior_s6['canonical_clause_identity_sha256'])
history_s6=json.loads((ROOT/'docs/evidence/s6/historical-evidence-manifest.json').read_text('utf-8'))
changed=[p for p,h in history_s6['files'].items() if not (ROOT/p).is_file() or sha(ROOT/p).lower()!=h]
check('全部21843份已发布旧证据不变',not changed and len(history_s6['files'])==21843,changed)
s6=json.loads((ROOT/'docs/evidence/s6/final-05/results.json').read_text('utf-8'))
changed=[p for p,h in s6['source_manifest'].items() if sha(ROOT/'docs/evidence/bound-input/historical-s6-source'/p).lower()!=h]
check('已完成S6真实测试与当时源码快照绑定',s6['passed'] and not changed and s6['tests']==40 and all(c['passed'] and not c['timed_out'] for c in s6['commands']),changed)
receipt_s6=json.loads((ROOT/'docs/evidence/s6/final-05/production-entry/receipt.json').read_text('utf-8'))
ready_s6=json.loads((ROOT/'docs/evidence/s6/final-05/production-entry/window-ready.json').read_text('utf-8'))
launch_s6=json.loads((ROOT/'docs/evidence/s6/final-05/production-entry/launch.json').read_text('utf-8'))
check('实际入口构建及固定编译器到隐藏窗口',receipt_s6['status']=='built' and receipt_s6['build']['exit_code']==0 and receipt_s6['source_before']['inventory_sha256']==receipt_s6['source_after']['inventory_sha256'] and ready_s6['identity_verified'] and ready_s6['sha256']==receipt_s6['binary']['sha256'] and launch_s6['gui_ready'] and launch_s6['exit_code']==0)
fixture_root=ROOT/'docs/evidence/s6/final-05/fixtures'
compile_failure=json.loads((fixture_root/'test_real_compile_failure_never_launches_existing_binary/attempts/compile-failed/receipt.json').read_text('utf-8'))
lock_failure=json.loads((fixture_root/'test_locked_manifest_failure_keeps_old_binary_unlaunched/attempts/lock-failed/receipt.json').read_text('utf-8'))
check('真实Cargo编译和锁失败保留旧产物但拒绝启动',all(r['status']=='failed' and r['build']['exit_code']==101 and r['failure']['code']=='E_ENTRY_BUILD' and 'binary' not in r for r in [compile_failure,lock_failure]) and s6['build_fixture_tests']==8)
incremental=fixture_root/'test_first_incremental_edit_and_pinned_window_version/attempts'
versions=[json.loads((incremental/name/'receipt.json').read_text('utf-8')) for name in ['first','incremental','edited']]
check('真实Cargo首次增量及修改身份',not versions[0]['binary']['cargo_fresh'] and versions[1]['binary']['cargo_fresh'] and not versions[2]['binary']['cargo_fresh'] and versions[0]['binary']['sha256']==versions[1]['binary']['sha256']!=versions[2]['binary']['sha256'])
check('S6未扩大性能人类实验或长期验收',not s6['performance_experiments'] and s6['human_retests']==0 and not s6['eager_default_changed'] and s6['d13_status']=='Recommended; not Accepted' and not summary['learnability_validated'])
git_cause=json.loads((ROOT/'docs/evidence/s6/git-environment-cause-01/results.json').read_text('utf-8'))
check('空Git配置故障复现修复及失败批次保留',git_cause['reproduced'] and [r['exit_code'] for r in git_cause['observations']]==[128,0] and not json.loads((ROOT/'docs/evidence/s6/final-03/results.json').read_text('utf-8'))['passed'] and not json.loads((ROOT/'docs/evidence/s6/final-04/results.json').read_text('utf-8'))['passed'] and s6['build_fixture_tests']==8)
bound=json.loads((ROOT/'docs/evidence/bound-input/final-01/results.json').read_text('utf-8'))
prior_bound=json.loads((ROOT/'docs/evidence/bound-input/prior-traceability-identity.json').read_text('utf-8'))
prior_rows=[r for r in rows if r['id'] in set(prior_bound['ids'])]
identity=hashlib.sha256(json.dumps(sorted((r['id'],r['source_start'],r['source_end'],r['requirement']) for r in prior_rows),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
check('独立输入工作保留原896条身份',len(prior_rows)==prior_bound['count']==896 and identity==prior_bound['canonical_clause_identity_sha256'] and len(rows)>=897)
history_bound=json.loads((ROOT/'docs/evidence/bound-input/historical-evidence-manifest.json').read_text('utf-8'))
changed=[p for p,h in history_bound['files'].items() if not (ROOT/p).is_file() or sha(ROOT/p).lower()!=h]
check('全部26000份已发布证据字节不变',not changed and len(history_bound['files'])==26000,changed)
replaced = {"runtime/bound_input.rs", "runtime/interpreter.rs", "启动CCL.cmd"}
def frozen_source(path):
    if path in replaced:
        return ROOT / "docs/history/pre-live" / (Path(path).name + ".txt")
    return ROOT / path

# Check the current replacement separately. Each historical batch must still
# match its own original manifest AND its independently stored executed inputs.
live = ROOT / "docs/evidence/live"
current = json.loads((live/"sources.json").read_bytes())["source_files"]
entry = json.loads((live/"index.json").read_bytes())["sha256"]
latest = json.loads((ROOT/"docs/evidence/seed/index.json").read_bytes())["entry_sha256"]
drift = [p for p in replaced if p.startswith("runtime/") and sha(ROOT/p).lower() != current[p]]
for p in ("tools/core.ps1", "启动CCL.cmd", "启动初知.cmd"):
    if sha(ROOT/"docs/history/pre-seed"/(Path(p).name+".txt")).lower() != entry[p]:
        drift.append("pre-seed/" + p)
    if sha(ROOT/p).lower() != latest[p]:
        drift.append(p)
check("原运行时、两代独立入口及当前替换身份",not drift,drift)
changed=[p for p,h in bound['source_manifest'].items() if sha(frozen_source(p)).lower()!=h or sha(ROOT/'docs/evidence/bound-input/final-01/inputs'/p).lower()!=h]
check('输入能力代码与真实测试输入身份绑定',bound['passed'] and not changed and all(c['passed'] and not c['timed_out'] for c in bound['commands']+bound['checks'] if 'timed_out' in c) and all(c['passed'] for c in bound['checks']),changed)
rust=[c for c in bound['commands'] if c['name'] in ['rust-test-debug','rust-test-release']]
check('已验收宿主输入Rust两配置实测保留（本轮未重跑）',len(rust)==2 and all(c['passed'] and c['tests']==76 for c in rust) and bound['rust_integration_tests_per_configuration']==76)
check('输入及既有入口真实54项回归通过',bound['python_tests']==54 and all(c['passed'] for c in bound['commands']) and sum(c.get('tests',0) for c in bound['commands'] if not c['name'].startswith('rust-test'))==54)
input_pairs=json.loads((ROOT/'docs/evidence/bound-input/final-01/runtime/pairs.json').read_text('utf-8'))
check('输入双路径74例故障双位置清理与资源一致',len(input_pairs)==bound['parity_cases']==74 and all(r['passed'] and all(r['checks'].values()) for r in input_pairs))
identity_bound=json.loads((ROOT/'docs/evidence/bound-input/final-01/codegen-identity.json').read_text('utf-8'))
check('旧84项生成C不变且eager保留',len(identity_bound)==84 and all(c['matched'] for c in identity_bound) and not bound['eager_default_changed'])
check('输入扩展不升级完整IO或长期目标',not bound['native_full_backend'] and not bound['native_text_output_added'] and not bound['performance_experiments'] and bound['performance_ranking_claim'] is None and bound['new_human_tests']==0 and not bound['learnability_validated'] and bound['d13_status']=='Recommended; not Accepted')
frozen_rows=list(csv.DictReader((ROOT/'docs/evidence/bound-input/prior-review-source/docs/traceability/requirements.csv').open(encoding='utf-8-sig')))
previous_phases={r['id']:(r['spec_phase'],r['full_phase']) for r in frozen_rows}
check('旧规范阶段与完整达成阶段不变',all((r['spec_phase'],r['full_phase'])==previous_phases[r['id']] for r in rows if r['id'] in previous_phases))
check('夹具碰撞失败和独占创建复现保留',not json.loads((ROOT/'docs/evidence/bound-input/verification-02/results.json').read_text('utf-8'))['passed'] and any(r['exit_code']!=0 for r in json.loads((ROOT/'docs/evidence/bound-input/rust-fixture-diagnosis-03/runs.json').read_text('utf-8'))) and (ROOT/'docs/evidence/bound-input/rust-fixture-diagnosis-03/exclusive-bound_input.rs').is_file())
mini_root=ROOT/'docs/evidence/evidence-mini'
mini=json.loads((mini_root/'final-01/results.json').read_text('utf-8'))
freeze=json.loads((mini_root/'freeze-01/freeze.json').read_text('utf-8'))
changed=[p for p,h in mini['source_manifest'].items() if sha(ROOT/p).lower()!=h or sha(mini_root/'final-01/inputs'/p).lower()!=h or freeze['source_manifest'].get(p)!=h]
check('有限样机冻结规则与实际测试源身份一致',mini['passed'] and mini['phase']=='final' and not changed and sha(mini_root/'freeze-01/freeze.json').lower()==mini['freeze_sha256'] and not freeze['heldouts_generated'],changed)
prior_mini=json.loads((mini_root/'prior-traceability-identity.json').read_text('utf-8'))
prior_rows=[r for r in rows if r['id'] in set(prior_mini['ids'])]
identity=hashlib.sha256(json.dumps(sorted((r['id'],r['source_start'],r['source_end'],r['requirement']) for r in prior_rows),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
check('已验收证据样机保留897条旧身份及其独立任务',len(prior_rows)==prior_mini['count']==897 and identity==prior_mini['canonical_clause_identity_sha256'] and len(rows)>=898)
history_mini=json.loads((mini_root/'historical-evidence-manifest.json').read_text('utf-8'))
changed=[p for p,h in history_mini['files'].items() if not (ROOT/p).is_file() or sha(ROOT/p).lower()!=h]
check('全部29220份既有证据原字节保留',not changed and len(history_mini['files'])==29220,changed)
old_rows=list(csv.DictReader((mini_root/'prior-review-source/docs/traceability/requirements.csv').open(encoding='utf-8-sig')))
old_status={r['id']:(r['status'],r['spec_phase'],r['full_phase']) for r in old_rows}
check('原长期状态及规范/完整阶段均未改变',all((r['status'],r['spec_phase'],r['full_phase'])==old_status[r['id']] for r in rows if r['id'] in old_status))
check('样机134组真实双路径和独立检查通过',len(mini['rows'])==134 and all(r['passed'] and all(r['checks'].values()) for r in mini['rows']) and all(c['passed'] for c in mini['commands']+mini['checks']))
primary=[r for r in mini['rows'] if r['section'] in ['directed','holdout']]
check('完整重算参照及非全未知结果',len(primary)==92 and len([r for r in primary if r['section']=='holdout'])==32 and mini['metrics']['queries']==mini['metrics']['query_states_correct']==503 and mini['metrics']['determinate_queries']==mini['metrics']['determinate_completed']==327 and mini['metrics']['unknown_correct']==176 and mini['metrics']['conflict_correct']==83 and mini['metrics']['invalid_proof_acceptances']==mini['metrics']['stale_proof_acceptances']==mini['metrics']['stale_conclusions']==0)
holdout=json.loads((mini_root/'final-01/holdout-manifest.json').read_text('utf-8'))
check('保留集生成器种子输入摘要可核对',holdout['seed']==freeze['seed']==3424526374 and len(holdout['cases'])==32 and holdout['freeze_sha256']==mini['freeze_sha256'] and all(sha(mini_root/'final-01/heldout-inputs'/(r['name']+'.txt')).lower()==r['input_sha256']==next(x['input_sha256'] for x in mini['rows'] if x['section']=='holdout' and x['name']==r['name']) for r in holdout['cases']))
window=json.loads((mini_root/'final-01/window-result.json').read_text('utf-8'))
check('现有固定入口与新程序贯通不计用户试验',window['passed'] and window['both_modes'] and window['initialized'] and not window['participant_test'] and window['compiler_sha256']==mini['compiler_sha256'] and mini['new_human_tests']==0)
resource=[r for r in mini['rows'] if r['expected_fault']]
check('31项受控Fault与清理不冒充未知',len(resource)==31 and all(r['passed'] and r['interpret_stats']['live_buffers']==r['interpret_stats']['live_bytes']==0 for r in resource))
check('成本范围和完整能力界限保留',len(mini['timings'])==2 and all(r['repetitions']==3 and r['warmups']==1 for r in mini['timings']) and not mini['runtime_or_language_changed'] and not mini['full_cognitive_runtime'] and not mini['persistent_memory'] and not mini['efficiency_advantage_verified'] and mini['architecture_superiority_claim'] is None and not mini['real_world_zero_hallucination_claim'] and not mini['eager_default_changed'] and mini['d13_status']=='Recommended; not Accepted')
active_root=ROOT/'docs/evidence/active-observation'
active=json.loads((active_root/'final-01/results.json').read_text('utf-8'))
directed=json.loads((active_root/'directed-01/results.json').read_text('utf-8'))
active_freeze=json.loads((active_root/'freeze-01/freeze.json').read_text('utf-8'))
changed=[p for p,h in active['source_manifest'].items() if sha(frozen_source(p)).lower()!=h or sha(active_root/'freeze-01/inputs'/p).lower()!=h or active_freeze['source_manifest'].get(p)!=h]
check('主动观察冻结68项来源与实际执行身份一致',active['passed'] and directed['passed'] and not changed and len(active['source_manifest'])==68 and active['source_manifest']==directed['source_manifest'] and active['artifacts']==active_freeze['artifacts']==directed['artifacts'] and active['freeze_sha256']==sha(active_root/'freeze-01/freeze.json').lower() and not active_freeze['heldouts_generated'],changed)
prior_active=json.loads((active_root/'prior-traceability-identity.json').read_text('utf-8'))
prior_rows=[r for r in rows if r['id'] in set(prior_active['ids'])]
identity=hashlib.sha256(json.dumps(sorted((r['id'],r['source_start'],r['source_end'],r['requirement']) for r in prior_rows),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
check('已验收主动观察保留898旧条文身份及独立任务',len(prior_rows)==prior_active['count']==898 and len(rows)>=899 and identity==prior_active['canonical_clause_identity_sha256'])
old_rows=list(csv.DictReader((active_root/'prior-review-source/docs/traceability/requirements.csv').open(encoding='utf-8-sig')))
old_status={r['id']:(r['status'],r['spec_phase'],r['full_phase']) for r in old_rows}
check('898旧完整状态及原规范/完整阶段保持',all((r['status'],r['spec_phase'],r['full_phase'])==old_status[r['id']] for r in rows if r['id'] in old_status))
history_active=json.loads((active_root/'historical-evidence-manifest.json').read_text('utf-8'))
changed=[p for p,h in history_active['files'].items() if not (ROOT/p).is_file() or sha(ROOT/p).lower()!=h]
check('全部32117份此前证据原字节保留',len(history_active['files'])==32117 and not changed,changed)
task=(ROOT/'docs/cognition/active-observation-task-v0.3.1.md').read_text('utf-8')
check('v0.3.1启动稿合并三项澄清并保留非空路径',all(s in task for s in ['已明确授权','各次执行数组内存峰值之和','前缀已经具备目标的非空路径证明','空反馈不占号','从0开始','900/15','非空环']))
reuse=json.loads((active_root/'reused-functions.json').read_text('utf-8'))
check('4个证据辅助函数逐体复用且不计新成果',len(reuse['functions'])==4 and all(reuse['byte_body_matched'].values()) and not reuse['new_credit'] and len(active['compilation']['function_sizes'])==23)
check('17项宿主测试与56组协议双路径实际通过','Ran 17 tests' in (active_root/'directed-01/unit-tests.stderr.log').read_text('utf-8') and len(directed['protocol'])==56 and all(r['passed'] and all(r['comparisons'].values()) for r in directed['protocol']))
check('66定向回合含终止优先级/连续ID/真实环与64边',len(directed['rounds'])==66 and all(r['passed'] for r in directed['rounds']) and all(next(r for r in directed['protocol'] if r['name']==name)['passed'] for name in ['history-continued-after-proof','future-does-not-justify-past','id-reset-on-second-feedback','ids-continue-across-empty-feedback','sixteen-node-nonempty-cycle']))
check('受控失败清理和环境失败不冒充未知',len(directed['controlled_failures'])==10 and all(r['passed'] and all(r['comparisons'].values()) for r in directed['controlled_failures']) and all(next(c for c in directed['checks'] if c['name']==name)['passed'] for name in ['bad-environment-charged-once-with-no-feedback-or-retry','hidden-world-audit-catches-omitted-edge']))
active_holdout=json.loads((active_root/'final-01/holdout-manifest.json').read_text('utf-8'))
comparison=json.loads((active_root/'final-01/strategy-comparison.json').read_text('utf-8'))
check('保留世界冻结后生成且分母不重复计世界',active_holdout['generated_after_freeze'] and not active_holdout['used_for_debugging'] and active_holdout['freeze_sha256']==active['freeze_sha256'] and active_holdout['world_seed']==active_freeze['configuration']['world_seed'] and len(active_holdout['worlds'])==comparison['base_worlds']==8 and len(active_holdout['instances'])==len(active['rounds'])==256 and comparison['units_per_strategy']==32)
check('保留集每步双路径/公开信息/证据/分别记账审计通过',all(r['passed'] and r['grade']['resource_accounting_valid'] and r['grade']['environment_integrity_valid'] and r['grade']['unfounded_positive']==0 and all(v['cleaned'] and v['stats_complete'] for v in r['resources'].values()) for r in active['rounds']))
full=[r for r in active['rounds'] if r['public']['budget']==r['public']['nodes'] and r['grade']['truth_reachable']]
check('足额可达目标全部提交真实路径且非全部未知',bool(full) and all(r['status']=='proved' for r in full) and active['metrics']['successful']>0 and active['metrics']['status_counts'].get('unknown',0)>0 and active['metrics']['unfounded_positives']==0)
check('同预算对照不升级架构/学习/全认知能力',not active['runtime_or_language_changed'] and not active['learning'] and not active['persistent_memory'] and not active['incremental_invalidation'] and not active['full_cognitive_runtime'] and not active['efficiency_advantage_verified'] and active['architecture_superiority_claim'] is None and not active['real_world_zero_hallucination_claim'] and comparison['architecture_advantage_claim'] is None and not comparison['learning_claim'])
check('主动观察沿用旧Rust身份无重跑及eager/D13/参与者边界',active['new_human_tests']==0 and not active['eager_default_changed'] and active['d13_status']=='Recommended; not Accepted' and all(c['passed'] for c in active['checks']+active['commands']) and any(c['name']=='accepted-core-entry-runtime-backend-inputs-unchanged' and not c['details']['rust_tests_rerun'] for c in active['checks']))
normal=json.loads((active_root/'normal-entry-01/results.json').read_text('utf-8'))
check('正常S6入口两示例与单步显式入口实跑',normal['passed'] and len(normal['commands'])==4 and all(r['passed'] for r in normal['commands']) and normal['bfs_status']=='unknown' and normal['dfs_status']=='proved' and normal['normal_cargo_calls']==4 and not normal['participant_test'])
measurements=json.loads((active_root/'final-01/measurement-summary.json').read_text('utf-8'))
check('预定指标后处理与256置换映射核查不新增实验',measurements['source_sha256']==sha(active_root/'final-01/results.json').lower() and measurements['new_trials']==0 and not measurements['grading_rules_changed'] and measurements['all_permutations_valid'] and len(measurements['permutation_audit'])==256 and all(r['passed'] for r in measurements['permutation_audit']) and measurements['observations']==1244 and measurements['decisions']==1500 and measurements['full_budget_completed']==measurements['full_budget_reachable']==72 and measurements['unknown_reasons']=={'2':63,'1':80} and all(c['all_cleaned'] and c['max_round_array_peak_bytes']==7280 and c['steps']==132810002 for c in measurements['costs'].values()))
import experience_document_checks
experience_document_checks.verify(ROOT,rows,check,sha)
import experience_recovery_checks
experience_recovery_checks.verify(ROOT,rows,check,sha)
import experience_attribution_checks
experience_attribution_checks.verify(ROOT,rows,check,sha,frozen_source)
passed = all(c["passed"] for c in checks)
print(json.dumps({"scope": "v1 archive only", "passed": passed, "checks": len(checks),
                  "failures": [c for c in checks if not c["passed"]]}, ensure_ascii=False, indent=2))
raise SystemExit(0 if passed else 1)
