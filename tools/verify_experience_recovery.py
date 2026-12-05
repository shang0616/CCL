"""Bounded recovery regressions only; never starts full training or heldouts."""
from pathlib import Path
import argparse
import copy
import hashlib
import json
import os
import re
import shutil
import sys
import time
import traceback
import entry_build
from probe_support import run,save_record

ROOT=entry_build.ROOT
sys.path.insert(0,str(ROOT/'experiments/experience-learning/v1'))
from learning_executor import LearningExecutor
from executor import Executor
from learning_store import Journal,JournalError,Interrupted,read,save,sha,freeze_identity
from learning_runner import service,response,observation,feedback,apply_pending,pending_input
import learning_wire as w
import learning_reference as reference
import learning_audit as audit

BASELINE='3a0e0a19e73596e01470db8a7ff8f03978652c278c148a0179f1f57c1ede60a1'
BASE=ROOT/'docs/evidence/experience-recovery'
OLD=ROOT/'docs/evidence/experience-learning/freeze-training-02/freeze-training.json'
WORLD=dict(nodes=2,edges=[[0,1]]) # Previously seen directed failure-probe graph.
TASK=dict(world=WORLD,start=0,target=1,budget=1,seed=19,q=1,regression=True)

def sources():
    names=set(read(OLD)['source_manifest'])|{'tools/verify_experience_recovery.py','tests/test_experience_recovery.py','docs/adr/0010-experience-recovery-bindings-v1.md'}
    return {name:sha(ROOT/name) for name in sorted(names)}

