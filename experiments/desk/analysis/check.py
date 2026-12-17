"""Read sealed R21–23 runs only. Recount useful controls, costs and edits from the raw data."""
from pathlib import Path
from collections import Counter
import json,hashlib,base64

ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence'
def get(p):
    return json.loads(p.read_bytes())
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):
    return list(map(json.loads,p.read_bytes().splitlines()))
def check(x):
    if not x:
        raise RuntimeError('inconsistent history')

def audit(stage):
    root=STORE/stage
    total=Counter()
    peak=0
    for d in sorted(root.iterdir()):
        v=get(d/'end.json')
        files=[p for p in d.rglob('*') if p.is_file()]
        check({p.relative_to(d).as_posix():sha(p) for p in files if p!=d/'seal.json'}==get(d/'seal.json'))
        total.update({k:v[k] for k in ('cpu','wall','calls')})
        total['bytes']+=sum(f.stat().st_size for f in files)
        peak=max(peak,v['peak_commit'])
        if v['status']!='ok':
            print('incomplete',d.name,v['calls'])
        calls=lines(d/'calls.jsonl') if (d/'calls.jsonl').exists() else []
        check(len(calls)==v['calls'])
        for c in calls:
            trace=c['raw'][0]
            output=json.loads(base64.b64decode(trace['stdout64']))
            check(not trace['exit'] and not trace['timeout'] and not output['fault'])
            total['steps']+=output['stats']['steps']
            if d.name=='public-01':
                total['public_'+c['role']]+=1
    public=root/'public-01'
    for p,digest in get(public/'start.json')['files'].items():
        check(sha(ROOT/p)==digest)
    for p in ['score.json','node.json']:
        check(sha(public/p)==sha(root/'verify-01'/p))
    print(stage,dict(total),peak,sha(public/'seal.json'))
    return total,peak

def controls():
    d=STORE/'clarify/public-01'
    for k in range(2):
        n=correct=absolute=asked=0
        for group in range(4):
            for twin in range(2):
                prefix=f'g{group}{twin}'
                trail=get(d/f'{prefix}{k}.json')['trail']
                change=get(d/f'{prefix}{k}-results.json')
                truth=get(STORE/f'referents/public-01/{prefix}-outcomes.json')
                for i,item in enumerate(trail):
                    n+=1
                    asked+=int('reply' in item)
                    check(('reply' in item)==(i%3==0))
                    check(change[i][1][0]=='denied')
                    correct+=change[i][0][1]==truth[i][k]
                    absolute+=item['selected']==trail[3*(i//3)]['selected']
        print('R21',k,n,correct,asked,absolute)
    d=STORE/'sensebook/public-01'
    course=get(d/'course.json')
    print('R22 offline rule: ask once per key, plus another when the first point was at either edge')
    rule=[i for i in range(6)]+[i+6 for i,r in enumerate(course[:6]) if r['reply']['raw'][1] in (0,3)]
    check(rule==[i for i,r in enumerate(course) if 'reply' in r])
    print('questions',len(rule))
    wrong=0
    for i,t in enumerate(get(d/'revision.json')):
        # If the intended side silently changed in a 4+4 case, no input to this procedure would change.
        other_side=[4,5,7,3,2,0][get(d/'teacher.json')[i]]
        wrong+=t['base']['choice']!=other_side
    print('silent reversal, hypothetical mismatches only',wrong)
    d=STORE/'desk/public-01'
    turns=lines(d/'turns.jsonl')
    score=get(d/'score.json')
    writes=[w for j in range(len(score['pids'])) for w in get(d/f'session-{j}.json')['invoked']]
    check(len(writes)==sum(t['response']['status']=='applied' for t in turns))
    print('R23',score)

if __name__=='__main__':
    stats=[audit(d) for d in ('clarify','sensebook','desk')]
    total=sum([k for k,_ in stats],Counter())
    peak=max(v for _,v in stats)
    print('all measured batches',dict(total),peak)
    check(total['calls']<1000 and total['cpu']<420 and total['wall']<900
          and peak<512*2**20 and total['bytes']<32*2**20)
    controls()
