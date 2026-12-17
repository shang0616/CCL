"""Check every transition against fixed transcripts and reconstruct all CCL answers."""
from launch import r1,parent
from run import get,put,require,rows,digest
from cases import DEV,PUBLIC
from common import finish
import subprocess,json,shutil
from pathlib import Path
from collections import Counter

def targets(l,r):
    a=list(range(l-1,-1,-1))
    b=list(range(l,l+r))
    return [s[i] if len(s)>i and s else -3 for s in (a,b) for i in (0,1,-1)]

def solve(frame):
    op,a,b,v,l,r,n,*vals=frame
    require(op==5 and n*7==len(vals),'event framing')
    active={}
    for j in range(n):
        k,x,y,z,p,q,u=vals[j*7:j*7+7]
        if (x,y,z)!=(a,b,v): continue
        if k in (0,1):
            permitted={u} if k else {i for i,t in enumerate(targets(p,q)) if t==u and u>=0}
            active[j+1]=[True,permitted]
        else:
            require(u in active and k in (2,3),'local reference')
            active[u][0]=k==3
    roots=[i for i,(used,_) in active.items() if used]
    keep=set(range(6)).intersection(*(active[i][1] for i in roots))
    vals=[targets(l,r)[i] for i in sorted(keep)]
    first=-2 if not vals else vals[0] if len(set(vals))==1 else -1
    return [len(roots),*roots,first,*[v for pair in zip(sorted(keep),vals) for v in pair]]

JS="""const fs=require('fs');
const xs=JSON.parse(fs.readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(xs.map(([s,p])=>{
const doc=Buffer.from(s,'utf8');
if(doc.readUInt8(p)!==88)throw Error('not X');
doc.writeUInt8(89,p);
return doc.toString('utf8');
})));"""

def review(d,out,dev):
    parent()
    calls=r1('audit').wires(d)
    cases=DEV if dev else PUBLIC
    count=Counter()
    actual=[]
    pids=[]
    serial=0
    last='not-issued'
    tokens=set()
    allturns=rows(d/'turns.jsonl')
    previous=[]
    for session,case in enumerate(cases):
        log=get(d/f'session-{session}.json')
        pids.append(log['pid'])
        require(log['records'][:len(previous)]==previous,'history lost')
        if session==len(cases)-1:
            require(previous==log['records'],'rejected instructions persisted')
        previous=log['records']
        text=''
        rev=0
        pending=None
        writes=[]
        for i,(expected,row) in enumerate(zip(case,log['log'],strict=True),1):
            cmd,status,*target=expected
            if cmd.startswith('@'):
                cmd='确认 '+last+('。' if cmd=='@punct' else ' ' if cmd=='@space' else '')
            reply=row['response']
            require(row==allturns.pop(0) and row['input']==cmd and reply['status']==status,
                    f'case {session} turn {i} {cmd} wanted {status}, got {reply}')
            count[status]+=1
            if status=='loaded':
                text=cmd[3:]
                rev+=1
            if status=='applied':
                require(pending and cmd=='确认 '+pending['token'] and pending['preview']==target[0],
                        'no current consent')
                new=target[0]
                diff=[j for j,(x,y) in enumerate(zip(text,new,strict=True)) if x!=y]
                require(len(diff)==1 and text[diff[0]]=='X' and new[diff[0]]=='Y','local change')
                pos=len(text[:diff[0]].encode())
                writes.append([i,rev,text,new,pos])
                actual.append(([text,pos],new))
                text=new
                rev+=1
            if status=='preview':
                require(reply['preview']==target[0] and reply['token'] not in tokens,'preview failure')
                last=reply['token']
                tokens.add(last)
                pending=reply
            elif status not in ('view','history'):
                pending=None
            require(text==row['text'] and rev==row['revision'],'unauthorized state change')
            for num in range(serial+1,row['calls']+1):
                role,key,frame,lines,_=calls.pop(num)
                require(role=='reason' and key.split('/')[0]=='turn'+str(i),'call origin')
                if key.endswith(('consider','candidate')):
                    require(frame[4:6]==[part.count('X') for part in text.replace('|','柳').split('柳')],
                            'card geometry')
                    answer=solve(frame)
                else:
                    require(frame[:2]==[2,2] and status=='preview' and frame[3]==1 and
                            frame[4:]==list(map(ord,text[:frame[2]+1])) and text[frame[2]]=='X','selector')
                    answer=[len(text[:frame[2]].encode()),1]
                require(list(map(int,lines))==answer,'core answer')
            serial=row['calls']
        require(writes==log['writes'] and len(writes)==len(log['invoked']),'hidden write')
        for w,(tick,args,result) in zip(writes,log['invoked']):
            require(tick==w[0] and args==[2,w[2],w[4],1,True,1] and
                    result==['applied',w[3].encode().hex(),[1,'58']],'write guard')
    require(not calls and not allturns and previous==get(d/'local.json'),'trace')
    exe=Path(shutil.which('node')).resolve()
    payload=[p for p,_ in actual]
    result=subprocess.run([str(exe),'-e',JS],input=json.dumps(payload).encode(),capture_output=True,timeout=10)
    put(out/'node.json',dict(sha=digest(exe.read_bytes()),source=JS,inputs=payload,output=result.stdout.decode()))
    require(result.returncode==0 and json.loads(result.stdout)==[v for p,v in actual],'other runtime')
    finish(d,out,dict(counts=dict(count),turns=sum(count.values()),calls=serial,pids=pids,
               writes=len(actual),retained_events=len(previous),passed=True))
