"""Reconstruct successful and failed changes without importing the language adapter."""
from itertools import product
from collections import Counter
from pathlib import Path
import json,shutil,subprocess
from preflight import memory
from run import get,put,require,digest
from common import Check,finish

def index(i):
    return ('云舟泉'.index(i[8]),'禾灯墨'.index(i[10]))

def groupings(text):
    p=text.index('柳')
    loc=[n for n,c in enumerate(text) if c=='X']
    return loc,sum(a<p for a in loc),sum(a>p for a in loc)

def nums(text,port,n):
    pos=groupings(text)[0][n]
    prefix=text[:pos]
    size=len(prefix) if port<2 else len(prefix.encode())
    return [size+port%2,1],[pos,1,*map(ord,prefix+'X')]

def pos(direction,meaning,l,r):
    return ((l-1,l-2,0),(l,l+1,l+r-1))[direction][meaning]

def decode(h):
    return h//216,tuple((h//2**i)%2 for i in range(3)),tuple((h//(8*3**i))%3 for i in range(3))
GRAMMAR=[decode(h) for h in range(432)]

def predict(h,i,j,l,r):
    slot,sides,ranks=GRAMMAR[h]
    return pos(sides[(i,j)[slot]],ranks[(j,i)[slot]],l,r)

def judge(check,rec,key,obs,mode,tests=()):
    bank=[h for h in range(432) if all((predict(h,*args)==k)==bool(y) for *args,k,y in obs)]
    probe=-1
    if mode==0:
        options={}
        for row,(a,b,*_) in enumerate(obs[:6]):
            for count in (2,3):
                votes=Counter(predict(h,a,b,count,count) for h in bank)
                for k,v in votes.items():
                    if v<len(bank):
                        options[row*12+6*(count-2)+k]=min(v,len(bank)-v)
        if options:
            probe=min(options,key=lambda k:(-options[k],k))
    answers=[]
    for request in tests:
        vals=[predict(h,*request) for h in bank]
        answers.extend([vals[0] if vals else -2,vals[0] if len(set(vals))==1 else (-1 if vals else -2)])
    args=[mode,len(obs),*[x for row in obs for x in row],*[x for row in tests for x in row]]
    check.call(rec,key,args,[len(bank),*bank,probe,*answers])
    return bank,probe,answers

def table(obs,goals):
    # Derive roles by grouping the two columns independently. No list of grammars.
    votes=[set() for _ in goals]
    for slot in (0,1):
        side=[{0,1} for _ in range(3)]
        meaning=[{0,1,2} for _ in range(3)]
        for i,j,l,r,k,_ in obs[:6]:
            side[(i,j)[slot]]&={int(k>=l)}
        if any(len(a)!=1 for a in side):
            continue
        for i,j,l,r,k,y in obs:
            s=next(iter(side[(i,j)[slot]]))
            meaning[(j,i)[slot]]&={m for m in range(3) if (pos(s,m,l,r)==k)==bool(y)}
        if not all(meaning):
            continue
        for target,(i,j,l,r) in zip(votes,goals):
            target.update(pos(next(iter(side[(i,j)[slot]])),m,l,r) for m in meaning[(j,i)[slot]])
    return [next(iter(v)) if len(v)==1 else -1 for v in votes]

def teacher(group,twin,request,exception=False):
    i,j,l,r=request
    if group>1:
        i,j=j,i
    right=(i==1 if group%2==0 else i==0)^exception
    if group%2==0:
        rank=1+twin if j==1 else 0
    else:
        rank=[1+twin,0,2-twin][j]
    return pos(int(right),rank,l,r)

def render(text,ordinal):
    j=groupings(text)[0][ordinal]
    return (text[:j]+'!'+text[j+1:]).encode().hex()

JS="""let xs=JSON.parse(require('fs').readFileSync(0,'utf8'));
process.stdout.write(JSON.stringify(xs.map(([s,h,start])=>{
  const t=h<2?Array.from(s):Buffer.from(s);
  const p=start-h%2;
  if(t[p]!=(h<2?'X':88))throw Error('location');
  t[p]=h<2?'!':33;
  return (h<2?Buffer.from(t.join('')):t).toString('hex');
})));"""

def node(out,records):
    exe=Path(shutil.which('node')).resolve()
    payload=[x for x,y in records]
    p=subprocess.run([str(exe),'-e',JS],input=json.dumps(payload).encode(),capture_output=True,timeout=12)
    put(out/'node.json',dict(sha=digest(exe.read_bytes()),source=JS,args=payload,
                              stdout=p.stdout.decode(),stderr=p.stderr.decode(),status=p.returncode))
    require(not p.returncode and json.loads(p.stdout)==[y for x,y in records],'writes')

