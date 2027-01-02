"""External fixture construction only. No action labels on the public wire."""
from itertools import permutations, combinations, product

def triples(seq):
    return sorted(set(permutations(seq)))

PAIRS = list(combinations(range(3),2))
LAWS = list(product(range(3),range(2)))
NAMES = [f"w{i}" for i in range(len(LAWS))]

def observations():
    for xyz in triples((1,2,3)):
        for k in range(3):
            yield xyz,k%2
    for seq in ((4,7,9),(4,4,9),(4,9,9)):
        for xyz in triples(seq):
            for gap in (0,1):
                yield xyz,gap

def world(w,variant="plain"):
    pair,turn = LAWS[w]
    rows = []
    for i,(xyz,gap) in enumerate(observations(),1):
        u,v = PAIRS[pair]
        left = xyz[u]<xyz[v]
        if i>18 and variant=="changed":
            left = not left
        # Private sockets carry two ingredients. There is no correct-action field.
        ports = [1,2,0] if left else [0,1,2]
        ports = ports[turn:]+ports[:turn]
        a,b,c = 2+i%7,13+i%5,1+i%9
        values = [a,b]
        values[gap] = 251
        mask = 0 if variant=="blank" and i<=18 else 7
        row = [i,0,*xyz,*values,c,3,251,mask]
        rows.append(row+ports+[a-1,1,b-3,3])
    if variant=="limits":
        for i,(a,b,g,q,m) in enumerate(((251,5,3,251,0),(251,5,2,9,7),(3,5,3,251,7),
                                        (251,5,3,251,2),(3,251,3,251,4),(3,5,1,251,0)),43):
            rows.append([i,0,2,4,6,a,b,1,g,q,m,1,2,0,1,2,2,3])
    else:
        ports = [1,2,0] if variant!="changed" else [0,1,2]
        ports = ports[turn:]+ports[:turn]
        rows.append([43,0,6,7,8,251,5,1,3,9,7,*ports,1,2,2,3])
        for op,val in enumerate((0,3,0,10,0),1):
            rows.append([43+op,op,0,0,0,val,0,0,0,0,0]+[0]*7)
    return rows

def precheck():
    worlds = [world(i) for i in range(6)]
    assert len({bytes(v for r in w for v in r[:11]) for w in worlds})==1
    count=[]
    for index,w in enumerate(worlds):
        history = [(row[2:5],k%3,row[11+k%3]) for k,row in enumerate(w[:18])]
        possible = []
        for j,(u,v) in enumerate(PAIRS):
            relations = {(arm,x[u]<x[v],kind) for x,arm,kind in history}
            if len(relations)==6:
                possible.append(j)
        assert possible==[LAWS[index][0]]
        changed=world(index,"changed")
        assert w[:18]==changed[:18]
        assert not {tuple(r[2:5]) for r in w[:18]} & {tuple(r[2:5]) for r in w[18:42]}
        counts=[0]*3
        for row,other in zip(w[18:42],changed[18:42]):
            need = row[5:7].index(251)+1
            methods = row[11:14]
            assert sorted(methods)==[0,1,2] and methods.index(need)!=other[11:14].index(need)
            counts[methods.index(need)]+=1
        count.append(counts)
    return dict(visible_sequences=1,distinct_worlds=6,fixed_hits=count,oracle_hits=24,
                hidden_reversal_same_prefix=18,strict_transfer=12,tied_transfer=12)

if __name__=="__main__":
    import json
    print(json.dumps(precheck()))
