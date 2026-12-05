"""Directed development -> F0 training freeze -> training -> F1 states -> unseen evaluation."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import sys
import time
import traceback
import zipfile
import entry_build
from probe_support import run,save_record

ROOT=entry_build.ROOT
sys.path.insert(0,str(ROOT/'experiments/experience-learning/v1'))
from learning_executor import LearningExecutor
from executor import Executor,write_json
import learning_wire as w
import learning_cases as cases
import learning_reference as oracle
import learning_audit as audit
import learning_generator as generator
from learning_runner import service,response,observation,feedback,apply_pending
from learning_store import Journal,JournalError,Interrupted,save,read,sha,digest
from learning_study import train_chain,evaluate_round,chain_identity
from environment import StaticGraph

BASELINE='6cc2f69e6427245c9165b1fb8c27327e78e9cb3a98291312fba468786b046232'
EVIDENCE=ROOT/'docs/evidence/experience-learning'
CONFIG=read(ROOT/'experiments/experience-learning/v1/learning-config.json')

def sources():
    paths=[ROOT/p for p in ['tools/verify_experience_learning.py','tools/experience_state.py','tests/test_experience_learning.py',
        'docs/cognition/experience-learning-task-v0.2.1.md','docs/adr/0009-experience-learning-v1.md',
        'docs/evidence/experience-learning/dependency-identity.json']]
    paths += [p for name in ['examples/experience-learning','experiments/experience-learning/v1'] for p in (ROOT/name).glob('*') if p.suffix in ('.py','.cclng','.json','.txt')]
    prior=read(ROOT/'docs/evidence/active-observation/final-01/results.json')
    paths += [ROOT/p for p in prior['source_manifest']]
    paths += [ROOT/p for p in ['tools/entry_build.py','tools/probe_support.py','tools/native_functions_probe.py','experiments/active-observation/v1/executor.py']]
    return {p.relative_to(ROOT).as_posix():sha(p) for p in sorted(set(paths))}

def dependencies():
    package=ROOT/'.tools/experience-python'
    wheel=ROOT/'.tools/experience-wheels/networkx-3.4.2-py3-none-any.whl'
    if sha(wheel)!=CONFIG['networkx_wheel_sha256']:raise RuntimeError('dependency wheel hash mismatch')
    files={}
    with zipfile.ZipFile(wheel) as z:
        for name in z.namelist():
            if name.startswith('networkx/') and not name.endswith('/'):
                expected=hashlib.sha256(z.read(name)).hexdigest()
                if sha(package/name)!=expected:raise RuntimeError('installed graph dependency differs from wheel')
                files[name]=expected
    return dict(version=generator.nx.__version__,wheel_sha256=sha(wheel),files=files,package_root=str(package),
        use='offline isomorphism only; not CCL input, runtime, or policy')

def check_dependencies():
    before=read(EVIDENCE/'dependency-identity.json')
    if dependencies()!=before:raise RuntimeError('pinned generator dependency changed')

def guard():
    total=sum(p.stat().st_size for p in EVIDENCE.rglob('*') if p.is_file())
    if total>=CONFIG['evidence_bytes']-8388608:raise RuntimeError('evidence storage budget; reserve next bounded trial, no deletion')

def artifacts(record,out):
    result=[]
    for name,cls in [('learner',LearningExecutor),('observer',Executor)]:
        folder=out/name;folder.mkdir()
        result.append(cls.from_record(record[name],folder))
    return result

def unchanged():
    historical=read(EVIDENCE/'historical-evidence-manifest.json')
    changed=[p for p,h in historical['files'].items() if not (ROOT/p).exists() or sha(ROOT/p)!=h]
    bound=read(ROOT/'docs/evidence/bound-input/final-01/results.json')
    product=[p for p,h in bound['source_manifest'].items() if sha(ROOT/p)!=h]
    return dict(passed=not changed and not product,history_files=len(historical['files']),changed=changed,product_changed=product,
        rust_tests_rerun=False,carried_rust_tests_per_configuration=76)

def recovery_probe(learner,observer,out,enabled=1):
    root=out/f'real-chain-{enabled}';root.mkdir()
    j=Journal(root,chain_identity(learner,observer,'directed-only-not-formal-training'))
    world=dict(nodes=5,edges=[[0,1],[0,2],[2,3],[3,4]])
    checks=[]
    with j.writer():
        init=service(learner,w.request(w.initial(enabled=enabled),3,3),root/'validate-initial');j.initialize(response(init)['state'])
        for q in range(1,4 if enabled else 3):
            before=j.current()['state'];sf=root/'selections'/f'{q:03}'
            selected=response(service(learner,w.request(before),sf))
            pending=j.prepare(selected,dict(directed=True,q=q),sf);j.start(pending)
            public=dict(round_id=10000+1000*enabled+q,nodes=5,start=0,target=4,budget=3,strategy=selected['arm'],seed=19)
            result=observation(observer,world,public,pending/'observer')
            grade=audit.observed(world,result,pending/'observer')
            if not grade['passed']:raise RuntimeError('directed actual observation invalid')
            values,receipt=feedback(before,selected,public,result,pending/'observer');j.feedback(pending,values,receipt)
            if enabled and q==2:
                try:apply_pending(learner,j,pending,flags=('--fail-allocation','1'))
                except JournalError:checks.append(dict(name='update-Fault-not-arm-failure',passed=j.current()['version']==1))
                else:raise RuntimeError('allocation failure not injected')
                try:apply_pending(learner,j,pending,crash='candidate')
                except Interrupted:checks.append(dict(name='candidate-not-commit',passed=j.recover()['version']==1))
                current=apply_pending(learner,j,pending)
                checks.append(dict(name='same-feedback-replay-exactly-once',passed=current['state'][7:11]==[1,0,1,1]))
                inputs=[sha(p/'input.txt') for p in sorted(pending.glob('apply-*')) if p.is_dir()]
                checks.append(dict(name='all-three-attempt-input-bytes-identical',passed=len(inputs)==3 and len(set(inputs))==1))
            elif enabled and q==3:
                try:apply_pending(learner,j,pending,crash='published')
                except Interrupted:checks.append(dict(name='published-survives-lost-ack',passed=j.recover()['version']==3 and j.pending() is None))
            else:apply_pending(learner,j,pending)
        recovered=j.recover()
        read_only=service(learner,w.request(recovered['state'],1,2),root/'eval-choice')
        choice=response(read_only)['arm']
        checks.append(dict(name='real-experience-choice' if enabled else 'disabled-actual-feedback-no-parameter-update',
            passed=(choice==2 if enabled else choice==1 and recovered['state'][7:]==[0]*6)))
        checks.append(dict(name='directed-partial-state-not-S48',passed=not recovered['complete']))
    for c in checks:
        if not c['passed']:raise RuntimeError(str(c))
    save(root/'probe-result.json',dict(passed=True,checks=checks,final_state=recovered['state'],actual_eval_choice=choice,
        formal_training=False,deliberate_public_mechanism_case=True))
    return dict(passed=True,checks=checks,choice=choice,actual_rounds=3 if enabled else 2)

def failed_observation_probe(learner,observer,out,kind):
    root=out/('real-observation-failure-'+kind);root.mkdir()
    j=Journal(root,chain_identity(learner,observer,'directed-only-observation-failure'))
    world=dict(nodes=2,edges=[[0,1]])
    class BadIdentity(StaticGraph):
        def inspect(self,request):
            result=super().inspect(request);result[2]+=1;return result
    with j.writer():
        j.initialize(response(service(learner,w.request(w.initial(),3,3),root/'initialize'))['state'])
        selected_record=service(learner,w.request(w.initial()),root/'select');selected=response(selected_record)
        pending=j.prepare(selected,dict(directed_failure=kind),root/'select');j.start(pending)
        public=dict(round_id=11001,nodes=2,start=0,target=1,budget=1,strategy=selected['arm'],seed=19)
        result=observation(observer,world,public,pending/'observer',flags=('--fail-allocation','1') if kind=='fault' else (),
            environment=BadIdentity(2,[[0,1]]) if kind=='environment' else None)
        facts=audit.settlement_facts(world,result,pending/'observer')
        if not facts['passed']:raise RuntimeError(str(facts))
        values,receipt=feedback(w.initial(),selected,public,result,pending/'observer');j.feedback(pending,values,receipt)
        committed=apply_pending(learner,j,pending)
        good=committed['state'][7:9]==[1,0] and committed['version']==1 and facts['observation_failed'] and not facts['success']
        save(root/'facts.json',facts)
        if not good:raise RuntimeError('eligible observation failure did not settle zero exactly once')
    return dict(passed=True,kind=kind,terminal=facts['terminal'],observations=result['observations'],reward=0,
        raw_status=result['status'],unknown=False,formal_training=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--phase',choices=['directed','freeze-training','train','freeze-states','evaluate','readonly'],required=True)
    p.add_argument('--run-id',required=True);p.add_argument('--directed-report',type=Path);p.add_argument('--freeze',type=Path)
    p.add_argument('--training-report',type=Path);p.add_argument('--state-freeze',type=Path)
    a=p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,60}',a.run_id):p.error('single ASCII batch name')
    out=EVIDENCE/a.run_id;work=ROOT/'target/experience-learning'/a.run_id
    if out.exists() or work.exists():p.error('batch exists; history is never overwritten')
    out.mkdir(parents=True);work.mkdir(parents=True)
    report=dict(phase=a.phase,passed=False,baseline=BASELINE,planned_training=288,planned_evaluation=768,checks=[],commands=[])
    began=time.perf_counter()
    def check(name,passed,details=None):
        report['checks'].append(dict(name=name,passed=bool(passed),details=details));print(('PASS ' if passed else 'FAIL ')+name,flush=True)
    def command(name,argv,timeout=60,env=None):
        result=run(argv,ROOT,timeout,env);meta=save_record(out,name,result);meta.update(name=name,passed=result['exit_code']==0 and not result['timed_out'])
        save(out/(name+'.command.json'),meta);report['commands'].append(meta);return result
    try:
        check_dependencies();manifest=sources();report['source_manifest']=manifest;report['configuration']=CONFIG
        frozen=None
        if a.phase not in ('directed','freeze-training'):
            if not a.freeze:p.error('--freeze F0 required')
            frozen=read(a.freeze)
            if frozen['source_manifest']!=manifest or frozen['configuration']!=CONFIG:raise RuntimeError('F0 sources/config changed; new batch required')
            if sha(frozen['training_table'])!=frozen['training_table_sha256']:raise RuntimeError('frozen training table changed')
            entry_build.validate_receipt(frozen['build_receipt'])
            learner,observer=artifacts(frozen['artifacts'],out)
            report.update(freeze_sha256=sha(a.freeze),artifacts=frozen['artifacts'],build_receipt=frozen['build_receipt'])
        if a.phase=='directed':
            env=os.environ.copy();env['EXPERIENCE_UNIT_ROOT']=str(out/'unit-fixtures')
            command('unit-tests',[sys.executable,'-X','utf8','-m','unittest','discover','-s','tests','-p','test_experience_learning.py','-v'],env=env)
            receipt=entry_build.prepare_build(run_id='experience-'+a.run_id);compiler,_=entry_build.validate_receipt(receipt)
            archive=out/'entry-build';archive.mkdir()
            for file in receipt.parent.iterdir():
                if file.is_file():shutil.copyfile(file,archive/file.name)
            for name in ['learner','observer']:(out/name).mkdir();(work/name).mkdir()
            learner=LearningExecutor(out/'learner',work/'learner',compiler);observer=Executor(out/'observer',work/'observer',compiler)
            report.update(artifacts=dict(learner=learner.artifact_record(),observer=observer.artifact_record()),build_receipt=str(receipt))
            rows=[]
            for case in cases.protocols():
                folder=out/'protocol'/case['name'];r=service(learner,case['values'],folder);grade=audit.call(folder,r)
                manual=all(g['expected'][:4]==[950,8,1,case['code']] for g in grade['grades'].values()) if case['code'] is not None else all(g['actual'][11]==case['arm'] for g in grade['grades'].values())
                row=dict(name=case['name'],passed=grade['passed'] and manual,grade=grade);save(folder/'assessment.json',row);rows.append(row)
                if not row['passed']:print('FAIL protocol '+case['name'],flush=True)
            report['protocol']=rows;check('real-bilingual-core-protocol-and-330',all(r['passed'] for r in rows),dict(cases=len(rows)))
            canonical=[]
            for name in ['learner.cclng','learner-en.cclng']:
                r=command('canonical-'+name,[compiler,'emit-ir',ROOT/'examples/experience-learning'/name,'--canonical','--no-project']);canonical.append(json.loads(r['stdout']))
            check('bilingual-canonical-ir',canonical[0]==canonical[1])
            command('check-produced-ir',[compiler,'check-ir',out/'learner/learner.ccir','--json'])
            probes=[recovery_probe(learner,observer,out,u) for u in [1,0]];report['recovery']=probes
            check('real-observe-update-save-recover-and-failure-classes',all(r['passed'] for r in probes))
            failed_probes=[failed_observation_probe(learner,observer,out,kind) for kind in ['fault','environment']]
            report['observation_failure_probes']=failed_probes
            check('real-eligible-observation-failures-settle-zero-without-becoming-unknown',all(r['passed'] for r in failed_probes))
            faults=[]
            for name,limits,flags,budget,code in [('quota',dict(quota_bytes=0),(),1000000,'E_QUOTA'),('output',dict(output_bytes=8),(),1000000,'E_OUTPUT'),
                ('depth',dict(depth=0),(),1000000,'E_DEPTH'),('steps',None,(),0,'E_STEPS'),('allocation',None,('--fail-allocation','1'),1000000,'E_ALLOC'),('input-empty',None,(),1000000,'E_INPUT_EMPTY')]:
                values=[] if name=='input-empty' else w.request(w.initial())
                r=service(learner,values,out/'faults'/name,limits=limits,flags=flags,budget=budget)
                good=not r['passed'] and all((e['payload'].get('fault') or {}).get('code')==code for e in r['executions'].values()) and all(r['comparisons'].values())
                faults.append(dict(name=name,passed=good,expected_fault=code))
            report['controlled_faults']=faults;check('controlled-faults-cleanup-and-no-application-action',all(r['passed'] for r in faults))
            instance=dict(world=dict(nodes=2,edges=[[0,1]]),start=0,target=1,budget=1,seed=19,base_world=0,target_index=0,permutation=0,mapping=[0,1])
            row=evaluate_round(learner,observer,out/'select-failure-denominator',instance,dict(name='directed-failed-selector',id=1,kind='learned',state=w.initial()),0,select_limits=dict(quota_bytes=0))
            check('SELECT-attempt-failure-is-started-evaluation-without-observation',row['started'] and not row['observation_started'] and row['status']=='failed' and row['failure_stage']=='SELECT')
            check('directed-time-budget',time.perf_counter()-began<1800)
        elif a.phase=='freeze-training':
            if not a.directed_report:raise RuntimeError('passing directed report required')
            directed=read(a.directed_report)
            if not directed['passed'] or directed['phase']!='directed' or directed['source_manifest']!=manifest:
                raise RuntimeError('directed development/source identity not current')
            entry_build.validate_receipt(directed['build_receipt'])
            learner,observer=artifacts(directed['artifacts'],out)
            tables=generator.training_tables();save(out/'training-tables.json',tables)
            f0=dict(schema='ccl.experience.freeze-training.v0.1',baseline=BASELINE,source_manifest=manifest,configuration=CONFIG,
                directed_report=str(a.directed_report.resolve()),directed_report_sha256=sha(a.directed_report),
                artifacts=directed['artifacts'],build_receipt=directed['build_receipt'],
                training_table=str((out/'training-tables.json').resolve()),training_table_sha256=sha(out/'training-tables.json'),
                training_started=False,heldouts_generated=False)
            for name,h in manifest.items():
                dest=out/'inputs'/name;dest.parent.mkdir(parents=True,exist_ok=True);data=(ROOT/name).read_bytes()
                if hashlib.sha256(data).hexdigest()!=h:raise RuntimeError('source changed during F0 snapshot')
                dest.write_bytes(data)
            save(out/'freeze-training.json',f0);report.update(artifacts=directed['artifacts'],build_receipt=directed['build_receipt'],training_table_sha256=f0['training_table_sha256'])
            check('F0-freezes-code-rules-budgets-training-table-and-real-artifacts',len(tables['tables'])==3 and all(len(t)==48 for t in tables['tables'].values()))
        elif a.phase=='train':
            table=read(frozen['training_table']);chains=[];report['chains']=chains;training_start=time.perf_counter()
            for rep in range(1,4):
                for enabled in [1,0]:
                    if time.perf_counter()-training_start>=10800:raise RuntimeError('training batch deadline')
                    root=out/'chains'/f'r{rep}-u{enabled}'
                    chain=train_chain(learner,observer,root,table['tables'][str(rep)],rep,enabled,sha(a.freeze),guard)
                    grade=audit.training_chain(root,table['tables'][str(rep)],chain);save(root/'independent-audit.json',grade)
                    item=dict(root=str(root),result=chain,audit=grade);chains.append(item)
                    print(f'training r{rep} U{enabled}: {chain["committed"]}/48 audit={grade["passed"]}',flush=True)
            report['chains']=chains
            check('all-288-planned-trials-settled-and-committed',len(chains)==6 and sum(c['result']['committed'] for c in chains)==288 and all(c['result']['complete'] and c['audit']['passed'] for c in chains))
        elif a.phase=='freeze-states':
            if not a.training_report:raise RuntimeError('training report required')
            training=read(a.training_report)
            if not training['passed'] or training['freeze_sha256']!=sha(a.freeze) or training['source_manifest']!=manifest:raise RuntimeError('training not complete/current')
            states=[]
            for c in training['chains']:
                j=Journal(c['root'],c['result']['identity']);recovered=j.recover()
                if not recovered['complete'] or recovered['commit_sha256']!=c['result']['commit_sha256']:raise RuntimeError('endpoint commit chain changed')
                states.append(dict(root=c['root'],identity=j.identity,state=recovered['state'],commit_sha256=recovered['commit_sha256'],
                    snapshot_sha256=recovered['records'][-1]['state_sha256'],rep=c['result']['rep'],enabled=c['result']['enabled']))
            f1=dict(schema='ccl.experience.freeze-states.v0.1',training_report=str(a.training_report.resolve()),training_report_sha256=sha(a.training_report),
                training_freeze=str(a.freeze.resolve()),training_freeze_sha256=sha(a.freeze),source_manifest=manifest,states=states,heldouts_generated=False)
            save(out/'freeze-states.json',f1);check('six-prescribed-endpoint-states-frozen-before-holdouts',len(states)==6)
        elif a.phase in ('evaluate','readonly'):
            if not a.state_freeze:raise RuntimeError('F1 required')
            f1=read(a.state_freeze)
            if f1['training_freeze_sha256']!=sha(a.freeze) or f1['source_manifest']!=manifest or f1['heldouts_generated'] or sha(f1['training_report'])!=f1['training_report_sha256']:
                raise RuntimeError('F1 identity changed')
            for state in f1['states']:
                recovered=Journal(state['root'],state['identity']).recover()
                if recovered['commit_sha256']!=state['commit_sha256'] or recovered['state']!=state['state']:raise RuntimeError('frozen state changed')
            report['state_freeze_sha256']=sha(a.state_freeze)
            if a.phase=='evaluate':
                holdout=generator.holdouts(read(frozen['training_table']));save(out/'holdout-manifest.json',dict(holdout,state_freeze_sha256=sha(a.state_freeze)))
                controllers=[dict(id=s['rep'],name='learned-'+str(s['rep']),kind='learned',state=s['state']) for s in f1['states'] if s['enabled']]
                controllers += [dict(id=3+arm,name='fixed-'+str(arm),kind='fixed',arm=arm) for arm in [1,2,3]]
                rows=[];report['evaluation']=rows;evaluation_start=time.perf_counter()
                for controller in controllers:
                    for index,instance in enumerate(holdout['instances']):
                        guard()
                        if time.perf_counter()-evaluation_start>=5400:raise RuntimeError('evaluation batch deadline; remaining planned rounds missing')
                        folder=out/'rounds'/controller['name']/f'{index:03}'
                        row=evaluate_round(learner,observer,folder,instance,controller,index)
                        grade=audit.evaluation(instance['world'],row,folder);save(folder/'assessment.json',grade)
                        rows.append(dict(controller=row['controller'],instance=index,started=row['started'],status=row['status'],arm=row.get('arm'),
                            failure_stage=row['failure_stage'],grade=grade,end_to_end_ms=row['end_to_end_ms'],folder=str(folder)))
                        if (index+1)%32==0:print(f'{controller["name"]}: {index+1}/128',flush=True)
                report['evaluation']=rows
                check('768-started-and-complete-evaluations-including-selector-denominator',len(rows)==768 and all(r['started'] and r['grade']['passed'] for r in rows))
                consistency=[]
                for row in (r for r in rows if r['controller'].startswith('learned')):
                    fixed=next(r for r in rows if r['instance']==row['instance'] and r['controller']=='fixed-'+str(row['arm']))
                    left=read(Path(row['folder'])/'evaluation.json')['observation'];right=read(Path(fixed['folder'])/'evaluation.json')['observation']
                    consistency.append(dict(controller=row['controller'],instance=row['instance'],fixed=fixed['controller'],passed=audit.observer_trace(left)==audit.observer_trace(right)))
                report['consistency']=consistency;check('all-learned-observer-traces-match-selected-fixed-policy',all(c['passed'] for c in consistency))
            else:
                results=[]
                samples=[dict(s,label=f'r{s["rep"]}-u{s["enabled"]}') for s in f1['states']]
                samples += [dict(state=w.initial(rep),label=f'initial-{rep}',root=None) for rep in [1,2,3]]
                for sample in samples:
                    state=Journal(sample['root'],sample['identity']).recover()['state'] if sample['root'] else sample['state']
                    folder=out/sample['label'];folder.mkdir()
                    original_sha=sha(Path(sample['root'])/'commit-048.json') if sample['root'] else None
                    for op,phase,name in [(1,2,'before-select'),(3,3,'restore-validate'),(1,2,'after-select')]:
                        r=service(learner,w.request(state,op,phase),folder/name);g=audit.call(folder/name,r)
                        selected=response(r);results.append(dict(name=sample['label']+'-'+name,passed=g['passed'] and selected['state']==state,arm=selected['arm']))
                    # Deliberately invalid APPLY/EVAL request, no observation and
                    # no claim that these synthetic fields are real feedback.
                    values=cases.fixture();values[3]=2;values[4]=2;values[9]=0
                    r=service(learner,values,folder/'forbidden-eval-update');g=audit.call(folder/'forbidden-eval-update',r)
                    results.append(dict(name=sample['label']+'-forbidden-update',passed=g['passed'] and not r['passed']))
                    if sample['root'] and original_sha!=sha(Path(sample['root'])/'commit-048.json'):raise RuntimeError('read-only check changed state')
                report['readonly']=results;check('real-initial-disabled-and-trained-state-restore-select-no-update',all(r['passed'] for r in results))
        preservation=unchanged();check('all-old-evidence-and-product-identities-preserved',preservation['passed'],preservation)
        check('source-identity-still-frozen',sources()==manifest)
        report['passed']=all(c['passed'] for c in report['checks']+report['commands'])
    except Exception as error:
        report.update(error=str(error),traceback=traceback.format_exc());print(report['traceback'],flush=True)
    if 'chains' in report:
        started=len(list((out/'chains').glob('*/trials/*/started.json')))
        completed=sum(max(0,len(list(p.glob('commit-*.json')))-1) for p in (out/'chains').iterdir() if p.is_dir())
        report['counts']=dict(planned=288,started=started,completed=completed,failed=started-completed,missing=288-started,
            main_complete=completed==288,observation_failures_settled=sum(r.get('observation_failed',False) for c in report['chains'] for r in c['result']['rows']))
    if 'evaluation' in report:
        rows=report['evaluation'];started=len(list((out/'rounds').glob('*/*/started.json')));completed=sum(r['grade'].get('completed',False) for r in rows)
        report['counts']=dict(planned=768,started=started,completed=completed,failed=started-completed,missing=768-started,
            main_complete=started==768,success=sum(r['grade'].get('success',False) for r in rows))
    report.update(wall_ms=(time.perf_counter()-began)*1000,environment=dict(platform=platform.platform(),python=platform.python_version()),
        d13_status='Recommended; not Accepted',eager_default_changed=False,product_core_changed=False,new_human_tests=0,
        scope='finite recoverable experience and selection among existing policies; not recursive self-modification or full cognitive persistence')
    save(out/'results.json',report)
    print(json.dumps(dict(passed=report['passed'],phase=a.phase,checks=len(report['checks']),error=report.get('error')),ensure_ascii=False),flush=True)
    return 0 if report['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
