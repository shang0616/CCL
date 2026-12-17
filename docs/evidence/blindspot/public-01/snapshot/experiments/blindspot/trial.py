"""The simulated principal owns the answer function. No ground truth in learning or planning frames."""
from itertools import chain
from launch import earlier
from run import put,require,append
from worlds import deck,truth
read=earlier('trial').read

def play(s,dev):
    spent=set()
    for case in deck(dev):
        name=case['name']
        pts=case['points']
        calls=[]
        def do(role,frame):
            k,reply=s.call(role,name,frame)
            calls.append(k)
            require(reply!=[900],'invalid learner response')
            return reply
        def observe(branch,t,slot):
            return read(s,name,branch,t,100+pts[slot],lambda:truth(case['rule'],pts[slot]),spent)['value']
        put(s.dir/(name+'.json'),case)
        g=do('generate',[0,*chain.from_iterable(case['train'])])
        old,tries,n,*rules=g
        if n==0 or n>10:
            append(s.dir/'paths.jsonl',dict(name=name,calls=calls,status='unresolved',g=g))
            continue
        require(len(rules)==n,'expressions')
        def decide(mode,paid=25,y=0,natural=-1):
            return do('plan' if mode==1 else 'forecast',
                      [mode,n,*case['weights'],paid,y,natural,*pts,*rules])
        plan=decide(1)
        action=plan[-1]
        require(len(plan)==12 and action in [-1,-2,*range(13,19)],'selection')
        append(s.dir/'decisions.jsonl',dict(name=name,policy=plan,generation=g))
        slot=25
        value=0
        if action>=0:
            slot=action
            value=observe('early',17,slot)
        first=decide(2,slot,value)
        append(s.dir/'committed.jsonl',dict(name=name,early=slot,first=first[1:5],mass=first[0]))
        # 'teach' is the inherited single-cost normal receipt, after commitment.
        free=observe('teach',18,12)
        if action==-2 and plan[free]!=-1:
            slot=plan[free]
            require(19<=slot<25,'late right')
            value=observe('late',19,slot)
        final=decide(2,slot,value,free)
        append(s.dir/'paths.jsonl',dict(name=name,calls=calls,status='complete',slot=slot,
               free=free,paid=value if slot!=25 else None,left=final[0],last=final[5:]))
        if name.endswith('gap-2'):
            print(name,s.count,flush=True)
    if dev:
        require(read(s,'admission','denied',20,150,None,spent,False) is None,'permission')
        for tag,cases in [('overlap',[0,0]*16),('impossible',[0,0,0,1]*8)]:
            k,r=s.call('stress',tag,[0,*cases])
            require(r[2]==(11 if tag=='overlap' else 0),'stop test')
            append(s.dir/'edge.jsonl',dict(call=k,name=tag,result=r))
