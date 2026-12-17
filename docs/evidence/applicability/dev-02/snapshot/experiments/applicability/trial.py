"""Synthetic matching ledger. Only decide() sends history to the CCL learner."""
from hashlib import sha256
from random import Random
from itertools import product, chain
from run import append, require, put, get
from chain import sha, commit, evidence

def rnd(domain, name):
    return Random(sha256((domain+'/'+name).encode()).digest())

def make(domain,i,j,flip):
    # IDs, attributes, query order, and operation list are invariant within twins.
    bits=list(product(range(2),repeat=3))
    ids=rnd(domain,'ids').sample(range(100,900),24)
    profiles=[]
    lookup={}
    for role in range(3):
        for version in (1,2):
            for k,x in enumerate(bits):
                item=ids[8*role+(k if version==1 else 7-k)]
                profiles.append([item,version,*x])
                lookup[role,version,x]=[item,version]
    rnd(domain,'observations').shuffle(profiles)
    deck=[(l,r) for l,r in product(bits,repeat=2) if (sum(l)+sum(r))%2==0]
    rnd(domain,'attempts').shuffle(deck)
    versions={}
    rng=rnd(domain,'editions')
    for side in (0,1):
        for x in bits:
            versions[side,x]=rng.sample([1,1,2,2],4)
    ops=[]
    refs=rnd(domain,'op').sample(range(1000,8000),32)
    actual={}
    for ref,(l,r) in zip(refs,deck):
        ops.append([ref,*lookup[0,versions[0,l].pop(),l],*lookup[1,versions[1,r].pop(),r]])
        actual[ref]=l[i]^r[j]
    # Shuffle the delivery queue separately. Only the foreign key changes between twins.
    queues=[sorted(k for k,v in actual.items() if v==y) for y in (0,1)]
    for z,q in enumerate(queues):
        rnd(domain,'queue'+str(z)).shuffle(q)
    schedule=rnd(domain,'delivery').sample([0,1]*16,32)
    queue=[queues[y^flip].pop() for y in schedule]
    fresh=[lookup[2,1,x] for x in bits]
    queries=[l+r for l,r in product(fresh,repeat=2)]
    rnd(domain,'questions').shuffle(queries)
    return profiles,ops,queries,queue,{r:t^flip for r,t in actual.items()}

def read(s,w,branch,t,ref,answer,spent,allow=True):
    req=dict(world=w,branch=branch,item=ref,t=t,version=t,mask=int(allow),action='read')
    ticket=commit(req,dict(req,arm=0),spent)
    key=f'{w}/{branch}/{t}'
    append(s.dir/'permissions.jsonl',dict(key=key,request=req,ticket=ticket))
    if not ticket:
        require(not allow,'unexpected refusal')
        return None
    # F's fee=1 is one consumed permission. Value accounting prices a probe at two.
    require(allow and commit(req,dict(req,arm=0),spent) is None,'reuse')
    receipt=dict(item=ref,v=t,root=f'{ref}@{t}',valid=True,value=answer())
    result=evidence(s,key,req,ticket,receipt)
    require(result['answer']==receipt['value'] and result['root']==receipt['root'],'bad evidence')
    data=dict(key=key,raw=receipt,call=result['call'],proof=result['binding'],
              value=result['answer'],price=1 if branch=='teach' else 2)
    append(s.dir/'receipts.jsonl',data)
    return data

def decide(s,w,stage,history,goals,ask=0):
    parts=[*history,goals]
    frame=[*map(len,parts),ask,*chain.from_iterable(chain.from_iterable(parts))]
    call,out=s.call('learn',w+'/'+stage,frame)
    require(out and out[0]!=900 and len(out)==46+out[0]+len(goals)*2,'learner response')
    p=out[0]+1
    result=dict(world=w,stage=stage,call=call,roots=out[1:p],witness=out[p:p+44],
                count=out[p+44],plan=out[p+45::2],ask=out[p+46::2])
    append(s.dir/'plans.jsonl',result)
    return result

def reload_history(s,w,seal):
    data=get(s.dir/(w+'.json'))
    require(sha(data)==seal,'tampered checkpoint')
    return data['history'],data['goals']

