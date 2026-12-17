"""Donor-only checks. Alternative enumeration uses original object identity."""
from itertools import product
from collections import Counter
from run import require,put,get,digest
from corpus import MAP,GRAPHS,files,deck,expose,enroll,fixture

def original(c,goals,dead=()):
    edges=c['links']
    valid=[j for j,r in enumerate(c['roots']) if r not in dead]
    found=set()
    for n in (1,2,3):
        for path in product(valid,repeat=n):
            if edges[path[-1]][1] in goals and all(edges[u][1]==edges[v][0] for u,v in zip(path,path[1:])):
                found.add(tuple(j+1 for j in path))
    return found

def backward(edges,goals,mode,dead=()):
    live=[(j,a,b) for j,(a,b,r) in enumerate(edges,1) if r not in dead]
    def fits(x,y):
        return x//4==y//4 and (mode is None or mode[x%4]==y%4)
    out=set()
    def expand(path,a):
        out.add(path)
        if len(path)<3:
            for j,u,v in live:
                if fits(v,a):
                    expand((j,)+path,u)
    for j,u,v in live:
        if v in goals:
            expand((j,),u)
    return out

def endpoints(paths,c):
    return {(c['links'][p[0]-1][0],c['links'][p[-1]-1][1]) for p in paths}

def check(d):
    groups=[get(p)['worlds'] for p in GRAPHS]
    require(len({(g['nodes'],tuple(sorted(map(tuple,g['edges'])))) for a in groups for g in a})==16
            and not { (g['nodes'],len(g['edges'])) for g in groups[0]}&
                {(g['nodes'],len(g['edges'])) for g in groups[1]},'graph collision')
    require(len({digest(p.read_bytes()) for p in files()[2:]})==16,'file collision')
    # Shape only. No external target is scored by the preflight.
    require(all(1<=len(z['links'])<=12 and z['n']<=16 and len(z['goals'])==4 for z in deck(1)),'input bounds')
    inputs=list(enroll())
    simple=[]
    for port in range(4):
        yes=[x for u,x,_,_,y in inputs if u==port and y]
        require(len(yes)==3,'coverage')
        bits=yes[0]&yes[1]&yes[2]
        simple.append(bits.bit_length()-1)
    require(tuple(simple)==MAP,'alignment')
    totals={}
    for c in deck(0):
        edges,goals=expose(c)
        ref=original(c,c['goals'])
        require(ref==backward(edges,goals,MAP),'reference')
        two={p for p in ref if len(p)<3}
        reuse=Counter(c['links'][p[-1]-1][0] for p in ref if len(p)==1)
        totals[c['name']]=dict(paths=len(ref),new=len(endpoints(ref,c)-endpoints(two,c)),
            repeat=sum(v-1 for k,v in reuse.items() if any(b==k for a,b in c['links'])),
            type_diff=len(ref^backward(edges,goals,None)),
            literal_diff=len(ref^backward(edges,goals,range(4))))
    f=fixture()
    require(original(f,f['goals'],[1])==backward(*expose(f),MAP,[1]),'withdrawal')
    put(d/'check.json',dict(donors=totals,simple=simple,signatures=inputs))
    require(all(sum(t[k] for t in totals.values())>0 for k in ('repeat','new','type_diff','literal_diff')),'no contrast')
