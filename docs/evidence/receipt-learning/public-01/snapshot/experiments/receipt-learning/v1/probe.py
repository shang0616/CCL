"""Hand counterexamples and a separate deterministic reversal. Never scored as public worlds."""
from run import append, require, put
from chain import choose, observe, commit, bind, evidence, request, sha
from world import World

def item(t,value=1,valid=True):
    return dict(item=91,v=t,root=f'91@{t}',value=value,valid=valid)

def event(i,a,hit):
    return dict(kind=1,id=i,c=0,arm=a,t=i,receipt=item(i-1+hit))

def run(s):
    p = dict(c=0,item=91,t=10,mask=3,order=[0,1])
    req = request('demo','read',p)
    a = [event(i,int(i>4),int(i in (1,5,6,7))) for i in range(1,9)]
    b = [event(i,int(i>4),int(i in (1,2,5,6,7))) for i in range(1,9)]
    def check(key,h,want,r=req,execute=False):
        result = choose(s,key,r,h)
        entry = dict(key=key,history=h,request=r,choice=result)
        if execute and result['arm'] in (0,1):
            def current(arm,obj):
                assert obj==91
                return item(10-arm)
            entry['event'],entry['proof'] = observe(s,key,r,result['arm'],set(),current)
        append(s.dir/'probes.jsonl',entry)
        require(result['arm']==want,key)
        return entry
    orig = check('original',a,1,execute=True)
    check('swap',[dict(x,arm=1-x['arm']) for x in a],0,execute=True)
    check('empty',[],0,execute=True)
    check('rename',a,1,dict(req,item=812))
    check('reverse',a,1,dict(req,order=[1,0]))
    def revoke(h,*ids):
        return h+[dict(h[i-1],kind=8) for i in ids]
    check('substitute',revoke(a,5),1,execute=True)
    check('before',b,1,execute=True)
    check('one',revoke(b,5),1)
    check('critical',revoke(b,5,6),0,execute=True)
    check('strict',revoke(b,5,6,7),0)
    restored = check('restored',a,1,execute=True)
    require(orig['proof']['binding']==restored['proof']['binding'],'restore')
    check('repeat',a+[a[4]],1)
    check('only-fact-withdrawal',a+[dict(a[4],kind=9)],1)
    check('non-experience',a+[dict(a[0],kind=k,id=9) for k in (4,5,6,7)],1)
    check('no-right',a,-1,dict(req,mask=0))
    check('only-A',a,0,dict(req,mask=1))
    check('only-B',[],1,dict(req,mask=2))
    check('cold',[],0,execute=True)
    checks = []
    for allowed in (False,True):
        for right_version in (False,True):
            cap = dict(req,mask=3 if allowed else 0)
            offer = dict(cap,arm=0,version=10 if right_version else 9)
            ticket = commit(cap,offer,set())
            checks.append(dict(grant=cap,offer=offer,ticket=ticket))
            require(bool(ticket)==(allowed and right_version),'authorization')
    spent = set()
    real = commit(req,dict(req,arm=0),spent)
    for offer in (dict(req,arm=1),dict(req,arm=0,item=1),dict(req,arm=0,branch='sim'),
                  dict(req,arm=0,world='other'),dict(req,arm=0,action='write')):
        token = commit(req,offer,spent if offer==dict(req,arm=1) else set())
        checks.append(dict(grant=req,offer=offer,ticket=token))
        require(token is None,'duplicate or mismatch')
    for wrong,r in [(dict(req,item=92),item(10)),(dict(req,branch='sim'),item(10)),
                    (req,item(11)),(req,dict(item(10),item=92))]:
        try:
            bind(real,wrong,r)
        except RuntimeError as exc:
            checks.append(dict(ticket=real,request=wrong,r=r,rejected=str(exc)))
        else:
            raise RuntimeError('wrong binding')
    put(s.dir/'denials.json',checks)
    for name,r in [('none',None),('invalid',item(10,0,False)),('late',item(9)),('fact',item(10))]:
        key='receipt-'+name
        ev,proof = observe(s,key,req,0,set(),lambda *_:r)
        row = dict(key=key,request=req,event=ev,proof=proof)
        if name=='fact':
            row['withdrawn']=evidence(s,key+'/withdraw',req,ev['ticket'],r,True)
            require(row['withdrawn']['answer'] is None,'E1 withdrawal')
        require((proof['answer'] is not None)==(name=='fact'),name)
        append(s.dir/'exceptions.jsonl',row)
        check(name+'-stats',[ev],0 if name=='fact' else 1)

    # Earlier A=4/4 B=0/4. Later A=0/6 B=6/6. Paid, paired opportunities.
    data = dict(ids=[91],public=[],hidden=[])
    for t in range(1,21):
        slow = int(t<=8)
        data['public'].append(dict(p,t=t))
        data['hidden'].append(dict(t=t,toggle=91,due=[t+int(a==slow) for a in (0,1)]))
    put(s.dir/'change-clock.json',data)
    env = World(data)
    history,paid = [],set()
    for i in range(20):
        key='change-'+str(i+1)
        q = request('change','teach',env.step())
        ev,proof = observe(s,key,q,i%2,paid,env.read)
        history.append(ev)
        update = choose(s,key,q,history,role='update')
        append(s.dir/'change.jsonl',dict(key=key,request=q,event=ev,proof=proof,update=update))
