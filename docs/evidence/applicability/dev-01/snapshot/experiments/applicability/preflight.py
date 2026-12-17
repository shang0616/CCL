"""Independent finite checks: bit masks, split counts and complete 2-level trees."""
from itertools import product, combinations
from collections import Counter
from run import require, put

def check(d):
    whole = list(product((0,1), repeat=6))
    train = [x for x in whole if sum(x)%2==0]
    fresh = [x for x in whole if x not in train]
    def mask(f):
        return sum(f(x)<<n for n,x in enumerate(train))
    columns = [mask(lambda x:x[j]) for j in range(6)] + [0]
    hypotheses = {(i,j,b):columns[i]^columns[j]^(b*((1<<32)-1))
                  for i,j in [*combinations(range(7),2),(6,6)] for b in (0,1)}
    require(len(set(hypotheses.values()))==44,'two conditions coincide')
    result=[]
    for a,b,v in product(range(3),range(3,6),range(2)):
        def y(x):
            return int((x[a]==x[b])==bool(v))
        obs = [(x,y(x)) for x in train]
        m = [k for k,f in hypotheses.items() if f==mask(y)]
        # Independently fit *all* leaf tables, allowing non-parity functions too.
        fits=[]
        for i,j in combinations(range(6),2):
            counts = Counter((x[i],x[j],t) for x,t in obs)
            if all(counts[u,w,0]*counts[u,w,1]==0 for u,w in product(range(2),repeat=2)):
                fits.append((i,j,int(counts[0,0,1]>0)))
        left=Counter((x[:3],t) for x,t in obs)
        right=Counter((x[3:],t) for x,t in obs)
        margins=[Counter((x[i],t) for x,t in obs) for i in range(6)]
        require(set(left.values())==set(right.values())=={2} and len(left)==len(right)==16
                and all(set(z.values())=={8} and len(z)==4 for z in margins),'margins')
        require(m==fits==[(a,b,v)],'two solvers differ')
        def rival(x):
            return (sum(value for i,value in enumerate(x) if i not in (a,b))+v)%2
        require(all(y(x)==rival(x) for x in train) and all(y(x)!=rival(x) for x in fresh),'alias')
        flips=[sum(y(x)!=y(x[3:]+x[:3]) for x in pool) for pool in (train,fresh)]
        require(flips==([0,0] if b==a+3 else [16,16]),'swap')
        result.append(dict(rule=m,tree=fits,mask=mask(y),swaps=flips,
                           left=[list(k)+[n] for k,n in sorted(left.items())],
                           right=[list(k)+[n] for k,n in sorted(right.items())],
                           alias_errors=32,tree_hits=sum((x[f[0]]^x[f[1]]^f[2])==y(x)
                                                       for f in fits for x in fresh)))
    for p,q in zip(result[::2],result[1::2]):
        require(p['left']==q['left'] and p['right']==q['right'] and
                p['mask']^q['mask']==(1<<32)-1,'unbound')
    put(d/'preflight.json',dict(train=train,new=fresh,signatures=list(hypotheses.values()),worlds=result))
    print('identified',len(result),'swaps',sum(r['swaps'][1] for r in result),
          'tree hits',sum(r['tree_hits'] for r in result),'outside errors',sum(r['alias_errors'] for r in result))
