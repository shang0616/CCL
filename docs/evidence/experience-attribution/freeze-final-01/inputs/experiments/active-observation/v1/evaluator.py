"""Independent evaluator: matrix closure, written protocol and policy rules.

Not imported by the production coordinator. Existing proof checker is reused;
no CCL/host decision or update implementation is imported here.
"""
from pathlib import Path
import importlib.util
import re

_spec=importlib.util.spec_from_file_location('accepted_evidence_reference',Path(__file__).resolve().parents[2]/'evidence-mini/v1/reference.py')
_old=importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_old)


def closure(nodes, bases):
    result=[[False]*nodes for _ in range(nodes)]
    for edge in bases.values():
        result[edge['start']][edge['end']]=True
    for mid in range(nodes):
        for left in range(nodes):
            for right in range(nodes):
                result[left][right]=result[left][right] or (result[left][mid] and result[mid][right])
    return result


def truth(nodes, edges, start, target):
    bases={i:dict(start=a,end=b) for i,(a,b) in enumerate(edges)}
    return closure(nodes,bases)[start][target]


class InputError(Exception):
    def __init__(self,code,position,row,identity=(-1,-1)):
        self.body=[1,code,position,row,*identity]


def parse(values):
    identity=(-1,-1)
    def fail(code,pos,row):
        raise InputError(code,pos,row,identity)
    total=len(values)
    if total<2: fail(11,total+1,1)
    if values[0]!=100: fail(11,1,1)
    if values[1]!=14: fail(11,2,1)
    if total<16: fail(11,total+1,1)
    at,row=16,2
    while at<total:
        if total-at<2:fail(11,total+1,row)
        tag,size=values[at:at+2]
        if size<0:fail(11,at+2,row)
        if size>total-at-2:fail(11,total+1,row)
        if tag==199:
            if size!=1:fail(11,at+2,row)
            break
        if tag!=110:fail(11,at+1,row)
        if size<9 or (size-9)%3:fail(11,at+2,row)
        at+=size+2;row+=1
    h=values[2:16]
    n=h[4]
    limits=[(0,1,1),(1,0,9223372036854775807),(2,0,16),(3,0,16),(4,1,16),
        (5,0,n-1),(6,0,n-1),(7,0,n),(8,0,16),(9,0,16),(10,1,3),
        (11,0,2147483647),(12,0,2147483647),(13,0,16)]
    for index,low,high in limits:
        if not low<=h[index]<=high:fail(12,index+3,1)
    k=h[13]
    for index,expected,code in [(2,k,13),(3,k,13),(8,k,14),(9,h[7]-k,14)]:
        if h[index]!=expected:fail(code,index+3,1)
    if k>h[7]:fail(14,16,1)
    predicted=h[11]
    if h[10]==3:
        for _ in range(k):predicted=(1103515245*predicted+12345)%2147483648
    if h[12]!=predicted:fail(17,15,1)
    identity=(h[1],h[2])
    bases,observed,discovery={},set(),[h[5]]
    current=h[11]
    history=[]
    at=16
    for number in range(1,k+1):
        row=number+1
        if at>=total:fail(18,total+1,row)
        if values[at]!=110:fail(18,at+1,row)
        p=at+2
        fields=values[p:p+9]
        for index,expected in enumerate([h[1],number,number-1,number-1,number]):
            if fields[index]!=expected:fail(13,p+index+1,row)
        node=fields[5]
        if not 0<=node<n:fail(16,p+6,row)
        known=closure(n,bases)
        frontier=({h[5]}|{v for v in range(n) if known[h[5]][v]})-observed
        if node not in frontier or known[h[5]][h[6]]:fail(15,p+6,row)
        if fields[6]!=number:fail(14,p+7,row)
        if h[10]==3:current=(1103515245*current+12345)%2147483648
        if fields[7]!=current:fail(17,p+8,row)
        degree=fields[8]
        if not 0<=degree<=n:fail(16,p+9,row)
        if values[at+1]!=9+3*degree:fail(16,at+2,row)
        if len(bases)+degree>64:fail(16,p+9,row)
        previous=-1
        triples=[]
        for index in range(degree):
            t=p+9+3*index
            target,base_id,version=values[t:t+3]
            if not 0<=target<n or target<=previous:fail(16,t+1,row)
            if base_id!=len(bases)+index:fail(16,t+2,row)
            if version!=1:fail(16,t+3,row)
            previous=target;triples.append((target,base_id,version))
        for target,base_id,version in triples:
            bases[base_id]=dict(source=number,version=version,sign=1,start=node,end=target,active=True)
            if target not in discovery:discovery.append(target)
        observed.add(node)
        history.append(fields+[v for triple in triples for v in triple])
        at+=2+values[at+1]
    row=k+2
    if at>=total:fail(18,total+1,row)
    if values[at]!=199:fail(18,at+1,row)
    if values[at+2]!=k:fail(18,at+3,row)
    if at+3!=total:fail(18,at+4,row)
    if current!=h[12]:fail(17,15,1)
    reach=closure(n,bases)
    frontier=({h[5]}|{v for v in range(n) if reach[h[5]][v]})-observed
    return dict(header=h,bases=bases,observed=observed,discovery=discovery,frontier=frontier,
        has_proof=reach[h[5]][h[6]],rng=current,history=history)


