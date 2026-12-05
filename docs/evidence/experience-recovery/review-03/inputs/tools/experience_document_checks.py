"""Read-only review linkage; no training, backend rebuild, or parameter mutation."""
import csv
import hashlib
import json
import experience_recovery_checks

def verify(root,rows,check,sha):
    base=root/'docs/evidence/experience-learning'
    def load(path):return json.loads(path.read_text('utf-8'))
    f0=load(base/'freeze-training-02/freeze-training.json')
    f1=load(base/'freeze-states-01/freeze-states.json')
    directed=load(base/'directed-04/results.json')
    training=load(base/'training-01/results.json')
    evaluation=load(base/'evaluation-01/results.json')
    readonly=load(base/'readonly-01/results.json')
    prior=load(base/'prior-traceability-identity.json');ids=set(prior['ids'])
    old=[r for r in rows if r['id'] in ids]
    identity=hashlib.sha256(json.dumps(sorted((r['id'],r['source_start'],r['source_end'],r['requirement']) for r in old),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    check('899旧ID条文身份保留及有限经验与修复任务分列',len(old)==prior['count']==899 and len(rows)==901 and identity==prior['canonical_clause_identity_sha256'])
    old_rows=list(csv.DictReader((base/'prior-review-source/docs/traceability/requirements.csv').open(encoding='utf-8-sig')))
    status={r['id']:(r['status'],r['spec_phase'],r['full_phase']) for r in old_rows}
    check('899旧完整状态及规范/完整阶段不因有限学习升级',all((r['status'],r['spec_phase'],r['full_phase'])==status[r['id']] for r in old))
    history=load(base/'historical-evidence-manifest.json')
    changed=[p for p,h in history['files'].items() if not (root/p).exists() or sha(root/p).lower()!=h]
    check('51230份此前发布证据原字节保留',len(history['files'])==51230 and not changed,changed)
    changed=[p for p,h in f0['source_manifest'].items() if sha(base/'freeze-training-02/inputs'/p).lower()!=h]+experience_recovery_checks.original_source_changes(root,f0['source_manifest'])
    check('原F0与3a0e0a19源码归档规则训练表产物身份保持',not changed and f0['source_manifest']==directed['source_manifest']==training['source_manifest']==evaluation['source_manifest'] and
        f0['artifacts']==directed['artifacts']==training['artifacts']==evaluation['artifacts'] and sha(base/'freeze-training-02/training-tables.json').lower()==f0['training_table_sha256'] and training['freeze_sha256']==evaluation['freeze_sha256']==sha(base/'freeze-training-02/freeze-training.json').lower(),changed)
    check('F1规定终点状态身份在生成保留集前固定',f1['training_freeze_sha256']==training['freeze_sha256'] and not f1['heldouts_generated'] and f1['training_report_sha256']==sha(base/'training-01/results.json').lower() and evaluation['state_freeze_sha256']==readonly['state_freeze_sha256']==sha(base/'freeze-states-01/freeze-states.json').lower() and len(f1['states'])==6)
    check('13项宿主测试71协议双路径及330澄清实跑通过',directed['passed'] and 'Ran 13 tests' in (base/'directed-04/unit-tests.stderr.log').read_text('utf-8') and len(directed['protocol'])==71 and all(r['passed'] for r in directed['protocol']))
    required=['range-before-identity','used-negative','used-over-budget','version-negative','version-over-used','proof-mark-zero','budget-needs-exhaustion','frontier-needs-accepted-observation','environment-needs-version-plus-one']
    check('330全部范围先关系且证明预算版本约束有明确用例',all(next(r for r in directed['protocol'] if r['name']==name)['passed'] for name in required))
    checks=[c for r in directed['recovery'] for c in r['checks']]
    check('真实经历影响与关闭更新分离且重放唯一提交',all(c['passed'] for c in checks) and directed['recovery'][0]['choice']==2 and directed['recovery'][1]['choice']==1 and any(c['name']=='all-three-attempt-input-bytes-identical' for c in checks) and all(r['passed'] and r['reward']==0 and not r['unknown'] for r in directed['observation_failure_probes']))
    check('SELECT失败实际启动即计分母而无观察',next(c for c in directed['checks'] if c['name']=='SELECT-attempt-failure-is-started-evaluation-without-observation')['passed'] and load(base/'directed-04/select-failure-denominator/evaluation.json')['started'] and not load(base/'directed-04/select-failure-denominator/evaluation.json')['observation_started'])
    check('六条训练链288有效结算与独立重算一致',training['passed'] and training['counts']['planned']==training['counts']['started']==training['counts']['completed']==288 and training['counts']['missing']==0 and len(training['chains'])==6 and all(c['result']['complete'] and c['audit']['passed'] for c in training['chains']))
    errors=[];states=[]
    for state in f1['states']:
        folder=base/'training-01/chains'/f'r{state["rep"]}-u{state["enabled"]}'
        parent=None
        for version in range(49):
            path=folder/f'commit-{version:03}.json';record=load(path)
            if record['parent']!=parent or record['version']!=version:errors.append(str(path))
            if sha(folder/record['state']).lower()!=record['state_sha256']:errors.append('state '+str(path))
            for ref in record.get('references',[]):
                if sha(folder/ref['path']).lower()!=ref['sha256']:errors.append(ref['path'])
            parent=sha(path).lower()
        if parent!=state['commit_sha256']:errors.append('endpoint '+str(folder))
        values=[int(v) for v in (folder/record['state']).read_text('utf-8').splitlines()][2:]
        if values!=state['state'] or values[5:7]!=[48,48]:errors.append('endpoint values '+str(folder))
        states.append(values)
    check('完整提交链原始引用和六个S48快照逐字节核对',not errors,errors)
    holdout=load(base/'evaluation-01/holdout-manifest.json')
    check('8未见基础图128实例6控制器768启动分母完整',holdout['generated_after_state_freeze'] and not holdout['used_for_debugging'] and len(holdout['worlds'])==8 and len(holdout['instances'])==128 and evaluation['passed'] and evaluation['counts']['planned']==evaluation['counts']['started']==768 and evaluation['counts']['missing']==0 and all(r['grade']['passed'] for r in evaluation['evaluation']))
    check('384学习回合与实际所选固定策略观察轨迹一致',len(evaluation['consistency'])==384 and all(c['passed'] for c in evaluation['consistency']))
    check('初始关闭及训练状态实际只读检查不冒充完整评价',readonly['passed'] and len(readonly['readonly'])==36 and all(r['passed'] for r in readonly['readonly']) and all(s[7:]==[0]*6 for s in states if not s[4]))
    cold=load(base/'cold-restore-01/results.json');expected=next(s for s in f1['states'] if s['rep']==1 and s['enabled']==1)
    check('独立进程CLI冷恢复F1链且零观察零更新',cold['passed'] and cold['command']['exit_code']==0 and cold['new_training_trials']==cold['new_evaluation_rounds']==0 and cold['result']['state']==expected['state'] and cold['result']['commit_sha256']==expected['commit_sha256'] and cold['result']['read_only'] and cold['result']['observation_rounds']==0 and all(sha(base/'cold-restore-01'/r['path']).lower()==r['sha256'] for r in cold['files']))
    failed=load(base/'directed-03/results.json');note=load(base/'f0-before-training-correction.json')
    check('冻结前评价适配失败与旧F0保留不改标准或保留集',not failed['passed'] and 'paired termination differs' in failed['error'] and (base/'directed-03/learning_audit.py').exists() and not note['formal_training_started'] and not note['heldouts_generated'] and (base/'freeze-training-01/freeze-training.json').exists())
    check('新实验不升级核心自改学习规则D13或参与者验收',all(not r['product_core_changed'] and not r['eager_default_changed'] and r['d13_status']=='Recommended; not Accepted' and r['new_human_tests']==0 for r in [directed,training,evaluation,readonly]))
    metrics=load(base/'measurement-summary.json')
    check('描述性指标来源固定且无新增调参与反事实输入',metrics['training_sha256']==sha(base/'training-01/results.json').lower() and metrics['evaluation_sha256']==sha(base/'evaluation-01/results.json').lower() and metrics['new_trials']==0 and metrics['main_evaluation_complete'] and metrics['base_worlds']==8 and metrics['paired_units']==32)
    check('128置换及768回合冻结目标预算种子与纯状态输入核对',metrics['all_permutations_valid'] and len(metrics['permutation_audit'])==128 and all(r['passed'] for r in metrics['permutation_audit']) and len(metrics['evaluation_input_audit'])==768 and all(r['passed'] for r in metrics['evaluation_input_audit']) and all(r['unique_select_input_hashes']==1 for k,r in metrics['controllers'].items() if k.startswith('learned-')))
