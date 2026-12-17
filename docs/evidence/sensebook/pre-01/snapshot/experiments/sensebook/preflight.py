from launch import parent
from run import require,put
def check(d):
    prior=parent()
    require(all(a['once']==a['n'] for a in prior['arms']),'R21')
    pair=[]
    for right in (False,True):
        record=[]
        for n in (2,3,1):
            side=list(range(n,2*n)) if right else list(reversed(range(n)))
            record.append([side[1] if len(side)>1 else None,side[-1]])
        pair.append(record)
        require(all((a==b)==(j==0) for j,(a,b) in enumerate(record)),'no new ambiguity')
    put(d/'gate.json',pair)
