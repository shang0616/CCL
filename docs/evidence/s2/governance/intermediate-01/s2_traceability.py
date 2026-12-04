"""S2 is an engineering batch name; language S0 and all long-term goals remain."""
import json

CURRENT='docs/evidence/s2/verification/final-03/report.json'
NATIVE='docs/evidence/s2/native/functions-final-01/results.json'
PERF='docs/evidence/s2/performance/span-ab-01/results.json'


def reconcile(root,rows):
    current=json.loads((root/CURRENT).read_text('utf-8'))
    native=json.loads((root/NATIVE).read_text('utf-8'))
    perf=json.loads((root/PERF).read_text('utf-8'))
    assert current['passed'] and native['passed'] and perf['passed']
    for r in rows:
        if 'docs/evidence/s1/verification.json' in r['evidence_paths']:
            r['evidence_paths']+='; '+CURRENT
            r['test_ids']+='; tools/verify_s2.py（当前输入）'
        if r['id']=='G-01':
            r.update(subset_status='已有一次辅助试点；普通入口已实现，易学性未复测',
                experiment_status='普通入口/六步样例/定位通过工程测试，不是人类使用复测',
                current_module='tools/playground.py; tools/playground_model.py; docs/guides/getting-started-zh-v1.md',
                evidence_paths='docs/evidence/s1/learnability/results.json; '+CURRENT,
                test_ids='tests/test_playground.py; tools/playground.py --smoke-test; 既有U001记录',
                goal_validation_status='未验证；没有新增参与者测试，不声称数天掌握',
                evidence='正常使用与研究记录器分开；默认只读不消费/深复制，消费单独说明，当前参与者无需新任务。')
        if r['id']=='G-04':
            r.update(subset_status='单一MFR问题已实测；未验证性能竞争力',
                experiment_status='42差分/329步数边界/65分配配额边界；位置写入候选未显示收益，保留eager默认',
                current_module='experiments/native-core/v2/emit_c.py; experiments/native-core/v2/runtime.h',
                test_ids='tools/native_functions_probe.py; tools/mfr_cost_probe.py',
                evidence_paths=NATIVE+'; '+PERF,
                goal_validation_status='未验证高性能目标；没有跨语言排名，失败优化不关闭目标')
        if r['id'] in {'CCL-10-0675','CCL-18-1144','CCL-20-1298'}:
            r.update(status='部分实现',status_scope='有限自动本机用户函数子集，非完整后端',
                subset_status='标量/只读/可变/消费/拥有返回/跨调用Fault清理已差分',
                current_module='experiments/native-core/v2/emit_c.py; experiments/native-core/v2/runtime.h',
                test_ids='tools/native_functions_probe.py; tests/test_native_subset.py; tools/verify_s2.py',
                implementation_evidence='v2自动lowerer及辅助运行时；新鲜源码经Core IR；生成C和原始GCC日志已保存',
                evidence_paths=NATIVE+'; '+CURRENT,experiment_status='有限子集实验完成；首批编译失败和所有后续批次保留',
                goal_validation_status='未完成正式后端、完整ABI/调试/平台及任意IR执行',blocker='Text/Array/F64格式化输出、较大函数等仍拒绝；正式LLVM/GPU后端未实施')
        if r['id']=='USR-20261203-17':
            r.update(evidence_paths=CURRENT+'; docs/rfc/0003-s0-resource-depth-v2.md; docs/evidence/s1/robustness-before/results.json',
                test_ids='tools/robustness_probe.py; tests/test_robustness_recorder.py; tests/robustness.rs',
                subset_status='两构建各19个独立进程案例；路径和超时分别标记',
                experiment_status='root类型拒绝、Text叶字段、独立通用JSON递归守卫分别验证；非栈安全普遍证明')
        if r['id'].startswith('USR-20261203-') and int(r['id'].rsplit('-',1)[1])>=22:
            item=int(r['id'].rsplit('-',1)[1]);r.update(status='已实现',status_scope='本轮明确收敛的工程/验证范围',
                subset_phase='S0子集/S2工程批次',spec_phase='用户S1收敛指令；不改原规范阶段',full_phase='长期能力按各原规范阶段',
                task_ids=f'S2-{item-21:02}',evidence_paths=CURRENT,decision_ids='D12',validation_ids='V-GOV',
                experiment_status='工程范围完成；不外推正式验收',goal_validation_status='未关闭任何长期能力目标',
                evidence='见本轮交付、实际输入/代码/日志/失败与未完成范围。',
                current_module='docs/reports/s2-delivery.md',test_ids='tools/verify_s2.py; tools/document_check.py',
                implementation_evidence='逐项见本轮实施表及实际代码/测试证据',subset_status='本条有限工程范围已验证',
                blocker='按后续计划推进长期能力；研究记录完成不等于目标验证')
            if item==22:r.update(decision_ids='D02/D05/D07/D12',validation_ids='V-ROB/V-IR/V-GOV',
                current_module='tools/robustness_probe.py; experiments/validation/ir_json_probe.rs',
                test_ids='tests/test_robustness_recorder.py; tools/verify_s2.py',subset_status='不可覆盖批次/输入日志/分路径/外部超时已验证')
            if item==23:r.update(decision_ids='D04/D05/D06/D07',validation_ids='V-NATIVE/V-MEM/V-EXEC',
                current_module='experiments/native-core/v2/emit_c.py; experiments/native-core/v2/runtime.h',evidence_paths=NATIVE+'; '+CURRENT,
                test_ids='tools/native_functions_probe.py; tests/test_native_subset.py',subset_status='有限普通函数及Fault清理通过；组合限制明确拒绝',
                goal_validation_status='未完成完整本机后端')
            if item==24:r.update(decision_ids='D05/D06/D07/D11',validation_ids='V-PERF/V-NATIVE',
                current_module='tools/mfr_cost_probe.py; experiments/native-core/v2/emit_c.py',evidence_paths=PERF+'; docs/evidence/s2/performance/eager-baseline-01/results.json',
                test_ids='tools/mfr_cost_probe.py; tools/native_functions_probe.py',subset_status='一个候选完成测量；无收益，未采用为默认',
                experiment_status='实验完成并保留负结果；相同观测配置分行，未宣称语言排名',goal_validation_status='未验证高性能目标')
            if item==25:r.update(decision_ids='D02/D04/D11',validation_ids='V-UX/V-EXEC',
                current_module='tools/playground.py; tools/playground_model.py; examples/start/',
                test_ids='tests/test_playground.py; tools/playground.py --smoke-test',
                subset_status='普通入口实现/组件测试通过；真实体验未复测',goal_validation_status='易学性未验证，当前参与者没有新增任务')
            if item==26:r.update(decision_ids='D02/D05/D09/D10/D12/D13',validation_ids='V-GOV/V-FILE',
                current_module='docs/planning/d13-acceptance.json; docs/rfc/0003-s0-resource-depth-v2.md; docs/planning/s2-plan.md',
                decision_status='D13 Recommended baseline; not Accepted',subset_status='阶段/实现边界/研究目标保留',goal_validation_status='未验证完整D13/认知/持续学习/递归自改')
