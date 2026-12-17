"""Independent backward proofs, full wire replay and paired outcome accounting."""
from collections import Counter,defaultdict
from itertools import product
from statistics import mean
from run import get,rows,require,put,packed,digest
from launch import earlier,lab,R5
from preflight import bits,views,candidates,routes
from preflight import actual,classify,schedule
from environment import cases
from oracle import Fact,decode,expected

def code(proof):
    top,left,right=proof
    return top*256+left*16+right

def leaves(p):
    z,l,r=p
    return l|r|((z&12)<<2)

def features(rules,mask):
    return [routes(h,bits(mask)) for h in product(*rules)]

def after(rules,truth,normal,paid):
    out=[]
    for i,choices in enumerate(rules,1):
        if i in (normal,paid):
            outcome=lambda h:any(bits(m)<=bits(12) for m in h)
            choices=[h for h in choices if outcome(h)==outcome(truth[i-1])]
        out.append(choices)
    return out

def assess(paths,true,cost):
    state,shared=classify(paths)
    wrong=(state==0 and bool(true)) or (state in (2,3,4) and not true) or not shared<=true
    gross=-8 if wrong else (4 if state in (0,3,4) else int(state==2))
    return Counter(n=1,paid=cost,delivered=int(not wrong and gross==4),status_only=int(state==2),
                   split=int(state==1),errors=int(wrong),gross=gross,net=gross-cost)

