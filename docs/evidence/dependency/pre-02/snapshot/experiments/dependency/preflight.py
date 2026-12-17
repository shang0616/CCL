"""Independent finite set algebra. No inference implementation import."""
from itertools import combinations
from collections import Counter,defaultdict
from run import put,require
from environment import systems,PAIRS,TEST,outcome

ROOTS=frozenset(range(4))
def members(n):
    return frozenset(i for i in ROOTS if n>>i&1)

def encode(group):
    return tuple(sorted(sum(1<<i for i in p) for p in group))

def options():
    atoms=[frozenset(s) for n in (1,2) for s in combinations(sorted(ROOTS),n)]
    return [frozenset(g) for n in (1,2) for g in combinations(atoms,n)
            if all(not a<b for a in g for b in g)]

def signature(h,items):
    return tuple(int(any(p<=members(x) for p in h)) for x in items)

def peers(log):
    return [h for h in options() if signature(h,[x for x,y in log])==tuple(y for x,y in log)]

def swaps(h):
    for a,b in combinations(sorted(ROOTS),2):
        f={a:b,b:a}
        alt=frozenset(frozenset(f.get(i,i) for i in p) for p in h)
        if alt!=h:
            yield a,b,alt

def check(d):
    cases=systems()
    require({encode(h) for h in options()}=={terms for name,terms in cases} and len(cases)==43,'space')
    prior=defaultdict(list)
    delta=Counter()
    check_rows=[]
    for name,terms in cases:
        h=frozenset(map(members,terms))
        log=tuple(outcome(terms,x) for x in PAIRS)
        require(log==signature(h,PAIRS) and peers(list(zip(PAIRS,log)))==[h],'identification')
        prior[log[:5]].append(h)
        a,b,other=next(swaps(h))
        t=signature(h,TEST)
        wrong=signature(other,TEST)
        require(sum(signature(other,PAIRS))==sum(log) and
                sum(t)==sum(wrong) and sorted(map(len,h))==sorted(map(len,other)),'balance')
        diff=sum(x!=y for x,y in zip(t,wrong))
        delta[name]+=diff
        check_rows.append([name,terms,log,encode(other),diff])
    aliases=sum(len(v) for v in prior.values() if len(v)>1)
    outside=[(x,15-x) for x in (1,2,4,8)]
    require(all([outcome((a,),x) for x in PAIRS]==[outcome((a,b),x) for x in PAIRS]
                and not outcome((a,),b) and outcome((a,b),b) for a,b in outside),'alias')
    require(all(sum(bool(r&x) for x in PAIRS)==3 for r in (1,2,4,8)),'exposure')
    put(d/'check.json',dict(cases=check_rows,ambiguous=aliases,detect=delta,aliases=outside))
    require(aliases>0 and sum(delta.values())>0,'main contrast')
    k=(1,6,7,10,11,12,13)
    tests=(3,5,9)
    branch=[]
    require(set(k).isdisjoint(tests) and all(sum(bool(r&x) for x in k)==4 for r in (1,2,4,8)),'balanced')
    for name,terms in cases:
        if name=='disjoint':
            h=frozenset(map(members,terms))
            other=next(swaps(h))[2]
            log=signature(h,k)
            good=signature(h,tests)
            wrong=signature(other,tests)
            require(peers(list(zip(k,log)))==[h] and sum(log)==sum(signature(other,k))==4
                    and sum(good)==sum(wrong)==1 and good!=wrong,'matched contrast')
            branch.append([terms,log,good,wrong])
    put(d/'challenge.json',branch)
    require(len(branch)==3,'diagnostic coverage')
