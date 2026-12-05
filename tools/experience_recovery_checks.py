"""Version-pinned read-only linkage; no CCL execution or experiment replay."""
import csv
import hashlib
import json
import subprocess

BASELINE='3a0e0a19e73596e01470db8a7ff8f03978652c278c148a0179f1f57c1ede60a1'
REPAIR_BASELINE='e3f741a7fbc57f2dd97a86304faca1f8709d6548dc171301a1e9aeb03c8086f0'

def original_source_changes(root,manifest,baseline=BASELINE):
    names=list(manifest)
    query=''.join(baseline+':'+p+'\n' for p in names).encode()
    data=subprocess.check_output(['git','cat-file','--batch'],input=query,cwd=root)
    cursor=0;changed=[]
    for name in names:
        end=data.index(b'\n',cursor);header=data[cursor:end].split();cursor=end+1
        if len(header)!=3 or header[1]!=b'blob':raise RuntimeError('original commit source unavailable: '+name)
        size=int(header[2]);blob=data[cursor:cursor+size];cursor+=size+1
        if hashlib.sha256(blob).hexdigest()!=manifest[name]:changed.append(name)
    return changed

def verify(root,rows,check,sha):
    base=root/'docs/evidence/experience-recovery'
    def load(p):return json.loads(p.read_text('utf-8'))
    old=load(base/'prior-traceability-identity.json');ids=set(old['ids']);prior=[r for r in rows if r['id'] in ids]
    identity=hashlib.sha256(json.dumps(sorted((r['id'],r['source_start'],r['source_end'],r['requirement']) for r in prior),ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    check('900旧条文身份保留且仅增局部恢复修复任务',len(prior)==old['count']==900 and len(rows)==901 and identity==old['canonical_clause_identity_sha256'])
    statuses={r['id']:(r['status'],r['spec_phase'],r['full_phase']) for r in csv.DictReader((base/'prior-review-source/docs/traceability/requirements.csv').open(encoding='utf-8-sig'))}
    check('900旧完整状态与规范完整阶段不升级',all((r['status'],r['spec_phase'],r['full_phase'])==statuses[r['id']] for r in prior))
    history=load(base/'historical-evidence-manifest.json')
    changed=[p for p,h in history['files'].items() if not (root/p).is_file() or sha(root/p).lower()!=h]
    check('113395份原始历史证据字节保留',len(history['files'])==113395 and not changed,changed)
    f0=load(base/'freeze-final-02/freeze.json');result=load(base/'final-02/results.json')
    changed=[p for p,h in f0['source_manifest'].items() if sha(base/'freeze-final-02/inputs'/p).lower()!=h]+original_source_changes(root,f0['source_manifest'],REPAIR_BASELINE)
    check('原v0.1.1修复冻结与e3f741a7f及inputs归档身份一致',not changed and result['source_manifest']==f0['source_manifest'] and result['freeze_sha256']==sha(base/'freeze-final-02/freeze.json').lower(),changed)
    oldf0=load(root/'docs/evidence/experience-learning/freeze-training-02/freeze-training.json')
    check('复用未变真实CCL产物且不重跑主训练评价',f0['artifacts']==oldf0['artifacts'] and f0['original_experiment_freeze_sha256']==sha(root/'docs/evidence/experience-learning/freeze-training-02/freeze-training.json').lower() and result['passed'] and not result['full_training_rerun'] and not result['heldout_rerun'] and not result['new_unseen_results'])
    check('13旧宿主及9来源单元实跑并明确替身', 'Ran 13 tests' in (base/'unit-development-01/stderr.log').read_text('utf-8') and 'Ran 9 tests' in (base/'unit-development-02/unit.stderr.log').read_text('utf-8'))
    check('37定向检查和真实48执行加CLI4执行',len(result['checks'])==37 and all(c['passed'] for c in result['checks']) and len(result['actual_executions'])==48 and len(list((base/'final-02/cli-correct').glob('*/interpret.command.json')))==2)
    check('16错误恢复均执行前拒绝且无新经验版本',len(result['mutations'])==16 and all(r['passed'] and r['ccl_calls']==0 and not r['new_version'] for r in result['mutations']))
    check('内部合法外来父状态反馈及被改成本仍被独立审计拒绝',all(next(r for r in result['mutations'] if r['name']==name)['packet_internally_valid'] and not next(r for r in result['mutations'] if r['name']==name)['independent']['passed'] for name in ['valid-foreign-parent','valid-wrong-feedback','old-attempt-steps-reset','old-attempt-wall-reset']))
    check('指定F0身份及链内身份错配CLI零执行拒绝',len(result['cli'])==7 and all(c['passed'] for c in result['cli']) and all(not c['result']['ccl_execution_started'] for c in result['cli'] if not c['expected_success']) and next(c for c in result['cli'] if c['name']=='original-freeze')['result']['stage']=='freeze-source')
    names={c['name'] for c in result['checks'] if c['passed']}
    check('真实预算累计原期限重放限制及发布唯一性保留',{'same-bytes-replay-publishes-once','replay-keeps-original-input-deadline-and-cost','cold-published-recovery-exactly-once','three-real-attempts-no-budget-or-replay-reset'}<=names and all('remaining-budget-'+a+'-'+m in names for a in ['apply-00','apply-01','apply-02'] for m in ['interpret','native']))
    check('所有拒绝与故障源记录未删除且无目标升级',len(list((base/'final-02').glob('*/rejections/*.json')))>=16 and not result['eager_default_changed'] and result['d13_status']=='Recommended' and result['new_human_tests']==0)