def review(d,out,dev):
    calls=earlier('audit').wires(d)
    raw=rows(d/'calls.jsonl')
    worlds=get(d/'worlds.json')
    require(worlds==get_as_json(cases(dev)),'deck')
    receipts=iter(rows(d/'receipts.jsonl'))
    lessons=iter(rows(d/'relationships.jsonl'))
    cards=iter(rows(d/'qualified.jsonl'))
    moves=iter(rows(d/'decisions.jsonl'))
    n=0
    fees=Counter()
    seen=set()
    def receive(w,i,why,t,m,value):
        event=next(receipts)
        r=dict(world=w,branch='XYZ'[i],action='read',t=t,version=t,item=m,mask=int(why!='denied'))
        p=dict(r,arm=0)
        ticket=dict(p,fee=1,seal=digest(packed(p))) if r['mask'] else None
        key=(w,i,t)
        require(key not in seen and event==dict(request=r,ticket=ticket,reason=why,value=value,after=n),'read order')
        seen.add(key)
        fees[why]+=1
    def consume(role,key,path):
        nonlocal n
        n+=1
        tag,name,frame,lines,sha=calls.pop(n)
        program=raw[n-1]['raw'][0]
        require((role,key)==(tag,name) and program['program']==str(path.relative_to(lab.ROOT))
                and program['source_sha']==digest(path.read_bytes()),'identity '+key)
        return frame,lines,sha
    def relearn(w,stage,i,log):
        frame,lines,_=consume('r5',w+'/'+stage+'/'+'XYZ'[i],R5)
        require(frame==[len(log)]+[z for j,(m,y) in enumerate(log,1) for z in (j,m,y)],'R5 history')
        opts=candidates(log)
        pairs=[list(t) if len(t)==2 else [t[0],0] for t in opts]
        states=[]
        for m in range(16):
            ys={int(any(bits(p)<=bits(m) for p in h)) for h in opts}
            states.append(ys.pop() if len(ys)==1 else -1)
        prefix=sum(pairs,[])+[100,len(opts)]+states
        require(list(map(int,lines[:len(prefix)]))==prefix and
                next(lessons)==dict(options=pairs,call=n),'R5 model')
        return opts
    def evidence(key,removed=0,expire=0):
        frame,lines,sha=consume('e1',key,lab.base.E1)
        facts=[dict(vars(Fact(*frame[j:j+11]))) for j in range(8,len(frame),11)]
        require(frame[:8]==[len(facts),1,5,5,16,0,0,0],'E1 header')
        for j,f in enumerate(facts[:9]):
            require(f==dict(kind=1,slot=j+1,version=1,source=j+1,world=1,begin=1,
                    end=4 if j in bits(expire) else 9,prop=5,sign=1,a=0,b=0),'E1 eligibility')
        require([f['slot']-1 for f in facts[9:] if f['kind']==10]==sorted(bits(removed))
                and len(facts)==9+len(bits(removed)),'withdraw')
        target=expected({'query':frame[1:8]},facts)
        record=next(cards)
        mask=511-removed-expire
        require(decode(lines)==target and record['call']==n and record['mask']==mask and
                sum(2**(node[1]-1) for node in target['nodes'])==mask and
                all(record['card'][k]==z for k,z in target.items()) and record['card']['frame']==sha,'proof filter')
        return mask
    def decision(key,models,current,later=None,normal=0):
        frame,lines,_=consume('compose',key,lab.APP)
        item=next(moves)
        expect=[*map(len,models),current,current if later is None else later,normal,int(later is not None)]
        for options in models:
            for rule in options:
                expect+=list(rule)+[0]*(2-len(rule))
        require(frame==expect and (item['key'],item['call'])==(key,n),'composition input')
        if not all(models):
            require(lines==['5'] and item['phases']==[dict(state=5,common=[],proofs=[])] and not item['action'],'no fit')
            return 0
        response=[]
        masks=[current] if later is None else [current,later]
        require(len(item['phases'])==len(masks),'phase count')
        for mask,phase in zip(masks,item['phases']):
            proofs=features(models,mask)
            state,shared=classify(proofs)
            require(phase['state']==state and sorted(phase['common'])==sorted(map(code,shared))
                    and list(map(sorted,phase['proofs']))==[sorted(map(code,t)) for t in proofs],'certificate '+key)
            for a in phase['proofs']:
                response.extend([len(a),*a])
            response+=phase['common']+[-2,state]
        pick=0 if later is None else schedule(models,bits(later),normal)
        require(item['action']==pick and list(map(int,lines))==response+[pick],'schedule or raw')
        return pick
    trace=[]
    summary=defaultdict(Counter)
    paired=defaultdict(lambda:defaultdict(list))
    effects=Counter()
    masks_by_family={}
    for idx,c in enumerate(worlds):
        w='w'+str(idx)
        h=c['truth']
        target=511-c['drop']-c['expire']
        normal=c['normal']
        log=views(c)
        models=[]
        for i,bank in enumerate(log):
            for t,(m,y) in enumerate(bank,1):
                receive(w,i,'teaching',t,m,y)
            models.append(relearn(w,'fit',i,bank))
        original=models.copy()
        now=evidence(w+'/now')
        pick=decision(w+'/choose',models,now,target,normal)
        first=n
        cname=c['name']
        before=features(original,now)
        initial=classify(before)[0]
        if not c['ood']:
            prefix=tuple(calls_raw['raw'][0]['sha'] for calls_raw in raw[first-5:first])
            require(masks_by_family.setdefault(cname,prefix)==prefix,'twin leak')
            require(initial>=2 and initial<=4 and actual(h,now) in before,'current scope')
        for channel,reason in [(pick,'paid'),(normal,'natural')]:
            if channel:
                i=channel-1
                y=int(any(bits(p)<=bits(12) for p in h[i]))
                receive(w,i,reason,6,12,y)
                log[i].append((12,y))
                models[i]=relearn(w,reason,i,log[i])
        live=evidence(w+'/change',c['drop'],c['expire'])
        decision(w+'/after',models,live)
        later_call=n
        require(after(original,h,normal,pick)==models,'illegal update')
        truth=actual(h,live)
        later=features(models,live)
        status,shared=classify(later)
        detail=dict(w=w,case=cname,initial=initial,choice=pick,normal=normal,final=status,
                    common=sorted(map(code,shared)),true=sorted(map(code,truth)),calls=[first,later_call])
        if c['ood']:
            summary['outside'].update(assess(later,truth,0))
            receive(w,0,'diagnostic',7,c['ood'],1)
            log[0].append((c['ood'],1))
            models[0]=relearn(w,'diagnostic',0,log[0])
            require(models[0]==[],'contradicted')
            decision(w+'/check',models,live)
            effects['no_fit']+=1
        else:
            require(truth in later and all(routes(o,bits(live))==actual(o,live) for o in product(*models)),'joint truth')
            eligible=[i for i in (1,2) if len(original[i-1])>1 and i!=normal]
            first_gap=eligible[0] if eligible else 0
            arms=dict(stop=0,incomplete=first_gap if initial!=4 else 0,
                      current=first_gap if initial==2 else 0,first=first_gap,scheduled=pick)
            detail['arms']={}
            for arm,a in arms.items():
                poss=features(after(original,h,normal,a),live)
                outcome=assess(poss,truth,int(a>0))
                summary[arm].update(outcome)
                paired[cname][arm].append(outcome['net'])
                detail['arms'][arm]=[a,classify(poss)[0],outcome['net']]
            effects['initial_'+str(initial)]+=1
            effects['final_'+str(status)]+=1
            effects['future_without_'+str(classify(features(original,live))[0])]+=1
            old=actual(h,now)
            require(truth<=old,'nonmonotone')
            effects['must_lose']+=int(not truth)
            effects['lost_correct']+=int(not truth and status==0)
            effects['kept_stale']+=int(not truth and status in (2,3,4))
            effects['still_valid']+=int(bool(truth))
            effects['retained']+=int(bool(truth) and status in (2,3,4))
            effects['collateral']+=int(bool(truth) and status==0)
            effects['partial_loss']+=int(bool(truth) and truth!=old)
            effects['alt_certified']+=int(bool(truth) and truth!=old and bool(shared))
            effects['independent']+=int(any(not leaves(s)&leaves(t) for s in truth for t in old-truth))
            effects['stale_proofs']+=len(old-truth)
            effects['certificates_left']+=len(truth)
            effects['root_collapse']+=int(status==2 and bool(set.intersection(*[{leaves(p) for p in group} for group in later])))
            effects['only_shared_leaf']+=int(any(p and q and p&q for z,p,q in old))
        original_v=evidence(w+'/rollback')
        require(decision(w+'/replay',original,original_v,target,normal)==pick and
                raw[first-1]['raw'][0]['sha']==raw[n-1]['raw'][0]['sha'] and
                decode_output(raw[first-1])==decode_output(raw[n-1]),'replay')
        trace.append(detail)
    receive('guard',0,'denied',1,12,None)
    require(not calls and n==len(raw) and all(next(it,None) is None for it in (receipts,lessons,cards,moves)),'coverage')
    means={k:{arm:mean(v) for arm,v in by.items()} for k,by in paired.items()}
    equal={a:mean(v[a] for v in means.values()) for a in means[next(iter(means))]}
    put(out/'score.json',dict(calls=n,fees=fees,results=summary,groups=means,equal=equal,effects=effects,
            roles=Counter(r['role'] for r in raw)))
    put(out/'cases.json',trace)

def get_as_json(value):
    import json
    return json.loads(packed(value))

def decode_output(record):
    import base64,json
    return json.loads(base64.b64decode(record['raw'][0]['stdout64']))['output']
