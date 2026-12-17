"""Post-run reconciliation. Rebuild targets from raw CLI output. Never edit sealed scores."""
from pathlib import Path
import base64,json,sys
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import product
ROOT=Path(__file__).resolve().parents[3]
OLD=ROOT/'docs/evidence/wiring'
STORE=ROOT/'docs/evidence/wiring-01a'
D=STORE/'public-01'
def get(p):
    return json.loads(p.read_bytes())
def sha(p):
    return sha256(p.read_bytes()).hexdigest()
def path(z):
    return tuple(k for k in (z//256,z//16%16,z%16) if k)
def content():
    assert sha(D/'seal.json')=='b01e1e5e0f9177d4a71866ad206f1fb9886db3bf7a50c6cbce69681e992a5b3b'
    volume=peak=0
    resources=Counter()
    for parent in (OLD,STORE):
        for batch in parent.iterdir():
            seal=batch/'seal.json'
            files=[p for p in batch.rglob('*') if p.is_file()]
            assert get(seal)=={p.relative_to(batch).as_posix():sha(p) for p in files if p!=seal}
            volume+=sum(p.stat().st_size for p in files)
            end=get(batch/'end.json')
            peak=max(peak,end['peak_commit'])
            resources.update({k:end[k] for k in ('cpu','wall','calls')})
    for name in ('score.json','sources-score.json'):
        assert sha(D/name)==sha(STORE/'verify-01'/name)
    saved=get(D/'sources-score.json')
    wires={entry['key']:entry for entry in map(json.loads,(D/'calls.jsonl').read_bytes().splitlines())}
    def output(key):
        wire=wires[key]
        return list(map(int,json.loads(base64.b64decode(wire['raw'][0]['stdout64']))['output']))[:-1]
    counts=defaultdict(Counter)
    records={}
    for c in get(D/'sources.json')[:-1]:
        w=c['name']
        nodes=c['links']
        scores=saved[w]
        roots=c['roots']
        facts={j:(u,v) for j,(u,v) in enumerate(nodes,1)}
        truth=set()
        trail=[(k,) for k in facts]
        for depth in range(3):
            truth.update(p for p in trail if facts[p[-1]][1] in c['goals'])
            if depth<2:
                trail=[p+(q,) for p in trail for q in facts if facts[p[-1]][1]==facts[q][0]]
        def pairs(paths):
            return {(facts[p[0]][0],facts[p[-1]][1]) for p in paths}
        endpoints=pairs(truth)
        m=Counter(valid_pairs=len(endpoints),goals_nonempty=len({v for u,v in endpoints}))
        for k,name in enumerate(['type','literal','forward','wrong','goal','reuse','shift']):
            data=output(w+('/m'+str(k) if k<6 else '/shift'))
            got={path(z) for z in data if z>0}
            ok=pairs(got)&endpoints
            hits=sum(-316<z<=-300 for z in data)
            if k in (2,4,5):
                assert got==truth and pairs(got)==endpoints
            # The original Counter added the reuse hit tally to the answer-pair count.
            assert scores[name]['hits']==len(ok)+(hits if k==5 else 0)
            if k==5:
                m['cache_hits']=hits
                m['raw_hits']=scores[name]['hits']
            assert scores[name]['false']==len(got-truth) and scores[name]['missed']==len(truth-got)
        data=output(w+'/m5')
        prefixes={}
        q=-1
        for v in data:
            if -116<v<=-100:
                q+=1
            elif v<=-200:
                key=-v%100
                target=c['perm'].index(key)
                if v>-300:
                    assert key not in prefixes
                    parts=[[a,b] for a in facts for b in facts if facts[b][1]==target and facts[b][0]==facts[a][1]]
                    prefixes[key]=dict(target=target,queries=[],prefixes=parts,
                        support=[[roots[a-1],roots[b-1]] for a,b in parts])
                prefixes[key]['queries'].append(c['goals'][q])
        assert q==3
        for v in prefixes.values():
            times=len(v['queries'])
            if v['prefixes']:
                m['two_keys']+=1
                m['multi_goal_two_keys']+=len(set(v['queries']))>1
                m['uses_two']+=times-1
                m['cross_two']+=len(set(v['queries']))-1
                m['reused_paths']+=len(v['prefixes'])*(times-1)
        assert m['uses_two']==scores['reuse']['with_two']
        m['step_delta']=scores['goal']['steps']-scores['reuse']['steps']
        m['win']=int(m['step_delta']>0)
        m['forward_saving']=int(scores['goal']['steps']<scores['forward']['steps'])
        records[w]=dict(call=wires[w+'/m5']['id'],stats=m,index=prefixes,
                        temporary_steps=scores['goal']['steps'],retained_steps=scores['reuse']['steps'])
        counts[c['domain']].update(m)
        counts['total'].update(m)
    return dict(resources=dict(resources,peak=peak,volume=volume),scope='local source and evidence version only',
                stats=counts,records=records)
if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    sys.path.append(str(ROOT/'experiments/e1/v1'))
    from meter import Meter
    job=Meter()
    result=content()
    dest=ROOT/'docs/evidence/wiring-review-01'
    report=dest/'reconciled.json'
    blob=json.dumps(result,sort_keys=True,indent=2).encode()+b'\n'
    if sys.argv[1:]==['--record']:
        dest.mkdir()
        report.write_bytes(blob)
        (dest/'reader.py').write_bytes(Path(__file__).read_bytes())
        (dest/'check.json').write_text(json.dumps(dict(score=sha(report),reader=sha(Path(__file__)),cost=job.sample())),encoding='utf8')
    else:
        assert report.read_bytes()==blob
    print(result['stats'],result['resources'],job.sample())
