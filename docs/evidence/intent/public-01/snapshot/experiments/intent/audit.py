"""Reconstruct policy by outcome vectors, then advance separate ticket ledgers. No desk import."""
from collections import Counter
from fractions import Fraction
from itertools import chain
from random import Random
from hashlib import sha256
from launch import earlier,FINAL
from run import put,rows,get,digest,require
wire=earlier('audit')
MODES=['learn','missing','panel','recent','neutral','target','inverse']
PHRASES=['先不处理','告知持有人','交付','你想查票在谁手里，还是要我交付？','这张票要交给哪位？','等待约定回复']
def stream(seed,key):
    return Random(sha256(f'{seed}|{key}'.encode()).digest())

def draws(seed):
    p=stream(seed,'private')
    return [int(p.randint(1,20)<=k) for k in [2,7,12,18]*2]

PANEL=[(c,draws('panel-'+str(i))[4*(i%2)+c]) for i in range(8) for c in range(4)]
def validate(src,seed):
    bits=draws(seed)
    x=stream(seed,'private-change').randrange(4)
    r=stream(seed,'surface')
    dest=stream(seed,'destination')
    names=r.sample(range(10000,99000),2)
    base=r.sample([0,0,1,1],4)
    for n,pack in enumerate(src['requests']):
        queue=r.sample(range(4),4)
        require(len(pack)==4,'group')
        for j,record in enumerate(pack):
            c=queue[j]
            actor=(1-base[c]) if n==1 else base[c]
            y=bits[4*actor+c]
            if n in (2,3) and c==x:
                y=1-y
            dst=dest.randrange(2)
            kind=-1
            if n==1 and j==3:
                kind=y=-2
            if n==1 and j==2:
                kind=y
            args=[actor,c//2,c%2,kind,-1 if n==1 and j in (0,2) else dst,int((n,j)!=(3,0)),
                  1 if (n,j)==(1,0) else 4 if n==2 else 3,int((n,j)==(1,1)),r.choice((8,24))]
            require(record==dict(actual=y,to=dst,words='这张票帮我处理一下',visible=args,
                  speaker=src['name']+'-'+str(names[actor])),'identity or role')
    return x

def policy(mode,mem,z):
    user,env,goal,known,target,legal,fee,notice,loss,holder,l,r=z
    c=2*env+goal
    p,t,root=1,2,0
    if mode in ('learn','panel'):
        bits=[b for k,b in PANEL if k==c]
        p,t=1+sum(bits),2+len(bits)
    if mode in ('learn','recent','inverse'):
        cond=[user,env,goal] if mode!='inverse' else [user,1-env,1-goal]
        for a in reversed(mem):
            if a[:3]==cond:
                root=a[-1]
                t=8
                p=7 if a[3] else 1
                break
    ask=5 if notice else 3
    if known!=-1:
        p,t,root=known,1,0
    if mode=='target' and known in (-1,1) and legal and target==-1:
        act=4
    elif known!=-1:
        act={-2:0,0:1,1:2 if legal else 0}[known]
    elif mode in ('missing','target'):
        act=ask
    else:
        # Enumerate payoffs under query and transfer intent. First maximum breaks ties.
        cost=1 if notice else fee
        missing=int(target<0)
        utilities=[(0,0,0),(ask,8-cost,legal*(8-missing)-cost),(1,8,-4)]
        if legal:
            utilities.append((2,-loss-missing,8-missing))
        act=max(utilities,key=lambda r:Fraction((t-p)*r[1]+p*r[2],t))[0]
    if act==2 and target<0:
        act=4
    obj=holder if act==1 else (l,r)[target] if act==2 else 0
    return [p,t,root,act,obj]

def total(arr):
    return {k:sum(a.get(k,0) for a in arr) for k in sorted(set().union(*arr))}

