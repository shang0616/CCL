"""Read-only secondary checks of all seals, proof independence and costs."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json,sys
ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence/dependency'
D=STORE/'public-01'
def digest(p):
    return sha256(p.read_bytes()).hexdigest()
def get(p):
    return json.loads(p.read_bytes())
def rows(name):
    return list(map(json.loads,(D/name).read_bytes().splitlines()))

def check():
    totals=Counter()
    peak=volume=0
    for folder in sorted(STORE.iterdir()):
        seal=folder/'seal.json'
        files=[p for p in folder.rglob('*') if p.is_file()]
        assert get(seal)=={p.relative_to(folder).as_posix():digest(p) for p in files if p!=seal}
        v=get(folder/'end.json')
        assert (v['status']=='error')==(folder.name=='pre-01')
        print(folder.name,v)
        totals.update({k:v[k] for k in ('calls','cpu','wall')})
        peak=max(peak,v['peak_commit'])
        volume+=sum(p.stat().st_size for p in files)
    print('resource',dict(totals),peak,volume)
    print('public SHA-256',digest(D/'seal.json'))
    for name in ('score.json','detail.json'):
        assert digest(D/name)==digest(STORE/'verify-01'/name)
    terms=get(D/'targets.json')
    plans={t['key']:t for t in rows('learned.jsonl')}
    stats=Counter()
    def roots(paths,x):
        return tuple(p for p in paths if p and p&x==p)
    def ambiguity(tag,options,x):
        proofs={roots(g,x) for g in options}
        stats[tag+'_different_basis']+=int(len(proofs)>1)
        stats[tag+'_same_status_different_basis']+=int(len(proofs)>1 and () not in proofs)
    for row in get(D/'detail.json'):
        key=row['name']
        if key.endswith('b'):
            continue
        typ,parts=terms[int(key[1:])]
        flags=row['variants']
        x=row['x']
        near=[m for m in (3,5,6,9,10,12) if (x&m).bit_count()==min(x.bit_count(),2)]
        assert len(near)==3
        def observed(g):
            return [bool(roots(g,m)) for m in near]
        similar=[g for _,g in terms if observed(g)==observed(parts)]
        assert len({bool(roots(g,x)) for g in similar})==1
        ambiguity('retrieval',similar,x)
        ambiguity('withdraw',plans[key+'/drop']['options'],x)
        assert row['actual']==flags['use']==flags['expand']
        assert row['roots']==[p for p in parts if row['x']&p==p]
        if len(parts)==2 and len(row['roots'])==1:
            group='shared' if parts[0]&parts[1] else 'independent'
            stats[group]+=1
            stats[group+'_wrong_kept']+=flags['wrong']
            stats[group+'_wrong_exact']+=int(row['roots']==row['alt'])
        if flags['drop']==-1:
            stats['exposed']+=1
            stats['exposed_positive']+=row['actual']
        if flags['screen']==-1:
            stats['extra_lookups']+=3
        stats['by_deletion_'+str(4-row['x'].bit_count())+'_need']+=1-row['actual']
    print('conditional effects',dict(stats))
    logs=rows('calls.jsonl')
    print('functions',Counter(record['role'] for record in logs))
    for arm in ('full','drop','corrupt','recover'):
        chosen=[logs[t['call']-1] for k,t in plans.items() if k.endswith('/'+arm)]
        print(arm,len(chosen),'seconds',sum(r['duration'] for r in chosen),
              'input bytes',sum(sum(len(str(n))+1 for n in r['raw'][0]['input']) for r in chosen))
    print('original lesson file bytes',(D/'lessons.jsonl').stat().st_size)
    for i,(typ,parts) in enumerate(terms):
        start,drop,recover=[plans['w'+str(i)+'/'+k] for k in ('full','drop','recover')]
        assert start['states']==recover['states'] and start['options']==recover['options']
        assert all(a==b or b==-1 for a,b in zip(start['states'],drop['states']))

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    sys.path.append(str(ROOT/'experiments/e1/v1'))
    from meter import Meter
    job=Meter()
    check()
    print('reader',job.sample())