def rewrite(path,value):
    # Only controlled mutation fixtures use this; original/main data never do.
    Path(path).write_text(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n',encoding='utf-8')

class Counted:
    def __init__(self,delegate,events):self.delegate=delegate;self.events=events
    def __getattr__(self,name):return getattr(self.delegate,name)
    def execute(self,mode,input_path,folder,remaining,config,flags=()):
        r=self.delegate.execute(mode,input_path,folder,remaining,config,flags)
        self.events.append(dict(mode=mode,folder=str(folder),input_sha256=sha(input_path),remaining_steps=remaining,result=r))
        return r

def assess(j,folder,world,task,expected_identity):
    """Independent recovery verdict requires both observation and binding checks."""
    folder=Path(folder);q=int(folder.name)
    c=read(j.root/f'commit-{q-1:03}.json');parent=audit.ints(j.root/c['state'])[2:]
    selected=reference.parse(audit.ints(j.root/'selections'/f'{q:03}'/'input.txt'))
    actual=read(folder/'observer/round.json')
    facts=audit.settlement_facts(world,actual,folder/'observer');public=actual['public']
    if facts['terminal'] is None:
        return dict(passed=False,errors=['observation verification failed',*facts['errors']],settlement_facts=facts,binding=None)
    values=[*parent[1:5],q,parent[5],selected['arm'],public['round_id'],1,public['nodes'],public['budget'],
        len(actual['charges']),len(actual['history']),facts['terminal'],facts['detail'],int(facts['terminal']==1),1,1,1]
    binding=audit.update_binding(j.root,folder,parent,selected,values,task,expected_identity)
    return dict(passed=facts['passed'] and binding['passed'],errors=[*facts['errors'],*binding['errors']],
        settlement_facts=facts,binding=binding)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--phase',choices=['freeze','run'],required=True)
    p.add_argument('--run-id',required=True);p.add_argument('--freeze',type=Path);a=p.parse_args()
    if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,60}',a.run_id):p.error('one ASCII batch name')
    out=BASE/a.run_id;work=ROOT/'target/experience-recovery'/a.run_id
    if out.exists() or work.exists():p.error('batch exists; never overwrite history')
    out.mkdir(parents=True);work.mkdir(parents=True)
    report=dict(passed=False,phase=a.phase,baseline=BASELINE,checks=[],cli=[],mutations=[],positive=[],actual_executions=[],
        full_training_rerun=False,heldout_rerun=False,new_unseen_results=False,eager_default_changed=False,d13_status='Recommended',new_human_tests=0)
    began=time.perf_counter()
    def check(name,passed,details=None):
        report['checks'].append(dict(name=name,passed=bool(passed),details=details))
        print(('PASS ' if passed else 'FAIL ')+name,flush=True)
        if not passed:raise RuntimeError(name)
    def command(name,args,timeout=120,env=None):
        r=run(args,ROOT,timeout,env);m=save_record(out,name,r);return r,m
    try:
        if a.phase=='freeze':
            old=read(OLD);entry_build.validate_receipt(old['build_receipt'])
            for name,cls in [('learner',LearningExecutor),('observer',Executor)]:
                folder=out/name;folder.mkdir();cls.from_record(old['artifacts'][name],folder)
            manifest=sources()
            for name in manifest:
                dest=out/'inputs'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((ROOT/name).read_bytes())
            frozen=dict(schema='ccl.experience.recovery.freeze.v0.1',baseline=BASELINE,source_manifest=manifest,
                artifacts=old['artifacts'],build_receipt=old['build_receipt'],configuration=old['configuration'],
                original_experiment_freeze_sha256=sha(OLD),scope='seen-task directed recovery regression; not main training or evaluation')
            save(out/'freeze.json',frozen);check('new-repair-freeze-preserves-original-artifacts',True,dict(sources=len(manifest),new_compilations=0))
        else:
            if not a.freeze:raise RuntimeError('--freeze required')
            frozen=read(a.freeze)
            if frozen['source_manifest']!=sources():raise RuntimeError('repair sources changed; new freeze and batch required')
            expected=freeze_identity(frozen,sha(a.freeze));report['freeze_sha256']=sha(a.freeze);report['source_manifest']=sources()
            events=report['actual_executions'];actors={}
            for name,cls in [('learner',LearningExecutor),('observer',Executor)]:
                folder=out/name;folder.mkdir();actors[name]=Counted(cls.from_record(frozen['artifacts'][name],folder),events)
            learner=actors['learner'];observer=actors['observer']
            def fixture(name):
                root=out/name;root.mkdir();j=Journal(root,expected)
                with j.writer():
                    s=response(service(learner,w.request(w.initial(),3,3),root/'initial-validation'))['state'];j.initialize(s)
                    sf=root/'selections/001';selected=response(service(learner,w.request(s),sf));folder=j.prepare(selected,TASK,sf);j.start(folder)
                    public=dict(round_id=11001,nodes=2,start=0,target=1,budget=1,strategy=1,seed=19)
                    obs=observation(observer,WORLD,public,folder/'observer')
                    if not audit.observed(WORLD,obs,folder/'observer')['passed']:raise RuntimeError('real regression observation invalid')
                    values,receipt=feedback(s,selected,public,obs,folder/'observer');j.feedback(folder,values,receipt)
                return j,folder
            def assess_fixture(j,folder):return assess(j,folder,WORLD,TASK,expected)
            def clone(source,name):
                root=out/name;shutil.copytree(source.root,root);j=Journal(root,expected);folder=root/'transactions/001'
                receipt=read(folder/'terminal-receipt.json');receipt['raw_round']=str(folder/'observer/round.json');rewrite(folder/'terminal-receipt.json',receipt)
                save(root/'regression-copy.json',dict(source=str(source.root),real_observations_added=0,description='copies real captured records; only receipt file path rebased, not new observed experience'))
                with j.writer():pending_input(j,folder)
                if not assess_fixture(j,folder)['passed']:raise RuntimeError('unmodified regression copy not valid')
                return j,folder
            # Real update Fault and byte-identical retries; original budgets remain.
            normal,folder=fixture('normal-replay');deadline=read(folder/'pending.json')['deadline_ns']
            with normal.writer():
                try:apply_pending(learner,normal,folder,flags=('--fail-allocation','1'))
                except JournalError:pass
                else:raise RuntimeError('missing actual update Fault')
                try:apply_pending(learner,normal,folder,crash='candidate')
                except Interrupted:pass
                else:raise RuntimeError('missing candidate interruption')
                check('candidate-not-committed',normal.current()['version']==0)
                final=apply_pending(learner,normal,folder)
                check('same-bytes-replay-publishes-once',final['version']==1 and final['state'][7:9]==[1,1])
                used={m:0 for m in ['interpret','native']};hashes=[]
                for attempt in sorted(folder.glob('apply-*/service.json')):
                    r=read(attempt);hashes.append(r['input_sha256'])
                    for mode in used:
                        command_line=r['executions'][mode]['command'];allowance=int(command_line[command_line.index('--steps')+1])
                        check('remaining-budget-'+attempt.parent.name+'-'+mode,allowance==1000000-used[mode])
                        used[mode]+=r['executions'][mode]['payload']['stats']['steps']
                check('replay-keeps-original-input-deadline-and-cost',len(hashes)==3 and len(set(hashes))==1 and deadline==read(folder/'pending.json')['deadline_ns'])
                before=len(events)
                try:apply_pending(learner,normal,folder)
                except JournalError:pass
                else:raise RuntimeError('duplicate committed update accepted')
                check('duplicate-after-publication-no-execution',len(events)==before and normal.current()['version']==1)
            check('independent-audit-binds-real-replay',assess_fixture(Journal(normal.root,expected),folder)['passed'])
            report['positive'].append(dict(name='normal-replay',version=1,apply_attempts=3,original_deadline_ns=deadline,spent_steps=used))
            published,pf=fixture('published-recovery')
            with published.writer():
                try:apply_pending(learner,published,pf,crash='published')
                except Interrupted:pass
                else:raise RuntimeError('missing publication interruption')
            cold=Journal(published.root,expected);before=len(events)
            with cold.writer():
                recovered=cold.recover()
                try:apply_pending(learner,cold,pf)
                except JournalError:pass
                else:raise RuntimeError('published replay accepted')
                check('cold-published-recovery-exactly-once',recovered['version']==1 and recovered['state'][7:9]==[1,1] and len(events)==before)
            source,sf=fixture('mutation-source')
            def mutate(name,action,why,internally_valid=False,actor=None):
                j,f=clone(source,name);before=len(events);original_version=j.recover()['version'];action(j,f)
                legal=reference.expected(audit.ints(f/'apply-input.txt'))[0]==400
                grade=assess_fixture(j,f)
                with j.writer():
                    try:apply_pending(actor or learner,j,f)
                    except JournalError as e:reason=str(e)
                    else:raise RuntimeError('corrupt recovery accepted: '+name)
                passed=len(events)==before and j.recover()['version']==original_version and why in reason
                if internally_valid:passed=passed and legal and not grade['passed']
                report['mutations'].append(dict(name=name,passed=passed,reason=reason,ccl_calls=len(events)-before,new_version=False,independent=grade,packet_internally_valid=legal,kind='controlled mutations of captured real inputs; no new observation'))
                check(name,passed)
            def pending_field(field,value):
                def change(j,f):v=read(f/'pending.json');v[field]=value;rewrite(f/'pending.json',v)
                return change
            def apply_values(indices):
                def change(j,f):
                    v=audit.ints(f/'apply-input.txt')
                    for index,value in indices.items():v[index]=value
                    (f/'apply-input.txt').write_bytes(w.encode(v))
                return change
            mutate('wrong-parent-commit',pending_field('parent','0'*64),'parent commit')
            mutate('wrong-parent-state-digest',pending_field('state_sha256','0'*64),'parent state digest')
            mutate('wrong-task-digest',pending_field('task_digest','0'*64),'task digest')
            mutate('wrong-choice',apply_values({35:3}),'APPLY choice')
            mutate('saved-choice-changed',pending_field('decision',[1,1,1,1,1,0,2,1]),'saved selection')
            mutate('valid-foreign-parent',apply_values({5:2,14:2,28:2,38:2}),'APPLY parent state',True)
            mutate('valid-wrong-feedback',apply_values({51:2,53:0}),'APPLY feedback',True)
            def feedback_file(j,f):
                v=audit.ints(f/'feedback.txt');v[15]=2;v[17]=0;(f/'feedback.txt').write_bytes(w.encode(v))
            mutate('feedback-file-changed',feedback_file,'feedback differs')
            def receipt_change(j,f):v=read(f/'terminal-receipt.json');v['values'][13]=2;rewrite(f/'terminal-receipt.json',v)
            mutate('terminal-receipt-changed',receipt_change,'terminal receipt differs')
            mutate('wrong-executor',lambda j,f:None,'executor learner identity',actor=observer)
            mutate('expired-original-deadline',pending_field('deadline_ns',time.time_ns()-1),'original trial deadline expired')
            # Create one real failed attempt, then retain it in corruption fixtures.
            with source.writer():
                try:apply_pending(learner,source,sf,flags=('--fail-allocation','1'))
                except JournalError:pass
                else:raise RuntimeError('expected real update allocation Fault')
            def old_input(j,f):(f/'apply-00/input.txt').write_bytes(b'0\n')
            mutate('old-attempt-input-changed',old_input,'previous attempt input')
            def old_digest(j,f):v=read(f/'apply-00/service.json');v['input_sha256']='0'*64;rewrite(f/'apply-00/service.json',v)
            mutate('old-attempt-digest-changed',old_digest,'previous attempt input')
            def old_steps(j,f):
                v=read(f/'apply-00/service.json')
                for e in v['executions'].values():e['payload']['stats']['steps']=0
                rewrite(f/'apply-00/service.json',v)
            mutate('old-attempt-steps-reset',old_steps,'previous attempt raw output mismatch')
            def old_wall(j,f):v=read(f/'apply-00/service.json');v['wall_ms']=0;rewrite(f/'apply-00/service.json',v)
            mutate('old-attempt-wall-reset',old_wall,'previous attempt wall cost inconsistent')
            def missing_cost(j,f):(f/'apply-00/service.json').rename(f/'apply-00/retained-service.json')
            mutate('old-attempt-cost-unknown',missing_cost,'execution cost unknown')
            # Separate real three-attempt prefix, none published: fourth is refused.
            limited,lf=fixture('replay-limit')
            with limited.writer():
                for _ in range(3):
                    try:apply_pending(learner,limited,lf,crash='candidate')
                    except Interrupted:pass
                before=len(events)
                try:apply_pending(learner,limited,lf)
                except JournalError as e:reason=str(e)
                else:raise RuntimeError('fourth replay executed')
                check('three-real-attempts-no-budget-or-replay-reset',len(events)==before and limited.current()['version']==0 and 'replay limit' in reason)
            # Real separate CLI processes, including wrong genuine artifact identities.
            def cli(name,freeze,chain,ok,stage=None):
                run_id='repair-'+hashlib.sha256(str(out).encode()).hexdigest()[:12]+'-'+name
                result,meta=command('cli-'+name,[sys.executable,'-X','utf8','tools/experience_state.py','--chain',str(chain),'--freeze',str(freeze),'--run-id',run_id])
                target=ROOT/'target/experience-state'/run_id;archive=out/('cli-'+name);shutil.copytree(target,archive)
                if ok:
                    v=read(archive/'result.json');good=result['exit_code']==0 and v['state']==normal.recover()['state'] and not v['training_complete'] and v['read_only']
                else:
                    v=read(archive/'rejection.json');good=result['exit_code']!=0 and not v['ccl_execution_started'] and v['stage']==stage and not (archive/'validate').exists()
                report['cli'].append(dict(name=name,passed=good,command=meta,result=v,expected_success=ok,kind='real CLI process; rejection must precede CCL'))
                check('cli-'+name,good)
            cli('correct',a.freeze,normal.root,True)
            for role in ['learner','observer']:
                root=out/('altered-chain-'+role);shutil.copytree(normal.root,root)
                identity=read(root/'identity.json');identity[role]=copy.deepcopy(expected['observer' if role=='learner' else 'learner'])
                rewrite(root/'identity.json',identity)
                cli('wrong-chain-'+role,a.freeze,root,False,'chain-source-binding')
            for name in ['wrong-freeze','wrong-learner','wrong-observer']:
                f=copy.deepcopy(frozen)
                if name=='wrong-freeze':f['configuration']['config_id']=2
                elif name=='wrong-learner':f['artifacts']['learner']=copy.deepcopy(frozen['artifacts']['observer'])
                else:f['artifacts']['observer']=copy.deepcopy(frozen['artifacts']['learner'])
                path=out/(name+'-freeze.json');save(path,f);cli(name,path,normal.root,False,'chain-source-binding')
            cli('original-freeze',OLD,normal.root,False,'freeze-source')
            check('repair-source-identities-still-frozen',sources()==frozen['source_manifest'])
        report['passed']=all(c['passed'] for c in report['checks'])
    except Exception as error:
        report.update(error=str(error),traceback=traceback.format_exc());print(report['traceback'],flush=True)
    report['wall_ms']=(time.perf_counter()-began)*1000
    report['source_manifest']=sources()
    save(out/'results.json',report)
    print(json.dumps(dict(passed=report['passed'],checks=len(report['checks']),actual_calls=len(report['actual_executions']),error=report.get('error')),ensure_ascii=False),flush=True)
    return 0 if report['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
