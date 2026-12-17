"""Solver A. Execute each admissible dictionary and both word orders forward."""
from functools import lru_cache
from itertools import permutations, product


@lru_cache(maxsize=1)
def domain():
    orders=list(permutations(range(3)))
    return frozenset(''.join(map(str,d+a+b))
                     for d in permutations(range(6)) for a,b in product(orders,repeat=2))


@lru_cache(maxsize=128)
def possible(row,point,words,actions):
    mark,x,y,z,_=row
    offset=6 if mark=='u' else 9
    index=[words.index(t) for t in (x,y,z)]
    need=[2+point[0],4+point[1]]
    out=set()
    for code in domain():
        meanings=[int(code[i]) for i in index]
        if any(m//2!=int(code[offset+i]) for i,m in enumerate(meanings)):
            continue
        if all(m in meanings for m in need) and any(a in meanings for a in actions):
            out.add(code)
    return frozenset(out)


def solve(view):
    # Replay provenance in chronological order. A copy inherits its root's lifetime.
    live={}
    for key,kind,*data in view['feedback']:
        if kind=='withdraw':
            live={k:v for k,v in live.items() if data[0] not in v[0]}
        elif kind=='copy':
            if data[0] in live:
                ancestors,row,opts=live[data[0]]
                live[key]=(ancestors|{key},row,opts)
        elif kind in ('reply','receipt','number'):
            idx=data[0]
            if kind=='number':
                opts={i for i,n in enumerate(data[1]) if n==data[2]}
            elif kind=='receipt':
                if not data[2]: continue
                opts={int(data[1]=='new')}
            else:
                opts={('READ','INSPECT').index(data[1])}
            live[key]=({key},idx,opts)
        elif kind not in ('declined','hypothetical'):
            raise ValueError(kind)
    pool=domain()
    for i,row in enumerate(view['rows']):
        opts={0,1}
        for _,j,allowed in live.values():
            if i==j: opts.intersection_update(allowed)
        pool=pool.intersection(possible(tuple(row),tuple(view['objects'][row[-1]]),
                                        tuple(view['words']),tuple(sorted(opts))))
    return pool


def interpret(code,words,phrase):
    start=6 if phrase[0]=='u' else 9
    result=[None]*3
    for j,word in enumerate(phrase[1:]):
        atom=int(code[words.index(word)])
        if atom//2!=int(code[start+j]): return None
        result[atom//2]=atom%2
    return result