def simulate(idx,src,m,proof,states,timeorder,diagnostic):
    online=m in MODES[:2]
    mode=MODES.index(m)
    name=src['name']+'m'+str(mode)
    memory=[]
    owners=[a['box'] for a in get(FINAL/'state-13.json')['states'][0]['orders']]
    reports=[]
    for n,group in enumerate(src['requests']):
        new=[]
        scores=Counter()
        frames=[]
        tag0=name+'/'+str(n)
        for i,card in enumerate(group):
            left=20000+100*idx+8*n+2*i
            frames.append(card['visible']+[owners[i],left,left+1])
        order=list(range(4))
        costs=[0]*4
        trace=[]
        for step in range(3):
            if not order:
                break
            tag=tag0+'/'+str(step)
            choices=[policy(m,memory,frames[i]) for i in order]
            if online:
                plans,turns,calls,ledger=proof
                plan=plans.pop(tag)
                data=[mode,len(memory),len(order),*chain.from_iterable(PANEL),*chain.from_iterable(memory),
                      *chain.from_iterable(frames[i] for i in order)]
                k=plan['call']
                a,b,f,y,_=calls.pop(k)
                require((a,b,f,list(map(int,y)))==('intent',tag,data,sum(choices,[]))
                        and plan['orders']==order and plan['decisions']==choices,'choice '+tag)
                trace.append(tag)
                if not mode and not step and n>=2:
                    alt=[policy('panel',[],frames[i]) for i in order]
                    r,title,f,y,_=calls.pop(k+1)
                    require((r,title,f,list(map(int,y)))==('erase',tag,
                           [0,0,4]+data[3:67]+data[-48:],sum(alt,[])),'erase')
                    trace.append(tag)
                    for x,v in zip(choices,alt):
                        diagnostic['paired']+=1
                        if x[3]!=v[3]:
                            diagnostic['changed']+=1
                            diagnostic['from_'+origins[name,x[2]]]+=1
            rest=[]
            for i,decision in zip(order,choices):
                card=group[i]
                true=card['actual']
                z=frames[i]
                before=z.copy()
                a,obj=decision[-2:]
                item=4*n+i+1
                t=item*10+step+1
                reply=None
                moves=[]
                cost=0
                net=None
                message=PHRASES[a]
                status='open'
                scores['operations']+=1
                scores[['hold','answer','deliver','purpose','recipient','wait'][a]]+=1
                if not step:
                    scores['initial'+str(a)]+=1
                if a in (3,4,5):
                    rest.append(i)
                    reply=card['to'] if a==4 else true
                    cost=z[6] if a==3 else 1
                    costs[i]+=cost
                    scores['fees']+=cost
                else:
                    if a==0:
                        status='unclear' if true==-2 else 'defer'
                        gross=0
                    elif a==1:
                        require(obj==owners[i],'basis')
                        message=f'票目前在 {obj} 手里。'
                        status='answer' if true==0 else 'mismatch'
                        gross=8 if true==0 else -4
                        if true!=0:
                            reply=true
                    else:
                        require(a==2 and z[5] and z[4]==card['to'] and obj==z[10+card['to']],'illegal delivery')
                        state=dict(text=f'站0 版1 人{z[10]} 汀递 人{z[11]} 1张',
                            from_id=owners[i],box=obj,status='done' if true==1 else 'dispute')
                        moves.append(state)
                        if true==1:
                            owners[i]=obj
                            message=f'投给 {obj}，已签收。'
                            status='delivered'
                            gross=8
                        else:
                            moves.append(dict(state,box=owners[i],status='returned',reply=-1,root=0))
                            status='dispute'
                            message=f'投给 {obj}，发生争议，已退回。'
                            reply=true
                            gross=-z[8]
                    scores['result_'+status]+=1
                    scores['correct']+=gross==8
                    scores['mistake']+=gross<0
                    net=gross-costs[i]
                    scores['net']+=net
                if reply!=None:
                    require(reply in (0,1),'not an answer')
                    if online:
                        ref=f'{name}/teach/{t}'
                        require(ledger.pop(ref)==[t,item,reply],'receipt')
                        trace.append(ref)
                    if a==4:
                        z[4]=reply
                    else:
                        prev=next((x for x in reversed(memory) if x[:3]==z[:3]),None)
                        if prev and prev[3]!=reply:
                            scores['revisions']+=1
                        z[3]=reply
                        new.append(z[:3]+[reply,t])
                        if online:
                            origins[name,t]='purpose' if a==3 else 'wait' if a==5 else 'correction'
                if online:
                    require(turns.pop((tag,item))==dict(tag=tag,item=item,before=before,after=z,
                        act=a,text=message,reply=reply,root=t if reply!=None else None,cost=cost,
                        moves=moves,status=status,net=net),'transition '+tag)
            order=rest
        require(not order and (scores['correct']+scores['mistake']+scores['hold']==4),'coverage')
        reports.append(dict(scores))
        memory+=new
        if online:
            timeorder[n,idx,mode]=trace
            require(states[n][2*idx+mode]==dict(owners=owners,memory=memory),'state')
    return reports

