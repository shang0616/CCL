"""Post-run independent audit. Not imported by production selection/update code."""
from pathlib import Path
import hashlib
import json
import math
import learning_reference as reference

def load(path):return json.loads(Path(path).read_text('utf-8'))
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def ints(path):return [int(v) for v in Path(path).read_text('utf-8').splitlines()]

def call(folder,record=None):
    folder=Path(folder);record=record or load(folder/'service.json');values=ints(folder/'input.txt')
    errors=[];grades={}
    if sha(folder/'input.txt')!=record['input_sha256']:errors.append('input changed')
    for mode in ['interpret','native']:
        r=record['executions'].get(mode)
        if r is None:errors.append(mode+' not executed');continue
        grades[mode]=reference.grade(values,r)
        if not grades[mode]['passed']:errors.append(mode+' disagrees with written learning rule')
        try:
            if load(folder/(mode+'.stdout.log'))!=r['payload']:errors.append(mode+' raw output differs from recorded payload')
        except (OSError,ValueError):errors.append(mode+' missing raw JSON')
    return dict(passed=not errors,errors=errors,grades=grades)

def observed(world,result,folder):
    # Accepted independent matrix-closure/proof audit is reused, not a new claim.
    import evaluator as old_reference
    return old_reference.grade_round(world,result,folder)

def settlement_facts(world,result,folder):
    """A failed observation can be eligible feedback; it is never success/unknown.

    The old observer oracle deliberately marks any failed round unsuccessful.
    Here we separately check the v0.2.1 documented settlement contract, using
    actual raw execution records. No production feedback projector is imported.
    """
    import evaluator as old_reference
    base=observed(world,result,folder);errors=[];terminal=None;detail=0
    if result['status'] in ('proved','unknown'):
        terminal=1 if result['status']=='proved' else 2 if result['reason']==2 else 3
        if not base['passed']:errors+=base['errors']
    elif result['status']=='runtime_failure':
        codes=['E_STEPS','E_QUOTA','E_ALLOC','E_OUTPUT','E_DEPTH']
        if not result['steps']:errors.append('no actual execution')
        else:
            last=result['steps'][-1]['executions'];faults=[(last.get(m,{}).get('payload') or {}).get('fault') or {} for m in ['interpret','native']]
            if any(f.get('code') not in codes for f in faults) or faults[0].get('code')!=faults[1].get('code'):
                errors.append('not a documented controlled observation Fault')
            else:terminal=4;detail=codes.index(faults[0]['code'])+1
            if result['steps'][-1].get('action'):errors.append('Fault execution triggered action')
    elif result['status']=='environment_failure':
        terminal=5;last=Path(folder)/f'step-{len(result["steps"])-1:02}'
        if not result['steps'][-1].get('action',{}).get('action')==1 or len(result['charges'])!=len(result['history'])+1:
            errors.append('environment failure without exactly one charged pending request')
        request=ints(last/'environment-request.txt');response_path=last/'environment-response.txt'
        if not response_path.exists():detail=1
        else:
            values=ints(response_path)
            if len(values)<8 or values[:2]!=[130,len(values)-2]:detail=3
            elif values[2:7]!=request[2:]:detail=2
            else:detail=4
    else:errors.append('protocol/incomplete observation is not eligible')
    if not base['resource_accounting_valid'] or not base['environment_integrity_valid']:errors.append('incomplete cleanup/accounting or false accepted observation')
    for number,step in enumerate(result['steps']):
        values=ints(Path(folder)/f'step-{number:02}/public-input.txt');payloads=[]
        for mode in ['interpret','native']:
            execution=step.get('executions',{}).get(mode)
            if not execution or execution.get('timed_out') or not execution.get('payload'):
                errors.append('missing execution');continue
            payload=execution['payload'];stats=payload.get('stats',{})
            if stats.get('live_buffers')!=0 or stats.get('live_bytes')!=0:errors.append('unclean observation')
            if load(Path(folder)/f'step-{number:02}'/(mode+'.stdout.log'))!=payload:errors.append('raw observation differs')
            if not payload.get('fault'):
                if not old_reference.grade_decision(values,payload,execution['exit_code'])['passed']:errors.append('invalid public-prefix decision')
            payloads.append(payload)
        fault_fields=lambda p:{k:(p.get('fault') or {}).get(k) for k in ['code','span','trace','input']}
        if len(payloads)!=2 or payloads[0]['output']!=payloads[1]['output'] or fault_fields(payloads[0])!=fault_fields(payloads[1]):
            errors.append('paired termination differs')
        if len(payloads)==2:
            for k in ['steps','allocation_attempts','allocations','freed_buffers','live_buffers','live_bytes','peak_bytes','explicit_copy_elements']:
                if payloads[0]['stats'][k]!=payloads[1]['stats'][k]:errors.append('paired resources differ')
    return dict(passed=not errors,errors=errors,terminal=terminal,detail=detail,observation_failed=terminal in (4,5),
        success=terminal==1 and not errors,normal_observer_grade=base)

