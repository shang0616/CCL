"""Read the sealed R6 wires, not a rerun or a new sample."""
from hashlib import sha256
from collections import defaultdict, Counter
from pathlib import Path
import sys,json

ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence/composition'
D=STORE/'public-01'
def read(p):
    return json.loads(p.read_bytes())

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def rows(name):
    return list(map(json.loads,(D/name).read_bytes().splitlines()))

def leaves(z):
    return ((z//256&12)<<2)|(z//16%16)|(z%16)

def check():
    volume=peak=0
    totals=Counter()
    assert digest(D/'seal.json')=='2bf77816631a21b95976d63c65716965f1903cdca1974f959d5a01688b18d380'
    for b in STORE.iterdir():
        seal=b/'seal.json'
        files=[p for p in b.rglob('*') if p.is_file()]
        assert read(seal)=={p.relative_to(b).as_posix():digest(p) for p in files if p!=seal}
        end=read(b/'end.json')
        assert (end['status']=='error')==(b.name=='dev-01')
        volume+=sum(p.stat().st_size for p in files)
        peak=max(peak,end['peak_commit'])
        totals.update({k:end[k] for k in ('calls','cpu','wall')})
    for fn in ('score.json','cases.json'):
        assert digest(D/fn)==digest(STORE/'verify-01'/fn)
    print('sealed batches',dict(totals),peak,volume)
    s=read(D/'score.json')
    print('roles',s['roles'],'fees',s['fees'])
    choices={m['key']:m for m in rows('decisions.jsonl')}
    grouped=defaultdict(set)
    report=Counter()
    for case in read(D/'cases.json'):
        if case['case']=='outside':
            continue
        w=case['w']
        start=choices[w+'/choose']
        before,preview=start['phases']
        final=choices[w+'/after']['phases'][0]
        assert choices[w+'/replay']['phases']==start['phases']
        for p in (before,preview,final):
            common=set.intersection(*map(set,p['proofs']))
            assert common==set(p['common'])
            assert (p['state']==2)==(all(p['proofs']) and not common)
        compressed=set.intersection(*({leaves(v) for v in branch} for branch in preview['proofs']))
        report['leaf_union_overclaim']+=int(bool(compressed) and not preview['common'])
        report['paid_'+str(case['choice'])]+=1
        if case['choice']:
            grouped[case['case']].add((final['state'],tuple(final['common'])))
            assert case['choice']!=case['normal']
        report['future_incomplete']+=int(final['state']==3)
        report['resolved_split']+=int(final['state'] in (0,3,4) and preview['state']==1)
        report['resolved_no_common']+=int(final['state'] in (3,4) and preview['state']==2)
    print('proof changes',dict(report))
    print('distinct final records by paid group',{k:len(v) for k,v in grouped.items()})
    for arm,v in s['results'].items():
        if arm=='outside':
            continue
        sign=Counter()
        for g in s['groups'].values():
            sign[(g['scheduled']>g[arm])-(g['scheduled']<g[arm])]+=1
        print(arm,v['net'],s['equal'][arm],sign[1],sign[0],sign[-1])

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('requires assertions')
    sys.path.append(str(ROOT/'experiments/e1/v1'))
    from meter import Meter
    job=Meter()
    check()
    print('reader',job.sample())
