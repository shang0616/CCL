"""Finite mechanism expressed by a CCL program, not a completed cognition runtime."""
import json

CURRENT='docs/evidence/evidence-mini/final-01/results.json'
DESIGN='docs/cognition/evidence-mini-v0.1.md'
REPORT='docs/reports/evidence-mini-v0.1-delivery.md'


def reconcile(root,rows):
    result=json.loads((root/CURRENT).read_text('utf-8'))
    assert result['passed'] and result['phase']=='final' and result['heldouts_generated']
    assert not result['runtime_or_language_changed'] and not result['persistent_memory']
    selected={'G-09','G-11','CCL-12-0751','CCL-12-0753','CCL-12-0755','CCL-12-0757','CCL-12-0759',
        'CCL-12-0764','CCL-12-0770','CCL-12-0771','CCL-12-0772','CCL-12-0774','CCL-12-0775','CCL-12-0779','CCL-12-0780',
        'CCL-12-0784','CCL-12-0787','CCL-12-0788','CCL-12-0789','CCL-12-0790','CCL-12-0792','CCL-12-0794',
        'CCL-12-0811','CCL-12-0818','CCL-12-0826','CCL-12-0832','CCL-12-0833','CCL-12-0836','CCL-12-0837',
        'CCL-12-0838','CCL-12-0840','CCL-12-0841','CCL-12-0843'}
    evidence='; '.join([CURRENT,DESIGN,REPORT])
    for r in rows:
        if r['id'] in selected:
            # Keep old complete-goal status, spec_phase and full_phase. Only the
            # explicitly scoped application experiment progresses.
            r['subset_status']+='；有限关系世界的CCL程序实验通过，完整认知能力未实现/未验证'
            r['subset_phase']+='；独立认知机制实验/现有S0用户程序，不提前验收P6'
            r['experiment_status']+='；v0.1全量失效重算实验完成，非增量更新/持久状态'
            r['evidence_paths']+='; '+evidence
            r['test_ids']+='; tests/test_evidence_mini.py; tools/verify_evidence_mini.py'
            r['current_module']+='; examples/evidence-mini/evidence.cclng; experiments/evidence-mini/v1/reference.py'
            r['implementation_evidence']+='；本次仅CCL用户程序中的有限机制，未增加认知原生类型/运行时'
            r['goal_validation_status']='完整能力未验证；有限工程/实验通过不关闭原认知/持续学习/自改目标'
        if r['id']=='USR-20261203-35':
            r.update(status='已实现',status_scope='有限关系世界用户程序及实验评价；非完整认知能力',
                evidence='CCL实际处理事件/证据/查询/候选/版本；独立闭包参照与保留集、双路径和受控失败有原始记录。',
                spec_phase='用户独立研究任务v0.1；不改原规范阶段',subset_phase='现有S0上的证据与全量失效重算微型样机',
                full_phase='本有限实验；完整认知扩展按P6，持续学习/递归自改按原规范',phase='独立有限研究实验',
                decision_ids='D09/D10/D11',validation_ids='V-EVIDENCE/V-MEM/V-EXEC/V-NATIVE/V-IR/V-GOV',
                task_ids='EP-01/EP-02/EP-03/EP-04/EP-05/EP-06',owner='CCL工程实施者（本轮AI Agent）；独立评价为分离实现，非另一人类团队',
                current_module='examples/evidence-mini/; experiments/evidence-mini/v1/; tools/verify_evidence_mini.py; tools/view_evidence_mini.py',
                implementation_evidence='21个CCL函数实际维护有限状态并输出；宿主仅绑定/运行/格式化，Python评价不替代生产计算',
                test_ids='tests/test_evidence_mini.py; tools/verify_evidence_mini.py; tools/document_check.py',
                evidence_paths=evidence+'; docs/planning/evidence-mini-plan-v0.1.md',
                subset_status='本有限工程与预定义实验通过；全部成功/失败及冻结/保留集身份保存',
                experiment_status='60定向+32冻结后保留用例；资源失败和相关入口验证；无新人测验或新语言核心',
                goal_validation_status='有限实验完成；额外效率/可靠性/开发成本优势未验证，不外推零幻觉/持续学习/AGI',
                decision_status='微型样机v0.1协议冻结仅供本实验；D13仍Recommended',
                blocker='仅Windows GNU单crate；完整认知运行时/持久记忆/增量失效算法/自然语言事实验证未实现，不自动扩展后续阶段')
