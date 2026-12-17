from launch import parent
from preflight import plan
from common import Check,native,finish
from run import get,require
from itertools import product

def reason(obs,mode,cards):
    live=[h for h in range(6) if all((plan(h,a,b)==(i,n))==y for a,b,i,n,y in obs)]
    choices=[]
    for k,(a,b) in enumerate(cards):
        proposals=[plan(h,a,b) for h in range(6)]
        for i,n in proposals:
            hits=sum(proposals[h]==(i,n) for h in live)
            if 0<hits<len(live):
                choices.append((min(hits,len(live)-hits),[k,i,n]))
    best=(max(choices,key=lambda e:e[0]) if mode else choices[0])[1] if choices else [-1,0,0]
    return [len(live),*live,*best]

def review(d,out,dev):
    parent()
    check=Check(d)
    typed=[]
    cards=list(product('m山😀','z田🌻'))
    fixed=[ord(c) for a,b in cards for c in [a,b]]
    tests=get(d/'tests.json')
    if not dev:
        require(tests==[list(pair) for pair in product(('ab','漢Z','βx','x🌱','áB'),
                            ('cd','京','🚂','é','界🪐'))],'tasks')
    scores={}
    for port in ([1,4] if dev else range(5)):
        for mode in range(2):
            name=f'g{port}{mode}'
            trail=get(d/(name+'.json'))
            facts=[]
            def verify(rec,key,obs):
                ans=reason(obs,mode,cards)
                frame=[mode,len(obs),*[v for a,b,i,n,y in obs for v in [ord(a),ord(b),i,n,y]],*fixed]
                check.call(rec,name+'/'+key,frame,ans)
                return ans
            for j,row in enumerate(trail):
                ans=verify(row,str(j),facts)
                k,i,n=ans[-3:]
                if k==-1:
                    require(j==len(trail)-1 and ans[:2]==[1,port],'selection')
                    break
                require(j<6,'limit')
                a,b=cards[k]
                msg=[a+b+'!',i,n,b]
                require(j or [k,i,n]==[0,1,1],'initial assumption')
                y=int(plan(port,a,b)==(i,n))
                check.query(row['rx'],name,j+1,msg,y)
                typed.append(([port,*msg],row['rx']['raw']))
                facts.append([a,b,i,n,y])
            else:
                require(False,'unfinished')
            no,yes,bad=get(d/(name+'-states.json'))
            verify(no,'withdraw',[])
            verify(yes,'restore',facts)
            verify(bad,'conflict',facts+[[*facts[0][:4],1-facts[0][4]]])
            plans=get(d/(name+'-plan.json'))
            responses=get(d/(name+'-returns.json'))
            for l,(label,h) in enumerate([('old',0),('new',port)]):
                frame=[2,h,*[v for a,b in tests for v in [len(a),len(b),*map(ord,a+b)]]]
                check.call(plans[l],name+'/'+label,frame,[v for a,b in tests for v in plan(h,a,b)])
                for (a,b),actual in zip(tests,responses[l],strict=True):
                    typed.append(([port,a+b+'#',*plan(h,a,b),b],actual))
            before,after=responses
            scores[name]=dict(h=ans[1],reads=len(facts),old=sum(v[0] for v in before),
                correct=sum(v[0] for v in after),n=len(tests),lost=sum(u[0] and not v[0]
                  for u,v in zip(before,after)),first=facts[0][4],evidence=[row['rx']['key'] for row in trail[:-1]])
    check.done()
    native(out,typed)
    finish(d,out,dict(scores=scores,passed=all(v['correct']==v['n'] and not v['lost'] for v in scores.values())
        and any(v['old']<v['correct'] for v in scores.values())))
