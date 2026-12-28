"""Offline verifier. Shared authored inputs only. No monitor, adapter, controller or S0 imports."""
from base64 import b64decode
from collections import Counter, defaultdict
import json
from hashlib import sha256
from pathlib import Path

from experiments.reuse.inputs import opening, continuation, challenges


def check(ok, *details):
    if not ok:
        raise ValueError(details)


def sets(rows):
    # Antijoin by family, slot and version, independent of the live-slot update algorithm.
    erased = {(k==10,s,v) for k,s,v,*_ in rows if k in (-1,10)}
    widths, support = {}, {1:[], -1:[]}
    for n,(k,s,v,x,w,a,b,q) in enumerate(rows,1):
        if (k>0,s,v) in erased:
            continue
        if k==0:
            widths[n] = x
        if k==1 and w==1 and a<=5<=b and q==0:
            support[x].append(n)
    highest = max(widths.values())
    pick = min(n for n,v in widths.items() if v==highest)
    yes, no = [max([0]+support[s]) for s in (1,-1)]
    return [pick,yes,no,highest,int(yes>0)+2*int(no>0)],list(widths.values())


def check_gate(fetch, key, rows):
    data,out = fetch(key,'memory')
    facts = [r for r in rows if r[0]>0]
    count = len(facts)
    check(data[:8]==[count,1,5,0,count,0,0,0] and len(data)==8+11*count,key)
    for i,(k,s,v,x,w,a,b,q) in enumerate(facts):
        packed = data[8+11*i:19+11*i]
        check(packed[:3]==[k,s,v] and packed[3]==(s if k!=10 else 0)
              and packed[4:]==[w,a,b,q,x,0,0],key,i)
    state = sets(rows)[0][-1]
    check(out[-8:-1]==[200,1,5,0,state,0,state if state<3 else 0],key,out)
    return state


def check_use(fetch, key, state, capacity, demand):
    data,out = fetch(key,'use')
    check(data==[state,capacity,*demand],key,data)
    expected = [0] if state!=1 else (['E_BOUNDS'] if max(demand)>capacity
                                      else [sum(range(2,len(demand)+2))])
    check(out==expected,key,out,expected)
    return out


def check_stats(fetch, key, demand):
    data,out = fetch(key,'stats')
    check(data==demand and out==[len(data),sum(data),min(data),max(data),sum(i>10 for i in data)],key)
    return out[3]


def check_stream(fetch, base, stage, totals):
    results = json.loads((base/stage/'result.json').read_bytes())
    check(set(results)==set(opening()),stage)
    for k,seed in opening().items():
        resume = stage=='resume'
        rows = seed+continuation()[k] if resume else seed
        segment = results[k]
        check(rows==segment['rows'],k)
        first = len(seed)+1 if resume else 1
        traces = []
        for m in range(4):
            data,out = fetch(f'{k}/path/{m}','watch')
            check(data==[m,*sum(rows,[])] and len(out)==5*len(rows),k,m)
            trace = [out[i:i+5] for i in range(0,len(out),5)]
            check(trace==segment['tracks'][m],stage,k,m)
            traces.append(trace)
        for i in range(len(rows)):
            prefix = rows[:i+1]
            expected,values = sets(prefix)
            check(all(trace[i]==expected for trace in traces[:3]),k,i,expected)
            if i+1<first:
                continue
            key = f'{k}/{i+1}/'
            check_stats(fetch,key+'num',values)
            check_gate(fetch,key+'fact',prefix)
            totals['prefixes'] += 1
            if i==0:
                continue
            old = traces[-1][i]
            totals['decisions'] += 1
            totals['witness_wrong'] += old[:3]!=expected[:3]
            totals['stale_capacity_or_state'] += old[3:]!=expected[3:]
            totals['unchanged_output_wrong_binding'] += old[3:]==expected[3:] and old[:3]!=expected[:3]
            result = check_use(fetch,key+'consume',expected[4],expected[3],values)
            faulty = check_use(fetch,key+'shadow',old[4],old[3],values)
            totals['held'] += result==[0]
            totals['changed_use'] += faulty!=result
            totals['shadow_bounds'] += faulty==['E_BOUNDS']
            totals['shadow_failed_to_hold'] += result==[0] and faulty!=[0]
            totals['shadow_unneeded_hold'] += result!=[0] and faulty==[0]
            receipt = segment['receipts'][i-max(first-1,1)]
            check(receipt==dict(ticket=[k,i+1,'buffer',1],actual=list(map(str,result)),
                                shadow=list(map(str,faulty))),key)


