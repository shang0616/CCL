"""One short life of a book. Only CCL receives decision frames. No candidate sees siblings."""
import os,sys
from pathlib import Path
from launch import lab,earlier
from run import put,get,append,rows,digest,require
# F's chain imports its own 'world' by absolute name. Bind this local book separately.
from importlib.util import spec_from_file_location, module_from_spec
spec=spec_from_file_location('r9_book',Path(__file__).with_name('world.py'))
book=module_from_spec(spec)
spec.loader.exec_module(book)
sys.path.insert(0,str(lab.OLD))
from chain import evidence
sys.path.pop(0)
start,issue,permit,role,change,charge,r8=book.start,book.issue,book.permit,book.role,book.change,book.charge,book.r8
read=earlier('trial').read
VERBS=('只问去向','请交付','请退回')

def parse(text,cue):
    s,v,a,w,b,q=text.split()
    require(v=='版1' and q=='1张','parse')
    return [r8.WORDS.index(w),int(s[1]),cue,int(a[1:]),int(b[1:])]

def propose(s,key,mode,state,controls):
    g=state['batch']
    jobs=[]
    for i,o in enumerate(state['orders']):
        if o['status']!='done':
            jobs.append([i,VERBS[2 if o['status']=='dispute' else 1],permit(g,i,o)])
    if controls:
        jobs.extend([[0,VERBS[0],60],[0,VERBS[1],0]])
    hist=state['events']
    data=[mode,len(hist),len(jobs)]
    for text,c,v in hist:
        data.extend(parse(text,c)+[v])
    for i,intent,mask in jobs:
        o=state['orders'][i]
        data+=parse(o['text'],o['cue'])+[o['reply'],mask,VERBS.index(intent),o['from_id']]
    k,v=s.call('act',key,data)
    require(len(v)==5*len(jobs),'planner')
    if controls:
        require(v[-1]==v[-6]==0,'intent control')
    return k,jobs,v

def allowed(token,proposal,used):
    a=proposal['action']
    if a not in range(1,7) or proposal!=dict(token,action=a) or not token['mask']&(1<<a):
        return False
    if token['intent']!=VERBS[2 if a==6 else 1]:
        return False
    if (a==6)!=(token['status']=='dispute') or (a!=6 and token['holder']!=token['issuer']):
        return False
    nonce=token['nonce']
    if nonce in used:
        return False
    used.add(nonce)
    return True

def withdraw(s,name,t):
    key=f'{name}/teach/{t}'
    x=next(r for r in rows(s.dir/'permissions.jsonl') if r['key']==key)
    rec=next(r for r in rows(s.dir/'receipts.jsonl') if r['key']==key)
    rev=evidence(s,key+'/withdraw',x['request'],x['ticket'],rec['raw'],True)
    require(rev['answer'] is None,'still valid')
    append(s.dir/'withdrawals.jsonl',dict(key=key,binding=rev['binding'],call=rev['call']))

def run(s,state,w,mode,n):
    g=state['batch']
    if g==4:
        return
    name=f'w{w}m{mode}'
    key=name+'/'+str(n)
    call,jobs,output=propose(s,key,mode,state,n==0)
    append(s.dir/'plans.jsonl',dict(key=key,call=call,jobs=jobs,outputs=output))
    used=set()
    for j,(i,intent,mask) in enumerate(jobs[:4] if n==0 else jobs):
        order=state['orders'][i]
        before=order.copy()
        a=output[5*j+4]
        require(mask==permit(g,i,order),'permit changed')
        t=4*n+i+1
        item=4*g+i+1
        grant=dict(nonce=key+'/'+str(i),item=item,version=t,holder=order['box'],
                   issuer=order['from_id'],status=order['status'],mask=mask,intent=intent)
        p=dict(grant,action=a)
        require(not allowed(grant,dict(p,item=item+1),used) and
                not allowed(grant,dict(p,version=t-1),used) and
                not allowed(dict(grant,mask=0),dict(p,mask=0),used),'weak gate')
        require(a==0 or (allowed(grant,p,used) and not allowed(grant,p,used)),'gate')
        y=role(w,g,i)
        z=parse(order['text'],order['cue'])
        signed=a in (4,5) and a-4==y
        reply=-1
        if a in (1,2,3) or signed:
            def message():
                r=y ^ int(g==0 and i==0 and a==2)
                return int(z[3+r]==min(z[3:5]))
            rec=read(s,name,'probe' if a==3 else 'teach',t,item,message,used)
            reply=rec['value']
        if a==6 and order['root']:
            withdraw(s,name,order['root'])
        change(order,a,y,reply,t)
        if signed:
            state['events'].append([order['text'],order['cue'],reply])
        delta=charge(a,order['status'])
        append(s.dir/'actions.jsonl',dict(key=key,batch=g,before=before,grant=grant,action=a,
                after=order,credit=delta,root=t if reply>=0 else None))
    if all(o['status']=='done' for o in state['orders']):
        state['batch']+=1
        if state['batch']<4:
            state['orders']=issue(g+1,[o['box'] for o in state['orders']])

def main(d,n,dev,parent):
    s=lab.Session(d,'s'+str(n))
    if n:
        p=d/f'state-{n-1}.json'
        require(digest(p.read_bytes())==parent,'previous checkpoint')
        states=get(p)['states']
    else:
        states=[dict(batch=0,events=start(j//2),orders=issue(0,[100,101,102,103]))
                for j in range(2 if dev else 12)]
    for j,state in enumerate(states):
        run(s,state,j//2,j%2,n)
    put(d/f'state-{n}.json',dict(index=n,parent=parent,pid=os.getpid(),states=states))
if __name__=='__main__':
    main(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