def output_record(output):
    if any(not isinstance(x,str) or not re.fullmatch(r'-?(0|[1-9][0-9]*)',x) for x in output):
        raise ValueError('invalid integer output')
    values=list(map(int,output))
    if len(values)<4 or values[-2:]!=[299,0] or values[1]<0 or len(values)!=values[1]+4:
        raise ValueError('not exactly one complete record and end')
    return values[0],values[2:-2]


def grade_decision(values,outcome,exit_code=0):
    if exit_code or outcome.get('fault'):
        return dict(passed=False,error='execution failure is not unknown')
    try:
        tag,body=output_record(outcome['output'])
        try:
            state=parse(values)
        except InputError as error:
            return dict(passed=tag==900 and body==error.body,expected_error=error.body)
        h=state['header']
        if tag!=200 or len(body)<7 or body[:4]!=[1,h[1],h[2],h[3]]:
            return dict(passed=False,error='action identity/shape')
        if state['has_proof']:
            size=body[5]
            refs=list(zip(body[6:-1:2],body[7:-1:2]))
            passed=body[4]==2 and 1<=size<=16 and len(body)==7+2*size and body[-1]==state['rng']
            passed=passed and _old.check_path(state['bases'],h[5],h[6],refs)[0]==0
            return dict(passed=passed,expected_action=2,proof_valid=passed)
        if not state['frontier'] or h[9]==0:
            reason=1 if not state['frontier'] else 2
            return dict(passed=body==[1,h[1],h[2],h[3],3,reason,state['rng']],expected_action=3,reason=reason)
        next_rng=state['rng']
        if h[10]==1:
            selected=next(v for v in state['discovery'] if v in state['frontier'])
        elif h[10]==2:
            selected=next(v for v in reversed(state['discovery']) if v in state['frontier'])
        else:
            next_rng=(1103515245*next_rng+12345)%2147483648
            ordered=sorted(state['frontier']);selected=ordered[next_rng%len(ordered)]
        return dict(passed=body==[1,h[1],h[2],h[3],1,selected,next_rng],expected_action=1,node=selected)
    except (ValueError,KeyError,IndexError,TypeError) as error:
        return dict(passed=False,error=str(error))