origins={}
def review(d,out,dev):
    draw=get(d/'draw.json')
    seeds=draw['seeds']
    sources=draw['stations']
    count=1 if dev else 6
    require(len(sources)==len(set(seeds))==len(seeds)==count and
            (dev or all(len(s)==48 and s!='dev-only' for s in seeds)),'split')
    changed=[]
    for i,src in enumerate(sources):
        require(src['name']==('D' if dev else f'H{i}') and len(src['requests'])==4,'station')
        changed.append(validate(src,seeds[i]))
    sessions=rows(d/'sessions.jsonl')
    require(len(sessions)==4,'process')
    states=[]
    prev='empty'
    for n,x in enumerate(sessions):
        path=d/f'state-{n}.json'
        state=get(path)
        require(state['parent']==x['parent']==prev and x['index']==n==state['index']
                and x['sha']==digest(path.read_bytes()) and not x['exit'] and
                len(state['states'])==2*count,'chain')
        states.append(state['states'])
        prev=x['sha']
    calls=wire.wires(d)
    ledger,_=wire.facts(d,calls)
    tr=rows(d/'turns.jsonl')
    pl=rows(d/'plans.jsonl')
    proof=[{p['key']:p for p in pl},{(t['tag'],t['item']):t for t in tr},calls,ledger]
    require(len(tr)==len(proof[1]) and len(pl)==len(proof[0]),'unique')
    report={}
    timeline={}
    diagnostic=Counter()
    for m in MODES:
        stations=[simulate(i,s,m,proof,states,timeline,diagnostic) for i,s in enumerate(sources)]
        report[m]=dict(detail=stations,sites=[total(g) for g in stations],
                       rounds=[total(g) for g in zip(*stations)],all=total(sum(stations,[])))
    if dev:
        test=get(d/'directed.json')
        for k,key,expect in zip(test['calls'],('dev/probe','dev/target'),
                               ([2,3,4,0],[2])):
            role,label,data,y,_=calls.pop(k)
            z=[data[i:i+12] for i in range(72,len(data),12)]
            results=[policy('learn',[[0,0,1,1,11]],q) for q in z]
            require(role=='intent' and label==key and [r[3] for r in results]==expect
                    and list(map(int,y))==sum(results,[]),'directed response')
        require([m['status'] for m in test['restored']]==['dispute','returned'] and
                test['target'][0][-1]==3002,'compensating action')
        timeline[4,0,0]=['dev/probe','dev/target']
    require(not any(proof),'unaccounted')
    require(sum([timeline[k] for k in sorted(timeline)],[])==
            [c['key'] for c in rows(d/'attempts.jsonl')],'order')
    def gate(other,rounds):
        delta=[sum(a[i]['net']-b[i]['net'] for i in rounds)
               for a,b in zip(report['learn']['detail'],report[other]['detail'])]
        return dict(differences=delta,passed=sum(delta)>0 and sum(a>0 for a in delta)>=4)
    replace=gate('missing',range(4))
    replace['passed']&=report['learn']['all'].get('result_dispute',0)<=report['missing']['all'].get('result_dispute',0)
    put(out/'score.json',dict(report=report,diagnostic=diagnostic,changed=changed,
        transfer=gate('missing',[0]),local=gate('panel',[2,3]),replace=replace))
