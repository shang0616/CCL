"""Bounded online interaction. The selector sees only an integer history projection."""
from random import Random
from hashlib import sha256
from time import perf_counter,process_time
from lab import APP, append, get, rows, put, packed, require
from chain import sha, commit, bind, evidence
from world import World
from policies import NAMES, baseline

FAMILIES='stable burst flip ramp blind down'.split()
def tape(block,family,dev):
    def rng(tag):
        seed='pilot' if dev else 'chuzhi-recheck-20261216'
        return Random(sha256(f'{seed}/{block}/{tag}'.encode()).digest())
    old=block%2
    v=100 if block<2 else 160
    prices=[3]*5+[18]*5
    rng('quote').shuffle(prices)
    lock=rng('access').randint(1,10)
    change=rng('onset').randint(3,5)
    u0,u1,coin,stock,display,objects=[rng(w) for w in ['A','B','coin','stock','display','item']]
    ids=[91,218,743]
    public,hidden=[],[]
    for t in range(1,17):
        i=t-6
        if i<=0:
            pr=[100,0]
            u=[0,0]
            fee,mask,item,x,m,bit=0,3,91,0,91,0
        else:
            k=i-change
            pr=[60,10] if family=='blind' else [80,20]
            if k>=0:
                if family=='burst' and k<2: pr=[10,80]
                if family=='flip': pr=[10,90]
                if family=='ramp': pr=[max(20,65-15*k),min(80,35+15*k)]
                if family=='blind': pr=[60,90]
                if family=='down': pr=[10,10]
            u=[u0.randrange(100),u1.randrange(100)]
            fee,mask=prices[i-1],1<<old if i==lock else 3
            item,x,m,bit=objects.choice(ids[1:]),display.randrange(2),stock.choice(ids),coin.randrange(5)
        probs=pr[::-1] if old else pr
        public.append(dict(t=t,c=0,mask=mask,item=item,order=[x,1-x],fee=fee,V=v,
                            H=min(3,16-t),coin=bit))
        hidden.append(dict(t=t,p=probs,u=u,toggle=m,due=[t+int(a>=b) for a,b in zip(u,probs)]))
    return dict(ids=ids,old=old,family=family,block=block,onset=change+6,public=public,hidden=hidden)

class Lookup:
    # Compile the finite public E1 interface before drawing a world.
    def __init__(self,s):
        self.kernels={}
        for a in (1,2):
            for t in (4,5):
                for sign in (-1,1):
                    row=dict(kind=1,slot=1,version=1,source=a,world=1,begin=t,end=t,prop=5,sign=sign,a=0,b=0)
                    self.kernels[sha([row])]=s.call('e1',f'kernel/{a}/{t}/{sign}',[row])
    def call(self,role,key,facts):
        assert role=='e1'
        return self.kernels[sha(facts)]

def view(p,left):
    return dict(t=p['t'],mask=p['mask'],fee=p['fee'],V=p['V'],H=p['H'],coin=p['coin'],left=left)

def kg(s,key,h,q,first=-1):
    frame=[q['t'],int(first>=0),q['mask'],q['fee'],q['V'],q['H'],q['left'],first,len(h)]
    for e in h:
        frame.extend([e['t'],e['arm'],e['age'],e['revoked']])
    n,r=s.call('policy',key,frame)
    require(len(r)==12,'CCL selector response')
    return dict(call=n,arm=r[-1],refs=r[0],strong=r[1:3],outcomes=r[3:7],info=r[7:9],score=r[9:11])

def decide(s,key,name,h,q,first=-1):
    st,ct=perf_counter(),process_time()
    # Deliberately strip external receipt identities before the baseline sees an event.
    legal=[{k:e[k] for k in ('t','arm','age','extra','revoked')} for e in h]
    r=kg(s,key,legal,q,first) if name=='KG' else baseline(name,legal,q,first)
    r.update(wall=perf_counter()-st,host_cpu=process_time()-ct)
    return r

def grant(p,branch,world,left,prior):
    extra=prior!=-1
    rights=p['mask']
    if extra:
        rights=(rights & ~(1<<prior)) if left>0 and p['H']>0 else 0
    return dict(t=p['t'],version=p['t'],world=world,branch=branch+('/verify' if extra else '/goal'),
                item=p['item'],order=p['order'],mask=rights,c=p['c'],action='read')

def read_one(s,adapter,key,q,arm,env,spent,fee,extra):
    token=commit(q,dict(q,arm=arm),spent)
    require(token is not None,'unauthorized proposal')
    append(s.dir/'commit.jsonl',dict(key=key,ticket=token,price=fee))
    r=env.read(arm,q['item'])
    fact=evidence(adapter,key,q,token,r)
    return dict(t=q['t'],arm=arm,age=q['t']-r['v'],ticket=token,extra=int(extra),
                receipt=r,revoked=0,price=fee,proof=fact)

def prefix(s,old,dev):
    w=World(tape(old,'stable',dev))
    h=[]
    spent=set()
    for j in range(6):
        p=w.step()
        r=grant(p,'course',str(old),0,-1)
        h.append(read_one(s,s,f'warm/{old}/{j+1}',r,j%2,w,spent,5,False))
    put(s.dir/f'warm{old}.json',h)
    return sha(h)

