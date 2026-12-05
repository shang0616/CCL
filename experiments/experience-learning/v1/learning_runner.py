"""Production coordination. No independent oracle imported and no policy/reward calculation."""
from pathlib import Path
import json
import math
import time
import learning_wire as w
from learning_store import sha,save,read,JournalError,Interrupted
from executor import write_json
from coordinator import account,absorb,FIELDS,run_round,DEFAULT
from environment import StaticGraph
from native_functions_probe import equal

def service(executor,values,folder,ledger=None,flags=(),timeout=40,limits=None,budget=1000000):
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=False)
    ledger=ledger if ledger is not None else {m:account() for m in ['interpret','native']}
    if any(not a['stats_complete'] for a in ledger.values()):raise JournalError('remaining resource budget unknown')
    raw=w.encode(values);path=folder/'input.txt';path.write_bytes(raw)
    began=time.perf_counter();executions={};parsed={};passed=True;why=None
    for mode in ['interpret','native']:
        try:
            remaining_time=timeout-(time.perf_counter()-began)
            if remaining_time<=0:raise RuntimeError('service deadline')
            config=dict(DEFAULT,**(limits or {}));config['process_timeout_seconds']=min(20,remaining_time)
            result=executor.execute(mode,path,folder,max(0,budget-ledger[mode]['steps']),config,flags)
            executions[mode]=result
            complete=absorb(ledger[mode],result,len(raw))
            if not complete or not ledger[mode]['cleaned'] or result['exit_code']!=0 or result['timed_out'] or result['payload'].get('fault'):
                passed=False;why='process/Fault/statistics failure';continue
            parsed[mode]=w.decode(result['payload']['output'])
            if parsed[mode]['kind']!='result':passed=False;why='application rejection'
        except (OSError,RuntimeError,ValueError,KeyError,TypeError) as error:
            ledger[mode]['stats_complete']=False
            passed=False;why=str(error)
    comparisons={}
    if len(parsed)==2:
        passed=passed and parsed['interpret']==parsed['native']
    else:passed=False
    if len(executions)==2 and all(isinstance(e.get('payload'),dict) and isinstance(e['payload'].get('stats'),dict) for e in executions.values()):
        comparisons=equal(executions['native']['payload'],executions['interpret']['payload'],executions['native']['exit_code'],executions['interpret']['exit_code'])
        passed=passed and all(comparisons.values())
    elapsed=(time.perf_counter()-began)*1000
    if elapsed>timeout*1000:passed=False;why='service deadline'
    result=dict(passed=passed,reason=why,input_sha256=sha(path),executions=executions,parsed=parsed,
        comparisons=comparisons,ledger=ledger,wall_ms=elapsed,identity=executor.identity,configured_steps=budget,limits_override=limits,flags=list(flags))
    write_json(folder/'service.json',result)
    return result

def response(record):
    if not record['passed']:raise JournalError(record['reason'] or 'paired execution failed')
    return record['parsed']['interpret']

def observation(executor,world,public,folder,timeout=120,flags=(),environment=None):
    # The actual old CCL program selects every node. Hidden truth is never
    # consulted to produce reward or feedback; independent audit happens later.
    return run_round(executor,environment or StaticGraph(world['nodes'],world['edges']),folder,public,dict(DEFAULT,round_timeout_seconds=timeout),flags)

def feedback(state,selected,public,result,folder):
    """Project ONLY actual attributable termination into the published 330 schema."""
    actual=result['public']
    if actual['strategy']!=selected['arm']:
        raise JournalError('actual observation strategy differs from SELECT arm')
    q=state[5]+1
    if actual['round_id']!=10000*state[3]+1000*state[4]+q:
        raise JournalError('actual observation round identity differs from learning sequence')
    if public!=actual:
        raise JournalError('projected public differs from actual observation')
    if not result['steps'] or any(not l['stats_complete'] or not l['cleaned'] for l in result['resources'].values()):
        raise JournalError('observation incomplete; cannot settle')
    for step in result['steps']:
        executions=step.get('executions',{})
        if len(executions)!=2 or any(not isinstance(e.get('payload'),dict) or e.get('timed_out') for e in executions.values()):raise JournalError('observation pair incomplete')
        n,i=executions['native'],executions['interpret']
        if not all(equal(n['payload'],i['payload'],n['exit_code'],i['exit_code']).values()):raise JournalError('observation pair contradiction')
    detail=0
    if result['status']=='proved':terminal=1
    elif result['status']=='unknown':terminal=2 if result['reason']==2 else 3
    elif result['status']=='runtime_failure':
        fault=result['steps'][-1]['executions']['interpret']['payload'].get('fault') or {}
        codes=['E_STEPS','E_QUOTA','E_ALLOC','E_OUTPUT','E_DEPTH']
        if fault.get('code') not in codes:raise JournalError('observation failure not eligible')
        terminal=4;detail=codes.index(fault['code'])+1
    elif result['status']=='environment_failure':
        terminal=5;last=Path(folder)/f'step-{len(result["steps"])-1:02}'
        p=last/'environment-response.txt'
        if not p.exists():detail=1
        else:
            values=[int(v) for v in p.read_text('utf-8').splitlines()]
            request=[int(v) for v in (last/'environment-request.txt').read_text('utf-8').splitlines()]
            if len(values)<8 or values[:2]!=[130,len(values)-2]:detail=3
            elif values[2:7]!=request[2:]:detail=2
            else:detail=4
    else:raise JournalError('observation protocol/integrity failure; cannot settle')
    values=[*state[1:5],q,state[5],selected['arm'],public['round_id'],1,public['nodes'],public['budget'],
        result['observations'],len(result['history']),terminal,detail,int(terminal==1),1,1,1]
    receipt=dict(launch=dict(program_identity=executor_identity(result),first_executions=result['steps'][0]['executions'],
        public=public),round_sha256=sha(Path(folder)/'round.json'),terminal=terminal,detail=detail,
        raw_round=str(Path(folder)/'round.json'),values=values,source='actual accepted observation chain; no hidden truth/other policy outcomes')
    return values,receipt