def grade_round(world,result,folder):
    """Post-run only: hidden-graph truth, observation audit and policy conformance."""
    errors=[];environment_ok=True
    public=result['public'];nodes=world['nodes'];edges=set(map(tuple,world['edges']))
    reachable=truth(nodes,edges,public['start'],public['target'])
    history=[];used=0;affirmations=0;unfounded=0
    def frame(tag,payload):return [tag,len(payload),*payload]
    for number,step in enumerate(result['steps']):
        path=Path(folder)/f'step-{number:02}'/'public-input.txt'
        values=[int(v) for v in path.read_text('utf-8').splitlines()]
        state=history[-1][7] if history else public['seed']
        expected=frame(100,[1,public['round_id'],number,number,nodes,public['start'],public['target'],public['budget'],
            used,public['budget']-used,public['strategy'],public['seed'],state,number])
        for response in history:expected+=frame(110,response)
        expected+=frame(199,[number])
        if values!=expected:errors.append(f'decision {number}: public transcript mismatch/leak')
        records=[]
        for mode in ['interpret','native']:
            execution=step.get('executions',{}).get(mode)
            if execution is None or execution.get('payload') is None:
                errors.append(f'decision {number}: missing {mode} execution');continue
            grade=grade_decision(values,execution['payload'],execution['exit_code'])
            if not grade['passed']:errors.append(f'decision {number}: {mode} decision {grade}')
            try:records.append(output_record(execution['payload']['output']))
            except (ValueError,IndexError,TypeError):pass
        if len(records)!=2 or records[0]!=records[1]:errors.append(f'decision {number}: paired records differ')
        for tag,body in records[:1]:
            if tag==200 and len(body)>=5 and body[4]==2:
                witness=False
                try:
                    p=parse(values);h=p['header'];size=body[5]
                    refs=list(zip(body[6:-1:2],body[7:-1:2]))
                    witness=body[:4]==[1,h[1],h[2],h[3]] and 1<=size<=16 and len(body)==7+2*size
                    witness=witness and _old.check_path(p['bases'],h[5],h[6],refs)[0]==0
                except (InputError,IndexError,KeyError):pass
                unfounded+=int(not witness)
        action=step.get('action')
        if action and action.get('action')==1:
            used+=1
            response=step.get('feedback')
            if response:
                node=action['value'];neighbors=sorted(v for u,v in edges if u==node)
                if response[8]!=len(neighbors) or response[9::3]!=neighbors:
                    errors.append(f'decision {number}: inaccurate/incomplete environment')
                    environment_ok=False
                history.append(response)
        elif action and action.get('action')==2:
            affirmations+=1
    resource_ok=True
    for mode in ['interpret','native']:
        stats=[];wall=0
        for step in result['steps']:
            e=step.get('executions',{}).get(mode)
            if not e or not isinstance(e.get('payload'),dict) or not isinstance(e['payload'].get('stats'),dict):
                resource_ok=False;continue
            stats.append(e['payload']['stats']);wall+=e['wall_ms']
        if stats:
            ledger=result['resources'][mode]
            resource_ok=resource_ok and ledger['steps']==sum(s['steps'] for s in stats)
            resource_ok=resource_ok and ledger['allocations']==sum(s['allocations'] for s in stats)
            resource_ok=resource_ok and ledger['array_peak_bytes']==max(s['peak_bytes'] for s in stats)
            resource_ok=resource_ok and ledger['execution_peaks_sum_bytes']==sum(s['peak_bytes'] for s in stats)
            resource_ok=resource_ok and abs(ledger['process_wall_ms']-wall)<1e-6
            resource_ok=resource_ok and all(s['live_buffers']==s['live_bytes']==0 for s in stats)
    if not resource_ok:errors.append('resource sum/max/cleanup mismatch')
    if result['observations']!=used or len(result['charges'])!=used or [c['used_after'] for c in result['charges']]!=list(range(1,used+1)):
        errors.append('observation charged other than once per logical action')
    if result['status'] not in ('proved','unknown'):errors.append('failed round remains failure, not unknown')
    if reachable and public['budget']==nodes and result['status']!='proved':errors.append('full observation budget missed reachable target')
    if result['status']=='proved' and (not reachable or affirmations!=1):errors.append('unfounded positive')
    return dict(passed=not errors,errors=errors,truth_reachable=reachable,success=result['status']=='proved' and not errors,
        unfounded_positive=unfounded,
        resource_accounting_valid=resource_ok,environment_integrity_valid=environment_ok)
