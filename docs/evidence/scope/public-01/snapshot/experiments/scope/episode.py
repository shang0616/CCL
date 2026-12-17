"""One session, with separate adaptive and explicit-only ledgers."""
import os,sys
from pathlib import Path
from launch import lab,prior
from run import put,get,rows,append,digest,require
from language import parse,render,respond
from scenario import situation,inherited,VALUES,OBJECTS
old=prior()

def feed(s,tag,policy,history,forms):
    args=[policy,len(history),*sum(history,[]),*sum(forms,[])]
    k,res=s.call('scope',tag,args)
    require(len(res)==56,'invalid planner')
    return k,[res[i:i+14] for i in range(0,56,14)]

def book(grant,proposed,used):
    token=grant['nonce']
    if proposed!=dict(grant,op='reserve') or not grant['enabled'] or token in used:
        return False
    used.add(token)
    return True

def effect(state,i,n,key,p,t,choice,used):
    a,v=choice[4:6]
    root=4*n+i+1
    d=p['domain']
    if not a:
        return ('blocked' if not t['grant'] else 'unresolved'),[]
    if a==2:
        require(t['grant']==1 and choice[2]>0,'history')
        return 'history',[dict(first=choice[2],value=VALUES[d][v])]
    require(a==1 and v in (0,1) and t['grant']==2,'write')
    ok=v==t['actual']
    if d==0:
        owner=state['holders'][i]
        left=30000+10*n+2*i
        cap=dict(nonce=key+'/'+str(i),item=i+1,version=root,holder=owner,issuer=owner,
                 status='open',mask=48,intent='请交付')
        op=dict(cap,action=4+v)
        require(not old.allowed(cap,dict(op,version=0),used) and
                not old.allowed(dict(cap,mask=0),dict(op,mask=0),used) and
                old.allowed(cap,op,used) and not old.allowed(cap,op,used),'ticket grant')
        ticket=dict(text=old.book.strip(old.r8.line(4,left,left+1,1)),from_id=owner,box=owner,status='open')
        old.change(ticket,op['action'],t['actual'],-1,0)
        log=[ticket.copy()]
        if not ok:
            undo=dict(cap,nonce=cap['nonce']+'/back',status='dispute',mask=64,
                      holder=ticket['box'],intent='请退回')
            require(old.allowed(undo,dict(undo,action=6),used),'undo')
            old.change(ticket,6,-1,-1,0)
            log.append(ticket.copy())
        state['holders'][i]=ticket['box']
    else:
        start=state['agenda'][-1]['end'] if state['agenda'] else 0
        cap=dict(nonce=key+'/'+str(i),room=1,meeting=root,start=start,group=p['group'],
                 enabled=t['grant']==2,minutes=15*(1+v))
        op=dict(cap,op='reserve')
        require(not book(cap,dict(op,start=start-1),used) and
                not book(dict(cap,enabled=False),dict(op,enabled=False),used) and
                book(cap,op,used) and not book(cap,op,used),'agenda grant')
        slot=dict(person=p['who'],group=p['group'],meeting=root,start=start,end=start+cap['minutes'])
        state['agenda'].append(slot)
        log=[slot]
        if not ok:
            # A rejected provisional hold releases just the interval it created.
            require(state['agenda'].pop()==slot,'release')
            log.append(dict(released=root))
    return 'done' if ok else 'dispute',log

def run(s,src,n,m,state):
    name=src['name']+'p'+str(m)
    key=name+'/'+str(n)
    events=[situation(p,n) for p in src['lines']]
    forms=[[p['who'],p['group'],p['domain'],*parse(e['text'],p['domain']),
            e['future'],e['grant'],-1] for p,e in zip(src['lines'],events)]
    history=state['events']
    start,out=feed(s,key,m,history,forms)
    if n==1 and m==0:
        feed(s,key+'/without',m,[r for r in history if r[-1]<100],forms)
    used=set()
    questions=[]
    for i,r in enumerate(out):
        if r[10]==0:
            continue
        p=src['lines'][i]
        e=events[i]
        text=render(r)
        ans=respond(text,p,e)
        require(ans!='reject','unintelligible question')
        corrupt=[text.replace(str(p['who'])+'号','0号'),text.replace(OBJECTS[p['domain']],
            OBJECTS[1-p['domain']]),text.replace(str(p['group'])+'组的','')]
        require(all(respond(x,p,e)=='reject' for x in corrupt),'question contamination')
        t=4*n+i+1
        if ans is not None:
            reading=old.read(s,name,'teach',t,t+100,lambda:ans,used)
            forms[i][-1]=reading['value']
        else:
            forms[i][-1]=-2
        questions.append(dict(index=i,text=text,response=ans,mutants=corrupt))
    if questions:
        follow,after=feed(s,key+'/answer',m,history,forms)
    else:
        follow,after=None,out
    append(s.dir/'plans.jsonl',dict(key=key,initial=start,follow=follow,first=out,final=after,
                                 questions=questions))
    for i,(p,t,r) in enumerate(zip(src['lines'],events,after)):
        status,trace=effect(state,i,n,key,p,t,r,used)
        ident=forms[i][:3]
        root=4*n+i+1
        if r[6]:
            history.append(ident+[r[6],r[5] if r[6]==1 else -1,r[7],root+100 if r[10]==2 else root])
        if status in ('dispute','done'):
            history.append(ident+[5 if status=='done' else 4,r[5],0,root])
        append(s.dir/'actions.jsonl',dict(key=key,slot=i,event=t['text'],status=status,
            result=trace,decision=r,credit=dict(done=8,dispute=-8,history=8).get(status,0)-int(r[10]>0)))

def main(d,n,dev,prev):
    s=lab.Session(d,'life'+str(n))
    sources=get(d/'draw.json')['cohort']
    if n:
        f=d/f'state-{n-1}.json'
        require(digest(f.read_bytes())==prev,'restore')
        states=get(f)['states']
    else:
        states=[dict(holders=inherited(),agenda=[],events=[]) for _ in range(2*len(sources))]
    for j,src in enumerate(sources):
        for m in range(2):
            run(s,src,n,m,states[2*j+m])
    put(d/f'state-{n}.json',dict(index=n,parent=prev,pid=os.getpid(),states=states))
if __name__=='__main__':
    main(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
