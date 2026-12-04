"""S4 entry review repairs; keep language, native subset and long-term goals."""
import json

CURRENT='docs/evidence/s5/repaired-02/results.json'
BASELINE='docs/evidence/s5/baseline-02/results.json'
TESTS='tests/test_playground_review.py; tests/test_playground_response.py; tests/test_playground.py; tests/test_playground_native.py; tests/test_native_subset.py'


def reconcile(root,rows):
    current=json.loads((root/CURRENT).read_text('utf-8'))
    assert current['passed'] and current['total_tests']==32 and not current['performance_experiments']
    for r in rows:
        if r['id'] in ('G-01','G-02','G-03','G-07','G-11','G-12','CCL-03-0201','CCL-04-0281','CCL-18-1122','CCL-20-1298','CCL-20-1308','USR-20261203-30'):
            r.update(current_module=r['current_module']+'; tools/playground.py; tools/playground_model.py',
                test_ids=r['test_ids']+'; tests/test_playground_review.py',evidence_paths=r['evidence_paths']+'; '+CURRENT+'; '+BASELINE,
                experiment_status='S4入口评审：14项新测试及18项既有回归/隐藏窗口通过；四类入口状态/显示问题已修复',
                subset_status='S0双执行路径/拒绝/定位及结果失效定向验证；完整能力仍按原范围',
                blocker='仅Windows现有S0/有限本机；完整后端/编辑器/生态/第二平台仍未验收')
        if r['id']=='G-01':
            r.update(evidence='无新真人测试；当前参与者不新增测验，工程回归不替代易学性证据。',
                subset_status='普通入口状态和诊断修复已验证；易学性未复测',
                goal_validation_status='未验证；不声称数天掌握',blocker='尚无本次改进的真人复测，不要求当前参与者新增测验')
        if r['id']=='USR-20261203-30':
            r.update(subset_status='S4基本整合保留；S5修复旧高亮/另存为旧结果/编译器故障/函数名显示',
                goal_validation_status='未完成正式本机后端或真实易学性验证')
        if r['id']=='USR-20261203-32':
            r.update(status='已实现',status_scope='本轮有限评审与修复要求',
                evidence='实际S4基线失败及S5修复回归保留；没有新增性能或人类实验。',
                spec_phase='用户S5入口评审；不改原规范阶段',subset_phase='S0语言/S5统一入口修复',full_phase='原规范P1工具/P2完整多语言/P3完整本机及长期目标',phase='S5有限工程',
                task_ids='S5-01/S5-02/S5-03/S5-04',decision_ids='D02/D05/D06/D11/D12/D13',validation_ids='V-EXEC/V-NATIVE/V-MEM/V-LOCALE/V-UX/V-GOV',
                current_module='tools/playground.py; tools/playground_model.py; docs/adr/0007-unified-execution-entry-v2.md',
                test_ids=TESTS+'; tools/playground.py --smoke-test; tools/verify_s5.py; tools/document_check.py',
                implementation_evidence='四类缺陷的实际修复、真实CLI/GCC和隐藏Tk窗口测试，非接口桩',
                evidence_paths=CURRENT+'; '+BASELINE+'; docs/reports/s5-entry-review.md; docs/planning/s6-plan.md',
                subset_status='本轮评审/修复/定向验证完成；下一阶段仅提收敛计划',experiment_status='32项测试及隐藏窗口通过；修改前失败、响应详情遗漏失败及无效测试输入说明均保留',
                goal_validation_status='未因此验证易学性、高性能或完整本机/认知/自改目标',decision_status='S0语义不变；D13 Recommended，未Accepted',
                blocker='S6入口构建版本一致性仅为后续建议；无自动性能实验或参与者新测验')
