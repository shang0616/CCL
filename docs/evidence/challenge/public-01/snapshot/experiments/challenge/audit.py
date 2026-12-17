"""Replay from primary evidence. Distinct point selection and per-branch proof check."""
from itertools import product,chain
from collections import Counter
from launch import earlier
from run import rows,get,put,require
from external import cross,verdict
wire=earlier('audit')
def rank(x):
    return tuple(1+sorted(set(x)).index(v) for v in x)
patterns=sorted({rank(x) for x in product(range(3),repeat=3)})

def choose(mode,observed,seed,anchor):
    if mode==1:
        v=[253,127,4,250,247][len(observed)]
        values=[v,v+1,v+2]
    if mode==2:
        acc=set()
        while len(acc)<3:
            seed=48271*seed%2147483647
            acc.add(seed%255+1)
        values=sorted(acc)
    if mode==3:
        # Compute via intervals rather than scanning all candidate distances.
        used=set([1,2,3]+[v for x in observed for v in x[:3]])
        for _ in range(3):
            pts=sorted(used)
            candidates=[(b-a>>1,-((a+b)//2)) for a,b in zip(pts,pts[1:])]
            candidates.append((255-pts[-1],-255))
            used.add(-max(candidates)[1])
        values=sorted(used-set([1,2,3]+[v for x in observed for v in x[:3]]))
    return [values[i-1] for i in anchor]

def confirm(name,table,x,raw,claim):
    a,b,c=x
    if name=='offset':
        require(raw[0]==claim==int(set(range(c,c+a))<=set(range(b))),'offset truth')
    elif name=='relay':
        require(raw[0]==claim==int(set(range(a))<=set(range(b))<=set(range(c))),'relay truth')
    else:
        require(verdict(table,x,raw,claim),'external mismatch')

def review(d,out,dev):
    calls=wire.wires(d)
    ledger,tokens=wire.facts(d,calls)
    paths=rows(d/'paths.jsonl')
    tables={} if dev else cross(d,out)
    groups=['offset','relay'] if dev else sorted(tables)
    require(len(paths)==4*len(groups),'coverage')
    scores=[Counter() for _ in range(4)]
    results=[]
    controls=0
    for j,g in enumerate(groups):
        base=get(d/f'base{j}.json')
        table=tables.get(g)
        name=base['task']
        require(name==(g if dev else f'iso8859_{g}'),'identity')
        prefix=base['prefix']
        require([tuple(z[0]) for z in prefix]==patterns,'anchor cover')
        for x,r in prefix:
            confirm(name,table,x,r,r[0])
        idx=max((i for i,(_,r) in enumerate(prefix) if r[0]),key=lambda i:len(set(patterns[i])))
        anchor=patterns[idx]
        changed=g=='offset' if dev else any(x not in table for x in range(1,256))
        if not dev:
            # Known-common-error test: policy log and self-scoring label both say failure.
            x,r=prefix[idx]
            corrupt=[0,0,1,'synthetic']
            controls+=int(corrupt[0]==0 and not verdict(table,x,corrupt,0))
            controls+=int(not verdict(None,x,r,1))
        group=dict(group=g,unstable=changed,paths=[])
        for m in range(4):
            path=paths[4*j+m]
            w=f'w{j}m{m}'
            facts=[]
            require(w==path['world'],'path')
            for t,e in enumerate(path['trail']):
                require(t==e['t'] and w==e['world'] and 0<=t<=6,'order')
                role,label,frame,stdout,_=calls.pop(e['call'])
                seed=e['seed']
                require((1<=seed<=2147483646 if m==2 else seed==1),'random exposure')
                history=[[*x,r[0]] for x,r in prefix]+facts
                require((role,label,frame)==('challenge',w+'/plan/'+str(t),
                        [m,seed,t,*chain.from_iterable(history)]),'wire')
                failed=[i for i,f in enumerate(facts) if not f[3]]
                if failed:
                    first=failed[0]
                    if first==t-1:
                        expect=[idx,2,*facts[first][:3]]
                    else:
                        require(first==t-2,'unbounded')
                        expect=[idx,3 if facts[first]==facts[-1] else 4]
                elif not m or t==5:
                    expect=[idx,0]
                else:
                    expect=[idx,1,*choose(m,facts,seed,anchor)]
                require(expect==e['output']==list(map(int,stdout)),'choice')
                if len(expect)==2:
                    require(t==len(path['trail'])-1 and 'value' not in e,'stop')
                    break
                a,b,c=x=expect[2:]
                require(rank(x)==anchor and x!=list(anchor),'preserve rank')
                bit=e['value']
                confirm(name,table,x,e['raw'],bit)
                key=w+'/teach/'+str(t+1)
                require(e['receipt']==key and tokens.pop(key)['ticket'] and
                        ledger.pop(key)==[t+1,(a*256+b)*256+c,bit],'binding')
                facts.append([a,b,c,bit])
            else:
                raise ValueError('missing stop')
            flag=expect[1]==3
            require(path['hold']==([list(anchor)] if flag else []),'local hold')
            correct=int(flag and changed)
            wrong=int(flag and not changed)
            n=len(facts)
            row=dict(found=correct,fp=wrong,miss=int(changed and not flag),cost=n,stable_cost=n*int(not changed),
                     net=correct*20-40*wrong-n,unresolved=int(expect[1]==4))
            scores[m].update(row)
            group['paths'].append(dict(**row,witness=facts[-1][:3] if flag else None))
        results.append(group)
    require(not any([calls,tokens,ledger]) and controls==(0 if dev else 30),'all evidence')
    if dev:
        require(scores[3]['found']==1 and not any(r['fp'] for r in scores),'transfer gate')
    replace=all(scores[3][k]>scores[m][k] for m in (1,2) for k in ('found','net'))
    score=dict(scores=scores,groups=results,controls=controls,replace=replace,
               keep=any(s['found'] for s in scores) and not any(s['fp'] for s in scores))
    put(out/'score.json',score)
    if d!=out:
        require((out/'score.json').read_bytes()==(d/'score.json').read_bytes(),'score changed')
