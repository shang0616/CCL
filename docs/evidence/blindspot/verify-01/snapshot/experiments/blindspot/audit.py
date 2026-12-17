"""Evaluator: models as 64-bit behaviour signatures, independent of the CCL interpreter."""
from itertools import product
from collections import defaultdict,Counter
from run import rows,put,require,get
from launch import earlier
from preflight import opt,space,BANK,BASE,GATES
wire=earlier('audit')

def bit(x,k):
    return (x//(2**k))%2

def actual(c,x):
    i,j,s,lits=c['rule']
    prediction=int(bit(x,i)!=bit(x,j))
    if s:
        prediction=1-prediction
    if lits and not any(bit(x,k)!=v for k,v in lits):
        prediction=1-prediction
    return prediction

def votes(pool,x):
    return [bit(BANK[i],x) for i in pool]

def unanimous(pool,x):
    labels=set(votes(pool,x))
    return labels.pop() if len(labels)==1 else -1

def observe(pool,x,v):
    return [i for i in pool if bit(BANK[i],x)==v]

def majority(v):
    return int(sum(2*y-1 for y in v)>0)

def tree(rows):
    def fit(a,b,c):
        def leaf(x):
            t=bit(x,a)
            return t,bit(x,c if t else b)
        groups=defaultdict(list)
        for x,y in rows:
            groups[leaf(x)].append(y)
        result={k:majority(v) for k,v in groups.items()}
        return lambda x:result.get(leaf(x),0)
    return max((fit(*v) for v in product(range(6),repeat=3)),
               key=lambda f:sum(f(x)==y for x,y in rows))

def nearest(train,x):
    distances=[(x^z).bit_count() for z,y in train]
    return majority(y for (z,y),d in zip(train,distances) if d==min(distances))

def schedule(pool,c):
    act,now,values,later=opt(pool,c['points'],c['weights'])
    best=13+now.index(max(now))
    return [*later,*values[:2],*now,best,[-1,-2,best][act]]

def score(c,pred,slot):
    goals=c['points'][:12]
    a,b=c['weights']
    signs=[0 if y==-1 else 1 if actual(c,x)==y else -2 for x,y in zip(goals,pred)]
    gross=a*sum(signs[:4])+b*sum(signs[4:])
    return dict(hit=signs.count(1),wrong=signs.count(-2),unknown=signs.count(0),slot=slot,
                buys=int(slot!=25),gross=gross,net=gross-2*int(slot!=25),pred=pred)

def compare(c,pool,plan):
    pts=c['points']
    free=actual(c,pts[12])
    def final_slot(p):
        return p[-1] if p[-1]>=0 else p[free] if p[-1]==-2 and p[free]>=0 else 25
    def apply(rules,slot=25,short=False):
        def answer(models,x):
            if short and models:
                def cost(r):
                    i,j=divmod(r//512,7)
                    return (int(r%256!=0),int(i<6)+int(j<6),r)
                return bit(BANK[min(models,key=cost)],x)
            return unanimous(models,x)
        first=rules
        if slot<19:
            first=observe(first,pts[slot],actual(c,pts[slot]))
        last=observe(first,pts[12],free)
        if 19<=slot<25:
            last=observe(last,pts[slot],actual(c,pts[slot]))
        return score(c,[answer(first,x) for x in pts[:4]]+[answer(last,x) for x in pts[4:12]],slot)
    full=space(c['train'],'full')
    old=space(c['train'],'old')
    random=13+c['random']
    allslots=[apply(pool,j) for j in range(13,19)]
    res=dict(active=apply(pool,final_slot(plan)),strict=allslots[plan[-2]-13],
             random=allslots[random-13],fixed=allslots[0],passive=apply(pool),
             old=apply(old),simple=apply(pool,short=True),bank=apply(full,final_slot(schedule(full,c))))
    # Immediate effect, without credit for future decisions or the ordinary observation.
    _,now,totals,_=opt(pool,pts,[c['weights'][0],0])
    res['myopic']=apply(pool,13+now.index(max(now)) if max(now)>totals[0] else 25)
    def split(j):
        ones=sum(votes(pool,pts[j]))
        return ones*(len(pool)-ones)
    pick=max(range(13,19),key=split)
    res['split']=apply(pool,pick if split(pick) else 25)
    res['late_only']=apply(pool,plan[free] if plan[free]!=-1 else 25)
    for key,slot in [('nearest',25),('tree',25),('nearest_random',random),('tree_random',random)]:
        train=c['train'][:]
        if slot!=25:
            train.append([pts[slot],actual(c,pts[slot])])
        preds=[]
        for phase in (pts[:4],pts[4:12]):
            f=tree(train) if key.startswith('tree') else lambda x:nearest(train,x)
            preds.extend(map(f,phase))
            train.append([pts[12],free])
        res[key]=score(c,preds,slot)
    return res,[a['net'] for a in allslots]

def totals(data):
    methods=data[0]['scores']
    return {name:{k:sum(w['scores'][name][k] for w in data)
                  for k in ('hit','wrong','unknown','buys','gross','net')} for name in methods}

def review(d,out,dev):
    calls=wire.wires(d)
    e1={k:r[1] for k,r in calls.items() if r[0]=='e1'}
    ledger,permits=wire.facts(d,calls)
    data=[]
    records=rows(d/'paths.jsonl')
    policies=rows(d/'decisions.jsonl')
    committed=rows(d/'committed.jsonl')
    require(len(records)==len(policies)==len(committed)==(9 if dev else 72),'path coverage')
    pre={} if dev else {r['name']:r for r in get(d.parent/'pre-01/preflight.json')['cases']}
    for row,policy,start in zip(records,policies,committed):
        name=row['name']
        c=get(d/(name+'.json'))
        train,pts=c['train'],c['points']
        require(c['name']==name==start['name']==policy['name'] and
                all(actual(c,x)==y for x,y in train) and len(set([x for x,y in train]+pts))==41,'labels or overlap')
        pool=space(train)
        old=space(train,'old')
        plan=schedule(pool,c)
        require(policy['policy']==plan,'independent option values')
        if not dev:
            cert=pre[name]
            require(train==cert['teaching'] and pts==cert['targets'] and pool==cert['candidates']
                    and c['weights']==cert['weights'],'preflight drift')
        g=policy['generation']
        require(g==[len(old),660 if not old else 60 if len(old)==1 else 0,len(pool),*pool],'search and dedup')
        require(len(row['calls'])==4,'number of decisions')
        def check_call(n,role,inp,output):
            r,key,v,lines,h=calls.pop(n)
            require((r,key,v,list(map(int,lines)))==(role,name,inp,output),'raw '+role)
        make,decide,first,last=row['calls']
        require(make<decide<first<last,'timeline')
        check_call(make,'generate',[0]+[z for pair in train for z in pair],g)
        def frame(mode,p=25,y=0,free=-1):
            return [mode,len(pool),*c['weights'],p,y,free,*pts,*pool]
        check_call(decide,'plan',frame(1),plan)
        def fact(branch,t,slot,lo,hi):
            key=f'{name}/{branch}/{t}'
            x=pts[slot]
            require(ledger.pop(key)==[t,100+x,actual(c,x)],'licensed receipt')
            idx=next(k for k,record in e1.items() if record==key)
            require(lo<idx<hi,'future observation')
            return actual(c,x)
        free=fact('teach',18,12,first,last)
        p1=plan[-1] if plan[-1]>=0 else 25
        p2=plan[free] if plan[-1]==-2 and plan[free]>=0 else p1
        v1=fact('early',17,p1,decide,first) if p1!=25 else 0
        v2=fact('late',19,p2,first,last) if p2!=p1 else v1
        require(start['early']==p1 and row['slot']==p2 and row['free']==free
                and row['paid']==(v2 if p2!=25 else None),'contract')
        def forecast(slot,y,natural):
            left=pool
            if slot!=25:
                left=observe(left,pts[slot],y)
            if natural>=0:
                left=observe(left,pts[12],natural)
            return [len(left),*[unanimous(left,x) for x in pts[:12]]]
        a=forecast(p1,v1,-1)
        b=forecast(p2,v2,free)
        check_call(first,'forecast',frame(2,p1,v1),a)
        check_call(last,'forecast',frame(2,p2,v2,free),b)
        require(start['mass']==a[0] and start['first']==a[1:5] and row['left']==b[0] and row['last']==b[5:],'commit')
        scores,allnets=compare(c,pool,plan)
        require(scores['active']==score(c,start['first']+row['last'],p2),'scoring')
        data.append(dict(name=name,block=c['block'],group=c['group'],z=c['z'],old=old,
                         expressions=pool,bank=space(train,'full'),plan=plan,tries=g[1],slots=allnets,
                         coverage=sum(len({(bit(x,i),bit(x,j)) for x,y in train})
                                      for i in range(6) for j in range(i+1,6)),scores=scores))
    if dev:
        for item in rows(d/'edge.jsonl'):
            record=calls.pop(item['call'])
            require(list(map(int,record[3]))==item['result'],'guard')
        require(permits['admission/denied/20']['ticket'] is None,'denied')
    require(not calls and not ledger,'unaccounted calls')
    main=[w for w in data if w['group']!='gap']
    groups={g:totals([r for r in data if r['group']==g]) for g in ['uniform','cluster','coverage']}
    groups['gap']=totals([r for r in data if r['group']=='gap' and r['z']!=2])
    groups['outside']=totals([r for r in data if r['z']==2])
    groups['main']=totals(main)
    blocks=[totals([r for r in main if r['block']==i]) for i in range(1 if dev else 8)]
    best=max((name for name in groups['main'] if name not in ('strict','active')),key=lambda m:groups['main'][m]['net'])
    def gate(a,b):
        diff=[r[a]['net']-r[b]['net'] for r in blocks]
        return dict(rival=b,deltas=diff,passed=sum(diff)>0 and sum(x>0 for x in diff)>=5)
    result=dict(groups=groups,blocks=blocks,A=gate('strict','random'),B=gate('active',best))
    put(out/'comparison.json',data)
    put(out/'score.json',result)
    print(result['A'],result['B'],groups['main']['active'],flush=True)
