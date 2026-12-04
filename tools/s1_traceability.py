"""Scoped reconciliation for the S1 engineering iteration (language remains S0)."""
import json

CURRENT="docs/evidence/s1/verification.json"
UX="docs/evidence/s1/learnability/results.json"
NATIVE="docs/evidence/s1/native/benchmark-03/benchmark.json"


def reconcile(root, rows):
    verified = json.loads((root/CURRENT).read_text(encoding="utf-8"))
    assert verified["passed"]
    gates={g["id"]:g for g in json.loads((root/"docs/planning/d13-acceptance.json").read_text(encoding="utf-8"))["gates"]}
    implemented={15,16,17,21,25,75,91,93,108,114,120,121,122,123,124,125,133,134,135,137,139,165,346,347,348,349,350,351,352,353}
    for r in rows:
        if r["source_file"]=="CCL_语言与编译器技术规范_v0.1.md" and r["subset_status"]=="S0已运行验证；完整范围未完成":
            r.update(evidence_paths=CURRENT+"; docs/evidence/s0/verification.json",test_ids="tests/s0.rs; tests/files.rs; tests/robustness.rs; tools/verify_s1.py",
                experiment_status="S0原49项及本轮增量在Debug/Release重跑通过；完整范围未验证")
        if r["id"]=="G-01":
            r.update(subset_phase="S0工程/一次真实试点",subset_status="一次真实辅助试点；易学性未验证",experiment_status="真实试点记录完成，含任务失败和评测器误判修正",
                evidence_paths=UX+"; docs/evidence/s1/learnability/assistance.json",current_module="tools/learnability_gui.py; docs/reports/s1-learnability.md",test_ids="tests/test_study_criteria.py; 实际U001操作记录",
                goal_validation_status="未验证；1名辅助参与者不能证明数天掌握",evidence="27次运行8次诊断；5题有结果（部分直接提示），函数拆分和消费修复未完成。")
        if r["id"]=="G-04":
            r.update(subset_phase="S0解释器/有限native实验",subset_status="真实成本对照已采集；性能竞争力未验证",experiment_status="18项native差分、28项跨路径数值/错误、36配置720测量；失败批次保留",
                current_module="experiments/native-core/v1/emit_c.py; experiments/native-core/v1/runtime.h",test_ids="tools/native_core_probe.py; tools/native_core_benchmark.py",evidence_paths=NATIVE+"; docs/evidence/s1/native/differential-02/results.json",
                goal_validation_status="未验证高性能竞争力；不同观测/预算profile不合并排名")
        if r["id"] in {"CCL-10-0675","CCL-18-1144","CCL-20-1298"}:
            r.update(status="部分实现",status_scope="有限自动native子集/完整长期要求",subset_phase="S0有限自动本机探针",subset_status="单主函数子集生成/差分已验证，完整能力未完成",
                current_module="experiments/native-core/v1/emit_c.py; experiments/native-core/v1/runtime.h",test_ids="tools/native_core_probe.py; tools/native_core_benchmark.py",
                evidence_paths="docs/evidence/s1/native/differential-02/results.json; "+NATIVE,experiment_status="有限实验完成，失败批次保留",goal_validation_status="未完成正式本机后端或全部后端等价验证")
        if r["id"]=="USR-20261203-02":
            r.update(status="部分实现",subset_status="一次真实中文试点完成；完整易学性未验证",goal_validation_status="易学性未验证，实际参与者1名且有直接帮助",evidence_paths=UX+"; "+CURRENT,blocker="需要分步教学及独立/迁移/保留复测")
        if r["id"]=="USR-20261203-15":
            r.update(subset_status="文件类型/locale/输出已接入；完整D13未验收",experiment_status="生产9项文件集成测试及31条当前命令通过；历史差距保留",
                current_module="compiler/files.rs; compiler/main.rs; docs/adr/0013-file-naming-v2.md",test_ids="tests/files.rs; tools/verify_s1.py",evidence_paths=CURRENT+"; docs/planning/d13-acceptance.json; docs/evidence/s1/d13-connected-code-search.json",blocker="完整AST/Unicode/编辑器/平台及发布验收未完成，不自动Accepted")
        if r["id"].startswith("FN-"):
            start=int(r["source_start"])
            r.update(subset_phase="S0文件策略集成；D13总体Recommended",current_module="docs/adr/0013-file-naming-v2.md; docs/rfc/0002-file-types-and-locales-v2.md",
                evidence_paths="docs/planning/d13-acceptance.json; docs/audit/document-verification.json",test_ids="本条完整功能未执行；tools/document_check.py仅核验来源/治理",
                evidence="按本条范围审阅：单文件生产入口已集成；未完成条款不由文档或局部测试提升。D13未Accepted。")
            if start in implemented:
                r.update(status="已实现",status_scope="S0单文件条款实现及测试（非D13正式接受）",subset_status="本条S0文件入口已实现验证",
                    current_module="compiler/files.rs; compiler/main.rs; compiler/syntax.rs",test_ids="tests/files.rs; tools/verify_s1.py",evidence_paths=CURRENT+"; docs/planning/d13-acceptance.json",
                    implementation_evidence="compiler/files.rs/main.rs/syntax.rs及真实CLI/集成测试",experiment_status="生产实现Debug/Release验证通过",blocker="只覆盖已安装en/zh-CN与单文件；完整目标按full_phase继续")
            elif start in {18,19,58,60,86,97,126,128,163,231,245,246,247,248,328,354,365,369}:
                r.update(status="部分实现",subset_status="相关单文件功能或治理已验证；本条完整范围尚缺",experiment_status="局部生产验证通过；完整集成未完成",
                    current_module="compiler/files.rs; docs/adr/0013-file-naming-v2.md",test_ids="tests/files.rs仅覆盖相关单文件范围；完整验收未执行",evidence_paths=CURRENT+"; docs/planning/d13-acceptance.json")
            if 424<=start<=433:
                g=gates[f"P0-D13-{start-423:02}"]
                r.update(status="已实现" if g["status"] in {"passed","documented"} else "部分实现",status_scope="D13单项阶段门；非整体Accepted",
                    test_ids="tests/files.rs; tools/verify_s1.py; tools/document_check.py（以门的实际覆盖为准）",evidence_paths=CURRENT+"; docs/planning/d13-acceptance.json; docs/evidence/s1/d13-connected-code-search.json; docs/evidence/d13/policy-probe.json",
                    subset_status=g["status"]+"；"+g["reason"],experiment_status="以逐门证据为准",implementation_evidence=g["reason"],blocker="D13仍Recommended，完整验收及接受记录未完成")
        if r["id"].startswith("USR-20261203-") and 16<=int(r["id"][-2:])<=21:
            n=int(r["id"][-2:])
            configs={
                16:("部分实现","P0文件/locale集成","D02/D13","compiler/files.rs; compiler/main.rs","tests/files.rs; tools/verify_s1.py",CURRENT+"; docs/planning/d13-acceptance.json","单文件生产功能通过；完整D13保持Recommended"),
                17:("部分实现","P1健壮性修复","D02/D05/D07","compiler/syntax.rs; compiler/semantic.rs; runtime/interpreter.rs","tests/robustness.rs; tools/robustness_probe.py","docs/evidence/s1/robustness-before/results.json; docs/evidence/s1/robustness-after-debug/results.json; docs/evidence/s1/robustness-after-release/results.json","四次旧崩溃已修复；有限语料不能证明所有栈/资源情况"),
                18:("部分实现","P2有限native可行性","D05/D06","experiments/native-core/v1/emit_c.py; experiments/native-core/v1/runtime.h","tools/native_core_probe.py; tools/native_core_benchmark.py",NATIVE+"; docs/evidence/s1/native/differential-02/results.json; docs/evidence/s1/native/benchmark-01/benchmark.json","有限自动生成及成本验证完成；完整后端和竞争力未验证"),
                19:("部分实现","P3一次真实中文试点","D02/D11","tools/learnability_gui.py; compiler/diagnostic.rs","tests/diagnostic_guidance.rs; tests/test_study_criteria.py; U001真实记录",UX+"; docs/evidence/s1/learnability/assistance.json","1名参与者，强帮助，T4/T7未完成；易学性目标未验证"),
                20:("已实现","治理/保留长期目标","D09/D10/D11/D12","SPEC.md; docs/traceability/requirements.csv","tools/document_check.py","docs/audit/document-verification.json","保留原始目标和阶段；认知/自改能力本身仍未实现"),
                21:("已实现","阶段报告及关联证据","D11/D12","docs/reports/s1-delivery.md; docs/planning/s1-plan.md","tools/document_check.py; tools/review_bundle.py",CURRENT+"; docs/audit/document-verification.json","交付材料/执行记录已形成；按授权验证后推送，不自指提交")}
            status,phase,decisions,module,tests,evidence,note=configs[n]
            r.update(status=status,status_scope="本轮分阶段要求（设计/实验/目标分开）",phase="S1工程迭代/"+phase,subset_phase="S1工程迭代/"+phase,
                decision_ids=decisions,current_module=module,test_ids=tests,evidence_paths=evidence,
                task_ids=f"S1-{n-15:02}",subset_status=note,experiment_status="本轮记录已执行；范围与失败见证据",goal_validation_status="长期能力未因此关闭或正式验收",blocker="继续按docs/planning/s1-plan.md推进完整范围",
                implementation_evidence=module,validation_ids="V-FILE/V-EXEC/V-GOV" if n==16 else "V-GOV/V-EXEC")
            if n==16:r["decision_status"]="Recommended baseline; not Accepted"
            if n==17:r["validation_ids"]="V-ROB/V-EXEC/V-GOV"
            if n==18:r["validation_ids"]="V-NATIVE/V-PERF/V-GOV"
            if n==19:r["validation_ids"]="V-UX/V-EXEC/V-GOV"
            r["full_phase"]={16:"P1文件入口/P2完整工具与包生态/P3完整IR工具",17:"P1–P4持续编译器/运行时健壮性",18:"原规范P3完整本机/P4–P5性能与异构",19:"P0起持续用户验证，包含独立/保留/多语言",20:"P6认知/P7自改/P8架构硬件（能力未实现）",21:"本轮交付及全程维护"}[n]
        if r["id"] in {"G-01","G-04","CCL-10-0675","CCL-18-1144","CCL-20-1298"}:
            r["phase"]=r["subset_phase"]
