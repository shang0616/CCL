"""Read-only totals plus a post-hoc complement lookup on first requests. No simulator calls."""
from pathlib import Path
import hashlib,time,json,base64
from collections import Counter

ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence/handover'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def data(p):
    return json.loads(p.read_bytes())
def rows(p):
    return [json.loads(x) for x in p.read_bytes().splitlines()]
def check(ok):
    if not ok:
        raise ValueError('cross-check')

def main():
    t=time.process_time()
    cpu=wall=peak=calls=volume=0
    for d in sorted(STORE.iterdir()):
        logs=[p for p in d.rglob('*') if p.is_file()]
        check({p.relative_to(d).as_posix():sha(p) for p in logs if p!=d/'seal.json'}==data(d/'seal.json'))
        v=data(d/'end.json')
        print(d.name,v['status'],v['calls'],v['cpu'],v['wall'])
        volume+=sum(p.stat().st_size for p in logs)
        cpu+=v['cpu']
        wall+=v['wall']
        peak=max(peak,v['peak_commit'])
        calls+=v['calls']
    print('total',cpu,wall,peak,calls,volume)
    d=STORE/'public-01'
    for key,h in data(d/'start.json')['files'].items():
        check(sha(ROOT/key)==h)
    check(sha(d/'score.json')==sha(STORE/'verify-01/score.json'))
    print('manifest',sha(d/'seal.json'))
    res=data(d/'score.json')
    print({k:v for k,v in res.items() if k!='report'})
    acts=rows(d/'actions.jsonl')
    for j,(m,r) in enumerate((m,res['report'][m]) for m in ('learn','cell','fixed','last','reset','sentence')):
        a=r['all']
        check(a['net']==8*a['completed']-4*a['miss']-a['steps']-a['cost'])
        if j<2:
            subset=[x for x in acts if x['key'].split('/')[0].endswith('m'+str(j))]
            check(len(subset)==a['steps'] and sum(x['credit'] for x in subset)==a['net'])
            for g in range(4):
                part=[x for x in subset if x['batch']==g]
                print(m,g,len(part),sum(x['credit'] for x in part),Counter(x['action'] for x in part))
        print(m,a,[x['net'] for x in r['families']])
    raw=rows(d/'calls.jsonl')
    for role in sorted({r['role'] for r in raw}):
        group=[r for r in raw if r['role']==role]
        print(role,len(group),round(sum(r['duration'] for r in group),4),
              sum(json.loads(base64.b64decode(r['raw'][0]['stdout64']))['stats']['steps'] for r in group))
    for index in (0,1):
        group=[r for r in raw if r['role']=='act' and f'm{index}/' in r['key']]
        print('live arm',index,sum(json.loads(base64.b64decode(r['raw'][0]['stdout64']))['stats']['steps']
                                for r in group),sum(r['duration'] for r in group))
    correct=tried=0
    for w in range(6):
        sig={}
        for r in acts:
            if r['key'].split('/')[0]!=f'w{w}m0' or r['after']['status']!='done':
                continue
            x=r['after']['cue']
            if r['batch']==0:
                # This action has already settled. Use only its own signed reply to recover the role.
                receipt=next(q for q in rows(d/'receipts.jsonl') if q['key']==f"w{w}m0/teach/{r['root']}")
                text=r['before']['text'].split()
                a,b=int(text[2][1:]),int(text[4][1:])
                sig[x]=4+int(b==sorted([a,b])[1-receipt['value']])
            if r['batch']==1:
                check(x not in sig)
                tried+=1
                correct+=int(sig[7-x]==r['action'])
    print('post-hoc complement on learned first-packet sides',correct,tried)
    print('checkpoint bytes',[r['bytes'] for r in rows(d/'sessions.jsonl')])
    print('analysis CPU',time.process_time()-t)
if __name__=='__main__':
    main()