def play(s,dev):
    adapter=Lookup(s)
    heads=[prefix(s,i,dev) for i in range(2)]
    if dev:
        probes(s)
    bundle={}
    for block in range(1 if dev else 4):
        for family in (['flip'] if dev else FAMILIES):
            world=f'{block}-{family}'
            data=tape(block,family,dev)
            put(s.dir/(world+'.json'),data)
            bundle[world]=sha(data)
            for paid in (0,1):
                for name in NAMES:
                    s.checkpoint()
                    st,ct=perf_counter(),process_time()
                    w=World(data)
                    for _ in range(6): w.step()
                    h=get(s.dir/f'warm{block%2}.json')
                    head=sha(h)
                    assert head==heads[block%2]
                    spent=set()
                    branch=f'{name}/{paid}'
                    left=4*paid
                    for _ in range(10):
                        p=w.step()
                        key=f"{world}/{branch}/{p['t']}"
                        q=view(p,left)
                        dec=decide(s,key,name,h,q)
                        cap=grant(p,branch,world,left,-1)
                        channel=dec['arm']
                        gate=s if name=='KG' else adapter
                        primary=read_one(s,gate,key,cap,channel,w,spent,5,False)
                        h.append(primary)
                        locked=sha(primary['proof'])
                        decision=None
                        extra=None
                        if paid:
                            decision=decide(s,key+'/probe',name,h,q,channel)
                            if decision['arm']!=-1:
                                cap=grant(p,branch,world,left,channel)
                                extra=read_one(s,gate,key+'/probe',cap,decision['arm'],w,spent,p['fee'],True)
                                h.append(extra)
                                left-=1
                        require(locked==sha(primary['proof']),'answer changed')
                        parent,head=head,sha([head,primary,extra])
                        append(s.dir/'rounds.jsonl',dict(key=key,q=q,choice=dec,primary=primary,locked=locked,
                            probe=decision,extra=extra,parent=parent,head=head))
                    append(s.dir/'cost.jsonl',dict(world=world,method=name,paid=paid,wall=perf_counter()-st,
                           host_cpu=process_time()-ct,queries=10+4*paid-left))
        print('finished block',block,s.count,s.job.sample(),flush=True)
    put(s.dir/'worlds.json',bundle)

def probes(s):
    # All are hypothetical projections except the separately authorized pilot interactions.
    p=tape(0,'flip',True)['public'][6]
    q=dict(view(p,4),mask=3,V=100,fee=3,H=3)
    h=get(s.dir/'warm0.json')
    # Same tick two nearly uncertain channels after a surprising observation.
    def check(label,h,q,first=-1):
        v=kg(s,'check/'+label,h,q,first)
        append(s.dir/'checks.jsonl',dict(label=label,h=h,q=q,first=first,v=v))
        return v
    a=check('start',h,q)
    flip=[dict(e,age=1-e['age']) for e in h]
    b=check('swap',flip,q)
    assert a['arm']!=b['arm']
    lost=check('revoke',[dict(e,revoked=1) for e in h],q)
    assert lost['strong']==[500,500]
    saved=check('restore',get(s.dir/'warm0.json'),q)
    assert saved['score']==a['score'] and saved['arm']==a['arm']
    assert check('deny',h,dict(q,mask=0))['arm']==-1
    sample=[dict(arm=0,t=7,age=1,revoked=0)]
    cheap=check('cheap',sample,q,0)
    for key,other in [('costly',dict(q,fee=18)),('end',dict(q,H=0)),('empty',dict(q,left=0)),
                      ('locked',dict(q,mask=1))]:
        assert check(key,sample,other,0)['arm']==-1
    # A prior giving two equal posteriors makes the next legal probe informative.
    matched=[dict(arm=1,t=6,age=1,revoked=0)]+sample
    test=check('disagreement',matched,q,0)
    assert 1 in (test['arm'],cheap['arm'])
    assert check('expensive',matched,dict(q,fee=18),0)['arm']==-1
    assert check('last',matched,dict(q,H=0),0)['arm']==-1
    assert check('no-budget',matched,dict(q,left=0),0)['arm']==-1
    assert check('no-permission',matched,dict(q,mask=1),0)['arm']==-1
    # A mistaken feedback, its removal and an independent substitute.
    bad=[dict(arm=0,t=6,age=1,revoked=0)]
    for label,hh in [('bad',bad),('removed',[dict(bad[0],revoked=1)]),
                     ('preserved',[dict(arm=0,t=5,age=1,revoked=0),dict(bad[0],revoked=1)])]:
        check(label,hh,q)
    cap=grant(p,'guard','demo',4,-1)
    spent=set()
    token=commit(cap,dict(cap,arm=0),spent)
    assert token
    tests=[]
    for req,arm in [(cap,1),(grant(p,'guard','demo',0,0),1),(grant(p,'guard','demo',4,0),0),
                    (dict(cap,mask=0),0)]:
        answer=commit(req,dict(req,arm=arm),spent)
        tests.append([req,arm,answer])
        assert answer is None
    assert commit(cap,dict(cap,version=0,arm=0),set()) is None
    put(s.dir/'guard.json',tests)
    # Entire old-arm-only visible histories are identical while B differs.
    d=tape(0,'blind',True)
    alt=tape(0,'blind',True)
    for e in alt['hidden'][6:]:
        e['p'][1]=10
        e['due'][1]=e['t']+int(e['u'][1]>=10)
    traces=[]
    for data in [d,alt]:
        world=World(data)
        trace=[]
        for i in range(16):
            now=world.step()
            if i>=6:
                trace.append([dict(now,mask=1),world.read(0,now['item'])])
        traces.append(trace)
    assert traces[0]==traces[1]
    put(s.dir/'blind.json',dict(visible=traces,hidden=[d,alt]))
