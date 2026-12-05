"""Append a scoped recovery repair without changing prior complete-goal states."""
import json

def reconcile(root,rows):
    evidence='docs/evidence/experience-recovery/'
    result=json.loads((root/(evidence+'final-02/results.json')).read_text('utf-8'))
    assert result['passed'] and not result['full_training_rerun'] and not result['heldout_rerun']
    paths='; '.join([evidence+'freeze-final-02/freeze.json',evidence+'final-02/results.json','docs/adr/0010-experience-recovery-bindings-v1.md','docs/reports/experience-recovery-v0.1.1.md'])
    patch='docs/evidence/experience-attribution/'
    latest=json.loads((root/(patch+'final-01/results.json')).read_text('utf-8'))
    assert latest['passed'] and not latest['full_training_rerun'] and not latest['heldout_rerun']
    paths+='; '+'; '.join([patch+'freeze-final-01/freeze.json',patch+'final-01/results.json','docs/adr/0011-experience-observation-attribution-v1.md','docs/reports/experience-recovery-v0.1.2.md'])
    for r in rows:
        if r['id'] in {'G-11','CCL-13-0871','CCL-13-0872','CCL-14-0920','USR-20261203-37'}:
            r['subset_status']+='；独立v0.1.1恢复绑定及v0.1.2实际观察归属补丁，原288/768归档保留'
            r['evidence_paths']+='; '+paths
        if r['id']=='USR-20261203-38':
            r.update(status='已实现',status_scope='Windows GNU单crate两个局部恢复检查修复',
                spec_phase='用户局部修复；不改原规范阶段',subset_phase='经验样机v0.1.1恢复绑定及v0.1.2观察归属补丁',full_phase='本有限修复；完整P6/P7/P8目标不变',
                phase='局部恢复修复',decision_ids='D09/D10/D11',validation_ids='V-LEARN/V-STATE/V-GOV',task_ids='LR-01/LR-02/LR-03/LR-04',
                owner='工程Agent；分离审计代码，非外部评审团队',current_module='tools/experience_state.py; experiments/experience-learning/v1/learning_store.py; learning_runner.py; learning_audit.py',
                evidence='新冻结的真实双路径恢复、来源拒绝和独立审计回归；原主实验未重跑、未改写。',
                implementation_evidence='预期身份来自F0；APPLY执行前绑定真实父/选择/任务/反馈及已有attempt，补实际观察策略/回合归属；独立assess要求观察核验通过，保留成本期限和唯一提交',
                test_ids='tests/test_experience_recovery.py; tools/verify_experience_recovery.py; tools/verify_experience_attribution.py; tools/document_check.py',evidence_paths=paths,
                subset_status='局部实现与定向回归通过；原主结论沿其冻结来源保留',experiment_status='13既有宿主、9来源替身单元实跑；原37定向、48执行及CLI4/16拒绝按原版本保留；v0.1.2实跑14相关单元/17定向，30真实执行中24准备/6APPLY，错配零APPLY零版本',
                goal_validation_status='不升级持续学习/持久认知/自改或原实验收益；不宣称新的未见验证',decision_status='局部宿主恢复v0.1.1及归属补丁v0.1.2；D13 Recommended不变',
                blocker='不隐式迁移旧F0/旧pending；非恶意宿主全文件伪造或任意掉电安全证明')
