"""Finite opportunity checks only, before candidate construction."""
from itertools import product
from environment import *
from run import require,put

def check(d):
    identity={}
    for v,bit in [(1,0),(2,1)]:
        require(identity.get(v) is None,'version gap')
        identity[v]=bit
    require([identity[v] for v in (2,1,2)]==[1,0,1],'version isolation')
    result=[]
    for f in range(3):
        x=changed(f)
        base=(f,0,0)
        tab=[direction(base,i,0) for i in range(9)]
        mirror=[direction((f,1,0),i,0) for i in range(9)]
        require(all(a!=b for a,b in zip(tab,mirror)) and tab[0]!=tab[8],'metadata')
        require(all(sum(tab[i:i+4])==2 for i in (0,4)),'word table collision')
        require(all(tab.count(y)>1 for y in (0,1)),'evidence')
        old=tab[x]
        alternatives=[]
        for slip in (0,1):
            world=(f,0,slip)
            prior=[direction(world,x,t) for t in (0,1)]
            alarm=direction(world,x,5)^slip
            probe=direction(world,x,6)
            alternatives.append([prior+[alarm],probe])
        require(alternatives[0][0]==alternatives[1][0] and
                alternatives[0][1]!=alternatives[1][1] and alternatives[1][1]==old,'identifiability')
        require(all([i for k in range(3) for i in natural(f,k)].count(j)==
                    (3 if j==0 else 2) for j in range(8)),'alternative support')
        rows=[]
        for stage in sum(STAGES,()):
            rows.extend(goals(f,stage,len(rows)))
        require(len({r[2] for r in rows})==len(rows),'fresh')
        for a,b,_ in rows:
            n,m=[int(s.split()[-1][:-1]) for s in (a,b)]
            require(len({i*n+j*m for i,j in product((-1,1),repeat=2)})==4,'role distinctions')
        result.append(dict(family=f,orientations=tab,opposite=mirror,shared_prefix=alternatives,
            per_line=len(rows),best_word_version_correct_on_balanced_old_cells=4,
            possible_exact_cells=8,explicit=identity))
    put(d/'opportunity.json',result)
