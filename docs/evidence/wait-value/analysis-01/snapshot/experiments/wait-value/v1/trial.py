"""Online two-slot offers. No policy is passed a world, a family or a future result."""
from time import perf_counter,process_time
from hashlib import sha256
from random import Random
from fractions import Fraction as F
from lab import rows,put,get,append,require
from exact import LAYOUTS,greedy,prob,update,transit
from live import Lookup,read_one
from chain import sha
from world import World
from judge import reference as oldkg
from policies import baseline

SHARED='early periodic random failure uncertainty one_step KG DP'.split()
EXTRA='hold decay decay_fail nativeKG'.split()
def tape(b,label,dev=False):
    mask,v1,v2,r=LAYOUTS[label]
    def rng(domain):
        seed='dev' if dev else 'chuzhi-wait-20261216'
        return Random(sha256(f'{seed}/{b}/{domain}'.encode()).digest())
    change=rng('latent')
    prev=change.randrange(2)
    cur=prev^int(change.randrange(4)<1)
    u=change.randrange(4)
    nxt=cur^int(label=='shock' or u<r)
    streams=[rng('service-A'),rng('service-B')]
    stock,items,display=rng('stock'),rng('ids'),rng('order')
    public,hidden=[],[]
    ids=[159,283,491,632]
    for t in range(1,7):
        high=prev if t==1 else cur if t<5 else nxt
        p=[6,1+8*high]
        raw=[a.randrange(10) for a in streams]
        draws=raw[:]
        if label=='shared' and t==4:
            draws[1]=hidden[2]['u'][1]
        first=display.randrange(2)
        public.append(dict(t=t,item=items.choice(ids),mask=[2,1,2,mask,2,3][t-1],
                           order=[first,1-first],c=0))
        hidden.append(dict(t=t,raw=raw,u=draws,high=high,p=p,toggle=stock.choice(ids),
                         due=[t+int(x>=y) for x,y in zip(draws,p)]))
    return dict(hidden=hidden,public=public,ids=ids,offer=list(LAYOUTS[label]),
                seedblock=b,rotation=u,coin=rng('slot').randrange(2))

def cap(world,branch,p,balance,active):
    mask=p['mask']
    if p['t'] in (3,5) and not (active and balance):
        mask=0
    return dict(**dict(p,mask=mask),version=p['t'],action='read',world=world,branch=branch)

def warm(s,b,d):
    w=World(d)
    events=[]
    spent=set()
    for a in (1,0):
        p=w.step()
        key=f"warm/{b}/{p['t']}"
        events.append(read_one(s,s,key,cap(str(b),'warm',p,1,1),a,w,spent,5,False))
    put(s.dir/f'warm{b}.json',events)
    return sha(events)

def frame(q,hist):
    return [q[k] for k in 't strict mask v1 v2 risk cost permit left open'.split()]+[len(hist)]+[
        e[k] for e in hist for k in ['t','arm','age']]

def belief(q,hist):
    x=F(1,2)
    for phase in range(1,q['t']+1):
        if phase==2: x=transit(x,1)
        if phase==5: x=transit(x,q['risk'])
        for e in hist:
            if e['t']==phase and e['arm']==1: x=update(x,1-e['age'])
    return x

def other(name,q,hist):
    t=q['t']
    x=belief(q,hist)
    if name in ('KG','nativeKG'):
        v=(q['v1']+q['v2'])//2 if t<=3 else q['v1'] if t==4 else q['v2']
        old=dict(t=t,mask=3 if t in (3,5) else q['permit'],V=v,H=(2 if t==3 else 1 if t<6 else 0),
                 fee=q['cost'],left=q['left'])
        output=oldkg(hist,old,0 if t in (3,5) else -1)
    if t in (4,6):
        if name in ('decay','decay_fail'):
            return baseline('decay',hist,dict(q,mask=q['permit'],H=0,coin=1))['arm']
        if name=='nativeKG': return output[-1]
        return greedy(x,q['permit'])
    if not q['open'] or not q['left']:
        return 0
    if name in ('hold','decay'): return 0
    if t==5 and q['strict']: return 2
    if name=='early': buy=True
    elif name=='periodic': buy=t==5
    elif name=='random': buy=(t==3+2*q['coin'])
    elif name in ('decay_fail','failure'): buy=hist[-1]['age']==1
    elif name=='uncertainty': buy=F(1,4)<=x<=F(3,4)
    elif name=='one_step':
        p=prob(x)
        future=sum(weight*max(F(3,5),prob(update(x,k))) for k,weight in enumerate([1-p,p]))
        buy=(future-max(F(3,5),p))*(q['v2']+(q['v1'] if t==3 else 0))>q['cost']
    elif name in ('KG','nativeKG'): buy=output[-1]==1
    else: raise ValueError(name)
    return 2 if buy else int(t==3)

