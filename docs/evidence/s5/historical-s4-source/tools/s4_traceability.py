"""S3 closeout and integration of existing S2 execution capabilities."""
import json

CURRENT='docs/evidence/s4/verification/final-01/results.json'
INTEGRATION='docs/evidence/s4/integration-01/results.json'
STARTUP='docs/evidence/s4/startup-fix-01/results.json'


def reconcile(root,rows):
    assert json.loads((root/CURRENT).read_text('utf-8'))['passed']
    for r in rows:
        if r['id']=='G-04':
            r.update(subset_status='S3范围收尾：cold未显示加速；候选未采纳',
                experiment_status='真实store减少，共同检查/句柄仍为主要wall-PC落点；不当CPU周期份额或唯一因果',
                goal_validation_status='未验证高性能目标；未决原因保留，不自动追加实验',
                blocker='仅在具体性能需求与可用测量条件明确后另订范围/退出条件',
                evidence_paths=r['evidence_paths']+'; docs/reports/s3-span-analysis.md; '+CURRENT)
        if r['id']=='G-01':
            r.update(subset_status='普通窗口整合双执行路径；易学性未复测',experiment_status='编辑/解释/有限本机/错误定位工程测试通过，无新真人测试',
                current_module='tools/playground.py; tools/playground_model.py; docs/guides/getting-started-zh-v1.md',
                test_ids='tests/test_playground.py; tests/test_playground_native.py; tools/playground.py --smoke-test',
                evidence_paths=INTEGRATION+'; docs/evidence/s1/learnability/results.json',goal_validation_status='未验证；无需当前参与者新测验，不声称数天掌握')
        if r['id']=='USR-20261203-28':
            r.update(experiment_status='S3按当前范围收尾，原数据和未决原因保留；首次恢复守卫独立修复，未重跑长基准',
                blocker='无自动追加PMU/布局/计步优化任务；明确需求/条件后才另行研究')
        if r['id'].startswith('USR-20261203-') and 29<=int(r['id'][-2:])<=31:
            number=int(r['id'][-2:]);r.update(status='已实现',status_scope='本轮有限修复/已有能力集成要求',
                spec_phase='用户S4指令；不改原规范阶段',subset_phase='S0语言/S4已有能力集成',full_phase='原规范P1工具/P3完整本机及长期目标',phase='S4有限工程',
                task_ids='S4-'+str(number-28).zfill(2),decision_ids='D02/D05/D06/D11/D12',validation_ids='V-EXEC/V-GOV',
                current_module='docs/reports/s4-delivery.md; docs/planning/s4-plan.md',test_ids='tools/verify_s4.py; tools/document_check.py',
                evidence_paths=CURRENT+'; docs/reports/s4-delivery.md',implementation_evidence='实际代码、测试与原始输出见本轮报告',
                subset_status='本条有限工程范围已验证',experiment_status='实际执行相关验证；历史失败保留',goal_validation_status='未因此验证长期能力或易学性',
                blocker='长期目标与未完成能力按原阶段继续，不以文档或局部测试升级')
            if number==29:r.update(decision_ids='D07/D11/D12',validation_ids='V-ROB/V-PERF/V-GOV',
                current_module='experiments/span-analysis/v1/sample_child.c; docs/reports/s3-span-analysis.md',test_ids='tests/test_sampler_startup.py',
                evidence_paths=STARTUP+'; docs/reports/s3-span-analysis.md',subset_status='标题/结论收紧；首次ResumeThread失败阶段与原始错误已验证',
                goal_validation_status='未确定唯一微架构原因，cold未采纳')
            if number==30:r.update(decision_ids='D02/D04/D05/D06/D11',validation_ids='V-NATIVE/V-EXEC/V-MEM/V-UX',
                current_module='tools/playground.py; tools/playground_model.py; experiments/native-core/v2/emit_c.py',
                test_ids='tests/test_playground_native.py; tests/test_playground.py; tests/test_native_subset.py; GUI隐藏组件检查',
                evidence_paths=INTEGRATION+'; '+CURRENT,subset_status='同一编辑框双路径与具体拒绝诊断已通过；没有静默fallback',
                goal_validation_status='未完成正式后端或易学性验证')
            if number==31:r.update(decision_ids='D09/D10/D11/D12/D13',validation_ids='V-GOV/V-FILE',
                decision_status='D13 Recommended baseline; not Accepted',subset_status='研究收尾边界/旧证据/目标保留，无真人新测验',
                goal_validation_status='D13整体/易学性/持续认知与递归自改仍未验证')
