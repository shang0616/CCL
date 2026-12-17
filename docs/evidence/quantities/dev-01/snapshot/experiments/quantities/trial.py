"""Real adverse feedback, then predictions on previously excluded arguments."""
from itertools import chain,product
from secrets import SystemRandom
from launch import earlier,lab,BASE
from run import put,get,require,append
from preflight import identity
from actions import action
read=earlier('trial').read
flat=chain.from_iterable

def fit(s,tag,facts,ask):
    num,raw=s.call('infer',tag,[0,int(ask),*flat(facts)])
    n,size,pick,t=raw[:4]
    require(0<=n<=98 and len(raw)==5*n+5,'fit')
    return dict(call=num,n=n,size=size,pick=pick,t=t,weights=[raw[4+5*j:9+5*j] for j in range(n)],
                query=raw[-1])

def apply(s,key,m,inputs):
    result=[]
    stride=min(180,2500//max(m['n'],1))
    for i in range(0,len(inputs),stride):
        xs=inputs[i:i+stride]
        num,raw=s.call('infer',key+'/'+str(i),[1,m['n'],m['pick'],m['t'],*flat(m['weights']),*flat(xs)])
        require(len(raw)==2*len(xs),'length')
        result.append(dict(call=num,pred=raw[0::2],consensus=raw[1::2]))
    return result

def learn(s,w,task,dev):
    order=[2,0,1] if dev else SystemRandom().sample(range(3),3)
    def show(x):
        return [x[i] for i in order]
    def act(x):
        return action(task,[x[order.index(i)] for i in range(3)])
    raw=get(lab.STORE/'pre-01/history.json')
    if dev:
        raw=[dict(x=list(x)) for x in [(1,4,5),(4,8,9),(3,2,1),(6,2,4),(1,4,3),(1,5,1)]]
    start=[]
    for r in raw:
        x=show(r['x'])
        out=[r['bit'],'archive'] if not dev and task=='offset' else act(x)
        start.append(dict(x=x,raw=out))
    put(s.dir/(w+'-input.json'),dict(task=task,order=order,initial=start))
    original=[r['x']+[r['raw'][0]] for r in start]
    facts=original.copy()
    trail=[]
    spent=set()
    for t in range(7):
        m=fit(s,w+'/solve/'+str(t),facts,t<6)
        row=dict(model=m)
        trail.append(row)
        code=m['query']
        if code==-1:
            break
        x=[1+code//36,1+code//6%6,1+code%6]
        require(0<=code<216 and not any(x==v[:3] for v in facts),'scope')
        def observe():
            row['raw']=act(x)
            return row['raw'][0]
        event=read(s,w,'teach',t+1,100+code,observe,spent)
        fact=x+[event['value']]
        row.update(fact=fact,key=event['key'])
        facts.append(fact)
        append(s.dir/'feedback.jsonl',dict(world=w,version=t+1,row=row))
    require(code==-1,'budget')
    # No evaluation inputs seen until after the fit and all six or fewer probes.
    put(s.dir/(w+'-commit.json'),trail)
    snapshot=get(s.dir/(w+'-commit.json'))
    restored=original+[r['fact'] for r in snapshot[:-1]]
    revoked=fit(s,w+'/revoke',original,True)
    recover=fit(s,w+'/recover',restored,len(trail)<7)
    require(dict(revoked,call=trail[0]['model']['call'])==trail[0]['model'] and
            dict(recover,call=m['call'])==m,'evidence replay')
    collision=fit(s,w+'/conflict',restored+[original[0][:3]+[1-original[0][-1]]],False)
    require(collision['size']==0,'conflict')
    put(s.dir/(w+'-states.json'),dict(revoke=revoked,recover=recover,conflict=collision))
    return show

def evaluate(s,w,task,show,dev):
    committed=get(s.dir/(w+'-commit.json'))
    old=get(s.dir/(w+'-input.json'))['initial']
    history=[t['x'] for t in old]+[e['fact'][:3] for e in committed[:-1]]
    seen=set(map(tuple,history))
    if task=='offset' and not dev:
        seen.update(tuple(show(x[:3])) for x in get(BASE/'review-01/derived/node.json')['x'])
    requests=[]
    def add(label,x):
        key=tuple(show(x))
        if key not in seen:
            seen.add(key)
            requests.append([label,list(x)])
    if dev:
        for x in [(2,7,4),(3,5,1),(2,5,6),(4,1,5)]:
            add(0,x)
    else:
        for label,levels in enumerate([range(7,13),(17,29,48,71,96,127),(260,311,375,482,570,701)]):
            for x in product(levels,repeat=3):
                add(label,x)
        if task!='relay':
            for a,c in product([13,23,47,89,131],repeat=2):
                center=(2 if task=='shorts' else 1)*a+c+int(task=='second')
                for delta in (-1,0,1):
                    add(3,[a,center+delta,c])
    xs=history+[show(x) for label,x in requests]
    reports={}
    for key,rec in [('initial',committed[0]),('active',committed[-1])]:
        reports[key]=apply(s,w+'/'+key,rec['model'],xs)
    put(s.dir/(w+'-predictions.json'),dict(requests=requests,outputs=reports))
    put(s.dir/(w+'-outcomes.json'),[action(task,x) for label,x in requests])

def play(s,dev):
    require(identity()==get(lab.STORE/'pre-01/solver.json'),'solver')
    tasks= ['offset','shorts','second','relay']
    branches=[('g'+str(j),t) for j,t in enumerate(tasks)]
    shown=[learn(s,w,t,dev) for w,t in branches]
    for (w,t),show in zip(branches,shown):
        evaluate(s,w,t,show,dev)
