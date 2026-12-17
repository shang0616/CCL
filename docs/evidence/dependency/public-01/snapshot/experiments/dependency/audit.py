"""Score causal limits, retrieval and revisions separately. Never call the CCL learner or its adapter."""
from collections import Counter,defaultdict
from functools import lru_cache
from launch import earlier
from run import require,rows,put,get,packed,digest
from preflight import members,encode,options,signature,peers,swaps
from oracle import expected,decode,Fact
raw=earlier('audit')
TRAIN=[3,5,6,9,10,12]
GOALS=[14,13,11,7,1,2,4,8]
PROBES=[1,6,7,10,11,12,13]
CAT=options()
@lru_cache(None)
def vector(h):
    return signature(h,range(16))

def consensus(group,x):
    values={vector(g)[x] for g in group}
    return values.pop() if len(values)==1 else -1

def basis(h,x):
    return sorted(encode([p])[0] for p in h if p<=members(x))

def role(h,r):
    return (all(r in p for p in h),any(r in p for p in h),
            frozenset([r]) in h,any(r in p and len(p)==2 for p in h))

def metrics(c,actual,answer,irrelevant,backup):
    c['n']+=1
    c['needed']+=1-actual
    c['unrelated']+=irrelevant
    c['alternate']+=backup
    c['hit']+=int(answer==actual)
    c['miss']+=int(not actual and answer==1)
    c['lost']+=int(actual and answer==0)
    c['undecided']+=int(answer<0)
    c['collateral']+=int(irrelevant and answer==0)
    c['retained']+=int(backup and answer==1)

def marginal(obs):
    return tuple(sum(y for k,y in obs if r&k) for r in (1,2,4,8))

def readout(obs):
    # Saturated vertices + residual positive edges: no candidate enumeration.
    singles={r for r in (1,2,4,8) if sum(y for x,y in obs if x&r)==3}
    edges={x for x,y in obs if y and not any(x&r for r in singles)}
    return tuple(sorted(singles|edges))

def baselines(notes,x,counts):
    close=max((x&k).bit_count() for k,y in notes)
    screen=[(k,y) for k,y in notes if (x&k).bit_count()==close]
    near=sum(y for k,y in screen)*2>len(screen)
    certain=any(y and k&x==k for k,y in notes)
    no=any(not y and k&x==x for k,y in notes)
    strongest=1 if certain else 0 if no else -1
    view=[h for h in CAT if all(vector(h)[k]==y for k,y in screen)]
    local=consensus(view,x)
    full=local if local>=0 else consensus([h for h in view if all(vector(h)[k]==y for k,y in notes)],x)
    return dict(frozen=1,blanket=0,nearest=int(near),seen_positive=int(certain),bounds=strongest,
                marginals=consensus(counts,x),screen=local,expand=full)

