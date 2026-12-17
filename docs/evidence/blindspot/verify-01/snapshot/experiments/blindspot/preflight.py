"""Independent finite library and direct enumeration of possible observation histories."""
from itertools import combinations,product
from collections import Counter
from run import put,require
from worlds import deck,cover

COL=[sum(((x>>k)&1)<<x for x in range(64)) for k in range(7)]
ALL=(1<<64)-1
BASE={(a*7+b)*2+s:COL[a]^COL[b]^(s*ALL)
      for a,b in [*combinations(range(7),2),(6,6)] for s in (0,1)}
GATES={1+16*(2*i+u)+2*j+v:(COL[i] if u else ALL^COL[i])&(COL[j] if v else ALL^COL[j])
       for i,j in combinations(range(6),2) for u,v in product(range(2),repeat=2)}
BANK={code*256+g:f^m for code,f in BASE.items() for g,m in {0:0,**GATES}.items()}

def space(train,mode='generate'):
    known=sum(1<<x for x,_ in train)
    wanted=sum(y<<x for x,y in train)
    simple=[c for c,v in BASE.items() if v&known==wanted]
    if mode=='old' or (mode=='generate' and len(simple)>1):
        return [c*256 for c in simple]
    result={}
    for code,val in BANK.items():
        if mode=='generate' and simple and code//256 not in simple:
            continue
        if val&known==wanted:
            result.setdefault(val,code)
    return list(result.values())

def direct(train):
    # A second solver uses disagreement sets rather than a bank of truth tables.
    from worlds import bit
    rem={}
    simple=[]
    for code in BASE:
        i,j=divmod(code//2,7)
        bad={x for x,y in train if bit(x,i)^bit(x,j)^code%2!=y}
        rem[code]=bad
        if not bad:
            simple.append(code)
    if len(simple)>1:
        return [c*256 for c in simple]
    keep={}
    for code in simple or rem:
        if not rem[code]:
            keep[code*256]=code*256
        for i,j in combinations(range(6),2):
            for u,v in product((0,1),repeat=2):
                if {x for x,y in train if bit(x,i)==u and bit(x,j)==v}==rem[code]:
                    c=code*256+1+16*(2*i+u)+2*j+v
                    keep.setdefault(BANK[c],c)
    return list(keep.values())

def opt(pool,points,weights):
    # Exact sum over equal-mass explanations, grouping the observed bits.
    n=len(pool)
    if n==0 or n>10:
        return 0,[],[0,0,0],[-1,-1]
    def value(ids,start,end,observe):
        groups={}
        for i in ids:
            key=tuple((BANK[i]>>points[p])&1 for p in observe)
            groups.setdefault(key,[]).append(i)
        return sum(len(g) for g in groups.values() for q in points[start:end]
                   if len({(BANK[i]>>q)&1 for i in g})==1)*weights[int(start>0)]
    first=value(pool,0,4,[])
    stop=first+value(pool,4,12,[12])
    now=[value(pool,0,4,[i])+value(pool,4,12,[i,12])-2*n for i in range(13,19)]
    wait=first
    later=[]
    for v in range(2):
        part=[i for i in pool if (BANK[i]>>points[12])&1==v]
        options=[value(part,4,12,[])]+[value(part,4,12,[j])-2*len(part) for j in range(19,25)]
        wait+=max(options)
        later.append(18+options.index(max(options)) if max(options)>options[0] else -1)
    choices=[stop,wait,max(now)]
    return choices.index(max(choices)),now,choices,later

def check(d):
    data=[]
    for case in deck():
        t=case['train']
        pool=space(t)
        require(set(pool)==set(direct(t)),'independent enumeration')
        action,now,values,later=opt(pool,case['points'],case['weights'])
        seen=set().union(*(cover(x) for x,y in t))
        require(len(set(case['points']+[x for x,y in t]))==41,'overlap')
        short=space(t,'old')
        data.append(dict(name=case['name'],old=len(short),count=len(pool),full=len(space(t,'full')),
                         candidates=pool,coverage=len(seen),action=action,values=values,
                         early=now,later=later,teaching=t,targets=case['points'],weights=case['weights']))
    gen=any(0<r['count']<=10 and not r['old'] for r in data) and any(
        r['old']==1 and 1<r['count']<=10 and len(set(r['early']))>1 for r in data)
    active={r['action'] for r in data if r['early']}=={0,1,2} and any(
        max(r['early'])*6>sum(r['early']) for r in data if r['early'])
    put(d/'preflight.json',dict(generation=gen,selection=active,cases=data))
    print('gen, selection',gen,active,'old',Counter(r['old'] for r in data),
          'new',Counter(r['count'] for r in data),'choices',Counter(r['action'] for r in data))
    require(gen and active,'review feasible paths')
