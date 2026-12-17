"""Set-based solver over possible rules. Independent of CCL integer encoding."""
from itertools import combinations,product,chain
from collections import Counter,defaultdict
from run import put,require
from environment import cases,PAIR,fact

def bits(x):
    return frozenset(i for i in range(9) if x>>i&1)
atoms=[sum(2**i for i in t) for n in (1,2) for t in combinations(range(4),n)]
RULES=sorted(h for k in (1,2) for h in combinations(sorted(atoms),k)
             if all(not bits(a)<bits(b) for a in h for b in h))

def candidates(log):
    return [h for h in RULES if all(any(bits(p)<=bits(x) for p in h)==y for x,y in log)]

def views(c):
    return [[(m,fact(h,m)) for m in PAIR[:n]] for h,n in zip(c['truth'],c['count'])]

def routes(h,visible):
    # Expand from each requested conclusion backward to original leaves.
    left,right,top=h
    paths=set()
    if 8 in visible:
        for z in top:
            tree=bits(z)
            if any(i+2 not in visible for i in tree if i>1):
                continue
            for l,r in product(left if 0 in tree else [0],right if 1 in tree else [0]):
                if l and (6 not in visible or not bits(l)<=visible):
                    continue
                if r and (7 not in visible or not bits(r)<=visible):
                    continue
                paths.add((z,l,r))
    return paths

def classify(proofs):
    if not proofs:
        return 5,set()
    common=set.intersection(*proofs)
    if not any(proofs):
        return 0,common
    if not all(proofs):
        return 1,common
    if not common:
        return 2,common
    return (4 if all(s==common for s in proofs) else 3),common

def partitions(rules,known):
    clusters=defaultdict(list)
    for hyp in product(*rules):
        key=tuple(any(bits(p)<=bits(12) for p in hyp[i-1]) for i in sorted(known-{0}))
        clusters[key].append(hyp)
    return clusters.values()

def schedule(rules,visible,normal):
    for action in [0,1,2]:
        if action and (action==normal or len(rules[action-1])==1):
            continue
        groups=partitions(rules,{action,normal})
        if all(classify([routes(h,visible) for h in g])[0] in (0,3,4) for g in groups):
            return action
    return 0

def actual(h,v):
    # Separate forward construction, including the outside case.
    left,right,top=h
    L=[p for p in left if v&64 and p&v==p]
    R=[p for p in right if v&128 and p&v==p]
    upper=bool(L)+2*bool(R)+4*(v//16%2)+8*(v//32%2)
    return {(z,l,r) for z in top if v&256 and z&upper==z
            for l in (L if z%2 else [0]) for r in (R if z&2 else [0])}

def check(d):
    require(len(RULES)==43,'R5 language')
    seen={}
    rows=[]
    classes=Counter()
    for c in cases(False):
        logs=views(c)
        for h,obs in zip(c['truth'],logs):
            require(all(y==any(bits(p)<=bits(x) for p in h) for x,y in obs),'lesson')
        rules=[candidates(g) for g in logs]
        require([len(t) for t in rules]==[7-n for n in c['count']],'lesson identifiability')
        active=511-c['drop']-c['expire']
        def phase(v):
            L=[routes(h,bits(v)) for h in product(*rules)]
            require(all(a==actual(h,v) for h,a in zip(product(*rules),L)),'composition disagreement')
            return classify(L)[0]
        now=phase(511)
        later=phase(active)
        act=schedule(rules,bits(active),c['normal'])
        require(now in (2,3,4),'current disagreement')
        if c['ood']:
            require(not candidates(logs[0]+[(c['ood'],1)]),'outside check')
        else:
            a=(logs,c['normal'],active,act)
            require(seen.setdefault(c['name'],a)==a,'hidden assignment leak')
            classes[now]+=1
        rows.append([c['name'],now,later,act])
    put(d/'pre.json',dict(rows=rows,now=classes))
    table={name:(now,later,a) for name,now,later,a in rows}
    require(set(classes)=={2,3,4} and len(seen)==14 and
            table['left'][2]==1 and table['right'][2]==2 and table['wait'][2]==0 and
            table['two'][1:]==(1,0) and table['shared-C'][1]==0 and
            table['independent'][1] in (3,4) and table['same-leaves'][1]==2,'no discrimination')