def decide(s,key,name,q,events):
    st=perf_counter()
    h=[{k:e[k] for k in ('t','arm','age','revoked','extra')} for e in events]
    if name=='DP':
        num,out=s.call('policy',key,frame(q,h))
        require(len(out)==7,('response',out))
        result=dict(call=num,weights=out[:2],values=out[2:5],scale=out[5],pick=out[6])
    else:
        result=dict(pick=other(name,q,h))
    result['wall']=perf_counter()-st
    return result

def play(s,dev):
    lookup=Lookup(s)
    bundle={}
    if dev: tests(s)
    for b in range(1 if dev else 8):
        prefix=warm(s,b,tape(b,'early',dev))
        for label in (['early','natural','late','small'] if dev else LAYOUTS):
            w=f'{b}-{label}'
            env=tape(b,label,dev)
            put(s.dir/(w+'.json'),env)
            bundle[w]=sha(env)
            mask,v1,v2,r=env['offer']
            for strict in (1,0):
                for name in (SHARED if strict else SHARED+EXTRA):
                    start=perf_counter()
                    clock=World(env)
                    clock.step()
                    clock.step()
                    hist=get(s.dir/f'warm{b}.json')
                    head=sha(hist)
                    assert head==prefix
                    branch=str(strict)+'/'+name
                    key=w+'/'+branch
                    left,active=1,1
                    spent=set()
                    for t in (3,4,5,6):
                        p=clock.step()
                        request=cap(w,branch,p,left,active)
                        q=dict(t=t,mask=mask,v1=v1,v2=v2,risk=r,cost=8,strict=strict,
                               permit=request['mask'],left=left,open=active,coin=env['coin'])
                        code=key+'/'+str(t)
                        dec=decide(s,code,name,q,hist)
                        opt=t in (3,5)
                        action=dec['pick']
                        event=None
                        if opt:
                            require(action in ((0,1,2) if t==3 else (0,2)),'invalid action')
                            if action==2:
                                require(active and left,'token')
                                left=0
                            active=int(action==1)
                        if not opt or action==2:
                            event=read_one(s,s if name=='DP' else lookup,code,request,
                                           1 if opt else action,clock,spent,8 if opt else 5,opt)
                            hist.append(event)
                        parent=head
                        head=sha([parent,code,q,action,event])
                        append(s.dir/'rounds.jsonl',dict(key=code,parent=parent,q=q,decision=dec,
                               event=event,head=head))
                    require(not strict or not left,'strict underspend')
                    append(s.dir/'cost.jsonl',dict(key=key,elapsed=perf_counter()-start,fee=10+8*(1-left)))
            s.checkpoint()
        print(b,s.count,s.job.sample(),flush=True)
    put(s.dir/'tapes.json',bundle)

def tests(s):
    from chain import commit
    for label,config in [('opportunity','early'),('wait','late'),('stop','small'),
                         ('natural','natural'),('expired','early'),('denied','early')]:
        mask,v1,v2,r=LAYOUTS[config]
        q=dict(t=3,mask=mask,v1=v1,v2=v2,risk=r,cost=8,strict=0,
               permit=0 if label=='denied' else 2,left=int(label!='expired'),open=1,coin=0)
        events=[dict(t=i+1,arm=1-i,age=0,revoked=0,extra=0) for i in range(2)]
        key='test/'+label
        dec=decide(s,key,'DP',q,events)
        append(s.dir/'tests.jsonl',dict(key=key,decision=dec,q=q,hist=events))
        assert dec['pick']==dict(opportunity=2,wait=1,stop=0,natural=0,expired=0,denied=1)[label]
    d=tape(0,'early',True)
    spent=set()
    cap1=cap('w','b',d['public'][2],1,1)
    result=[]
    for q,a in [(cap1,1),(cap1,1),(cap('w','b',d['public'][4],0,0),1)]:
        result.append(commit(q,dict(q,arm=a),spent))
    result.append(commit(cap1,dict(cap1,arm=1,version=7),set()))
    result.append(commit(cap1,dict(cap1,arm=0),set()))
    assert result[0] and not any(result[1:])
    put(s.dir/'guard.json',result)
