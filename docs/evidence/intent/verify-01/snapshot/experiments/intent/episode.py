"""Source-private sessions. The interpreter only sees the public request and its permitted past."""
from pathlib import Path
import sys,os
from launch import lab,prior
from market import original,calibration,PHRASE,QUESTIONS
from run import put,get,append,require,digest
r9=prior()

def decide(s,key,m,memory,visible):
    frame=[m,len(memory),len(visible)]
    for _,cell,v in calibration():
        frame.extend([cell,v])
    for row in memory+visible:
        frame.extend(row)
    call,v=s.call('intent',key,frame)
    require(len(v)==5*len(visible),'decision')
    return call,[v[i:i+5] for i in range(0,len(v),5)]

def move(grant,who,card,z,used):
    # '请交付' labels the proposed operation, not a fabricated signed utterance.
    require(z[4] in (0,1) and who==z[10+z[4]],'unbound recipient')
    proposal=dict(grant,action=4+z[4])
    require(not r9.allowed(grant,dict(proposal,item=0),used) and
            not r9.allowed(dict(grant,mask=0),dict(proposal,mask=0),used) and
            not r9.allowed(grant,dict(proposal,version=0),used),'authorization flaw')
    require(r9.allowed(grant,proposal,used) and not r9.allowed(grant,proposal,used),'authorization')
    ticket=dict(text=r9.book.strip(r9.r8.line(4,z[10],z[11],1)),from_id=z[9],box=z[9],status='open')
    r9.change(ticket,proposal['action'],card['to'] if card['actual']==1 else -1,-1,0)
    require(ticket['box']==who,'destination')
    dispute=ticket['status']=='dispute'
    log=[ticket.copy()]
    if dispute:
        rollback=dict(grant,nonce=grant['nonce']+'/return',status='dispute',intent='请退回',
                      holder=who,mask=64)
        require(r9.allowed(rollback,dict(rollback,action=6),used),'compensation')
        r9.change(ticket,6,-1,-1,0)
        log.append(ticket.copy())
    return log

def session(s,n,k,m,src,state):
    key=f'{src["name"]}m{m}'
    cards=src['requests'][n]
    memory=state['memory']
    owners=state['owners']
    require(all(r['words']==PHRASE for r in cards),'surface')
    # Random destinations are private. Only the two nominee identities enter this frame.
    visible=[]
    for i,c in enumerate(cards):
        left=20000+100*k+8*n+2*i
        visible.append(c['visible']+[owners[i],left,left+1])
    pending=list(range(4))
    fees=[0]*4
    updates=[]
    used=set()
    for step in range(3):
        if not pending:
            break
        tag=f'{key}/{n}/{step}'
        call,actions=decide(s,tag,m,memory,[visible[i] for i in pending])
        append(s.dir/'plans.jsonl',dict(key=tag,call=call,orders=pending,decisions=actions))
        if m==0 and step==0 and n in (2,3):
            # Paired same-visible-input ablation. Never submit its suggestions.
            frame=[0,0,4]+[v for _,c,y in calibration() for v in (c,y)]+sum(visible,[])
            s.call('erase',tag,frame)
        nextq=[]
        for i,decision in zip(pending,actions):
            card=cards[i]
            z=visible[i]
            a,who=decision[3:]
            old=z.copy()
            item=4*n+i+1
            t=10*item+step+1
            moves=[]
            value=None
            cost=0
            gain=None
            result='open'
            rendering=QUESTIONS[a]
            if a in (3,4,5):
                require(step<2 and ((a==4 and z[4]<0 and z[5]) or
                        (a in (3,5) and z[3]==-1 and (a==3 or z[7]))),'bad question')
                value=card['to'] if a==4 else card['actual']
                require(value in (0,1),'unavailable answer')
                cost=z[6] if a==3 else 1
                fees[i]+=cost
                nextq.append(i)
            elif a==0:
                gain=0
                result='unclear' if card['actual']==-2 else 'defer'
            elif a==1:
                require(who==owners[i],'unsupported answer')
                rendering=f'票目前在 {who} 手里。'
                gain=8 if card['actual']==0 else -4
                result='answer' if gain==8 else 'mismatch'
            elif a==2:
                require(z[5] and z[9]==owners[i],'owner or grant')
                grant=dict(nonce=tag+'/'+str(i),item=item,version=t,holder=owners[i],
                    issuer=owners[i],status='open',mask=z[5]*48,intent='请交付')
                moves=move(grant,who,card,z,used)
                owners[i]=moves[-1]['box']
                gain=8 if len(moves)==1 else -z[8]
                result='delivered' if gain==8 else 'dispute'
                rendering=f'投给 {who}，'+('已签收。' if gain==8 else '发生争议，已退回。')
            else:
                raise ValueError('action')
            if result in ('dispute','mismatch'):
                value=card['actual'] # explicit customer correction
            if value is not None:
                r=r9.read(s,key,'teach',t,item,lambda:value,used)
                if a==4:
                    z[4]=r['value']
                else:
                    updates.append([*z[:3],r['value'],t])
                    z[3]=r['value']
            append(s.dir/'turns.jsonl',dict(tag=tag,item=item,before=old,after=z.copy(),
                act=a,text=rendering,reply=value,root=t if value is not None else None,
                cost=cost,moves=moves,status=result,net=gain-fees[i] if gain is not None else None))
        pending=nextq
    require(not pending,'unfinished')
    memory.extend(updates)

def main(d,n,dev,parent):
    s=lab.Session(d,'session'+str(n))
    sources=get(d/'draw.json')['stations']
    if n:
        p=d/f'state-{n-1}.json'
        require(digest(p.read_bytes())==parent,'checkpoint')
        states=get(p)['states']
    else:
        states=[dict(owners=original(),memory=[]) for j in range(2*len(sources))]
    for k,src in enumerate(sources):
        for m in range(2):
            session(s,n,k,m,src,states[2*k+m])
    put(d/f'state-{n}.json',dict(index=n,parent=parent,pid=os.getpid(),states=states))
if __name__=='__main__':
    main(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
