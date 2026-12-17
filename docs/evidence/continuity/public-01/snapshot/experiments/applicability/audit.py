"""Independent reconstruction from sealed wire data. No generator or policy import."""
from itertools import combinations, product
from collections import Counter, defaultdict
from base64 import b64decode
from json import loads
from run import put,get,rows,require,digest,packed,EXE
from oracle import decode,expected

def sha(x):
    return digest(packed(x))

def wires(d):
    seen={}
    log=rows(d/'calls.jsonl')
    require(len(log)==len(rows(d/'attempts.jsonl')),'unfinished call')
    for n,t in enumerate(log,1):
        r,=t['raw']
        require(n==t['id'] and r['exit']==0 and not r['timeout'] and not r['stderr64']
                and r['binary']==EXE,'failure')
        v=r['input']
        require(digest((''.join('%s\n'%a for a in v)).encode())==r['sha'],'wire hash')
        answer=loads(b64decode(r['stdout64']))
        require(not answer.get('fault') and not answer['stats']['live_buffers'],'CCL fault')
        seen[n]=(t['role'],t['key'],v,answer['output'],r['sha'])
    return seen

def facts(d,calls):
    ledger={}
    tokens={}
    for event in rows(d/'permissions.jsonl'):
        req,ticket,key=event['request'],event['ticket'],event['key']
        w,branch,num=key.split('/')
        require(key not in tokens and req==dict(world=w,branch=branch,item=req['item'],version=int(num),
                t=int(num),action='read',mask=int(branch!='denied')),'grant')
        proposal=dict(req,arm=0)
        require(ticket==(dict(proposal,fee=1,seal=sha(proposal)) if req['mask'] else None),'permit')
        tokens[key]=event
    for record in rows(d/'receipts.jsonl'):
        key=record['key']
        event=tokens[key]
        t=event['ticket']
        v=record['value']
        received=record['raw']
        require(t and key not in ledger and v in (0,1) and received==dict(item=t['item'],v=t['t'],
                root=str(t['item'])+'@'+str(t['t']),valid=True,value=v),'unbound')
        role,name,frame,lines,h=calls.pop(record['call'])
        require(role=='e1' and name==key and frame==[1,1,5,5,16,0,0,0,1,1,1,1,1,5,5,5,2*v-1,0,0],'E1 input')
        fact=dict(kind=1,slot=1,version=1,source=1,world=1,begin=5,end=5,prop=5,sign=2*v-1,a=0,b=0)
        require(decode(lines)==expected({'query':[1,5,5,16,0,0,0]},[fact]) and
                record['proof']==sha([event['request'],t,received,False,h]),'E1 card')
        require(record['price']==(1 if t['branch']=='teach' else 2),'price')
        ledger[key]=[t['t'],t['item'],v]
    require(set(ledger)=={k for k,v in tokens.items() if v['ticket']},'coverage')
    return ledger,tokens

def parse(values):
    p=5
    records=[]
    for n,stride in zip(values[:4],(5,5,3,4)):
        end=p+n*stride
        records.append([values[k:k+stride] for k in range(p,end,stride)])
        p=end
    require(p==len(values),'length')
    return records

def join(parts):
    attrs,ops,receipts,goals=parts
    table={(a,b):tuple(v) for a,b,*v in attrs}
    def profile(q):
        return table[tuple(q[:2])]+table[tuple(q[2:])]
    cases={ref:profile(pair) for ref,*pair in ops}
    active={}
    for root,k,y in receipts:
        if y<0:
            del active[root]
        else:
            active[root]=[cases[k],y]
    return active,list(map(profile,goals))

def solve(active,tests):
    # Compare whole-column signatures. First differing bit identifies the witness.
    values=[x for x,_ in active.values()]+tests
    masks=[sum(x[j]<<i for i,x in enumerate(values)) for j in range(6)]+[0]
    n=len(active)
    y=sum(t<<k for k,(_,t) in enumerate(active.values()))
    yes,no=[],[]
    for i,j in [*combinations(range(7),2),(6,6)]:
        for sign in range(2):
            vec=masks[i]^masks[j]^(((1<<len(values))-1)*sign)
            misses=(vec^y)&((1<<n)-1)
            no.append(list(active)[(misses&-misses).bit_length()-1] if misses else 0)
            if not misses:
                yes.append((i,j,sign,vec>>n))
    predictions=[]
    for k in range(len(tests)):
        pool={(v>>k)&1 for *_,v in yes}
        predictions.append(pool.pop() if len(pool)==1 else -1)
    return [a[:3] for a in yes],no,predictions

