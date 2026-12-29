"""Read-only linkage for the narrow observation-attribution repair."""
import csv
import json

def verify(root,rows,check,sha,frozen_source):
    base=root/'docs/evidence/experience-attribution'
    def load(path):return json.loads(path.read_text('utf-8'))
    history=load(base/'prior-recovery-evidence.json')
    changed=[p for p,h in history['files'].items() if not (root/p).is_file() or sha(root/p).lower()!=h]
    check('4047份恢复修复旧证据及final01/02原字节保留',len(history['files'])==4047 and not changed,changed)
    prior=list(csv.DictReader((base/'prior-review-source/docs/traceability/requirements.csv').open(encoding='utf-8-sig')))
    fields=['id','requirement','source_start','source_end','status','spec_phase','full_phase']
    check('901旧条文身份完整状态与完整阶段不因归属补丁升级',sorted(tuple(r[k] for k in fields) for r in rows)==sorted(tuple(r[k] for k in fields) for r in prior))
    f0=load(base/'freeze-final-01/freeze.json');r=load(base/'final-01/results.json')
    changed=[p for p,h in f0['source_manifest'].items() if sha(frozen_source(p)).lower()!=h or sha(base/'freeze-final-01/inputs'/p).lower()!=h]
    check('归属补丁91项历史源码与对应冻结原始回归一致',len(f0['source_manifest'])==91 and not changed and r['source_manifest']==f0['source_manifest'] and r['freeze_sha256']==sha(base/'freeze-final-01/freeze.json').lower(),changed)
    old=load(root/'docs/evidence/experience-recovery/freeze-final-02/freeze.json')
    check('新修复身份保留旧产物且无主训练评价迁移',f0['artifacts']==old['artifacts'] and f0['prior_repair_freeze_sha256']==sha(root/'docs/evidence/experience-recovery/freeze-final-02/freeze.json').lower() and r['passed'] and not r['full_training_rerun'] and not r['heldout_rerun'] and not r['new_unseen_results'] and r['new_compilations']==0)
    check('14相关单元与17定向回归有真实命令和原始输出',len(r['checks'])==17 and all(c['passed'] for c in r['checks']) and 'Ran 14 tests' in (base/'unit-01/unit.stderr.log').read_text('utf-8') and load(base/'unit-01/unit.command.json')['exit_code']==0 and load(base/'invocation-final-01/regression.command.json')['exit_code']==0)
    check('24次真实准备与6次APPLY执行分开计费',len(r['actual_executions'])==30 and sum(p['calls'] for p in r['preparations'])==24 and len(r['preparations'])==3 and r['apply_calls']==6 and all(p['kind'].startswith('real CCL') and all(c['all_cleaned'] for c in p['costs'].values()) for p in r['preparations']) and all(c['all_cleaned'] for c in r['apply_costs'].values()))
    check('实际策略及回合错配独立拒绝且零APPLY零新版本',len(r['refusals'])==2 and {f['name'] for f in r['refusals']}=={'wrong-actual-strategy','wrong-actual-round'} and all(f['ccl_calls']==f['new_apply_calls']==f['new_experience_versions']==0 and f['independent']['settlement_facts']['passed'] and not f['independent']['binding']['passed'] and not f['independent']['passed'] for f in r['refusals']))
    bad=load(base/'final-01/bad-observation-audit/independent.json')
    check('观察核验失败不能由合法terminal或来源绑定掩盖',bad['settlement_facts']['terminal']==1 and not bad['settlement_facts']['passed'] and bad['binding']['passed'] and not bad['passed'])
    names={c['name'] for c in r['checks'] if c['passed']}
    check('同父反馈重放保留成本原期限及唯一提交',{'candidate-recovery-keeps-parent','same-parent-feedback-bytes-cost-and-deadline-preserved','published-cold-recovery-only-one-commit','normal-replay-final-independent-audit'}<=names)
    report=(root/'docs/reports/experience-recovery-v0.1.1.md').read_text('utf-8')
    check('原37项报告关联final02且外层计时明确未归档','[invocation-final-02](../evidence/experience-recovery/invocation-final-02/regression.stdout.log)' in report and '--phase run --run-id final-02 --freeze docs/evidence/experience-recovery/freeze-final-02/freeze.json' in report and '16.194s没有可核对的归档来源' in report)
    check('仅归属恢复补丁不改变eager或D13及参与者状态',not r['eager_default_changed'] and r['d13_status']=='Recommended' and r['new_human_tests']==0)