def review(d,out,dev):
    ports=memory()
    check=Check(d)
    requests=get(d/'requests.json')
    goals=[(*index(label),*groupings(text)[1:]) for label,text in requests]
    num=len(requests)-6
    require(num==(3 if dev else 9) and set(t[:2] for t in goals[:num])=={(0,0),(1,1),(2,2)},'new')
    if not dev:
        require(set(goals[:num])=={(i,i,l,r) for i in range(3) for l,r in [(3,4),(4,3),(2,5)]},'variation')
    results={}
    records=[]
    for g,t in ([(0,0),(3,1)] if dev else product(range(4),range(2))):
        key=f'g{g}{t}'
        data=get(d/(key+'.json'))
        port=ports[g][1]
        require(data['port']==port and port<4,'port')
        obs=[]
        for label,text,after in data['demos']:
            goal=(*index(label),*groupings(text)[1:])
            k=teacher(g,t,goal)
            require(render(text,k)==after,'demonstration')
            records.append(([text,port,nums(text,port,k)[0][0]],after))
            obs.append([*goal,k,1])
        require([tuple(x[:4]) for x in obs]==goals[num:] and
                {tuple(x[:2]) for x in obs}=={(i,j) for i,j in product(range(3),repeat=2) if i!=j},'old')
        for j,rec in enumerate(data['trail']):
            bank,q,_=judge(check,rec,key+'/choose/'+str(j),obs,0)
            require((q==-1)==(j+1==len(data['trail'])) and j<=3,'stop')
            if q==-1:
                break
            a,b=obs[q//12][:2]
            text=rec['text']
            l,r=groupings(text)[1:]
            k=q%6
            require((a,b)==index(rec['label']) and l==r==2+q//6%2,'practice')
            plan,frame=nums(text,port,k)
            check.call(rec['plan'],key+'/addr/'+str(j),[2,port,*frame],plan)
            wanted=teacher(g,t,(a,b,l,r))
            y=int(k==wanted)
            rx=rec['rx']
            check.query(rx,key,j+1,[text,rec['label'],*plan],y)
            _,action,answer=rx['raw']
            require(answer==render(text,wanted) and action[:2]==['applied',render(text,k)],'practice outcome')
            records.extend([([text,port,plan[0]],action[1]),([text,port,nums(text,port,wanted)[0][0]],answer)])
            obs.append([a,b,l,r,k,y])
        require(obs==data['facts'],'history')
        plans=get(d/(key+'-plans.json'))
        before,_,old=judge(check,plans['withdraw'],key+'/withdraw',obs[:6],1,goals)
        after,_,new=judge(check,plans['restore'],key+'/restore',obs,1,goals)
        chosen=plans['choices']
        require(chosen==new[1::2] and after==bank,'recovery')
        predictions=table(obs,goals)
        effects=get(d/(key+'-outcomes.json'))
        frame=[2,port]
        addresses=[]
        counts=Counter()
        for j,((label,text),goal,idx,result) in enumerate(zip(requests,goals,chosen,effects,strict=True)):
            expected=teacher(g,t,goal)
            flip=teacher(g,t,goal,goal[:2]==(0,0))
            answer,alt,action,blocked=result
            require(answer==render(text,expected) and alt==render(text,flip),'target')
            records.extend([([text,port,nums(text,port,k)[0][0]],output)
                            for k,output in [(expected,answer),(flip,alt)]])
            if idx>=0:
                plan,more=nums(text,port,idx)
                frame.extend(more)
                addresses.extend(plan)
                require(action[:2]==['applied',render(text,idx)] and
                        blocked==['denied',text.encode().hex()],'action')
                records.append(([text,port,plan[0]],action[1]))
            else:
                require(action==blocked==None,'unknown write')
            if j>=num:
                counts['kept']+=idx==expected
                continue
            counts['total']+=1
            counts['correct']+=idx==expected
            counts['wrong']+=idx>=0 and idx!=expected
            counts['unknown']+=idx<0
            counts['exception_correct']+=idx==flip
            counts['exception_wrong']+=idx>=0 and idx!=flip
            counts['initial_unknown']+=old[2*j+1]<0
            counts['initial_correct']+=old[2*j+1]==expected
            counts['first_correct']+=old[2*j]==expected
            counts['table_correct']+=predictions[j]==expected
            counts['memorized']+=goal[:2] in {tuple(o[:2]) for o in obs}
        check.call(plans['wire'],key+'/wire',frame,addresses)
        results[key]=dict(counts,banks=[len(before),len(after)],practice=len(obs)-6)
    check.done()
    node(out,records)
    changed=[]
    if not dev:
        for g in range(4):
            a,b=[get(d/f'g{g}{t}.json') for t in (0,1)]
            require(a['demos']==b['demos'] and a['trail'][0]['out']==b['trail'][0]['out'],'twin leakage')
            x,y=[get(d/f'g{g}{t}-plans.json')['choices'] for t in (0,1)]
            changed.append(sum(i!=j for i,j in zip(x,y)))
    passed=all(r['correct']==num and r['kept']==6 for r in results.values()) and all(changed) and (
           sum(r['correct']-r['initial_correct']-r['practice'] for r in results.values())>0)
    finish(d,out,dict(worlds=results,changed=changed,checked=len(records),passed=passed))
