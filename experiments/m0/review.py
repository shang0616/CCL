"""Offline check of public-02 only. No calls to the controller, interpreter or benchmarks."""
import gzip
import hashlib
import json
from pathlib import Path
from statistics import median
import sys

import analyze

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'docs/evidence/m0'
RUN = BASE/'public-02'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def get(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def review():
    for name in ('public-01', 'public-02'):
        for raw, digest in get(BASE/name/'identity.json')['versions'].items():
            relative = Path(raw.replace(chr(92),'/'))
            source = ROOT/relative
            if relative.name in ('m0.md','SPEC.md','analyze.py'):
                source = BASE/'as-run'/(relative.name+'.txt')
            if name=='public-01' and relative.name=='candidate.py':
                source = BASE/'development'/(relative.name+'.txt')
            require(sha(source)==digest, f'as-run source: {name}/{relative}')
    starts = get(RUN/'starts.json')
    oracle = get(RUN/'oracle.json')
    counts = {'steps':0,'rejections':0,'reversions':0,'proof_cases':0}
    for i, (item, trace) in enumerate(zip(starts, oracle, strict=True)):
        rows = item['public']['rows']
        require(sum(row[1]>=3 for row in rows)==item['size'], 'incorrect operation count')
        require(trace[0][2][3]==42 and trace[5][2][3]==['E_OVERFLOW','1'], 'arm fault')
        require(trace[0][2][2]==trace[1][2][2] and trace[0][2][1]!=trace[1][2][1], 'locality')
        if item['kind'].startswith('proof'):
            counts['proof_cases']+=1
            before, after = (([1],[]) if item['kind']=='proof-alias' else ([3,4],[4]))
            require((trace[0][2][1],trace[3][2][1])==(before,after), 'support')
        else:
            require(trace[3][2][2]-trace[0][2][2]==7, 'arithmetic edit')
    with gzip.open(RUN/'audit.jsonl.gz','rt',encoding='utf-8') as f:
        for line in f:
            r = json.loads(line)
            case = starts[r['instance']]['public']
            original = {k: row for k,*row in case['rows']}
            current = original.copy()
            for j,step in enumerate(r['steps']):
                counts['steps'] += 1
                for key,old,new in step['diff']:
                    require(current[key]==old, "broken revision sequence")
                    current[key] = new
                if j in (2,4,6):
                    require(current==original, "incomplete recovery")
                    counts['reversions']+=1
                if j>=7:
                    require(current==original and not step['diff'] and
                            r['states'][j][2]==r['states'][0][2], "invalid commit")
                    counts['rejections']+=1
                for k,record in step['projection']:
                    require(current[k]==record,'incorrect explanation')
    require(counts==dict(steps=1728,rejections=720,reversions=432,proof_cases=12),'coverage')
    require(all(len(x['mutations'])==18 for x in get(RUN/'controls.json')), 'control coverage')
    raw = get(RUN/'results.json')
    checked = analyze.audit(RUN)
    require(all(raw[k]==v for k,v in checked.items() if k not in ('pairs','gate')), 'unrelated drift')
    require(not raw['expand'] and not checked['expand'], "expansion decision")
    batches = [json.loads(s) for s in (RUN/'batches.jsonl').read_text().splitlines()]
    zeros = {m:sum(b['index']>0 and b['cpu_ns']==0 and b['method']==m for b in batches)
             for m in analyze.METHODS}
    require(checked['pairs']['BI/AF']['balanced']['high']==1, 'exact tie near boundary')
    detail = {}
    for rep in 'ABT':
        full = [x for x in checked['starts'] if x['method']==rep+'F']
        inc = [x for x in checked['starts'] if x['method']==rep+'I']
        at = lambda rows: {x['instance']:x for x in rows}
        pairs = [(at(inc)[i],at(full)[i]) for i in range(24)]
        detail[rep] = {k:dict(lower=sum(a[k]<b[k] for a,b in pairs),
                              paired_median_ratio=median(a[k]/b[k] for a,b in pairs))
                       for k in ('hot_wall_us','recomputed','wire')}
    return dict(checked=counts, batch_count=len(batches), zero_hot_cpu_batches=zeros,
                zero_hot_medians=[[r['instance'],r['method']] for r in raw['starts']
                                  if not r['hot_cpu_us']],
                corrected_gate=checked['gate'], corrected_pairs=checked['pairs'],
                correction="Raw BI/AF balanced upper bound rounds below 1. Exact ratio of batch times is 1. Zero median or interval covering parity cannot support a win. Raw data preserved.",
                causal_scope="Full vs local changes transmission, validation, reverse index and reuse together. Their individual effects are not identified.",
                local_vs_full=detail, expand=checked['expand'])


if __name__=='__main__':
    data = review()
    if '--record' in sys.argv:
        with (BASE/'review.json').open('x', encoding='utf-8') as f:
            json.dump(data,f,indent=2,allow_nan=False)
            f.write('\n')
    else:
        require(data==get(BASE/'review.json'), 'offline audit drift')
    print(json.dumps({k:v for k,v in data.items() if k!='corrected_pairs'},indent=2))