def majority(values):
    return int(sum(2*t-1 for t in values)>0)

def baselines(active,tests):
    cases=list(active.values())
    x,y=zip(*cases)
    # Best training fit among all root/left/right feature choices. Lexical tie break.
    def fit(root,l,r):
        def key(a):
            return a[root],a[r if a[root] else l]
        leaves=defaultdict(list)
        for a,t in cases:
            leaves[key(a)].append(t)
        result={k:majority(v) for k,v in leaves.items()}
        return lambda a:result.get(key(a),0)
    trees=[fit(*nodes) for nodes in product(range(6),repeat=3)]
    tree=max(trees,key=lambda f:sum(f(a)==t for a,t in cases))
    def match(a,f):
        return majority(t for b,t in cases if f(a)==f(b))
    def neighbor(a):
        dist=[sum(u!=v for u,v in zip(a,b)) for b in x]
        return majority(t for d,t in zip(dist,y) if d==min(dist))
    result=defaultdict(list)
    for a in tests:
        res=dict(constant=majority(y),last=y[-1],id=majority(y),sender=match(a,lambda b:b[:3]),
                 receiver=match(a,lambda b:b[3:]),bits=majority(t for b,t in cases for u,v in zip(a,b) if u==v),
                 memory=match(a,tuple),nearest=neighbor(a),
                 unordered=match(a,lambda b:sorted([b[:3],b[3:]])),tree=tree(a))
        for name,t in res.items():
            result[name].append(t)
    return result