def branch(s,w,seal,flip,spent):
    (p,o,r),qs=reload_history(s,w,seal)
    val={(a,b):x for a,b,*x in p}
    def bits(q):
        return val[tuple(q[:2])]+val[tuple(q[2:])]
    # Auxiliary branch for the first pair only. Leave two competing explanations.
    pool={k for k,*q in o if bits(q)[0]!=bits(q)[1]}
    ids=[root for root,k,y in r if k in pool]
    require(len(ids)==16,'ablation')
    drop=[[k,0,-1] for k in ids]
    one=next(q for q in qs if bits(q)==[1,0,0,0,0,0])
    for n,tag in [(14,'two'),(15,'one'),(16,'lost')]:
        decide(s,w,tag,[p,o,r+drop[:n]],qs)
    reduced=[p,o,r+drop]
    decide(s,w,'duplicate',[p,o,r+[r[0]]],qs)
    bid=decide(s,w,'seek',reduced,[one],1)
    require(bid['ask']==[1],'no check proposed')
    ref=9001
    require(read(s,w,'denied',33,ref,None,spent,False) is None,'unauthorized')
    decide(s,w,'denied',reduced,[one],0)
    event=read(s,w,'probe',33,ref,lambda:bits(one)[0]^bits(one)[3]^flip,spent)
    added=[*o,[ref,*one]]
    updated=r+drop+[[33,ref,event['value']]]
    decide(s,w,'updated',[p,added,updated],qs)
    decide(s,w,'remove_probe',[p,added,updated+[[33,0,-1]]],qs)
    # Separate, observationally identical world with a four-position dependency.
    a=read(s,w,'outside',33,ref,lambda:sum(bits(one)[k] for k in (1,2,4,5))%2^flip,spent)
    conflict=[*r,[33,ref,a['value']]]
    decide(s,w,'outside',[p,added,conflict],qs)
    decide(s,w,'exclude',[p,added,conflict+[[33,0,-1]]],qs)
    h,q=reload_history(s,w,seal)
    decide(s,w,'restore',h,q)

def play(s,dev):
    spent=set()
    if dev:
        # Reject an absent target at admission before collecting any observations.
        bad=[1,0,0,1,0, 10,1,0,0,1, 10,1,11,1]
        missing,output=s.call('reject','missing-profile',bad)
        require(output==[900],'unknown profile')
    cases=list(product(range(3),range(3),range(2))) if not dev else [(0,0,1)]
    for i,j,flip in cases:
        w=f'w{i}{j}{flip}'
        domain=('development' if dev else 'chuzhi-r1-20261216')+f'/{i}/{j}'
        p,o,q,queue,truth=make(domain,i,j,flip)
        r=[]
        for t,k in enumerate(queue,1):
            row=read(s,w,'teach',t,k,lambda:truth[k],spent)
            r.append([t,k,row['value']])
        cp=dict(world=w,history=[p,o,r],goals=q,schema=1)
        put(s.dir/(w+'.json'),cp)
        seal=sha(cp)
        append(s.dir/'checkpoints.jsonl',dict(world=w,seal=seal,domain=domain))
        h,goals=reload_history(s,w,seal)
        decide(s,w,'main',h,goals)
        decide(s,w,'empty',[p,o,[]],q)
        # Change all old left observations only. Goal IDs, bits, refs and order unchanged.
        old={row[1] for row in o}
        altered=[[item,v,*[x^int(item in old) for x in xs]] for item,v,*xs in p]
        decide(s,w,'invert',[altered,o,r],q)
        # Change all numbers, column names and physical row order at once.
        def rename(z):
            return 25000-z
        def pair(a,b,c,d):
            return [rename(a),b,rename(c),d]
        remap=[[rename(a),v,y,z,x] for a,v,x,y,z in reversed(p)]
        ops=[[rename(k),*pair(*a)] for k,*a in reversed(o)]
        receipts=[[rename(k),rename(t),y] for k,t,y in reversed(r)]
        decide(s,w,'rename',[remap,ops,receipts],[pair(*a) for a in reversed(q)])
        if i==j==0:
            branch(s,w,seal,flip,spent)
        print('done',w,s.count,flush=True)
    if dev:
        # Admission only: previously spent nonce, wrong version, forged item and missing profile.
        req=dict(world='dev',branch='guard',t=3,version=3,item=9,mask=1,action='read')
        tests=[dict(req,arm=0,version=2),dict(req,arm=0,item=8),dict(req,arm=1)]
        for z in tests:
            require(commit(req,z,spent) is None,'guard')
        put(s.dir/'guard.json',dict(denied=tests,missing=missing))
