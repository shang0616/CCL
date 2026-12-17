"""Read-only R18–R20 audit, including failed starts. Run from any directory, no CCL calls."""
from collections import Counter
from pathlib import Path
import json,base64,hashlib,time

ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence'
def get(p):
    return json.loads(p.read_bytes())

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def check(condition):
    if not condition:
        raise ValueError('evidence disagreement')

def verify(name):
    data=STORE/name
    public=data/'public-01'
    stats=Counter()
    peak=0
    errors=[]
    for d in sorted(data.iterdir()):
        files=[p for p in d.rglob('*') if p.is_file()]
        check(get(d/'seal.json')=={p.relative_to(d).as_posix():digest(p)
                                   for p in files if p!=d/'seal.json'})
        end=get(d/'end.json')
        for k in ('cpu','wall','calls'):
            stats[k]+=end[k]
        peak=max(peak,end['peak_commit'])
        stats['bytes']+=sum(p.stat().st_size for p in files)
        if end['status']!='ok':
            errors.append((d.name,(d/'failure.txt').read_text(encoding='utf8').splitlines()[-1]))
        if end['calls']:
            logs=[json.loads(line) for line in (d/'calls.jsonl').read_bytes().splitlines()]
            check(len(logs)==end['calls'])
            for call in logs:
                raw,=call['raw']
                result=json.loads(base64.b64decode(raw['stdout64']))
                check(raw['exit']==0 and not result.get('fault') and not raw['timeout'])
                stats['steps']+=result['stats']['steps']
                if d==public:
                    stats['public_'+call['role']]+=1
    for key,h in get(public/'start.json')['files'].items():
        check(digest(ROOT/key)==h)
    for f in ['node.json','score.json']:
        check(digest(public/f)==digest(data/'verify-01'/f))
    result=get(public/'score.json')
    check(result['passed'])
    print(name,digest(public/'seal.json'),dict(stats),peak,errors)
    return stats,peak,result

def main():
    start=time.process_time()
    a,b,c=[verify(k) for k in ('segments','anchors','referents')]
    total=a[0]+b[0]+c[0]
    peak=max(z[1] for z in (a,b,c))
    check(total['cpu']<=420 and total['wall']<=900 and total['calls']<=1000 and
          total['bytes']<=32*2**20 and peak<=512*2**20)
    print('three stages',dict(total),peak)
    for mode in (0,1):
        rows=[a[2]['scores'][f'g{p}{mode}'] for p in range(5)]
        print('R18',mode,{k:sum(r[k] for r in rows) for k in ('old','correct','lost','reads','n')})
    print('R19',b[2]['summary'],b[2]['cost'])
    old=Counter()
    for key,record in b[2]['worlds'].items():
        for k,v in record['results']['old'].items():
            old[k]+=v
    check(all(b[2]['summary']['old_'+k]==n for k,n in old.items()))
    # Recount writes from the actual edited documents, not just predicted indices.
    d=STORE/'referents/public-01'
    saved=c[2]['worlds']
    count=Counter()
    for group in range(4):
        names=[f'g{group}{t}' for t in (0,1)]
        p,q=[get(d/(k+'.json')) for k in names]
        check(p['demos']==q['demos'] and p['trail'][0]['out']==q['trail'][0]['out'])
        x,y=[get(d/(k+'-plans.json')) for k in names]
        check(x['withdraw']['out']==y['withdraw']['out'])
        check(sum(l!=r for l,r in zip(x['choices'],y['choices']))==c[2]['changed'][group])
        for k in names:
            results=get(d/(k+'-outcomes.json'))
            check(len(results)==15)
            check(all(e[3][0]=='denied' for e in results))
            r=saved[k]
            for key,i in [('correct',0),('exception_correct',1)]:
                check(sum(e[2][1]==e[i] for e in results[:9])==r[key])
            check(sum(e[2][1]==e[0] for e in results[9:])==r['kept'])
            count.update({f:n for f,n in r.items() if isinstance(n,int)})
    print('R20',dict(count),'different decisions by twin',c[2]['changed'])
    print('read-only checking CPU',time.process_time()-start)
if __name__=='__main__':
    main()
