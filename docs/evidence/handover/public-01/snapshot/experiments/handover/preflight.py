from itertools import product
from run import put,require
from world import start,role,issue,change
def check(d):
    h=[start(i) for i in (0,1)]
    require(len(h[0])==17 and all(a[:2]==b[:2] and a[2]!=b[2] and '班' not in a[0]
                                 for a,b in zip(*h)),'mirror')
    curves={tuple((a+b*i+c*j+e*k)%2 for k,j,i in product([0,1],repeat=3))
            for a,b,c,e in product([0,1],repeat=4)}
    proof=[]
    for w in range(6):
        obs=[role(w,0,i) for i in range(4)]
        compatible=[r for r in curves if [r[c] for c in (0,1,2,4)]==obs]
        require(len(compatible)==1,'independent role recovery')
        y,=compatible
        require([y[c] for c in (3,5,6,7)]==[role(w,1,i) for i in range(4)]
                and sum(y)==4 and all(sum(y[i] for i in range(8) if i & m)==2 for m in [1,2,4]),'shortcut')
        require(role(w,2,0)!=y[3] and all(role(w,g,i)!=role(w^1,g,i) for g in range(4)
                for i in range(4)),'out of class or mirror')
        require(all(0==sum(i==j for i in (0,1,2,4)) for j in (3,5,6,7)),'unseen')
        proof.append([w,obs,y])
    # At a common decision point the other three tickets have already settled.
    seen=[]
    for a in [4,5,2]:
        orders=issue(0,[100,101,102,103])
        for i,o in enumerate(orders):
            change(o,4+role(0,0,i) if i else a,role(0,0,i),1,1)
        open_next=all(o['status']=='done' for o in orders)
        seen.append([a,orders[0],issue(1,[o['box'] for o in orders])[0] if open_next else None])
    require([bool(row[-1]) for row in seen]==[True,False,False] and
            len({r[1]['status'] for r in seen})==3,'action has no effect')
    put(d/'opportunity.json',dict(old=len(h[0]),class_size=len(curves),cases=proof,forks=seen))
