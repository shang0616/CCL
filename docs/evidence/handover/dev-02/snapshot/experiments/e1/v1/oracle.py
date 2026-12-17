"""Independent backward proof checker. Reads named fixtures, never calls the encoder."""
from dataclasses import dataclass

@dataclass(frozen=True)
class Fact:
    kind: int
    slot: int
    version: int
    source: int
    world: int
    begin: int
    end: int
    prop: int
    sign: int
    a: int
    b: int

def require(ok):
    if not ok:
        raise ValueError("invalid protocol")

def expected(case, rows, flat=False):
    w,t,q,cap,x,y,z = case['query']
    require(len(rows)<=16 and w in (1,2) and 1<=t<=9 and 0<=q<=7 and
            0<=cap<=16 and all(0<=u<=99 for u in (x,y,z)))
    facts, dead, depth = {}, {}, {}
    for i,r in enumerate(rows,1):
        f=Fact(**r)
        require(1<=f.kind<=10 and 1<=f.slot<=16 and 1<=f.version<=16)
        previous=[j for j,g in facts.items() if g.slot==f.slot]
        j=previous[-1] if previous else None
        if f.kind==10:
            require(j and j not in dead and facts[j].version==f.version and
                    not any((f.source,f.world,f.begin,f.end,f.prop,f.sign,f.a,f.b)))
            dead[j]=i
            continue
        require((j is None or j in dead) and f.version==1+len(previous))
        require(f.world in (1,2) and 1<=f.source<=99 and 1<=f.begin<=f.end<=9 and 0<=f.prop<=7)
        require(all(not p or p in facts for p in (f.a,f.b)))
        if f.kind==2:
            require((f.prop,f.sign,f.a,f.b)==(4,0,0,0))
        else:
            require(abs(f.sign)==1)
        if f.kind==3:
            require(f.a and f.b and (facts[f.a].prop,facts[f.b].prop,f.prop,f.sign)==(1,2,0,1))
        else:
            require(not f.b)
        if f.kind==8:
            require(f.a and facts[f.a].prop==f.prop)
        if f.kind==9:
            require(f.prop==3 and f.sign==1)
        depth[i]=1+max(depth[p] for p in (f.a,f.b) if p) if f.kind in (3,8) else 0
        require(depth[i]<=2)
        facts[i]=f

    def prove(i,epoch):
        f=facts[i]
        if dead.get(i,17)<=epoch or f.world!=w or not f.begin<=t<=f.end:
            return 0
        if f.kind==2:
            return 1 if z-y==x else -1
        if f.kind==1:
            return f.sign
        # Projection fixes eligibility at insertion, losing later ancestry changes.
        at=i if flat else epoch
        if f.kind==8 and prove(f.a,at)==f.sign:
            return f.sign
        if f.kind==3 and all(prove(j,at)>0 for j in (f.a,f.b)):
            return 1
        return 0

    nodes=[]
    for i,f in facts.items():
        if i<=cap and (sign:=prove(i,len(rows))):
            nodes.append([i,f.slot,f.version,f.source,f.kind,f.prop,sign,
                          f.a if f.kind in (3,8) else 0,f.b])
    signs={r[6] for r in nodes if r[5]==q}
    state=int(1 in signs)+2*int(-1 in signs)
    cut=int(len(rows)>cap)
    decision=state if not cut and len(signs)==1 else 0
    phrases=["本范围内未知。","本范围内有正支持。","本范围内有负支持。","本范围内正负支持冲突。"]
    phrase="检索未完成，仅列已见依据。" if cut else phrases[state]
    return dict(nodes=nodes,answer=[w,t,q,state,cut,decision],text=phrase)

def decode(lines):
    if lines==["900"]:
        return dict(reject=True)
    nodes=[]
    while lines and lines[0]=='110':
        nodes.append(list(map(int,lines[1:10])))
        lines=lines[10:]
    require(len(lines)==8 and lines[0]=='200')
    return dict(nodes=nodes,answer=list(map(int,lines[1:7])),text=lines[7])

def label(result):
    if 'fault' in result: return 'fault'
    if 'reject' in result: return 'reject'
    w,t,q,state,cut,decision=result['answer']
    roots={}
    claims=[]
    for i,slot,v,source,kind,p,sign,a,b in result['nodes']:
        roots[i]=({i} if not a else roots[a] | (roots[b] if b else set()))
        if p==q:
            claims.append(('-' if sign<0 else '+')+str(i)+':'+'.'.join(map(str,sorted(roots[i]))))
    return ('cut' if cut else 'done')+f'/{state}/{decision} '+','.join(claims) if claims else ('cut' if cut else 'done')+f'/{state}/{decision}'

def verify_input(case,rows,raw):
    vals=list(map(int,raw.splitlines()))
    require(vals[:8]==[len(rows),*case['query']] and len(vals)==8+11*len(rows))
    for i,r in enumerate(rows):
        require(Fact(*vals[8+11*i:19+11*i])==Fact(**r))