def update_binding(root,folder,parent_state,selected,expected_feedback,task,expected_identity):
    """Independent source binding; does not call the production preflight/codec."""
    root=Path(root);folder=Path(folder);errors=[]
    def canonical(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode('utf-8')
    def fingerprint(v):return hashlib.sha256(canonical(v)).hexdigest()
    def encoded(v):return ''.join(str(i)+'\n' for i in v).encode('utf-8')
    try:
        q=parent_state[5]+1;p=load(folder/'pending.json');parent=root/f'commit-{q-1:03}.json';c=load(parent)
        actual_state=root/c['state'];identity=expected_identity
        if load(root/'identity.json')!=identity or c['identity_digest']!=fingerprint(identity):errors.append('freeze-bound chain identity differs')
        if sha(parent)!=p['parent'] or c['state_sha256']!=p['state_sha256'] or sha(actual_state)!=c['state_sha256'] or ints(actual_state)!=[310,13,*parent_state]:errors.append('actual committed parent differs')
        if p.get('schema')!='ccl.learning.pending.v2':errors.append('new pending source format required')
        if p.get('task_source')!='task.json' or load(folder/'task.json')!=task or p['task_digest']!=fingerprint(task) or sha(folder/'task.json')!=p['task_sha256']:errors.append('recorded task source differs')
        h=selected['header'];choice=[*h[3:7],h[7],h[8],selected['arm'],selected['reason']]
        expected_selected=dict(kind='result',**selected)
        if selected['state']!=parent_state or p['decision']!=choice or p.get('selection_source')!='selection.json' or load(folder/'selection.json')!=expected_selected or sha(folder/'selection.json')!=p['selection_sha256']:errors.append('verified SELECT differs from pending choice')
        for ref in p['selection_files']:
            path=(root/ref['path']).resolve()
            if not path.is_relative_to(root.resolve()) or sha(path)!=ref['sha256']:errors.append('SELECT source reference differs')
        source=root/'selections'/f'{q:03}'/'service.json'
        if source.relative_to(root).as_posix() not in {r['path'] for r in p['selection_files']} or load(source)['identity']!=identity['learner']:errors.append('SELECT learner source differs')
        actual=load(folder/'observer/round.json');receipt=load(folder/'terminal-receipt.json')
        if actual['program_identity']!=identity['observer'] or receipt['round_sha256']!=sha(folder/'observer/round.json'):errors.append('observation identity or receipt differs')
        public=actual['public']
        if public['strategy']!=selected['arm']:errors.append('actual observation strategy differs from verified SELECT')
        if public['round_id']!=10000*parent_state[3]+1000*parent_state[4]+q:errors.append('actual observation round identity differs from committed sequence')
        if all(k in task for k in ['world','start','target','budget','seed']) and (public['nodes']!=task['world']['nodes'] or any(public[k]!=task[k] for k in ['start','target','budget','seed'])):errors.append('actual task differs from recorded task source')
        if receipt['values']!=expected_feedback or (receipt['terminal'],receipt['detail'])!=tuple(expected_feedback[13:15]) or load(folder/'launch-receipt.json')!=receipt['launch'] or receipt['launch']['public']!=actual['public'] or receipt['launch']['program_identity']!=identity['observer'] or receipt['launch']['first_executions']!=actual['steps'][0]['executions']:errors.append('terminal feedback source differs')
        if ints(folder/'feedback.txt')!=[330,19,*expected_feedback]:errors.append('330 feedback differs from verified observation')
        apply_header=list(h);apply_header[1]=2
        expected=encoded([300,9,*apply_header,310,13,*parent_state,320,8,*choice,330,19,*expected_feedback,399,0])
        if (folder/'apply-input.txt').read_bytes()!=expected:errors.append('APPLY not bound to verified parent/SELECT/feedback')
        for attempt in sorted(p for p in folder.glob('apply-*') if p.is_dir()):
            path=attempt/'service.json'
            record=load(path)
            if (path.parent/'input.txt').read_bytes()!=expected or record['input_sha256']!=hashlib.sha256(expected).hexdigest() or record['identity']!=identity['learner']:errors.append('APPLY attempt input/digest/identity differs from real sources')
            raw_wall=0
            for mode in ['interpret','native']:
                execution=record['executions'][mode];payload=execution['payload'];stats=payload['stats']
                if load(attempt/(mode+'.stdout.log'))!=payload or any(not isinstance(stats.get(k),int) or stats[k]<0 for k in ['steps','allocations','live_buffers','live_bytes','peak_bytes','allocation_attempts','freed_buffers','explicit_copy_elements']):errors.append('APPLY raw execution/cost record incomplete')
                meta=load(attempt/(mode+'.command.json'))
                if any(meta[k]!=execution[k] for k in ['command','exit_code','timed_out','wall_ms']):errors.append('APPLY command cost source differs')
                raw_wall+=meta['wall_ms']
            if not math.isfinite(record['wall_ms']) or record['wall_ms']<raw_wall:errors.append('APPLY wall cost inconsistent with raw processes')
    except (OSError,ValueError,KeyError,TypeError,AttributeError) as e:errors.append('incomplete binding source: '+str(e))
    return dict(passed=not errors,errors=errors)

def training_chain(root,tasks,result):
    root=Path(root);errors=[];checks=[];attempts={1:0,2:0,3:0};rewards={1:0,2:0,3:0}
    initial=call(root/'initial-validation')
    if not initial['passed']:errors.append('initial validation')
    state=load(root/'initial-validation/service.json')['parsed']['interpret']['state']
    for row in result['rows']:
        q=row['q']
        if not row['committed']:errors.append(f'q{q} not committed');continue
        folder=root/'transactions'/f'{q:03}';task=tasks[q-1]
        select=call(root/'selections'/f'{q:03}')
        if not select['passed']:errors.append(f'q{q} SELECT')
        selected=reference.parse(ints(root/'selections'/f'{q:03}'/'input.txt'))
        if selected['state']!=state:errors.append(f'q{q} wrong parent state')
        arm=selected['arm'];attempts[arm]+=1
        actual=load(folder/'observer/round.json');grade=settlement_facts(task['world'],actual,folder/'observer')
        if not grade['passed']:errors.append(f'q{q} observation: {grade["errors"]}')
        p=actual['public']
        wanted_public=dict(round_id=10000*result['rep']+1000*result['enabled']+q,nodes=task['world']['nodes'],
            start=task['start'],target=task['target'],budget=task['budget'],strategy=arm,seed=task['seed'])
        if p!=wanted_public:errors.append(f'q{q} task or policy input changed')
        terminal=grade['terminal']
        expected_feedback=[*state[1:5],q,state[5],arm,p['round_id'],1,p['nodes'],p['budget'],len(actual['charges']),len(actual['history']),terminal,grade['detail'],int(terminal==1),1,1,1]
        actual_feedback=ints(folder/'feedback.txt')
        if actual_feedback!=[330,19,*expected_feedback]:errors.append(f'q{q} feedback is not the actual selected-arm result')
        receipt=load(folder/'terminal-receipt.json')
        if receipt['round_sha256']!=sha(folder/'observer/round.json'):errors.append(f'q{q} changed observation receipt')
        binding=update_binding(root,folder,state,selected,expected_feedback,task,result['identity'])
        if not binding['passed']:errors.append(f'q{q} APPLY source binding: {binding["errors"]}')
        apply_files=sorted(folder.glob('apply-*/service.json'))
        for path in apply_files:
            g=call(path.parent)
            if not g['passed']:errors.append(f'q{q} UPDATE attempt {path.parent.name}')
            if sha(path.parent/'input.txt')!=sha(folder/'apply-input.txt'):errors.append(f'q{q} replay input changed')
        expected=reference.parse(ints(folder/'apply-input.txt'))
        state=expected['state'];rewards[arm]+=expected['reward']
        if state!=row['state']:errors.append(f'q{q} committed state differs from independent update')
        checks.append(dict(q=q,arm=arm,reward=expected['reward'],observation=grade,select=select,binding=binding,
            state_sha256=hashlib.sha256(json.dumps(state).encode()).hexdigest()))
    if state!=result['final_state']:errors.append('final state mismatch')
    if not result['complete'] or len(checks)!=48:errors.append('prescribed training endpoint not reached')
    return dict(passed=not errors,errors=errors,trials=checks,actual_attempts_by_policy=attempts,actual_rewards_by_policy=rewards)

def evaluation(world,row,folder):
    folder=Path(folder);errors=[];call_grade=None;obs_grade=None
    if not row['started']:return dict(passed=False,errors=['planned but never started'],missing=True,failed=False)
    if row['selector'] is not None:
        call_grade=call(folder/'select',row['selector'])
        if not call_grade['passed']:errors.append('SELECT failure in started denominator')
    if row['observation'] is None:errors.append('no observation result after started trial')
    else:
        obs_grade=observed(world,row['observation'],folder/'observer')
        if not obs_grade['passed']:errors+=obs_grade['errors']
    completed=row['status'] in ('proved','unknown') and not errors
    return dict(passed=not errors,errors=errors,missing=False,failed=not completed,completed=completed,
        success=completed and row['status']=='proved',selection=call_grade,observation=obs_grade)

def observer_trace(result):
    trace=[]
    for step in result['steps']:
        outputs={}
        for mode,e in step['executions'].items():
            out=list(e['payload']['output'])
            if len(out)>3 and out[0]=='200':out[3]='<round-id>'
            stats=e['payload']['stats']
            outputs[mode]=dict(output=out,stats={k:stats[k] for k in ['steps','allocation_attempts','allocations','freed_buffers','live_buffers','live_bytes','peak_bytes','explicit_copy_elements']},fault=e['payload'].get('fault'))
        feedback=step.get('feedback')
        trace.append(dict(executions=outputs,feedback=feedback[1:] if feedback else None))
    return dict(status=result['status'],reason=result['reason'],observations=result['observations'],trace=trace)
