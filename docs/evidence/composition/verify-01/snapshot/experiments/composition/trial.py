"""Single host. Only the environment reader may access a hidden local function."""
from launch import lab,R5
from chain import commit
from engine import FIELDS
from environment import PAIR,cases,fact
from run import append,put,require,digest

def teach(s,spent,w,c,i,events,x,reason):
    t=len(events)+1
    req=dict(action='read',world=w,branch='XYZ'[i],t=t,version=t,item=x,mask=int(reason!='denied'))
    proposal=dict(req,arm=0)
    ticket=commit(req,proposal,spent)
    require(bool(ticket)==bool(req['mask']) and not commit(req,proposal,spent),'permission')
    y=fact(c['truth'][i],x) if ticket else None
    append(s.dir/'receipts.jsonl',dict(request=req,ticket=ticket,reason=reason,value=y,after=s.count))
    if ticket:
        events.append([t,x,y])

def learn(s,w,i,phase,events):
    old=lab.base.APP
    lab.base.APP=R5
    try:
        k,out=s.call('r5',w+'/'+phase+'/'+'XYZ'[i],[len(events)]+sum(events,[]))
    finally:
        lab.base.APP=old
    p=out.index(100)
    require(p==2*out[p+1] and out[p+1]<=2,'R5 envelope')
    pairs=[out[j:j+2] for j in range(0,p,2)]
    append(s.dir/'relationships.jsonl',dict(call=k,options=pairs))
    return pairs

def qualify(s,key,drop=0,expire=0):
    rows=[]
    for i in range(9):
        rows.append(dict(zip(FIELDS,[1,i+1,1,i+1,1,1,4 if expire>>i&1 else 9,5,1,0,0])))
    for i in range(9):
        if drop>>i&1:
            rows.append(dict(zip(FIELDS,[10,i+1,1]+[0]*8)))
    k,card=s.call('e1',key,rows)
    require(not card['answer'][4],'incomplete')
    v=sum(1<<(r[1]-1) for r in card['nodes'] if r[6]==1)
    append(s.dir/'qualified.jsonl',dict(call=k,mask=v,card=card))
    return v

def combine(s,key,bindings,v,plan=None):
    frame=[*map(len,bindings),v,*(plan or [v,0]),int(plan is not None)]
    k,out=s.call('compose',key,frame+[a for group in bindings for rule in group for a in rule])
    require(out!=[900],'join')
    result=dict(call=k,key=key,phases=[],action=0)
    if out==[5]:
        result['phases'].append(dict(state=5,common=[],proofs=[]))
    else:
        pos=0
        for run in range(1+int(plan is not None)):
            proofs=[]
            for j in range(len(bindings[0])*len(bindings[1])):
                end=pos+out[pos]+1
                proofs.append(out[pos+1:end])
                pos=end
            sep=out.index(-2,pos)
            result['phases'].append(dict(state=out[sep+1],common=out[pos:sep],proofs=proofs))
            pos=sep+2
        require(pos==len(out)-1 and out[pos] in (0,1,2),'join output')
        result['action']=out[pos]
    append(s.dir/'decisions.jsonl',result)
    return result

def play(s,dev):
    s.bridge.sources[str(R5.relative_to(lab.ROOT))]=digest(R5.read_bytes())
    spent=set()
    deck=cases(dev)
    for idx,c in enumerate(deck):
        w=f'w{idx}'
        log=[[],[],[]]
        learned=[]
        for i,n in enumerate(c['count']):
            for x in PAIR[:n]:
                teach(s,spent,w,c,i,log[i],x,'teaching')
            learned.append(learn(s,w,i,'fit',log[i]))
        initial=learned.copy()
        v=qualify(s,w+'/now')
        task=[511-c['drop']-c['expire'],c['normal']]
        first=combine(s,w+'/choose',learned,v,task)
        for arm,reason in [(first['action'],'paid'),(c['normal'],'natural')]:
            if arm:
                i=arm-1
                require(len(log[i])==5,'single local probe')
                teach(s,spent,w,c,i,log[i],12,reason)
                learned[i]=learn(s,w,i,reason,log[i])
        later=qualify(s,w+'/change',c['drop'],c['expire'])
        combine(s,w+'/after',learned,later)
        if c['ood']:
            teach(s,spent,w,c,0,log[0],c['ood'],'diagnostic')
            learned[0]=learn(s,w,0,'diagnostic',log[0])
            combine(s,w+'/check',learned,later)
        original=qualify(s,w+'/rollback')
        replay=combine(s,w+'/replay',initial,original,task)
        require(first['phases']==replay['phases'] and first['action']==replay['action'],'checkpoint')
    teach(s,spent,'guard',deck[0],0,[],12,'denied')
    put(s.dir/'worlds.json',deck)