def executor_identity(result):return result['program_identity']

def pending_input(journal,folder):
    folder=Path(folder);current,pending,selected,task=journal.pending_sources(folder)
    if not (folder/'start-intent.json').is_file():raise JournalError('missing observation launch intent')
    result=read(folder/'observer/round.json');receipt=read(folder/'terminal-receipt.json')
    if result['program_identity']!=journal.identity['observer']:raise JournalError('observation program identity mismatch')
    projected,expected_receipt=feedback(current['state'],selected,result['public'],result,folder/'observer')
    if receipt!=expected_receipt or read(folder/'launch-receipt.json')!=receipt['launch']:raise JournalError('terminal receipt differs from actual observation source')
    raw_feedback=w.encode(w.frame(330,projected))
    if (folder/'feedback.txt').read_bytes()!=raw_feedback:raise JournalError('feedback differs from terminal receipt or actual observation')
    if all(k in task for k in ['world','start','target','budget','seed']):
        public=result['public']
        if public['nodes']!=task['world']['nodes'] or any(public[k]!=task[k] for k in ['start','target','budget','seed']):raise JournalError('observed task differs from recorded task source')
    raw=(folder/'apply-input.txt').read_bytes()
    values=[int(v) for v in raw.decode('utf-8').splitlines()]
    if len(values)!=59:raise JournalError('APPLY input frame size mismatch')
    if values[13:26]!=current['state']:raise JournalError('APPLY parent state mismatch')
    if values[28:36]!=pending['decision']:raise JournalError('APPLY choice mismatch')
    if values[38:57]!=projected:raise JournalError('APPLY feedback mismatch')
    expected=w.encode(w.request(current['state'],2,1,pending['decision'],projected))
    if raw!=expected:raise JournalError('APPLY canonical bytes mismatch')
    return values,pending,raw

def _apply_pending(executor,journal,folder,crash=None,flags=()):
    journal.require_writer();journal.current()
    if executor.identity!=journal.identity['learner']:raise JournalError('APPLY executor learner identity mismatch')
    values,pending,raw=pending_input(journal,folder)
    if time.time_ns()>pending['deadline_ns']:raise JournalError('original trial deadline expired')
    attempts=sorted(folder.glob('apply-*'))
    attempts=[p for p in attempts if p.is_dir()]
    if len(attempts)>=3:raise JournalError('replay limit')
    ledgers={m:account() for m in ['interpret','native']};spent_ms=0
    for attempt in attempts:
        file=attempt/'service.json'
        if not file.exists():raise JournalError('interrupted execution cost unknown; no budget reset')
        old=read(file)
        if (attempt/'input.txt').read_bytes()!=raw or old['input_sha256']!=sha(folder/'apply-input.txt'):raise JournalError('previous attempt input or digest mismatch')
        if old['identity']!=journal.identity['learner']:raise JournalError('previous attempt learner identity mismatch')
        if not isinstance(old['wall_ms'],(int,float)) or not math.isfinite(old['wall_ms']) or old['wall_ms']<0:raise JournalError('previous attempt wall cost invalid')
        raw_wall=0
        for mode in ledgers:
            if mode not in old['executions']:raise JournalError('replay cost unknown')
            executed=old['executions'][mode]
            if read(attempt/(mode+'.stdout.log'))!=executed.get('payload'):raise JournalError('previous attempt raw output mismatch')
            meta=read(attempt/(mode+'.command.json'))
            if any(meta[k]!=executed[k] for k in ['command','exit_code','timed_out','wall_ms']):raise JournalError('previous attempt command cost record mismatch')
            if not isinstance(meta['wall_ms'],(int,float)) or not math.isfinite(meta['wall_ms']) or meta['wall_ms']<0:raise JournalError('previous attempt process cost invalid')
            raw_wall+=meta['wall_ms']
            if mode not in old['executions'] or not absorb(ledgers[mode],old['executions'][mode],len(raw)):raise JournalError('replay cost unknown')
        if old['wall_ms']<raw_wall:raise JournalError('previous attempt wall cost inconsistent')
        spent_ms+=old['wall_ms']
    if any(l['steps']>=1000000 for l in ledgers.values()):raise JournalError('original update step budget exhausted')
    remaining=min(40-spent_ms/1000,(pending['deadline_ns']-time.time_ns())/1e9)
    if remaining<=0:raise JournalError('original update time exhausted')
    record=service(executor,values,folder/f'apply-{len(attempts):02}',ledgers,flags=flags,timeout=remaining)
    candidate=response(record)
    if pending_input(journal,folder)[2]!=raw:raise JournalError('APPLY sources changed during execution')
    expected=w.header(journal.current()['state'],2,1)
    if candidate['header']!=expected or candidate['arm']!=pending['decision'][6]:raise JournalError('update identity mismatch')
    return journal.commit(folder,candidate,record,crash)

def apply_pending(executor,journal,folder,crash=None,flags=()):
    folder=Path(folder)
    try:return _apply_pending(executor,journal,folder,crash,flags)
    except Interrupted:raise
    except (OSError,RuntimeError,ValueError,KeyError,TypeError,AttributeError) as error:
        journal.reject('APPLY preflight/execution',error,folder)
        if isinstance(error,JournalError):raise
        raise JournalError('invalid pending recovery source: '+str(error)) from error
