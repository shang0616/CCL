"""Bounded goal search. No global entity ID, reference chain or score in the input."""
from launch import lab,R5
from chain import commit
from engine import FIELDS
from corpus import SHIFT,expose,deck,fixture,enroll
from run import append,put,require,digest

def acquire(s,spent,port,t,mask,source,node,value):
    request=dict(world='registration',branch=str(port),action='read',mask=int(port>=0),
                 t=t,version=t,item=mask)
    prop=dict(request,arm=0)
    ticket=commit(request,prop,spent)
    require(bool(ticket)==(port>=0) and commit(request,prop,spent) is None,'single grant')
    append(s.dir/'registration.jsonl',dict(request=request,ticket=ticket,source=source,
           node=node,value=value if ticket else None,after=s.count))
    if ticket:
        return [t,mask,value]

def infer(s,key,log):
    old=lab.base.APP
    lab.base.APP=R5
    try:
        num,out=s.call('r5',key,[len(log)]+sum(log,[]))
    finally:
        lab.base.APP=old
    idx=out.index(100)
    return out[:idx]

def qualify(s,key,roots,drop=0,expired=0):
    events=[dict(zip(FIELDS,[1,j,1,j,1,1,4 if j==expired else 9,5,1,0,0])) for j in sorted(set(roots))]
    if drop:
        events.append(dict(zip(FIELDS,[10,drop,1]+[0]*8)))
    num,card=s.call('e1',key,events)
    require(card['answer'][4]==0,'incomplete')
    active={r[1] for r in card['nodes'] if r[6]==1}
    append(s.dir/'qualification.jsonl',dict(key=key,call=num,active=sorted(active)))
    return active

def search(s,key,mode,model,edges,goals,active):
    frame=[mode,len(edges),len(goals),*model]
    for a,b,r in edges:
        frame.extend((a,b,int(r in active)))
    num,out=s.call('search',key,frame+goals)
    require(out and out[-1]==8000,'search fault')
    append(s.dir/'plans.jsonl',dict(key=key,call=num,out=out[:-1]))

def play(s,dev):
    s.bridge.sources[str(R5.relative_to(lab.ROOT))]=digest(R5.read_bytes())
    logs=[[] for _ in range(4)]
    spent=set()
    for p,mask,source,node,v in enroll():
        logs[p].append(acquire(s,spent,p,len(logs[p])+1,mask,source,node,v))
    model=[]
    for p,log in enumerate(logs):
        rule=infer(s,'initial/'+str(p),log)
        require(len(rule)==2 and rule[1]==0,'need unique singleton')
        model.append(rule[0])
    put(s.dir/'model.json',model)
    sources=deck(0 if dev else 1)
    if dev:
        sources=[sources[0],sources[8]]
    for i,c in enumerate(sources):
        w=c['name']
        edges,goals=expose(c)
        active=qualify(s,w,c['roots'])
        # Rotate run order, identical masks, branch inputs and batch size per method.
        for j in range(6):
            k=(j+i)%6
            search(s,w+'/m'+str(k),k,model,edges,goals,active)
        for k in (2,4,5):
            search(s,w+'/one'+str(k),k,model,edges,goals[:1],active)
        shifted,q=expose(c,SHIFT)
        search(s,w+'/shift',5,model,shifted,q,active)
    f=fixture()
    edges,q=expose(f)
    for stage,d,e in [('base',0,0),('cut',1,0),('expire',1,3),('restore',0,0)]:
        key='pressure/'+stage
        active=qualify(s,key,f['roots'],d,e)
        search(s,key,5,model,edges,q,active)
    example=next(i for i,x in enumerate(sources[0]['perm']) if x%4==SHIFT[0])
    observed=acquire(s,spent,0,7,3,sources[0]['name'],example,int(bool(3&(1<<SHIFT[0]))))
    require(infer(s,'shift-conflict',logs[0]+[observed])==[],'stale fit')
    acquire(s,spent,-1,1,3,'denied',0,None)
    put(s.dir/'sources.json',sources+[f])
