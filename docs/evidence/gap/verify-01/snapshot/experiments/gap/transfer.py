"""New task after the calendar core passed development. No policy or expected actions here."""
from random import Random
from itertools import product

def other(seed,j):
    rng=Random(seed)
    nodes=rng.sample(range(1,32),9)
    src,a,b,u,v,w,h,k,end=nodes
    layers=[[src],[a,b],[u,v,w],[h,k],[end]]
    for layer in layers:
        rng.shuffle(layer)
    rel=rng.choice([5,6,7])
    rules=[[rel,-src,1],[rel,1,2],[rel,2,3],[rel,3,-end]]
    rng.shuffle(rules)
    names=dict(zip(map(str,nodes),['信号源','青口','白口','中继甲','中继乙','中继丙','南端','北端','显示器']))
    ids=rng.sample(range(1,31),9)
    people={str(person):names[str(node)]+'值守员' for node,person in zip(nodes,ids)}
    edges=[pair for left,right in zip(layers,layers[1:]) for pair in product(left,right)]
    rng.shuffle(edges)
    directory=[[rel,node,person,1] for node,person in zip(nodes[:-1],ids)]
    directory.append([rel,0,ids[-1],0])
    rng.shuffle(directory)
    def task(label,up,missing,conflict=(),blocked=None):
        truth=[[rel,x,y,int((x,y) in up)] for x,y in edges]
        records=[]
        for p,x,y,bit in truth:
            if (x,y) not in missing:
                records.append([p,x,y,bit])
                if (x,y) in conflict:
                    records.append([p,x,y,1-bit])
        return dict(label=label,domains=layers[1:4],rules=rules,facts=records,
                    registry=[[p,x,o,ok if x!=blocked else 0] for p,x,o,ok in directory],
                    entities=names,people=people,lex={str(rel):'信号能从{}单向传到{}吗？'},reality=truth)
    path={(src,a),(a,u),(u,h),(h,end)}
    fork=path|{(a,v),(v,k),(k,end),(a,w),(w,k)}
    # A simulator line may be down even though a downstream link is up.
    down={(src,a)} if j%3==0 else {rng.choice([(a,u),(a,v),(a,w)])}
    # In one family the upstream check is readable, the downstream record private.
    return [
        task('fork',fork-down,[(src,a),(a,u),(a,v),(a,w)]),
        task('cross',(path|{(src,b),(b,v),(v,k),(k,end)})-
             ({(u,h)} if j%2 else {(v,k)}),[(v,k)],[(u,h)]),
        task('three',path,[(src,a),(a,u),(h,end)]),
        task('private',path-({(src,a)} if j%2 else set()),[(src,a),(u,h)],blocked=u)]
