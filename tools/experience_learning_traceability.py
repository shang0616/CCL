"""Scoped experience-state application; keep every original complete-goal status."""
import json

ROOT_EVIDENCE='docs/evidence/experience-learning/'
REPORT='docs/reports/experience-learning-v0.1-delivery.md'
TASK='docs/cognition/experience-learning-task-v0.2.1.md'

def reconcile(root,rows):
    evaluation=json.loads((root/(ROOT_EVIDENCE+'evaluation-01/results.json')).read_text('utf-8'))
    training=json.loads((root/(ROOT_EVIDENCE+'training-01/results.json')).read_text('utf-8'))
    readonly=json.loads((root/(ROOT_EVIDENCE+'readonly-01/results.json')).read_text('utf-8'))
    metrics=json.loads((root/(ROOT_EVIDENCE+'measurement-summary.json')).read_text('utf-8'))
    assert evaluation['passed'] and training['passed'] and readonly['passed']
    assert training['counts']['completed']==288 and evaluation['counts']['started']==768
    evidence='; '.join([TASK,REPORT,ROOT_EVIDENCE+'freeze-training-02/freeze-training.json',ROOT_EVIDENCE+'freeze-states-01/freeze-states.json',ROOT_EVIDENCE+'training-01/results.json',ROOT_EVIDENCE+'evaluation-01/results.json',ROOT_EVIDENCE+'readonly-01/results.json',ROOT_EVIDENCE+'cold-restore-01/results.json',ROOT_EVIDENCE+'measurement-summary.json'])
    selected={'G-09','G-11','CCL-12-0759','CCL-13-0871','CCL-13-0872','CCL-14-0915','CCL-14-0920'}
    for r in rows:
        if r['id'] in selected:
            r['subset_status']+='；有限CCL经验更新及宿主快照/恢复实验通过，完整能力未验证'
            r['subset_phase']+='；现有S0上的独立跨回合经验样机，不提前验收完整P6/P7'
            r['experiment_status']+='；两次冻结、288训练及768未见评价完成；收益与选择变化另判'
            r['current_module']+='; examples/experience-learning/learner.cclng; experiments/experience-learning/v1/'
            r['implementation_evidence']+='；CCL计算均值偏好/奖励/更新，宿主仅协调保存恢复和唯一提交'
            r['test_ids']+='; tests/test_experience_learning.py; tools/verify_experience_learning.py'
            r['evidence_paths']+='; '+evidence
            r['goal_validation_status']+='；有限经验状态不关闭通用记忆/持续学习/递归自改目标'
        if r['id']=='USR-20261203-37':
            r.update(status='已实现',status_scope='Windows GNU单crate有限经验更新、宿主恢复与既有策略选择实验',
                evidence='CCL实际SELECT/APPLY/VALIDATE；真实反馈、唯一提交、冻结终点与保留对照有原始记录；选择变化和收益不由工程完成代替。',
                spec_phase='独立用户任务v0.2.1，不改原规范阶段',subset_phase='现有S0上的跨回合经验更新与策略选择学习样机v0.1',
                full_phase='本有限实验；完整持续学习/认知/递归自改沿原P6/P7/P8',phase='独立有限应用实验',
                decision_ids='D09/D10/D11',validation_ids='V-LEARN/V-ACTIVE/V-EVIDENCE/V-MEM/V-EXEC/V-NATIVE/V-IR/V-GOV',
                task_ids='LP-01/LP-02/LP-03/LP-04/LP-05/LP-06/LP-07',owner='本轮工程Agent；独立评价采用分离实现，非外部人类团队',
                current_module='examples/experience-learning/; experiments/experience-learning/v1/; tools/experience_state.py; tools/verify_experience_learning.py',
                implementation_evidence='双语CCL应用计算策略和经验；旧观察器完全复用；固定学习规则不自改，不生成新搜索规则',
                test_ids='tests/test_experience_learning.py; tools/verify_experience_learning.py; tools/document_check.py',
                evidence_paths=evidence+'; docs/adr/0009-experience-learning-v1.md; docs/planning/experience-learning-plan-v0.1.md',
                subset_status='有限工程与预定义实验完成；更新恢复、实际选择变化、未见收益分别报告',
                experiment_status=f'13宿主测试、71协议对照、真实失败/恢复、288训练、768评价及36只读检查；{metrics["actual_choice_changed"]}/3冻结选择变化；8图三状态等权证明率较默认BFS差{100*metrics["equal_mean_over_three_states"]["success_difference_vs_bfs"]:+.3f}个百分点',
                goal_validation_status='有限机制完成；收益按实际对照，不外推最优策略/新架构/完整持久认知/递归自改',
                decision_status='仅应用协议v0.2.1与本实验冻结；D13仍Recommended',
                blocker='仅准确静态图、全局非上下文偏好；冻结状态固定选一个既有策略，无通用数据库/自改/第二平台验收')