def cuts(fetch,base):
    observed = json.loads((base/'isolate/result.json').read_bytes())
    summary = {}
    for name,(seed,edits) in challenges().items():
        width = check_stats(fetch,name+'/seed',sets(seed)[1])
        def subset(mask):
            return seed+[r for i,r in enumerate(edits) if mask & (1<<i)]
        def fails(mask):
            state,nums = sets(subset(mask))
            return state[-1]==1 and max(nums)>width
        def compare(key, mask):
            rows = subset(mask)
            state = check_gate(fetch,key+'/gate',rows)
            out = check_use(fetch,key+'/copy',state,width,sets(rows)[1])
            check(fails(mask)==(out==['E_BOUNDS']),name,key)
            return int(out==['E_BOUNDS'])
        full = (1<<len(edits))-1
        check(compare(name+'/initial',full)==1 and compare(name+'/base',0)==0,name)
        reachable = [mask for mask in range(full+1) if fails(mask)]
        size = min(mask.bit_count() for mask in reachable)
        best = [m for m in reachable if m.bit_count()==size]
        choices = []
        for policy in (0,1):
            answers,tests = [],[]
            for i in range(len(edits)+1):
                key = f'{name}/{policy}/{i}'
                frame,out = fetch(key+'/ask','ask')
                check(frame==[policy,len(edits),*answers],key,'feedback')
                hits = [mask for mask,ok in zip(tests,answers) if ok]
                current = min(hits,key=int.bit_count) if hits else full
                if i==len(edits):
                    check(out==[0,current] and current in reachable,key,'unreproduced')
                    check(observed[name][policy]==dict(tests=tests,feedback=answers,final=current),key)
                    choices.append(current)
                else:
                    target = 1<<i if policy else current ^ (1<<i)
                    check(out==[1,target],key)
                    tests.append(target)
                    answers.append(compare(key,target))
        cut = subset(choices[0])
        state = check_gate(fetch,name+'/repair/gate',cut)
        capacity = check_stats(fetch,name+'/repair/recompute',sets(cut)[1])
        check_use(fetch,name+'/repair/use',state,capacity,sets(cut)[1])
        summary[name]=dict(failing=len(reachable),optimal=best,actual=choices)
    return summary


def audit(base):
    root = Path(__file__).resolve().parents[2]
    ledger = [json.loads(s) for s in (base/'usage.jsonl').read_bytes().splitlines()]
    costs = defaultdict(Counter)
    totals = Counter()
    by_stream = {}
    reports = {}
    for entry in ledger:
        stage = entry['stage']
        if stage=='audit':
            continue
        check(entry['passed'] and all(sha256((root/p).read_bytes()).hexdigest()==h
                                      for p,h in entry['sources'].items()),stage,'source')
        batch = {}
        for rec in map(json.loads,(base/stage/'raw.jsonl').read_bytes().splitlines()):
            key,tool = rec['key'],rec['tool']
            check(key not in batch and not rec['err'],stage,key)
            stdout = b64decode(rec['out'],validate=True)
            doc = json.loads(stdout)
            if doc['fault']:
                check(rec['code']==1 and doc['fault']['code']=='E_BOUNDS' and tool=='use',key)
                out = ['E_BOUNDS']
            else:
                check(rec['code']==0,key)
                words = doc['output'][:-1] if tool=='memory' else doc['output']
                out = list(map(int,words))
                if tool=='memory':
                    out.append(doc['output'][-1])
            batch[key]=(tool,rec['frame'],out)
            group = tool
            if tool=='watch' and stage in ('open','resume'):
                group += str(rec['frame'][0])
                by_stream[stage+'/'+key]=doc['stats']['steps']
            if stage=='isolate' and len(key.split('/'))>=3 and key.split('/')[1] in ('0','1'):
                group = 'policy'+key.split('/')[1]
            c = costs[stage+'/'+group]
            c.update(calls=1,steps=doc['stats']['steps'],process_ns=rec['ns'],write_ns=rec['write_ns'],
                     input_bytes=sum(len(str(n))+1 for n in rec['frame']),out_bytes=len(stdout),
                     bounds=int(bool(doc['fault'])))
            c['peak_buffer_bytes']=max(c['peak_buffer_bytes'],doc['stats']['peak_bytes'])
        check(len(batch)==entry['calls'],stage)
        def fetch(key,tool):
            kind,data,out = batch.pop(key)
            check(tool==kind,key)
            return data,out
        if stage in ('open','resume'):
            check_stream(fetch,base,stage,totals)
        elif stage=='isolate':
            reports=cuts(fetch,base)
        elif stage=='pre':
            check(fetch('old','use')[1]==['E_BOUNDS'] and fetch('current','use')[1]==[5],stage)
            for i,width in enumerate((4,9)):
                check(fetch(f'max/{i}','stats')[1][3]==width,i)
            for i,state in enumerate((1,1,1,3,1)):
                check(fetch(f'state/{i+1}','memory')[1][-4]==state,i)
                check(fetch(f'try/{i}','use')[1]==([0] if i==3 else [2]),i)
        elif stage.startswith('check-'):
            for i in range(5):
                check(fetch(f'bad/{i}','watch')[1][-1]==900,stage)
            for i in range(4):
                check(fetch(f'mode/{i}','watch')[1][-5:]==([3,2,4,9,3] if i!=3 else [1,2,0,4,1]),i)
        check(not batch,stage,'unused',list(batch)[:2])
    wins = [k for k in opening() if by_stream[f'resume/{k}/path/2']<by_stream[f'resume/{k}/path/1']]
    return dict(counts=totals,diagnosis=reports,steps=by_stream,cheaper=wins,costs=costs)