def review(d,out,dev):
    calls=raw.wires(d)
    total=len(calls)
    logs=rows(d/'calls.jsonl')
    lesson=rows(d/'lessons.jsonl')
    receipts={}
    for item in lesson:
        r=item['request']
        w,t=r['world'],r['t']
        key=w,t
        require(key not in receipts and r==dict(world=w,branch='lesson',t=t,item=r['item'],
                version=t,mask=int(w!='guard'),action='read'),'ticket')
        p=dict(r,arm=0)
        require(item['ticket']==(dict(p,seal=digest(packed(p)),fee=1) if w!='guard' else None),'authority')
        receipts[key]=(t,r['item'],item['value'])
    require(receipts.pop(('guard',1))==(1,1,None),'denied')
    history=rows(d/'learned.jsonl')
    learned={l['key']:l for l in history}
    runs=rows(d/'deployed.jsonl')
    cards={l['key']:l for l in runs}
    require(len(learned)==len(history) and len(cards)==len(runs),'unique keys')
    worlds=get(d/'targets.json')
    require(dev or {tuple(v) for _,v in worlds}=={encode(h) for h in CAT} and len(worlds)==43,'space')
    summary=defaultdict(Counter)
    family=defaultdict(Counter)
    movement=Counter()
    roles=Counter()
    comparison=[]
    repair_seconds=[]
    def evidence(key,paths,x,expired=False):
        # Parse original bytes; check semantics of the parent graph regardless of orientation.
        if not expired:
            item=cards.pop(key)
            n=item['call']
        else:
            n,=[n for n,v in calls.items() if v[1]==key]
        tag,name,v,lines,sha=calls.pop(n)
        require(tag=='e1' and name==key and v[1:8]==[1,5,0,16,0,0,0] and len(v)==8+11*v[0],'E1 frame')
        facts=[dict(vars(Fact(*v[j:j+11]))) for j in range(8,len(v),11)]
        card=decode(lines)
        require(card==expected({'query':v[1:8]},facts),'backward proof')
        for j,r in enumerate(facts[:4],1):
            require(r['kind']==1 and r['slot']==r['source']==j and r['version']==r['world']==r['begin']==1
                    and r['end']==(4 if expired else 9) and r['sign']==1 and not r['a'] and not r['b'],'slots')
        require(all(r['kind'] in (3,10) for r in facts[4:]),'only joins/withdrawals')
        terms=[1<<i for i,r in enumerate(facts[:4]) if not r['prop']]
        terms+=[(1<<(r['a']-1))+(1<<(r['b']-1)) for r in facts if r['kind']==3]
        require(sorted(terms)==list(encode(paths)) and
                sorted(r['slot']-1 for r in facts if r['kind']==10)==sorted(set(range(4))-members(x)),'binding')
        supports=sorted(1<<(r[0]-1) if r[4]==1 else (1<<(r[7]-1))+(1<<(r[8]-1))
                        for r in card['nodes'] if r[5]==0)
        require(supports==([] if expired else basis(paths,x)),'eligible supports')
        if not expired:
            stored=item['card']
            require(all(stored[k]==card[k] for k in card) and stored['frame']==sha,'stored proof')
        return card['answer'][-1],supports,n
    def reconstruct(key,events):
        entry=learned.pop(key)
        n=entry['call']
        role_tag,label,v,lines,sha=calls.pop(n)
        require(role_tag=='discover' and label==key and v==[len(events)]+[z for e in events for z in e],'visible')
        active={}
        for ident,x,y in events:
            if ident<0:
                del active[-ident]
            else:
                active[ident]=(x,y)
        valid=peers(list(active.values()))
        pairs=[list(encode(h)) if len(h)==2 else [encode(h)[0],0] for h in valid]
        states=[consensus(valid,x) for x in range(16)]
        mapping=[]
        if len(valid)==1:
            a,b,alt=next(swaps(valid[0]))
            mapping=[1<<a,1<<b,*encode(alt)]+[0]*(2-len(alt))
        require(sorted(entry['options'])==sorted(pairs) and entry['states']==states and entry['wire']==mapping,'model')
        require(list(map(int,lines))==[v for p in entry['options'] for v in p]+[100,len(valid)]+states+mapping,'raw fit')
        return valid,states,n
    def course(name,h,features):
        values=[receipts.pop((name,j)) for j in range(1,len(features)+1)]
        require(values==[(j,k,vector(h)[k]) for j,k in enumerate(features,1)],'lessons')
        return values
    for i,(kind,terms) in enumerate(worlds):
        h=frozenset(map(members,terms))
        shape={(1,):'single',(2,):'joint',(1,1):'either',(1,2):'mixed'}
        typ=shape.get(tuple(sorted(map(len,h))),'shared' if len(set.union(*map(set,h)))==3 else 'disjoint')
        require(kind==typ,'classification')
        w='w'+str(i)
        log=course(w,h,TRAIN)
        obs=[(x,y) for j,x,y in log]
        group,full,num=reconstruct(w+'/full',log)
        require(group==[h] and full==list(vector(h)),'discovery')
        movement['readout']+=int(readout(obs)==tuple(terms))
        reduced=log+[(-6,0,0)]
        after,partial,j1=reconstruct(w+'/drop',reduced)
        noisy,corrupt,j2=reconstruct(w+'/corrupt',reduced+[(7,12,1-obs[-1][1])])
        new=receipts.pop((w,7))
        require(new==(7,12,obs[-1][1]),'new version')
        final,restored,j3=reconstruct(w+'/recover',reduced+[new])
        require(num<j1<j2<j3 and restored==full and final==group,'recovery')
        repair_seconds.append(logs[j3-1]['duration'])
        movement['ambiguous']+=int(len(after)>1)
        movement['bad_outside']+=int(len(noisy)==0)
        movement['bad_unique']+=int(len(noisy)==1)
        movement['restored']+=1
        for r in range(4):
            necessary,used,enough,part=role(group[0],r)
            require(role(h,r)==role(group[0],r),'roles')
            roles['necessary']+=int(necessary)
            roles['replaceable']+=int(used and not necessary)
            roles['unrelated']+=int(not used)
            roles['sufficient']+=int(enough)
            roles['partial']+=int(part)
        counts=[
            g for g in CAT if marginal(list(zip(TRAIN,signature(g,TRAIN))))==marginal(obs)]
        movement['marginal_unique']+=int(len(counts)==1)
        if i==0:
            require(evidence('expiration',h,15,True)[0]==0,'expired')
        fc=family[kind]
        fc['worlds']+=1
        fc['ambiguous']+=int(len(after)>1)
        for is_extra in ([False,True] if kind=='disjoint' else [False]):
            name=w+('b' if is_extra else '')
            test=PROBES if is_extra else TRAIN
            if is_extra:
                matched,_,num=reconstruct(name+'/match',course(name,h,test))
                require(matched==[h],'matched discovery')
            _,_,other=next(swaps(h))
            targets=(3,5,9) if is_extra else GOALS
            require(sum(signature(h,test))==sum(signature(other,test)) and
                    sum(signature(h,targets))==sum(signature(other,targets)) and
                    sorted(map(len,h))==sorted(map(len,other)),'equal strength')
            if kind=='disjoint' and not is_extra:
                require(marginal(list(zip(test,signature(h,test))))==
                        marginal(list(zip(test,signature(other,test)))),'marginal')
            for x in targets:
                expected_y=vector(h)[x]
                correct,roots,a=evidence(f'{name}/use/{x}',h,x)
                wrong,alt,b=evidence(f'{name}/wrong/{x}',other,x)
                require(a>num and b>num,'causal order')
                unchanged=set.union(*(set(p) for p in h))<=members(x)
                backup=bool(expected_y and not unchanged)
                record=dict(name=name,x=x,actual=expected_y,roots=roots,alt=alt,calls=[a,b])
                if is_extra:
                    variants={'probe':correct,'probe_wrong':wrong}
                else:
                    variants=dict(use=correct,wrong=wrong,drop=partial[x],corrupt=corrupt[x],
                                  **baselines(obs,x,counts))
                    fc['goals']+=1
                    fc['need']+=1-expected_y
                    fc['use_error']+=int(correct!=expected_y)
                    fc['wrong_error']+=int(wrong!=expected_y)
                    fc['wrong_basis']+=int(alt!=roots)
                    fc['drop_unknown']+=int(partial[x]<0)
                    fc['wrong_hidden']+=int(wrong==correct and alt!=roots)
                    movement['stale_definite']+=int(partial[x]<0)
                    movement['correct_repair']+=int(corrupt[x]>=0 and corrupt[x]!=expected_y)
                    movement['unaffected']+=int(corrupt[x]==expected_y)
                    movement['bad_rejected']+=int(not noisy)
                for method,v in variants.items():
                    metrics(summary[method],expected_y,v,unchanged,backup)
                comparison.append(dict(record,variants=variants))
    for a in (1,2,4,8):
        h=frozenset([members(a),members(15-a)])
        name='alias'+str(a)
        g,v,n=reconstruct(name,course(name,h,TRAIN))
        require(len(g)==1 and v[15-a]==0 and vector(h)[15-a]==1,'outside family')
    require(not reconstruct('no-fit',[(j,k,0) for j,k in enumerate(TRAIN,1)])[0],'no fit')
    require(not receipts and not calls and not cards and not learned,'unmatched data')
    # Two structural equations fit every logged snapshot X=U. If X is intervened
    # on, the second world retains U. Neither mechanism is supplied to the learner.
    twins=[dict(u=u,x=u,y=int(u&1!=0),swap_direct=int(u&1==0),swap_common=int(u&1!=0)) for u in TRAIN]
    require(all(t['swap_direct']!=t['swap_common'] for t in twins),'causal ambiguity')
    put(out/'score.json',dict(worlds=len(worlds),runs=total,history=len(history),cards=len(runs),
            reads=len(lesson)-1,results=summary,classes=family,revision=movement,roles=roles,
            correction_call_seconds=sum(repair_seconds),causal_counterexample=twins))
    put(out/'detail.json',comparison)
