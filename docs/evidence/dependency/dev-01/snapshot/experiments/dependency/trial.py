"""Only teaching receipts reach the learner. Learned bindings are projected into E1."""
from chain import commit
from run import require,append,put
from environment import PAIRS,TEST,systems,outcome
from engine import FIELDS

def learn(s,key,events):
    cid,out=s.call('discover',key,[len(events)]+[v for e in events for v in e])
    require(100 in out,'response')
    i=out.index(100)
    n=out[i+1]
    require(i==2*n and len(out)==i+18+4*(n==1),'shape')
    plans=[out[j:j+2] for j in range(0,i,2)]
    result=dict(key=key,call=cid,options=plans,states=out[i+2:i+18],wire=out[i+18:])
    append(s.dir/'learned.jsonl',result)
    return result

def obtain(s,spent,w,t,x,fn,ok=True):
    req=dict(world=w,branch='lesson',item=x,version=t,t=t,mask=int(ok),action='read')
    grant=commit(req,dict(req,arm=0),spent)
    require(bool(grant)==ok and not commit(req,dict(req,arm=0),spent),'permission')
    value=fn(x) if grant else None
    append(s.dir/'lessons.jsonl',dict(request=req,ticket=grant,value=value))
    return [t,x,value]

def encode(paths,x,expiration=False):
    # A single root can have only one E1 role. Shared endpoints go on the A side.
    roles={r:5 for r in (1,2,4,8)}
    edges=[]
    for p in paths:
        bits=[r for r in roles if p&r]
        if len(bits)==1:
            roles[p]=0
        elif len(bits)==2:
            edges.append(bits)
    for left,right in edges:
        if roles[left]==2 or roles[right]==1:
            left,right=right,left
        roles[left],roles[right]=1,2
    rows=[]
    def fact(kind,slot,prop,a=0,b=0):
        rows.append(dict(zip(FIELDS,[kind,slot,1,slot,1,1,4 if expiration and kind==1 else 9,prop,1,a,b])))
    for r,prop in roles.items():
        fact(1,r.bit_length(),prop)
    for a,b in edges:
        if roles[a]==2:
            a,b=b,a
        fact(3,len(rows)+1,0,a.bit_length(),b.bit_length())
    for r in roles:
        if not r&x:
            rows.append(dict(zip(FIELDS,[10,r.bit_length(),1]+[0]*8)))
    return rows

def deploy(s,w,result,targets):
    require(len(result['options'])==1,'ambiguous binding')
    for tag,rule in [('use',result['options'][0]),('wrong',result['wire'][2:])]:
        for x in targets:
            key=f'{w}/{tag}/{x}'
            cid,card=s.call('e1',key,encode(rule,x))
            append(s.dir/'deployed.jsonl',dict(key=key,call=cid,card=card))

def play(s,dev):
    # This batch uses E1 prop 0 (P), not F's fixed prop 5. Keep the same raw meter.
    evidence=s.bridge.evidence
    s.bridge.evidence=lambda rows,_:evidence(rows,0)
    spent=set()
    obtain(s,spent,'guard',1,1,None,False)
    for i,(family,paths) in enumerate(systems(dev)):
        w=f'w{i}'
        fn=lambda x:outcome(paths,x)
        events=[obtain(s,spent,w,j,x,fn) for j,x in enumerate(PAIRS,1)]
        learned=learn(s,w+'/full',events)
        deploy(s,w,learned,TEST)
        revoked=events+[[-6,0,0]]
        learn(s,w+'/drop',revoked)
        # An explicit counterfactual branch. No authority or evidence attached.
        learn(s,w+'/corrupt',revoked+[[7,12,1-events[5][2]]])
        new=obtain(s,spent,w,7,12,fn)
        learn(s,w+'/recover',revoked+[new])
        if family=='disjoint':
            name=w+'b'
            lesson=[obtain(s,spent,name,j,x,fn) for j,x in enumerate((1,6,7,10,11,12,13),1)]
            result=learn(s,name+'/match',lesson)
            deploy(s,name,result,(3,5,9))
        if i==0:
            s.call('e1','expiration',encode(learned['options'][0],15,True))
    for a in (1,2,4,8):
        w='alias'+str(a)
        log=[obtain(s,spent,w,j,x,lambda u:outcome([a,15-a],u)) for j,x in enumerate(PAIRS,1)]
        learn(s,w,log)
    learn(s,'no-fit',[[j,x,0] for j,x in enumerate(PAIRS,1)])
    put(s.dir/'targets.json',systems(dev))
