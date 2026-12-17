"""Inspect the existing runs. Does not start an experiment or write results."""
import time,json,hashlib,base64
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence/localize'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    return json.loads(p.read_bytes())
def rows(p):
    return [json.loads(s) for s in p.read_bytes().splitlines()]
def check(ok):
    if not ok:
        raise ValueError('cross-check failed')

def main():
    start=time.process_time()
    cpu=wall=peak=n=volume=0
    for folder in sorted(STORE.iterdir()):
        files=[p for p in folder.rglob('*') if p.is_file()]
        check(read(folder/'seal.json')=={p.relative_to(folder).as_posix():sha(p) for p in files
                                       if p!=folder/'seal.json'})
        v=read(folder/'end.json')
        cpu+=v['cpu']
        wall+=v['wall']
        peak=max(peak,v['peak_commit'])
        n+=v['calls']
        volume+=sum(p.stat().st_size for p in files)
    print('cumulative',n,cpu,wall,peak,volume)
    failed=STORE/'public-01'
    check(read(failed/'end.json')['status']=='error')
    check(sha(failed/'seal.json')=='d0ba2142104388d30a476cb16de26a4eedd841565106d20c04878d3e2b658874')
    d=STORE/'review-01'
    for key,value in read(d/'start.json')['files'].items():
        check(sha(ROOT/key)==value)
    print('review',sha(d/'seal.json'))
    d=d/'derived'
    for p in d.iterdir():
        if p.name not in ('score.json','node.json'):
            check(p.read_bytes()==(failed/p.name).read_bytes())
    check(sha(d/'score.json')==sha(STORE/'verify-01/score.json'))
    v=read(d/'score.json')
    check(read(failed/'start.json')['files']==read(STORE/'dev-01/start.json')['files'])
    check(sha(d/'node.json')==sha(STORE/'verify-01/node.json'))
    print('decisions',v['local'],v['transfer'])
    for name,g in v['groups'].items():
        relevant=[r for r in v['cases'] if name=='all' or (r['task']=='offset')==(name=='write')]
        for domain,m in g.items():
            for method,a in m.items():
                for key in ('harm','miss','tp','kept'):
                    check(a[key]==sum(z[domain][method][key] for z in relevant))
                count=sum(a[k] for k in ('harm','miss','tp','kept'))
                check(count==(6*len(relevant) if domain=='local' else sum(z['targets'] for z in relevant)))
                print(name,domain,method,count,a['harm'],a['miss'],a['tp'],a['kept'],a['cost'])
    print('minima',Counter(tuple(r['minimum']) for r in v['cases']))
    print('reverse edges, affected minima',sum(r['reverse'] for r in v['cases']),sum(r['lost'] for r in v['cases']))
    print('verified actions',len(read(d/'node.json')['bits']))
    # Post hoc lower bound. Any deterministic table keyed by (episode, mask)
    # incurs the minority outcomes within every cell, even with hindsight.
    from itertools import permutations
    from collections import defaultdict
    past=defaultdict(set)
    pool=set()
    for batch in ('dev-01','public-01'):
        old=STORE.parent/'challenge'/batch
        for w in rows(old/'paths.jsonl'):
            b=read(old/('base'+w['world'][1:].split('m')[0]+'.json'))
            past[b['task']].update(tuple(x) for x,y in b['prefix'])
            for e in w['trail']:
                if 'value' in e:
                    t=tuple(e['output'][2:])
                    pool.update(permutations(t))
                    past[b['task']].add(t)
    episodes=read(d/'cases.json')
    for i,r in enumerate(episodes):
        for event in read(d/f'p{i}.json')['book']:
            past[r['task']].add(tuple(event['plan']['x']))
    sets=defaultdict(dict)
    amounts=Counter()
    unique=defaultdict(set)
    for i,r in enumerate(episodes):
        name=r['task']
        group='write' if name=='offset' else 'decode'
        truth={tuple(x):y for *x,y,_ in read(d/(name+'.json'))}
        for bg in pool:
            if not truth[bg] or any(x in (a,b) for a,b,x in zip(r['a'],r['b'],bg)):
                continue
            for m in range(1,7):
                z=tuple(r['b'][k] if m&(1<<k) else bg[k] for k in range(3))
                if z not in past[name]:
                    sets[i,m][z]=truth[z]
                    unique[group].add((name,z))
        for m in range(1,7):
            c=Counter(sets[i,m].values())
            amounts[group,'floor']+=min(c[0],c[1])
            amounts[group,'mixed']+=int(len(c)==2)
            amounts[group,'n']+=sum(c.values())
    check(sum(len(vv) for vv in sets.values())==sum(q['targets'] for q in v['cases']))
    print('retrospective',amounts,'distinct',{k:len(x) for k,x in unique.items()})
    k=next(key for key,y in sets.items() if len(set(y.values()))==2)
    print('conflicting cell',k,[min(z for z,bit in sets[k].items() if bit==b) for b in (0,1)])
    calls=rows(d/'calls.jsonl')
    for role in ('locate','e1'):
        rr=[t for t in calls if t['role']==role]
        print(role,len(rr),sum(json.loads(base64.b64decode(t['raw'][0]['stdout64']))['stats']['steps']
            for t in rr),round(sum(t['duration'] for t in rr),5))
    print('CPU read-only',time.process_time()-start)
if __name__=='__main__':
    main()
