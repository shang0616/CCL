"""Preserve v0.1 IDs and source spans; reconcile scoped S0 evidence and supplements."""
from pathlib import Path
from collections import Counter
import csv
import hashlib
import json
import re
import naming_requirements
import s1_traceability
import s2_traceability
import s3_traceability
import s4_traceability
import s5_traceability
import s6_traceability
import bound_input_traceability
import evidence_mini_traceability
import active_observation_traceability
import experience_learning_traceability
import experience_recovery_traceability

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "CCL_语言与编译器技术规范_v0.1.md"
OUT = ROOT / "docs/traceability"
HASH = "A5F66CF2122D8DE0D251475B94C3B9ACF31B426A1BEE11F44E8F035EC5FCE3C9"
assert hashlib.sha256(BASE.read_bytes()).hexdigest().upper() == HASH
rows = list(csv.DictReader((OUT / "requirements.csv").open(encoding="utf-8-sig")))
original = [r for r in rows if r["source_file"] == BASE.name]
assert len(original) == 704
history = OUT / "history/initial-baseline.json"
history.parent.mkdir(parents=True, exist_ok=True)
if not history.exists():
    snapshot = [{k: r[k] for k in ["id", "source_start", "source_end", "status", "status_scope", "phase", "decision_ids"]} |
                {"requirement_sha256": hashlib.sha256(r["requirement"].encode()).hexdigest()} for r in original]
    history.write_text(json.dumps({"spec_sha256": HASH, "rows": snapshot}, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
prior = {r["id"]: r for r in json.loads(history.read_text(encoding="utf-8"))["rows"]}
assert {r["id"] for r in original} == set(prior)

EVIDENCE = "docs/evidence/s0/verification.json"
TESTS = "tests/s0.rs; tools/verify.py"
SUPPORTED = {
    3: {197,198,199,200,201,202,208,209,211,212,213,217,240,242,243},
    4: {255,257,271,275,276,277,278,279,281,283,293,294,296,297,323,324},
    5: set(range(333,339)) | {344,345,346,347,348,349,354,355,387,388,389,390,393,396},
    6: {404,408,409,410,411,412,418,419,420,422,424,450,451,452,453,454,456,458},
    7: {491,493,495,514,516,518,519,520},
    8: {528,532,538,544,546,552,555},
    10: set(range(631,640)) | {643,649,650,651,652,653,654,656,664},
    11: {691,705,707,709,726,728,729,730,731,732,733,734,735,736,737,739},
    16: {1018,1020,1022},
    17: {1084,1085,1088,1089,1090},
    20: {1291,1292,1293,1294,1295,1296,1297,1304,1305,1306,1307,1308,1313,1314,1315,1316,1317,1319,1320},
}
CURRENT = {
    3:"compiler/syntax.rs; compiler/semantic.rs; compiler/ir.rs; runtime/interpreter.rs",
    4:"compiler/syntax.rs; compiler/semantic.rs; locales/registry.json",
    5:"compiler/syntax.rs; compiler/semantic.rs",6:"compiler/semantic.rs; compiler/ir.rs",
    7:"compiler/semantic.rs; runtime/interpreter.rs",8:"runtime/interpreter.rs",
    10:"compiler/ir.rs; compiler/main.rs",11:"tools/benchmark.py; experiments/native/probe.c",
    16:"runtime/interpreter.rs",17:"Cargo.toml; Cargo.lock; tools/bootstrap.ps1",
    20:"tests/s0.rs; tools/verify.py",
}
goals_supported = {"G-02","G-03","G-05","G-07","G-08","G-11","G-12"}
for r in original:
    old = prior[r["id"]]
    assert hashlib.sha256(r["requirement"].encode()).hexdigest() == old["requirement_sha256"]
    r["status"], r["status_scope"], r["decision_ids"] = old["status"], old["status_scope"], old["decision_ids"]
    ch = int(r["section"].split(".")[0]); line = int(r["source_start"])
    spec = {0:"P0/全程",1:"P0–P8",2:"P0–P8",3:"P1–P6",4:"P2（统一语义为P0约束）",5:"P1基础/P2–P4扩展",6:"P1基础/P3–P6扩展",7:"P0设计/P4完整",8:"P4数据/P5张量",9:"P4并行/P5设备",10:"P3（§10.1前端步骤P1）",11:"P3–P8",12:"P6",13:"P6",14:"P7",15:"P7/P8",16:"P7完整/全程安全约束",17:"P2/P3/P5",18:r["section"].removeprefix("18."),19:"随阶段落地",20:"对应P1–P8",21:"P0–P8研究",22:"全程",24:"v0.1规范及工程层"}[ch]
    r.update(source_sha256=HASH, spec_phase=spec, subset_phase="未纳入S0", full_phase=spec,
             decision_status="按对应RFC/ADR分范围，未整批冻结",
             owner="研究负责人（待指定）" if ch in (12,13,14,15,21) else "CCL工程实施者（本轮AI Agent）",
             subset_status="未实现", experiment_status="未开展", goal_validation_status="未整体验证",
             current_module="无", test_ids="未执行", evidence_paths="无", original_mapping_phase=old["phase"])
    if r["status"] not in ("已实现","部分实现"):
        r["evidence"]="本轮尚无本条完整实现或验证证据；初始A01仅为历史快照。"
    r["implementation_evidence"]="无本条完整实现；见子集状态及证据列"
    if r["status_scope"] in ("文档/流程","本轮文档/流程"):
        r.update(subset_phase="P0/S0设计治理",subset_status="文档已记录",experiment_status="文档/流程检查",
                 current_module="docs/design/technical-proposal.md; docs/planning/p0-p1-plan.md",evidence_paths="docs/audit/document-verification.json",
                 owner="CCL工程实施者（本轮AI Agent）；用户确认重大变更")
        if r["status"]=="已实现":r["blocker"]="持续更新；不代表完整产品或研究目标验证。"
    selected=line in SUPPORTED.get(ch,set()) or r["id"] in goals_supported
    if ch==18 and r["section"]=="18.P1" and r["category"]!="里程碑引导":selected=True
    if ch==18 and r["section"]=="18.P2" and line in (1130,1131,1132,1133):selected=True
    if ch==18 and r["section"]=="18.P3" and line==1142:selected=True
    if selected:
        r.update(status="部分实现",status_scope="产品子集/完整目标",subset_phase="P1-S0（提前子集）",subset_status="S0已运行验证；完整范围未完成",
                 experiment_status="S0实验完成",current_module=CURRENT.get(ch,"compiler/syntax.rs; compiler/semantic.rs; compiler/ir.rs; runtime/interpreter.rs"),
                 test_ids=TESTS,evidence_paths=EVIDENCE,
                 evidence="S0真实实现及执行证据；范围为I64数组、基础标量、普通/内建函数参数模式、双语及类型化CFG，不外推完整要求。",
                 implementation_evidence="见current_module和evidence_paths；不是拟定目录或接口桩。",
                 blocker="完整能力按full_phase推进；没有覆盖的类型/平台/工具/研究语义不计通过。")
    if ch==10 and r["section"]=="10.2":r["full_phase"]="P3完整Core IR/优化/后端；并行P4与设备P5"
    if ch==10 and 631<=line<=637:r["spec_phase"]="P1"
    if (ch==10 and line in (638,639)) or (ch==3 and r["section"]=="3.1.C"):r.update(spec_phase="P3（P0草案）",full_phase="P3完整Core IR")
    if (ch==7 and line==495) or (ch==10 and line==653):
        selected=False
        r.update(status="尚未实现",subset_status="unsafe区域或优化前后等价尚未实现",current_module="无",test_ids="未执行",evidence_paths="无",implementation_evidence="无；不能以安全子集或宿主优化替代本条能力。",experiment_status="未开展",subset_phase="未纳入S0")
    if ch==8 and line==555:r["subset_status"]="仅显式clone复制；Slice/View零拷贝视图尚未实现"
    if ch==7 and line==518:r["subset_status"]="S0单线程拥有权/借用已验证；并发数据竞争检查尚未实现"
    if ch==17 and line==1089:r["subset_status"]="仅Windows GNU实跑；第二平台未验证"
    if ch==20 and line==1297:r["subset_status"]="200条固定随机坏输入语料；完整程序生成及覆盖引导模糊测试未实现"
    if ch in (12,13):
        r.update(decision_ids="D09",spec_phase="P6",full_phase="P6",subset_phase="未纳入S0",subset_status="未实现",
                 current_module="无（未来runtime/cognition及持久层）",test_ids="未执行",evidence_paths="无",experiment_status="未开展",
                 implementation_evidence="无；S0临时数组heap不是持久认知状态",goal_validation_status="未验证")
        r["owner"]="认知与持久存储研究负责人（待指定）"
    if r["id"]=="G-01":r.update(subset_phase="S0可运行样例；V-UX待试点",subset_status="样例已运行；易学性未验证",evidence_paths=EVIDENCE,experiment_status="工程样例完成；用户实验未开展",evidence="实际用户参与数0，不能声称数天掌握。")
    if r["id"]=="G-04":r.update(subset_phase="P1-S0成本框架",subset_status="解释器成本采样，未证明竞争力",experiment_status="9项S0基准完成；跨语言性能实验未开展",evidence_paths="docs/evidence/s0/benchmark.json; docs/evidence/s0/native-probe.json")
    if ch==21 and r["task_ids"] in ("Q01","Q02","Q03","Q05"):
        r.update(subset_phase="P0/P1-S0局部验证",subset_status="有S0规则和工程结果，完整问题仍开放",experiment_status="局部实验完成",evidence_paths=EVIDENCE)
    if ch==24 and line in (1440,1441,1442,1443,1444):
        r.update(status="已实现",status_scope="产品S0最低工程验收项",subset_phase="P1-S0",subset_status="已验证本条最低要求",
                 current_module="compiler/lib.rs; compiler/main.rs; tests/s0.rs; tools/benchmark.py",test_ids=TESTS,evidence_paths=EVIDENCE,
                 experiment_status="最低工程检查完成",goal_validation_status="仅本条最低验收通过；长期目标未关闭",
                 evidence="可运行最小原型、自动化测试、至少一组双语、一项数据任务、可复现基准框架均有真实证据。",
                 implementation_evidence="compiler/、runtime/、tests/s0.rs和实际日志",blocker="不表示所有P0/P1或完整语言、性能与研究目标完成。")
    if r["id"]=="CCL-24-1439":r.update(status="已实现",evidence="ADR0001/0002及RFC0001记录决定、备选及成本；未整批冻结D01–D12。")
    if ch==0 and line in (25,27,29,31,33,35,39):
        r.update(status="部分实现",evidence="本轮S0按先定义规则再实现、运行验证、如实报告及保留目标的流程推进；持续规则仍需维护。")
    if ch in (14,15) or (ch==18 and r["section"] in ("18.P7","18.P8")):
        r["goal_validation_status"]="未验证；失败实验记录也不能关闭能力目标"
    r["phase"] = r["subset_phase"] if selected else r["full_phase"]

extra = []
supplement_sources = []
user_source=ROOT/"docs/planning/accepted-revisions.md"
user_lines=user_source.read_text(encoding="utf-8").splitlines()
source_hash=hashlib.sha256(user_source.read_bytes()).hexdigest().upper()
for n,line in enumerate(user_lines,1):
    m=re.match(r"(\d+)\. ",line)
    if not m:continue
    item=int(m.group(1));row=dict(original[0]);row.update(id=f"USR-20261203-{item:02}",source_file=str(user_source.relative_to(ROOT)).replace("\\","/"),source_sha256=source_hash,
        section=f"USR.{item:02}",source_start=str(n),source_end=str(n),category="用户本轮修订",status_scope="本轮工程/治理要求",requirement=line,
        status="部分实现" if item in (2,14) else "已实现",evidence="见S0运行、RFC/ADR及交付核验；不代表所有长期目标已验证。",
        decision_ids="D02/D03/D04/D05/D06/D09/D10/D11/D12",planned_module="本轮实际模块及docs/",implementation_evidence="对应代码、文档与实际日志",
        validation_ids="V-GOV/V-EXEC",acceptance="逐项核对用户修订与S0输入、预期、测试和证据，不以文档替代运行。",
        phase="P0/P1-S0",spec_phase="用户增补，不改原规范阶段",subset_phase="P0/P1-S0",full_phase="本轮修订；长期能力沿原规范",
        task_ids="S0-01/S0-02/S0-03/S0-04/S0-05/S0-06/S0-07/S0-08/S0-09/S0-10",owner="CCL工程实施者（本轮AI Agent）",
        subset_status="工程要求已落实",experiment_status="对应运行/检查完成",goal_validation_status="只核验本轮修订，长期能力保持独立状态",
        current_module="compiler/lib.rs; runtime/interpreter.rs; docs/rfc/0001-first-subset-v1.md",test_ids=TESTS,
        evidence_paths=EVIDENCE+"; docs/audit/document-verification.json",blocker="持续维护；不外推研究目标",original_mapping_phase="新增")
    if item==2:row.update(subset_status="双语样例已运行，真实易学性未验证",goal_validation_status="易学性未验证，实际参与数0",blocker="小规模实际使用性试点")
    if item==14:
        published=ROOT/"docs/evidence/s0/git-publication.json"
        row.update(status="已实现" if published.exists() else "部分实现",subset_status="已推送验证后代码" if published.exists() else "已关联SHA256远端，等待验证后推送",evidence_paths=str(published.relative_to(ROOT)).replace("\\","/") if published.exists() else "docs/evidence/s0/git-preparation.json",blocker="快进推送并核验远端" if not published.exists() else "仅记录已发布代码提交；不自指最终文档提交")
    if item==15:
        row.update(status="部分实现",status_scope="D13推荐/纳入与待验收",decision_ids="D02/D13",validation_ids="V-FILE/V-GOV",subset_status="规范/设计/有限检查已纳入；生产集成未完成",experiment_status="56候选检查、3输出/IR断言及19次兼容观察完成；9项生产差距保留",goal_validation_status="D13未Accepted；无全球唯一性保证",decision_status="Recommended baseline; not Accepted",current_module="docs/adr/0013-file-naming-v1.md; experiments/file-types/v1/policy_probe.py",test_ids="tools/verify_file_policy.py; tools/document_check.py",evidence_paths="docs/planning/d13-acceptance.json; docs/evidence/d13/policy-probe.json; docs/evidence/d13/ecosystem-snapshot.json",task_ids="P0-D13-01/P0-D13-02/P0-D13-03/P0-D13-04/P0-D13-05/P0-D13-06/P0-D13-07/P0-D13-08/P0-D13-09/P0-D13-10",blocker="范围阶段门未完成，不自动接受；保留历史S0命名。")
    extra.append(row)
    supplement_sources.append(dict(source_file=row["source_file"],source_sha256=source_hash,start=n,end=n,requirement_id=row["id"]))

diff=ROOT/"docs/spec/25-differentiation-v1.md";dl=diff.read_text(encoding="utf-8").splitlines();dh=hashlib.sha256(diff.read_bytes()).hexdigest().upper()
starts=[i for i,line in enumerate(dl) if re.match(r"## 25\.\d",line)]
for item,start in enumerate(starts,1):
    end=starts[item] if item<len(starts) else len(dl);text=" ".join("\n".join(dl[start:end]).split());row=dict(extra[0])
    row.update(id=f"DIF-25-{item:02}",source_file="docs/spec/25-differentiation-v1.md",source_sha256=dh,section=f"25.{item}",source_start=str(start+1),source_end=str(end),requirement=text,
        category="差异化规范增补",status_scope="文档/研究边界要求",status="已实现",spec_phase="规范增补第25章",subset_phase="P0设计治理",full_phase="P0–P8持续研究",
        current_module="docs/spec/25-differentiation-v1.md",test_ids="tools/document_check.py",evidence_paths="docs/audit/document-verification.json",validation_ids="V-GOV",
        subset_status="归属与实验要求已记录",experiment_status="文档检查完成；优势实验未验证",goal_validation_status="未证明首创、性能或认知/学习/自改优势",task_ids="S0-10",blocker="各研究目标仍按原规范与实验推进")
    extra.append(row);supplement_sources.append(dict(source_file=row["source_file"],source_sha256=dh,start=start+1,end=end,requirement_id=row["id"]))

naming_rows,naming_refs,naming_index=naming_requirements.collect(ROOT,original[0])
extra.extend(naming_rows);supplement_sources.extend(naming_refs)
rows=original+extra
s1_traceability.reconcile(ROOT, rows)
s2_traceability.reconcile(ROOT, rows)
s3_traceability.reconcile(ROOT, rows)
s4_traceability.reconcile(ROOT, rows)
s5_traceability.reconcile(ROOT, rows)
s6_traceability.reconcile(ROOT, rows)
bound_input_traceability.reconcile(ROOT, rows)
evidence_mini_traceability.reconcile(ROOT, rows)
active_observation_traceability.reconcile(ROOT, rows)
experience_learning_traceability.reconcile(ROOT, rows)
experience_recovery_traceability.reconcile(ROOT, rows)
with (OUT/"requirements.csv").open("w",encoding="utf-8-sig",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
mapping=json.loads((OUT/"source-map.json").read_text(encoding="utf-8"));mapping["supplements"]=supplement_sources;mapping["revision"]="Experience recovery v0.1.1: source-bound restore and pending preflight; original F0/F1 and 288/768 preserved as versioned archives; no main rerun";mapping["naming_spec"]=naming_index
(OUT/"source-map.json").write_text(json.dumps(mapping,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
counts=Counter(r["status"] for r in rows)
summary=dict(spec_sha256=HASH,source_lines=1460,original_requirements=704,requirements=len(rows),original_ids_preserved=True,
    naming_spec_sha256=naming_requirements.HASH,naming_spec_lines=455,d13_status="Recommended baseline",d13_accepted=False,
    prior_723_ids_preserved=all(rid in {r["id"] for r in rows} for rid in json.loads((ROOT/"docs/evidence/d13/prior-traceability-identity.json").read_text(encoding="utf-8"))["ids"]),
    all_status_counts=dict(counts),subset_status_counts=dict(Counter(r["subset_status"] for r in rows)),
    scope_status_counts={scope:dict(Counter(r["status"] for r in rows if r["status_scope"]==scope)) for scope in sorted({r["status_scope"] for r in rows})},
    prior_878_ids_preserved=all(rid in {r["id"] for r in rows} for rid in json.loads((ROOT/"docs/evidence/s1/prior-traceability-identity.json").read_text(encoding="utf-8"))["ids"]),
    prior_884_ids_preserved=all(rid in {r["id"] for r in rows} for rid in json.loads((ROOT/"docs/evidence/s2/prior-traceability-identity.json").read_text(encoding="utf-8"))["ids"]),
    prior_890_ids_preserved=all(rid in {r["id"] for r in rows} for rid in json.loads((ROOT/"docs/evidence/s3/prior-traceability-identity.json").read_text(encoding="utf-8"))["ids"]),
    prior_891_ids_preserved=all(rid in {r["id"] for r in rows} for rid in json.loads((ROOT/"docs/evidence/s4/prior-traceability-identity.json").read_text(encoding="utf-8"))["ids"]),
    prior_894_ids_preserved=all(rid in {r["id"] for r in rows} for rid in json.loads((ROOT/"docs/evidence/s5/prior-traceability-identity.json").read_text(encoding="utf-8"))["ids"]),
    prior_895_ids_preserved=all(rid in {r["id"] for r in rows} for rid in json.loads((ROOT/"docs/evidence/s6/prior-traceability-identity.json").read_text(encoding="utf-8"))["ids"]),
    prior_896_ids_preserved=all(rid in {r["id"] for r in rows} for rid in json.loads((ROOT/"docs/evidence/bound-input/prior-traceability-identity.json").read_text(encoding="utf-8"))["ids"]),
    prior_897_ids_preserved=all(rid in {r["id"] for r in rows} for rid in json.loads((ROOT/"docs/evidence/evidence-mini/prior-traceability-identity.json").read_text(encoding="utf-8"))["ids"]),
    prior_898_ids_preserved=all(rid in {r["id"] for r in rows} for rid in json.loads((ROOT/"docs/evidence/active-observation/prior-traceability-identity.json").read_text(encoding="utf-8"))["ids"]),
    prior_899_ids_preserved=all(rid in {r["id"] for r in rows} for rid in json.loads((ROOT/"docs/evidence/experience-learning/prior-traceability-identity.json").read_text(encoding="utf-8"))["ids"]),
    prior_900_ids_preserved=all(rid in {r["id"] for r in rows} for rid in json.loads((ROOT/"docs/evidence/experience-recovery/prior-traceability-identity.json").read_text(encoding="utf-8"))["ids"]),
    research_experiment_rule="实验完成不等于能力目标验证；失败不关闭目标",human_participants=1,learnability_validated=False,
    phase_fields=["spec_phase","subset_phase","full_phase"],source_supplements=len(extra),current_engineering_batch="Independent recovery binding repair v0.1.1; targeted seen-task regression only; original 288/768 conclusions retained under original sources",new_human_tests=0,performance_optimization_adopted=False,cold_candidate_status="not adopted; evidence retained")
(OUT/"matrix-summary.json").write_text(json.dumps(summary,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
md=["# CCL 完整需求追踪矩阵：S0、D13与独立实验","",f"共{len(rows)}条：原始704条及此前全部878条ID/条文身份保留，当前含{len([r for r in rows if r['id'].startswith('USR-')])}条用户修订、5项第25章增补及{len(naming_rows)}条文件命名记录。原规范1460行和新命名规范455行保留各自哈希/来源覆盖。D13状态为Recommended，未Accepted。","",
    "状态必须结合范围：S0运行通过、完整能力达成、研究实验完成和目标验证分别记录，不用一个进度百分比混合。当前有1名真实中文初学者辅助试点，易学性未验证；有限本机实验也不证明高性能竞争力。","",
    "[CSV主矩阵](requirements.csv)包含规范阶段/子集阶段/完整阶段、责任、实际模块、测试、证据和阻碍；[来源映射](source-map.json)、[统计](matrix-summary.json)、[初始状态快照](history/initial-baseline.json)可核对ID连续性。","",
    "原规范§23文献、标题、排版及引导语保留在来源索引，不伪装成实现要求。下面是精简阅读视图，完整原文/验收/状态对象以CSV为准。","",
    "|状态（含文档/流程）|记录数|","|---|---:|"]
md += [f"|{s}|{counts[s]}|" for s in ["已实现","部分实现","尚未实现","需要研究"]]
for section in sorted({r["section"].split(".")[0] for r in rows},key=lambda s:(not s.isdigit(),int(s) if s.isdigit() else s)):
    md += ["",f"## 来源 {section}","","|ID / 原文行|要求|完整状态与对象|规范阶段|子集阶段|完整阶段|决定 / 验证|","|---|---|---|---|---|---|---|"]
    for r in rows:
        if r["section"].split(".")[0]!=section:continue
        text=r["requirement"].replace("|","\\|").replace("```","")
        if len(text)>350:text=text[:300]+"…（全文见CSV）"
        md.append(f"|{r['id']} / L{r['source_start']}-{r['source_end']}|{text}|{r['status']}；{r['status_scope']}|{r['spec_phase']}|{r['subset_phase']}|{r['full_phase']}|{r['decision_ids']}；{r['validation_ids']}|")
(OUT/"requirements.md").write_text("\n".join(md)+"\n",encoding="utf-8")
print(json.dumps({"rows":len(rows),"preserved":len(original),"counts":counts},ensure_ascii=False))
