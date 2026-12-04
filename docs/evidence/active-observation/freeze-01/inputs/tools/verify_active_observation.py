"""Retained directed -> artifact freeze -> first-use heldout experiment."""
from pathlib import Path
import argparse
import hashlib
import inspect
import json
import os
import platform
import re
import shutil
import sys
import time
import entry_build as entry
from probe_support import run,save_record
from native_functions_probe import equal

ROOT=entry.ROOT
sys.path.insert(0,str(ROOT/'experiments/active-observation/v1'))
import cases
import evaluator
import wire
from coordinator import DEFAULT,run_round
from environment import StaticGraph
from executor import Executor,write_json
from study import execute_episode,summary,weighted_comparison

BASELINE='29ed5a4693532ff15f06308f81f3f77b8487d17838a907ae09984963a6e31588'


def inputs():
    paths=[ROOT/p for p in ['docs/cognition/active-observation-task-v0.3.1.md',
        'docs/cognition/active-observation-design-v0.1.md','tools/run_active_observation.py',
        'tools/verify_active_observation.py','tests/test_active_observation.py']]
    paths += [p for folder in ['experiments/active-observation/v1','examples/active-observation']
        for p in (ROOT/folder).glob('*') if p.suffix in ('.py','.json','.cclng')]
    # Freeze the reused implementation dependencies too. Old reports remain
    # historical; this manifest controls the current experiment, not those reports.
    previous=json.loads((ROOT/'docs/evidence/bound-input/final-01/results.json').read_text('utf-8'))
    paths += [ROOT/p for p in previous['source_manifest']]
    paths += [ROOT/p for p in ['tools/entry_build.py','tools/probe_support.py','tools/native_functions_probe.py',
        'experiments/evidence-mini/v1/reference.py','examples/evidence-mini/evidence-en.cclng']]
    return {p.relative_to(ROOT).as_posix():entry.sha(p) for p in sorted(set(paths))}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--phase',choices=['directed','freeze','final'],required=True)
    parser.add_argument('--run-id',required=True)
    parser.add_argument('--directed-report',type=Path)
    parser.add_argument('--freeze',type=Path)
    args=parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,60}',args.run_id):parser.error('one ASCII batch name required')
    out=ROOT/'docs/evidence/active-observation'/args.run_id
    work=ROOT/'target/active-observation'/args.run_id
    if out.exists() or work.exists():parser.error('batch exists; refusing to overwrite any history')
    out.mkdir(parents=True,exist_ok=False);work.mkdir(parents=True,exist_ok=False)
    manifest=inputs();config=json.loads((ROOT/'experiments/active-observation/v1/study-config.json').read_text('utf-8'))
    if config['resource']!=DEFAULT:raise RuntimeError('configuration and runtime defaults differ')
    checks=[];commands=[];protocol=[];rounds=[];failures=[]
    def check(name,passed,details=None):
        item=dict(name=name,passed=bool(passed),details=details);checks.append(item)
        print(('PASS ' if passed else 'FAIL ')+name,flush=True);return passed
    def command(name,argv,timeout=60,env=None):
        result=run(argv,ROOT,timeout,env);record=save_record(out,name,result)
        record.update(name=name,passed=result['exit_code']==0 and not result['timed_out'])
        write_json(out/(name+'.command.json'),record);commands.append(record);return result
    if args.phase=='freeze':
        if not args.directed_report:parser.error('freeze requires directed report')
        prior=json.loads(args.directed_report.read_text('utf-8'))
        if not prior['passed'] or prior['phase']!='directed' or prior['source_manifest']!=manifest:
            raise RuntimeError('directed validation missing or frozen inputs changed')
        artifacts=prior['artifacts']
        Executor.from_record(artifacts,out)
        entry.validate_receipt(Path(prior['build_receipt']))
        frozen=dict(schema='ccl.active-observation.freeze.v0.1',baseline=BASELINE,source_manifest=manifest,
            configuration=config,artifacts=artifacts,build_receipt=prior['build_receipt'],
            directed_report=str(args.directed_report.resolve()),directed_report_sha256=entry.sha(args.directed_report),
            heldouts_generated=False,heldouts_used_for_debugging=False,extra_tuning_or_training=False)
        write_json(out/'freeze.json',frozen)
        print(json.dumps(dict(passed=True,phase='freeze',sources=len(manifest),heldouts_generated=False)),flush=True)
        return 0
    frozen=None
    if args.phase=='final':
        if not args.freeze:parser.error('final requires freeze file')
        frozen=json.loads(args.freeze.read_text('utf-8'))
        if frozen['source_manifest']!=manifest or frozen['configuration']!=config or frozen['heldouts_generated']:
            raise RuntimeError('frozen inputs changed or invalid freeze')
        if entry.sha(frozen['directed_report'])!=frozen['directed_report_sha256']:
            raise RuntimeError('directed evidence changed after freeze')
        compiler,receipt_record=entry.validate_receipt(Path(frozen['build_receipt']))
        receipt=Path(frozen['build_receipt'])
        executor=Executor.from_record(frozen['artifacts'],out)
    else:
        unit_env=os.environ.copy();unit_env['ACTIVE_FIXTURES']=str(out/'unit-fixtures')
        command('unit-tests',[sys.executable,'-X','utf8','-m','unittest','discover','-s','tests','-p','test_active_observation.py','-v'],env=unit_env)
        receipt=entry.prepare_build(run_id='active-'+args.run_id)
        compiler,receipt_record=entry.validate_receipt(receipt)
        archived=out/'entry-build';archived.mkdir()
        for path in receipt.parent.iterdir():
            if path.is_file():shutil.copyfile(path,archived/path.name)
        executor=Executor(out,work,compiler)
    write_json(out/'artifacts.json',executor.artifact_record())
    command('gcc-version',['gcc','--version'])
    canonical=[]
    for name in ['agent.cclng','agent-en.cclng']:
        result=command('canonical-'+name,[compiler,'emit-ir',ROOT/'examples/active-observation'/name,'--canonical','--no-project'])
        canonical.append(json.loads(result['stdout']))
    check('bilingual-canonical-ir-equivalent',canonical[0]==canonical[1])
    ir=Path(executor.source).parent/'agent.ccir'
    command('check-produced-ir',[compiler,'check-ir',ir,'--json'])
    if args.phase=='directed':
        for index,case in enumerate(cases.protocol_cases()):
            folder=out/'protocol'/case['name'];folder.mkdir(parents=True)
            path=folder/'public-input.txt';path.write_bytes(wire.encode(case['values']))
            executions={mode:executor.execute(mode,path,folder,DEFAULT['step_limit'],DEFAULT) for mode in ['interpret','native']}
            grades={mode:evaluator.grade_decision(case['values'],r['payload'] or {},r['exit_code']) for mode,r in executions.items()}
            native,interpret=(executions[m] for m in ['native','interpret'])
            comparisons=equal(native['payload'],interpret['payload'],native['exit_code'],interpret['exit_code'])
            decoded=wire.decode_action(interpret['payload']['output'])
            manual=decoded['kind']=='error' and decoded['body'][1]==case['manual_code'] if case['manual_code'] is not None else decoded['kind']=='action' and decoded['action']==case['manual_action']
            if case['manual_node'] is not None:manual=manual and decoded['value']==case['manual_node']
            if case['manual_reason'] is not None:manual=manual and decoded['value']==case['manual_reason']
            row=dict(name=case['name'],input_sha256=entry.sha(path),manual=manual,grades=grades,
                comparisons=comparisons,executions=executions,passed=manual and all(g['passed'] for g in grades.values()) and all(comparisons.values()))
            protocol.append(row);write_json(folder/'result.json',row)
            if not row['passed']:print('FAIL protocol '+case['name'],flush=True)
        check('real-ccl-protocol-directed',all(r['passed'] for r in protocol),dict(cases=len(protocol)))
        counter=0
        for world in cases.directed_worlds():
            for budget in world['budgets']:
                for strategy,seed in [(1,7),(2,7),(3,19)]:
                    counter+=1
                    public=dict(round_id=counter,nodes=world['nodes'],start=world['start'],target=world['target'],budget=budget,strategy=strategy,seed=seed)
                    row=execute_episode(executor,out/'rounds',f'{counter:03}-{world["name"]}-b{budget}-s{strategy}',world,public)
                    rounds.append(row)
                    if not row['passed']:print('FAIL round '+row['name'],flush=True)
                    if counter%10==0:print(f'directed rounds {counter}',flush=True)
        check('real-ccl-directed-rounds',all(r['passed'] for r in rounds),dict(rounds=len(rounds)))
        # Real controlled failures: neither complete-looking buffered output nor
        # an exhausted runtime budget is allowed to become an environment action.
        sample=next(r for r in rounds if r['name'].endswith('direct-b1-s1'))
        original=json.loads((out/'rounds'/sample['name']/'round.json').read_text('utf-8'))
        first=original['steps'][0]['executions']['interpret']['payload']['stats']
        second=original['steps'][1]['executions']['interpret']['payload']['stats']
        injections=[('steps-zero',dict(step_limit=0),(),'E_STEPS',0),
            ('steps-across-executions',dict(step_limit=first['steps']+second['steps']-1),(),'E_STEPS',1),
            ('quota-zero',dict(quota_bytes=0),(),'E_QUOTA',0),
            ('quota-one-below-peak',dict(quota_bytes=first['peak_bytes']-1),(),'E_QUOTA',0),
            ('output-eight',dict(output_bytes=8),(),'E_OUTPUT',0),('depth-zero',dict(depth=0),(),'E_DEPTH',0)]
        for n in sorted({1,2,first['allocation_attempts']//2,first['allocation_attempts']}):
            injections.append(('allocation-'+str(n),{},('--fail-allocation',str(n)),'E_ALLOC',0))
        for name,override,flags,code,expected_observations in injections:
            folder=out/'controlled-failures'/name
            env=StaticGraph(3,[[0,2]])
            public=dict(round_id=501,nodes=3,start=0,target=2,budget=1,strategy=1,seed=7)
            result=run_round(executor,env,folder,public,dict(DEFAULT,**override),flags)
            last=result['steps'][-1]['executions'];i,n=last['interpret'],last['native']
            comparisons=equal(n['payload'],i['payload'],n['exit_code'],i['exit_code'])
            passed=result['status']=='runtime_failure' and result['observations']==len(env.requests)==expected_observations
            passed=passed and all((e['payload'].get('fault') or {}).get('code')==code for e in last.values()) and all(comparisons.values())
            row=dict(name=name,passed=passed,expected_fault=code,observations=result['observations'],comparisons=comparisons)
            failures.append(row);write_json(folder/'expectation.json',row)
        check('real-controlled-faults-cleanup-and-no-unearned-observation',all(r['passed'] for r in failures),failures)
        class WrongIdentity(StaticGraph):
            def inspect(self,request):
                response=super().inspect(request);response[2]+=1;return response
        class MissingEdge(StaticGraph):
            def inspect(self,request):
                response=super().inspect(request);return [130,6,*response[2:7],0]
        public=dict(round_id=601,nodes=2,start=0,target=1,budget=1,strategy=1,seed=7)
        bad=run_round(executor,WrongIdentity(2,[[0,1]]),out/'bad-environment-identity',public)
        check('bad-environment-charged-once-with-no-feedback-or-retry',bad['status']=='environment_failure' and bad['observations']==1 and bad['history']==[] and len(bad['charges'])==1)
        # A syntactically valid environment lie cannot be discovered from public
        # data by CCL. The independent hidden-world audit must retain the failure.
        missing=execute_episode(executor,out,'bad-environment-omission',dict(nodes=2,edges=[[0,1]]),public,environment=MissingEdge(2,[[0,1]]))
        check('hidden-world-audit-catches-omitted-edge',missing['status']=='environment_failure' and not missing['passed'] and not missing['grade']['environment_integrity_valid'])
        # Two distinct private graphs have identical first public input/action.
        other=execute_episode(executor,out,'isolation-other-world',dict(nodes=3,edges=[[0,1],[1,2]]),dict(round_id=1,nodes=3,start=0,target=2,budget=1,strategy=1,seed=7))
        first_path=out/'rounds'/sample['name']/'step-00/public-input.txt'
        other_path=out/'isolation-other-world/step-00/public-input.txt'
        a=[int(x) for x in first_path.read_text().splitlines()];b=[int(x) for x in other_path.read_text().splitlines()]
        a[3]=b[3]
        check('different-hidden-worlds-same-public-input-and-node-choice',a==b and original['steps'][0]['action']['value']==0 and other['passed'])
    else:
        # First call of the generator is deliberately AFTER source/artifact
        # freeze. Complete world metadata is only retained in host evidence.
        worlds=cases.heldout_worlds(config['world_seed'])
        instances=cases.evaluation_instances(worlds,config['permutation_seed'])
        if len(worlds)!=config['base_worlds'] or len(instances)!=config['logical_rounds']:
            raise RuntimeError('frozen scale differs from generator')
        records=[]
        for index,instance in enumerate(instances):
            public=dict(round_id=index+1001,nodes=instance['world']['nodes'],start=instance['start'],target=instance['target'],
                budget=instance['budget'],strategy=instance['strategy'],seed=instance['seed'])
            raw=wire.encode(wire.public_input(**public,history=[]))
            records.append(dict(index=index,public=public,initial_input_sha256=hashlib.sha256(raw).hexdigest(),private=instance))
        write_json(out/'holdout-manifest.json',dict(freeze_sha256=entry.sha(args.freeze),generator_sha256=manifest['experiments/active-observation/v1/cases.py'],
            world_seed=config['world_seed'],permutation_seed=config['permutation_seed'],worlds=worlds,instances=records,
            generated_after_freeze=True,used_for_debugging=False,cryptographically_blinded=False))
        for index,record in enumerate(records):
            instance=record['private']
            metadata={k:instance[k] for k in ['base_world','target_index','permutation','repeat','mapping']}
            row=execute_episode(executor,out/'rounds',f'{index:03}',instance['world'],record['public'],metadata)
            rounds.append(row)
            if not row['passed']:print('FAIL heldout '+row['name'],flush=True)
            if (index+1)%16==0:print(f'heldout rounds {index+1}/{len(records)}',flush=True)
        comparison=weighted_comparison(rounds);write_json(out/'strategy-comparison.json',comparison)
        check('heldout-rounds-conform-to-frozen-independent-rules',all(r['passed'] for r in rounds),dict(rounds=len(rounds)))
        check('paired-world-target-budget-units',comparison['base_worlds']==8 and comparison['units_per_strategy']==32)
    full=[r for r in rounds if r['public']['budget']==r['public']['nodes'] and r['grade']['truth_reachable']]
    check('full-budget-reachable-goals-all-proved',bool(full) and all(r['passed'] and r['status']=='proved' for r in full),dict(reachable=len(full)))
    check('not-all-unknown',any(r['status']=='proved' for r in rounds) and any(r['status']=='unknown' for r in rounds))
    check('zero-unfounded-positive-actions',all(r['grade']['unfounded_positive']==0 for r in rounds))
    accepted=json.loads((ROOT/'docs/evidence/bound-input/final-01/results.json').read_text('utf-8'))
    changed=[p for p,h in accepted['source_manifest'].items() if entry.sha(ROOT/p)!=h]
    check('accepted-core-entry-runtime-backend-inputs-unchanged',not changed,dict(changed=changed,rust_tests_rerun=False,carried_rust_tests=76))
    check('pinned-compiler-matches-accepted-core',entry.sha(compiler)==accepted['compiler_binary_sha256']['debug'])
    import playground_model
    check('eager-default-kept',inspect.signature(playground_model.native_emitter().lower).parameters['span_strategy'].default=='eager')
    historical=json.loads((ROOT/'docs/evidence/active-observation/historical-evidence-manifest.json').read_text('utf-8'))
    changed=[p for p,h in historical['files'].items() if entry.sha(ROOT/p)!=h]
    check('all-published-evidence-preserved',not changed,dict(files=len(historical['files']),changed=changed))
    check('frozen-source-identity-current',inputs()==manifest)
    report=dict(phase=args.phase,baseline=BASELINE,passed=all(r['passed'] for r in checks+commands+protocol+rounds+failures),
        source_manifest=manifest,configuration=config,checks=checks,commands=commands,protocol=protocol,rounds=rounds,controlled_failures=failures,
        metrics=summary(rounds),compilation=executor.compilation,artifacts=executor.artifact_record(),build_receipt=str(receipt),
        freeze_sha256=entry.sha(args.freeze) if args.freeze else None,heldouts_generated=args.phase=='final',
        resource_scope='Separate execution paths; sum steps/allocations/process wall; max execution array payload peaks; sum peaks separately named; raw buffers/host not array payload',
        timing_scope='process wall includes startup/frontend/input/runtime/output; round end-to-end additionally includes public files, both modes, host validation and environment; compilation and independent evaluation separate',
        runtime_or_language_changed=False,new_human_tests=0,learning=False,persistent_memory=False,incremental_invalidation=False,
        full_cognitive_runtime=False,efficiency_advantage_verified=False,architecture_superiority_claim=None,
        real_world_zero_hallucination_claim=False,d13_status='Recommended; not Accepted',eager_default_changed=False,
        environment=dict(platform=platform.platform(),python=platform.python_version()))
    write_json(out/'results.json',report)
    print(json.dumps(dict(passed=report['passed'],phase=args.phase,protocol_cases=len(protocol),rounds=len(rounds),
        metrics=report['metrics'],failures=[r.get('name') for r in checks+commands+protocol+rounds+failures if not r['passed']]),ensure_ascii=False),flush=True)
    return 0 if report['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
