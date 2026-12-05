"""Production coordinator: bind public history, validate actions, charge, inspect.

No independent evaluator or strategy chooser is imported. Hidden edges are
accessible only to the supplied environment, never serialized into CCL input.
"""
from pathlib import Path
import hashlib
import time
import wire
from executor import write_json

DEFAULT=dict(step_limit=20000000,quota_bytes=16777216,output_bytes=65536,depth=64,
    process_timeout_seconds=20,round_timeout_seconds=120)
FIELDS=['steps','allocation_attempts','allocations','freed_buffers','live_buffers','live_bytes','peak_bytes','explicit_copy_elements']


def account():
    return dict(steps=0,allocation_attempts=0,allocations=0,freed_buffers=0,explicit_copy_elements=0,
        array_peak_bytes=0,execution_peaks_sum_bytes=0,process_wall_ms=0,runs=0,native_runtime_ns=0,
        history_input_bytes=0,stats_complete=True,cleaned=True)


def absorb(total,result,input_bytes):
    total['runs']+=1;total['process_wall_ms']+=result.get('wall_ms',0)
    total['history_input_bytes']+=input_bytes
    p=result.get('payload')
    stats=p.get('stats') if isinstance(p,dict) else None
    if not isinstance(stats,dict) or any(not isinstance(stats.get(k),int) or isinstance(stats.get(k),bool) or stats[k]<0 for k in FIELDS):
        total['stats_complete']=False;return False
    for key in ['steps','allocation_attempts','allocations','freed_buffers','explicit_copy_elements']:total[key]+=stats[key]
    total['array_peak_bytes']=max(total['array_peak_bytes'],stats['peak_bytes'])
    total['execution_peaks_sum_bytes']+=stats['peak_bytes']
    total['cleaned']=total['cleaned'] and stats['live_buffers']==stats['live_bytes']==0
    total['native_runtime_ns']+=p.get('kernel_ns',0)
    return True


def public_state(start,target,history):
    bases={}
    observed=set()
    for feedback in history:
        node=feedback[5];observed.add(node)
        for i in range(feedback[8]):
            end,identity,version=feedback[9+3*i:12+3*i]
            bases[identity]=(node,end,version)
    reached={start}
    while True:
        expanded=reached|{end for node,end,_ in bases.values() if node in reached}
        if expanded==reached:break
        reached=expanded
    has_proof=any(node in reached and end==target for node,end,_ in bases.values())
    return bases,reached-observed,has_proof


def validate_action(action,public,history,used):
    if action['kind']!='action':raise ValueError('CCL input protocol error')
    rid,n,start,target,budget,strategy,seed=(public[k] for k in ['round_id','nodes','start','target','budget','strategy','seed'])
    k=len(history);body=action['body']
    if body[:4]!=[1,rid,k,k]:raise ValueError('action identity')
    current=history[-1][7] if history else seed
    bases,frontier,has_proof=public_state(start,target,history)
    if action['action']==1:
        if has_proof or not frontier or used>=budget or action['value'] not in frontier:raise ValueError('illegal observation')
        expected=wire.advance(current) if strategy==3 else current
        if action['rng']!=expected:raise ValueError('random transition')
    elif action['action']==2:
        if action['rng']!=current:raise ValueError('proof changed random state')
        cursor=start
        for identity,version in action['refs']:
            if identity not in bases:raise ValueError('unobserved proof')
            a,b,v=bases[identity]
            if v!=version or a!=cursor:raise ValueError('invalid proof')
            cursor=b
        if cursor!=target or not has_proof:raise ValueError('wrong proof endpoint')
    else:
        expected=1 if not frontier else 2 if used>=budget else None
        if has_proof or expected is None or action['value']!=expected or action['rng']!=current:raise ValueError('illegal unknown stop')


def accept_response(response,request,nodes,next_id):
    if len(response)<8 or response[:2]!=[130,len(response)-2] or response[2:7]!=request[2:]:raise ValueError('environment identity/frame')
    degree=response[7];neighbors=response[8:]
    if not isinstance(degree,int) or not 0<=degree<=nodes or len(neighbors)!=degree or neighbors!=sorted(set(neighbors)) or any(not isinstance(v,int) or not 0<=v<nodes for v in neighbors) or next_id+degree>64:
        raise ValueError('environment incomplete/invalid adjacency')
    return neighbors


