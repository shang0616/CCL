"""Donor-only leave-source-out reference and input checks. No outer target scoring."""
from collections import Counter
from run import put,require,get,digest
from inputs import KINDS,old,fresh,donor,ARCHIVE,history

def vote(x,h):
    return h if h<2 else x>>(h-2)&1

def train(groups):
    return min(range(5),key=lambda h:sum(vote(x,h)!=y for g in groups for c,x,y in g[:8]))

def fold(groups,i):
    rest=groups[:i]+groups[i+1:]
    h=train(rest)
    records=[(x,vote(x,h)==y) for g in rest for _,x,y in g[8:]]
    scores=[]
    diffs=room=kept=0
    for mask in range(16):
        loss=0
        freq=Counter((x&mask,v) for x,v in records)
        for _,x,y in groups[i][8:]:
            b,a=[1+freq[x&mask,z] for z in (False,True)]
            good=vote(x,h)==y
            loss+=10**6*(b if good else a)**2//(a+b)**2
            # Independent tuple matching and direct rational recheck.
            peers=[ok for u,ok in records if all((x>>k)%2==(u>>k)%2 for k in range(4) if mask>>k&1)]
            assert a==1+sum(peers) and b==1+len(peers)-sum(peers)
            if not mask:
                room+=int(not good)
                kept+=int(good)
            elif mask==15:
                diffs+=sum((4*a>L*b)!=(4*(1+sum(v for u,v in records))>L*(50-sum(v for u,v in records)))
                           for L in (1,3,4,12))
        scores.append(loss)
    return dict(rule=h,scores=scores,split=diffs,wrong=room,right=kept)

def cv(groups):
    folds=[fold(groups,i) for i in range(8)]
    scores=list(map(sum,zip(*(row['scores'] for row in folds))))
    pick=min(range(16),key=lambda m:(scores[m],m.bit_count(),m))
    return dict(folds=folds,rule=train(groups),mask=pick,scores=scores)

def check(d):
    seal=ARCHIVE/'seal.json'
    require(digest(seal.read_bytes())=='f01c12c1b338156b7722c54610685571387911f7ef8c5978bffbf936c348c25d','R3 identity')
    for kind in KINDS:
        for i in range(8):
            p=donor(kind,i)
            require(digest(p.read_bytes())==get(seal)[p.name],'R3 record')
            c=get(p)
            used=c['fit']+c['exam']+[c['normal']]
            bank={r[0]:r[:8] for r in old.pool(kind,i)}
            require(len({r[0] for r in used})==15 and all(r==bank[r[0]] for r in used),'donor roots')
    sizes=[]
    fingerprints=set()
    files=set()
    for data in (old,fresh):
        stats=[]
        for g in get(data.GRAPH)['worlds']:
            stats.append([g['nodes'],len(g['edges'])])
            fingerprints.add((g['nodes'],tuple(sorted(map(tuple,g['edges'])))))
        sizes.append(stats)
        for p in data.sources()[1:]:
            files.add(digest(p.read_bytes()))
            require(sum(bool(x.strip()) for x in p.read_bytes().splitlines())>=50,'short source')
    require(len(files)==len(fingerprints)==16 and len(sizes[0])==len(sizes[1])==8
            and not any(x in sizes[0] for x in sizes[1]),'source overlap')
    lessons={k:cv(history(k)) for k in KINDS}
    put(d/'check.json',dict(graph_sizes=sizes,unique_files=len(files),cv=lessons))
    require(any(t['scores'][t['mask']]<t['scores'][0] for t in lessons.values()),'no CV signal')
    for name in ('split','right','wrong'):
        require(all(sum(x[name] for x in t['folds']) for t in lessons.values()),'no headroom '+name)
