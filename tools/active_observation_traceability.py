"""A limited active-observation application; do not promote full cognition goals."""
import json

CURRENT='docs/evidence/active-observation/final-01/results.json'
DESIGN='docs/cognition/active-observation-design-v0.1.md'
TASK='docs/cognition/active-observation-task-v0.3.1.md'
REPORT='docs/reports/active-observation-v0.1-delivery.md'


def reconcile(root,rows):
    result=json.loads((root/CURRENT).read_text('utf-8'))
    assert result['passed'] and result['phase']=='final' and result['heldouts_generated']
    assert not result['runtime_or_language_changed'] and not result['learning']
    selected={'G-09','G-11','CCL-12-0751','CCL-12-0760','CCL-12-0770','CCL-12-0824','CCL-12-0832',
        'CCL-14-0915','CCL-14-0920','CCL-14-0921'}
    evidence='; '.join([CURRENT,DESIGN,TASK,REPORT])
    for r in rows:
        if r['id'] in selected:
            # Preserve complete-goal status and original/full phase.
            r['subset_status']+='；有限公开历史主动观察应用实验通过，完整能力未验证'
            r['subset_phase']+='；现有S0上的独立预算内主动求证样机，不提前验收P6/P7'
            r['experiment_status']+='；固定策略/隐藏图/同预算对照及节点置换实验完成'
            r['evidence_paths']+='; '+evidence
            r['test_ids']+='; tests/test_active_observation.py; tools/verify_active_observation.py'
            r['current_module']+='; examples/active-observation/agent.cclng; experiments/active-observation/v1/'
            r['implementation_evidence']+='；CCL实际选择动作；旧BFS/证据检查复用不计新增成果，固定策略不计学习'
            r['goal_validation_status']+='；主动观察有限闭环不关闭完整认知/活动调度/学习/自改目标'
        if r['id']=='USR-20261203-36':
            r.update(status='已实现',status_scope='Windows GNU单crate；有限隐藏静态图的预算内主动观察应用实验',
                evidence='公开历史由CCL验证并选择动作；宿主只绑定/核验/执行一次观察；冻结后保留集与独立重算评价、双路径和失败清理有原始证据。',
                spec_phase='用户独立任务v0.3.1；不改原规范阶段',subset_phase='现有S0上的有限主动观察与证据核验控制闭环',
                full_phase='本有限实验；完整认知/学习/递归自改沿原P6/P7/P8',phase='独立有限研究实验',
                decision_ids='D09/D10/D11',validation_ids='V-ACTIVE/V-EVIDENCE/V-MEM/V-EXEC/V-NATIVE/V-IR/V-GOV',
                task_ids='AP-01/AP-02/AP-03/AP-04/AP-05/AP-06',owner='CCL工程实施者（本轮AI Agent）；分离评价实现，非独立人类团队',
                current_module='examples/active-observation/; experiments/active-observation/v1/; tools/run_active_observation.py; tools/verify_active_observation.py',
                implementation_evidence='23函数CCL应用；4个原证据函数逐函数复用；生产宿主不替CCL选点，隐藏图只供环境和事后评价',
                test_ids='tests/test_active_observation.py; tools/verify_active_observation.py; tools/document_check.py',
                evidence_paths=evidence+'; docs/evidence/active-observation/directed-01/results.json; docs/evidence/active-observation/freeze-01/freeze.json; docs/planning/active-observation-plan-v0.1.md',
                subset_status='有限工程与冻结实验通过，全部原始输入/反馈/输出/失败保留',
                experiment_status='17宿主测试、56协议双路径、66定向回合及256冻结后保留回合；受控Fault/环境失败另列',
                goal_validation_status='有限闭环完成；没有架构/学习/现实零幻觉或额外效率优势验收',
                decision_status='应用协议v0.3.1及实验v0.1冻结；语言核心和D13接受状态不变',
                blocker='只在Windows GNU单crate、准确静态环境、16节点64边内；无跨运行记忆/策略学习/自主修改/完整认知运行时')