def review(d,out,dev):
    calls=wires(d)
    ledger,tokens=facts(d,calls)
    plans=rows(d/'plans.jsonl')
    cp=rows(d/'checkpoints.jsonl')
    require(len(cp)==(1 if dev else 18),'world count')
    results=[]
    report={}
    for checkpoint in cp:
        w=checkpoint['world']
        i,j,b=map(int,w[1:])
        raw=get(d/(w+'.json'))
        require(sha(raw)==checkpoint['seal'] and raw['world']==w,'restore')
        profiles,ops,receipts=raw['history']
        require(receipts==[ledger[f'{w}/teach/{k}'] for k in range(1,33)],'teaching records')
        goals=raw['goals']
        history=[profiles,ops,receipts,goals]
        active,tests=join(history)
        require(len(set(row[0] for row in ops))==32 and
                len({(row[0],row[1]) for row in profiles})==len(profiles)==48,'identity')
        old={item for _,a,_,c,_ in ops for item in (a,c)}
        require(old.isdisjoint({item for a,_,c,_ in goals for item in (a,c)}),'ID transfer')
        def label(x):
            return int((x[i]==x[j+3])==bool(b))
        require(len(set(tests))==64 and len(active)==32 and
                {x for x,y in active.values()}=={x for x in tests if sum(x)%2==0} and
                all(y==label(x) for x,y in active.values()),'teaching truth')
        truth=list(map(label,tests))
        by={}
        for plan in [p for p in plans if p['world']==w]:
            stage=plan['stage']
            role,key,values,lines,_=calls.pop(plan['call'])
            require(role=='learn' and key==w+'/'+stage and stage not in by,'learner identity')
            parts=parse(values)
            live,targets=join(parts)
            rules,first,actions=solve(live,targets)
            ask=[int(len(rules)>1 and z<0 and len(targets)==1 and values[4]==1) for z in actions]
            wire=[len(live),*live,*first,len(rules)]
            for x,y in zip(actions,ask):
                wire.extend([x,y])
            require(list(map(int,lines))==wire and plan['roots']==list(live) and plan['witness']==first
                    and plan['count']==len(rules) and plan['plan']==actions and plan['ask']==ask,'independent vote')
            require(values[4]==int(stage=='seek'),'proposal scope')
            if stage in ('main','restore'):
                require(history==parts,'raw history')
            elif stage=='empty':
                require(parts==[profiles,ops,[],goals] and len(rules)==44 and actions==[-1]*64,'amnesia')
            elif stage=='invert':
                require(parts[1:]==history[1:] and [a[:2] for a in parts[0]]==[a[:2] for a in profiles]
                        and targets==tests and actions==[1-z for z in truth],'metadata mirror')
            elif stage=='rename':
                require(actions==truth[::-1] and len(rules)==1,'rename')
            else:
                require(parts[0]==profiles and parts[1][:32]==ops and parts[2][:32]==receipts,'branch parent')
                if stage in ('two','one','lost','duplicate','updated','remove_probe','exclude','outside'):
                    require(targets==tests,'same goals')
                if stage in ('updated','remove_probe','outside','exclude'):
                    source='probe' if stage in ('updated','remove_probe') else 'outside'
                    data=ledger[w+'/'+source+'/33']
                    require(data in parts[2] and parts[1][-1][0]==data[1] and
                            join([profiles,[],[],[parts[1][-1][1:]]])[1]==[(1,0,0,0,0,0)]
                            and data[2]==(b if source=='outside' else 1-b),'feedback')
                if stage in ('two','one','duplicate','updated','exclude'):
                    require(len(rules)==1 and actions==truth,'remaining support')
                if stage in ('lost','remove_probe'):
                    require(len(rules)>1 and actions.count(-1)>0,'uncertainty')
                if stage=='outside':
                    require(not rules and actions==[-1]*64,'counterexample')
                if stage in ('seek','denied'):
                    require(targets==[(1,0,0,0,0,0)] and actions==[-1] and ask==[int(stage=='seek')],'request')
            by[stage]=dict(call=plan['call'],rules=rules,n=len(live),unknown=actions.count(-1),
                           plan=actions,ask=sum(ask))
        require(len(by)==(15 if i==j==0 else 4),'branch coverage')
        if i==j==0:
            require([by[a]['n'] for a in ('two','one','lost','duplicate','updated','remove_probe')]==
                    [18,17,16,32,17,16] and tokens[w+'/denied/33']['ticket'] is None,'changes')
            require(by['remove_probe']['plan']==by['lost']['plan'] and
                    by['restore']['plan']==by['main']['plan'],'replay')
        if b and not dev:
            twin=get(d/(w[:-1]+'0.json'))
            other=twin['history'][2]
            require(twin['history'][:2]==[profiles,ops] and twin['goals']==goals and
                    [(t,y) for t,k,y in receipts]==[(t,y) for t,k,y in other] and
                    {k:y for t,k,y in receipts}=={k:1-y for t,k,y in other},'paired keys')
        require(by['main']['rules']==[(i,j+3,b)],'discovery')
        pred=by['main']['plan']
        votes=baselines(active,tests)
        votes.update(learn=pred,empty=by['empty']['plan'],wrong=by['invert']['plan'])
        if not dev:
            # Wrong binding is a real decision on the opposite member, not an oracle prediction.
            otherworld=w[:-1]+str(1-b)
            votes['wrong']=next(p['plan'] for p in plans if p['world']==otherworld and p['stage']=='main')
        scores={}
        for name,v in votes.items():
            same,new=[sum(t==z for x,t,z in zip(tests,truth,v) if sum(x)%2==flag) for flag in (0,1)]
            u=v.count(-1)
            gross=same+new-2*(64-u-same-new)
            scores[name]=[same,new,u,gross,gross-(0 if name in ('empty','constant') else 33)]
        mapping=dict(zip(tests,pred))
        changes=Counter()
        for x,y in mapping.items():
            rev=x[3:]+x[:3]
            if x>=rev:
                continue
            key='changed' if label(x)!=label(rev) else 'stable'
            changes[key]+=1
            changes[key+'_ok']+=int(y==label(x) and mapping[rev]==label(rev))
        alias=[(sum(x[k] for k in range(6) if k not in [i,j+3])+b)%2 for x in tests]
        require(all((a==t)==(sum(x)%2==0) for x,a,t in zip(tests,alias,truth)),'outside family')
        results.append(dict(world=w,swap=changes,scores=scores,alias_wrong=sum(a!=t for a,t in zip(alias,pred))))
        report[w]=dict(details=by,test=tests,truth=truth,alias=alias,predictions=votes)
    if dev:
        tag=get(d/'guard.json')
        require(calls.pop(tag['missing'])[3]==['900'],'missing profile')
    require(not calls,'unused call')
    totals={method:[sum(r['scores'][method][z] for r in results) for z in range(5)]
            for method in results[0]['scores']}
    gate=all(r['scores']['learn'][1]>=29 and all(r['scores']['learn'][4]>r['scores'][m][4]
             for m in ('empty','constant','wrong')) for r in results)
    put(out/'detail.json',report)
    put(out/'score.json',dict(totals=totals,worlds=results,gate=gate,receipts=len(ledger),
                              plans=len(plans),denied=len(tokens)-len(ledger)))
    print('checked',len(ledger),len(plans),gate,totals,flush=True)