def run_round(executor,environment,folder,public,config=None,flags=()):
    config=dict(DEFAULT if config is None else config)
    folder=Path(folder);folder.mkdir(parents=True,exist_ok=False)
    started=time.perf_counter()
    history,steps,charges=[],[],[]
    used=0;edge_count=0;status=None;reason=None
    ledgers={mode:account() for mode in ['interpret','native']}
    while status is None:
        if time.perf_counter()-started>config['round_timeout_seconds']:
            status,reason='runtime_failure','round timeout';break
        number=len(history)
        directory=folder/f'step-{number:02}';directory.mkdir()
        values=wire.public_input(**public,history=history)
        raw=wire.encode(values);input_path=directory/'public-input.txt';input_path.write_bytes(raw)
        row=dict(decision=number,input_sha256=hashlib.sha256(raw).hexdigest(),input_bytes=len(raw),used_before=used,
            remaining_steps={m:config['step_limit']-ledgers[m]['steps'] for m in ledgers},executions={})
        try:
            for mode in ['interpret','native']:
                remaining_time=config['round_timeout_seconds']-(time.perf_counter()-started)
                if remaining_time<=0:
                    status,reason='runtime_failure','round timeout';break
                execution_config=dict(config,process_timeout_seconds=min(config['process_timeout_seconds'],remaining_time))
                r=executor.execute(mode,input_path,directory,max(0,row['remaining_steps'][mode]),execution_config,flags)
                row['executions'][mode]=r
                complete=absorb(ledgers[mode],r,len(raw))
                if not complete or r.get('timed_out') or r.get('exit_code')!=0 or r['payload'].get('fault') or not ledgers[mode]['cleaned']:
                    status,reason='runtime_failure','Fault, process failure, or missing statistics'
            if time.perf_counter()-started>=config['round_timeout_seconds']:
                status,reason='runtime_failure','round timeout'
            if status is None:
                actions={m:wire.decode_action(row['executions'][m]['payload']['output']) for m in ledgers}
                for action in actions.values():validate_action(action,public,history,used)
                if actions['interpret']!=actions['native']:raise ValueError('paired action mismatch')
                # Extra consistency check for this deterministic CCL program;
                # budgets and totals remain separate even if equal here.
                row['resource_equal']=all(row['executions']['interpret']['payload']['stats'][k]==row['executions']['native']['payload']['stats'][k] for k in FIELDS)
                if not row['resource_equal']:raise ValueError('paired resource semantics mismatch')
                action=actions['interpret'];row['action']=action
                if action['action']==1:
                    used+=1
                    charge=dict(request=number+1,used_after=used,accepted_feedback=False)
                    charges.append(charge)
                    request=wire.frame(120,[public['round_id'],number+1,number,number,action['value']])
                    (directory/'environment-request.txt').write_bytes(wire.encode(request))
                    try:
                        response=environment.inspect(request)
                        (directory/'environment-response.txt').write_bytes(wire.encode(response))
                        neighbors=accept_response(response,request,public['nodes'],edge_count)
                        feedback=[public['round_id'],number+1,number,number,number+1,action['value'],used,action['rng'],len(neighbors)]
                        for target in neighbors:
                            feedback += [target,edge_count,1];edge_count+=1
                        history.append(feedback);charge['accepted_feedback']=True
                        row['feedback']=feedback
                    except (ValueError,OSError,RuntimeError) as error:
                        status,reason='environment_failure',str(error)
                elif action['action']==2:
                    status,reason='proved',None
                else:
                    status,reason='unknown',action['value']
        except (ValueError,KeyError,TypeError,IndexError) as error:
            status,reason='protocol_failure',str(error)
        except (OSError,RuntimeError) as error:
            status,reason='runtime_failure',str(error)
        row.update(used_after=used,status=status,reason=reason)
        write_json(directory/'step.json',row);steps.append(row)
    result=dict(public=public,config=config,status=status,reason=reason,observations=used,history=history,
        charges=charges,resources=ledgers,decisions=len(steps),end_to_end_ms=(time.perf_counter()-started)*1000,
        timing_scope='paired run includes input files, both process executions, validation and environment; excludes batch build',
        program_identity=executor.identity,steps=steps)
    write_json(folder/'round.json',result)
    return result
