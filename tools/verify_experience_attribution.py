"""Narrow actual-observation recovery regressions; no training or evaluation."""
from pathlib import Path
import argparse
import json
import re
import shutil
import time
import traceback
import verify_experience_recovery as previous
from verify_experience_recovery import (
    ROOT,OLD,WORLD,TASK,Counted,LearningExecutor,Executor,Journal,JournalError,
    Interrupted,read,save,sha,freeze_identity,service,response,observation,
    feedback,apply_pending,assess,w,audit,entry_build)

BASELINE='e3f741a7fbc57f2dd97a86304faca1f8709d6548dc171301a1e9aeb03c8086f0'
BASE=ROOT/'docs/evidence/experience-attribution'

def sources():
    names=set(previous.sources())|{'tools/verify_experience_attribution.py','docs/adr/0011-experience-observation-attribution-v1.md'}
    return {p:sha(ROOT/p) for p in sorted(names)}

def rewrite(path,value):
    Path(path).write_bytes((json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode('utf-8'))

def costs(events):
    result={}
    for mode in ['interpret','native']:
        rows=[e['result'] for e in events if e['mode']==mode]
        stats=[r['payload']['stats'] for r in rows]
        result[mode]=dict(calls=len(rows),steps=sum(s['steps'] for s in stats),
            allocations=sum(s['allocations'] for s in stats),allocation_attempts=sum(s['allocation_attempts'] for s in stats),
            process_wall_ms=sum(r['wall_ms'] for r in rows),array_payload_peak_bytes=max([s['peak_bytes'] for s in stats],default=0),
            all_cleaned=all(s['live_buffers']==s['live_bytes']==0 for s in stats))
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=['freeze','run'],required=True)
    parser.add_argument('--run-id',required=True);parser.add_argument('--freeze',type=Path)
    args=parser.parse_args()
    if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_.-]{0,60}',args.run_id):parser.error('one ASCII batch name')
    out=BASE/args.run_id
    if out.exists():parser.error('batch exists; never overwrite history')
    out.mkdir(parents=True);began=time.perf_counter()
    report=dict(passed=False,baseline=BASELINE,phase=args.phase,checks=[],actual_executions=[],preparations=[],refusals=[],
        full_training_rerun=False,heldout_rerun=False,new_unseen_results=False,new_compilations=0,
        eager_default_changed=False,d13_status='Recommended',new_human_tests=0)
    def check(name,passed,details=None):
        report['checks'].append(dict(name=name,passed=bool(passed),details=details))
        print(('PASS ' if passed else 'FAIL ')+name,flush=True)
        if not passed:raise RuntimeError(name)
    try:
        if args.phase=='freeze':
            old=read(OLD);entry_build.validate_receipt(old['build_receipt'])
            for name,cls in [('learner',LearningExecutor),('observer',Executor)]:
                folder=out/name;folder.mkdir();cls.from_record(old['artifacts'][name],folder)
            manifest=sources()
            for name in manifest:
                dest=out/'inputs'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes((ROOT/name).read_bytes())
            save(out/'freeze.json',dict(schema='ccl.experience.attribution.freeze.v0.1',baseline=BASELINE,
                source_manifest=manifest,artifacts=old['artifacts'],build_receipt=old['build_receipt'],configuration=old['configuration'],
                original_experiment_freeze_sha256=sha(OLD),prior_repair_freeze_sha256=sha(previous.BASE/'freeze-final-02/freeze.json'),
                scope='seen-task recovery attribution regression only; no main-chain migration or rerun'))
            check('new-freeze-preserves-CCL-artifacts',True,dict(sources=len(manifest)))
        else:
            if not args.freeze:raise RuntimeError('--freeze required')
            frozen=read(args.freeze)
            if frozen['source_manifest']!=sources():raise RuntimeError('sources changed; new freeze/batch required')
            expected=freeze_identity(frozen,sha(args.freeze));report['freeze_sha256']=sha(args.freeze)
            events=report['actual_executions'];actors={}
            for name,cls in [('learner',LearningExecutor),('observer',Executor)]:
                folder=out/name;folder.mkdir();actors[name]=Counted(cls.from_record(frozen['artifacts'][name],folder),events)
            learner=actors['learner'];observer=actors['observer']
            def fixture(name,strategy=1,rid=11001):
                root=out/name;root.mkdir();j=Journal(root,expected);start=len(events);started=time.perf_counter()
                with j.writer():
                    state=response(service(learner,w.request(w.initial(),3,3),root/'initial-validation'))['state'];j.initialize(state)
                    sf=root/'selections/001';selected=response(service(learner,w.request(state),sf));f=j.prepare(selected,TASK,sf);j.start(f)
                    public=dict(round_id=rid,nodes=2,start=0,target=1,budget=1,strategy=strategy,seed=19)
                    actual=observation(observer,WORLD,public,f/'observer')
                grade=audit.settlement_facts(WORLD,actual,f/'observer')
                check(name+'-real-observation-valid-in-own-context',grade['passed'],grade)
                report['preparations'].append(dict(name=name,kind='real CCL VALIDATE/SELECT and observation, seen graph',
                    calls=len(events)-start,costs=costs(events[start:]),end_to_end_ms=(time.perf_counter()-started)*1000,
                    round_sha256=sha(f/'observer/round.json'),selected_arm=selected['arm'],actual_public=public))
                return j,f,state,selected,actual
            normal,nf,state,selected,actual=fixture('normal-replay')
            with normal.writer():
                values,receipt=feedback(state,selected,actual['public'],actual,nf/'observer');normal.feedback(nf,values,receipt)
            check('normal-sources-pass-both-independent-checks',assess(normal,nf,WORLD,TASK,expected)['passed'])
            for name,strategy,rid,reason,audit_reason in [
                ('wrong-actual-strategy',2,11001,'strategy differs','strategy differs'),
                ('wrong-actual-round',1,11002,'round identity differs','round identity differs')]:
                j,f,s,sel,result=fixture(name,strategy,rid);before=len(events)
                with j.writer():
                    try:feedback(s,sel,result['public'],result,f/'observer')
                    except JournalError as error:j.reject('feedback attribution',error,f);projection_reason=str(error)
                    else:raise RuntimeError('wrong actual observation projected')
                check(name+'-before-projection',reason in projection_reason and len(events)==before and
                    not any((f/p).exists() for p in ['feedback.txt','terminal-receipt.json','apply-input.txt']) and j.recover()['version']==0)
                # Controlled persisted packet exercises recovery independently
                # of the now-refusing projector. It is not production feedback.
                public=result['public'];controlled=[*s[1:5],1,s[5],sel['arm'],public['round_id'],1,2,1,1,1,1,0,1,1,1,1]
                receipt=dict(launch=dict(program_identity=result['program_identity'],first_executions=result['steps'][0]['executions'],public=public),
                    round_sha256=sha(f/'observer/round.json'),terminal=1,detail=0,values=controlled,raw_round=str(f/'observer/round.json'),
                    source='controlled settlement fixture; not legitimate production feedback')
                save(f/'controlled-fixture.json',dict(kind='constructed pending settlement around real mismatched observation',new_observations=0))
                with j.writer():j.feedback(f,controlled,receipt)
                grade=assess(j,f,WORLD,TASK,expected)
                check(name+'-independent-binding-rejects',grade['settlement_facts']['passed'] and not grade['passed'] and
                    any(audit_reason in e for e in grade['binding']['errors']),grade)
                version=j.recover()['version'];before=len(events);attempts=list(f.glob('apply-*'))
                with j.writer():
                    try:apply_pending(learner,j,f)
                    except JournalError as error:apply_reason=str(error)
                    else:raise RuntimeError('wrong actual observation reached APPLY')
                refusal=dict(name=name,projection_reason=projection_reason,apply_reason=apply_reason,
                    ccl_calls=len(events)-before,new_apply_calls=0 if len(events)==before else None,
                    new_experience_versions=j.recover()['version']-version,independent=grade,
                    kind='real observation; controlled pending feedback; real production preflight refusal')
                report['refusals'].append(refusal)
                check(name+'-zero-APPLY-and-version',reason in apply_reason and len(events)==before and
                    list(f.glob('apply-*'))==attempts and refusal['new_experience_versions']==0,refusal)
            # Reusing actual raw records is explicitly different from executing
            # another observation. Re-seal only the controlled round receipt.
            root=out/'bad-observation-audit';shutil.copytree(normal.root,root);bad=Journal(root,expected);bf=root/'transactions/001'
            changed=read(bf/'observer/round.json');changed['resources']['interpret']['cleaned']=False
            changed['resources']['interpret']['steps']+=1
            rewrite(bf/'observer/round.json',changed)
            receipt=read(bf/'terminal-receipt.json');receipt['round_sha256']=sha(bf/'observer/round.json');receipt['raw_round']=str(bf/'observer/round.json')
            rewrite(bf/'terminal-receipt.json',receipt)
            save(root/'controlled-fixture.json',dict(kind='copied real records, changed cleanup/accounting summary and re-sealed receipt only',
                copied_from=str(normal.root),original_round_sha256=sha(nf/'observer/round.json'),new_executions=0))
            grade=assess(bad,bf,WORLD,TASK,expected);save(root/'independent.json',grade)
            check('failed-observation-cannot-pass-assess-even-with-valid-binding',not grade['settlement_facts']['passed'] and
                grade['binding']['passed'] and not grade['passed'],grade)
            before=len(events)
            with bad.writer():
                try:apply_pending(learner,bad,bf)
                except JournalError as error:why=str(error)
                else:raise RuntimeError('unclean observation reached APPLY')
            check('failed-observation-zero-APPLY-and-version',len(events)==before and
                bad.recover()['version']==0 and 'observation incomplete' in why)
            deadline=read(nf/'pending.json')['deadline_ns'];apply_start=len(events)
            with normal.writer():
                try:apply_pending(learner,normal,nf,flags=('--fail-allocation','1'))
                except JournalError:pass
                else:raise RuntimeError('expected actual allocation Fault')
                try:apply_pending(learner,normal,nf,crash='candidate')
                except Interrupted:pass
                else:raise RuntimeError('expected candidate interruption')
                check('candidate-recovery-keeps-parent',normal.current()['version']==0)
                published=apply_pending(learner,normal,nf)
            attempts=sorted(nf.glob('apply-*/service.json'));used={m:0 for m in ['interpret','native']};same=[];allowances=True
            for path in attempts:
                r=read(path);same.append(r['input_sha256'])
                for mode in used:
                    command=r['executions'][mode]['command']
                    allowances &= int(command[command.index('--steps')+1])==1000000-used[mode]
                    used[mode]+=r['executions'][mode]['payload']['stats']['steps']
            check('same-parent-feedback-bytes-cost-and-deadline-preserved',len(attempts)==3 and len(set(same))==1 and allowances and
                read(nf/'pending.json')['deadline_ns']==deadline and published['state'][5:9]==[1,1,1,1])
            cold=Journal(normal.root,expected);before=len(events)
            with cold.writer():
                recovered=cold.recover()
                try:apply_pending(learner,cold,nf)
                except JournalError:pass
                else:raise RuntimeError('duplicate published settlement accepted')
            check('published-cold-recovery-only-one-commit',len(events)==before and recovered['version']==1 and len(list(normal.root.glob('commit-*.json')))==2)
            final_grade=assess(cold,nf,WORLD,TASK,expected);save(normal.root/'independent.json',final_grade)
            check('normal-replay-final-independent-audit',final_grade['passed'],final_grade)
            report['apply_costs']=costs(events[apply_start:]);report['apply_calls']=len(events)-apply_start
            check('source-identities-remain-frozen',sources()==frozen['source_manifest'])
        report['passed']=all(c['passed'] for c in report['checks'])
    except Exception as error:
        report.update(error=str(error),traceback=traceback.format_exc());print(report['traceback'],flush=True)
    report['internal_wall_ms']=(time.perf_counter()-began)*1000;report['source_manifest']=sources()
    save(out/'results.json',report)
    print(json.dumps(dict(passed=report['passed'],checks=len(report['checks']),actual_calls=len(report['actual_executions']),error=report.get('error'))),flush=True)
    return 0 if report['passed'] else 1

if __name__=='__main__':raise SystemExit(main())
