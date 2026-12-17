"""Inspect the existing runs. Does not start an experiment or write results."""
import time,json,hashlib,base64
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence/revision'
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
    d=STORE/'public-01'
    for key,value in read(d/'start.json')['files'].items():
        check(sha(ROOT/key)==value)
    print('public',sha(d/'seal.json'))
    check(sha(d/'score.json')==sha(STORE/'verify-01/score.json'))
    v=read(d/'score.json')
    dev,after,public=[read(STORE/n/'start.json')['files'] for n in ['dev-01','dev-02','public-01']]
    check(dev.items()^after.items()=={('experiments/revision/extra.py',public['experiments/revision/extra.py'])})
    check(after==public and sha(STORE/'dev-01/score.json')==sha(STORE/'dev-02/score.json'))
    calls=rows(d/'calls.jsonl')
    for role in ('revision','e1'):
        rr=[t for t in calls if t['role']==role]
        print(role,len(rr),sum(json.loads(base64.b64decode(t['raw'][0]['stdout64']))['stats']['steps']
            for t in rr),round(sum(t['duration'] for t in rr),5))
    print(v['totals'], v['retain'],v['replace'],v['wins'])
    for m,total in v['totals'].items():
        items=[g['scores'][m] for g in v['tasks']]
        check(all(sum(s[k] for s in items)==total[k] for k in items[0]))
        check(total['net']==total['fixed']-total['lost']-total['probes'])
    print('partial',Counter(q['end'][0] for q in rows(d/'branches.jsonl')))
    print('common',v['common'],'unseen',v['unseen'])
    extra=Counter()
    def rank(row):
        scale=sorted(set(row))
        return tuple(scale.index(x)+1 for x in row)
    for j,task in enumerate(v['tasks']):
        old=read(d/f'g{j}-draw.json')
        out=read(d/f'g{j}-out.json')
        test=out['test']
        truth=[x[0] for x in out['effects']]
        once=set()
        for m in 'bf':
            book=read(d/f'g{j}{m}.json')
            observations=book['prefix']+[u['fact'] for u in book['updates']]
            seen={rank(x):y for *x,y in observations}
            check(len(seen)==len(observations))
            check(all(max(x)<=3 for *x,y in observations) and all(min(x)>=4 for x in test))
            once.update(seen)
            for key in ('full','prior'):
                a=out['plans'][m][key]['bits']
                check(sum(x==y for x,y in zip(a,truth))==task['scores'][m if key=='full' else 'prefix']['hit'])
            extra[m+'-drop']+=task['paths'][m]['affected']
            extra[m+'-revoke']+=task['paths'][m]['reverted']
            if m=='b':
                # Exploratory offline checks, unchanged score and gate. Compare ranks at equal cost.
                exact=[]
                near=[]
                for x,b in zip(test,out['original']['bits']):
                    r=rank(x)
                    exact.append(seen.get(r,b))
                    top=min(seen,key=lambda t:sum(abs(u-v) for u,v in zip(t,r)))
                    near.append(seen[top])
                for tag,pred in [('rank',near),('lookup',exact)]:
                    extra[tag]+=sum(x==y for x,y in zip(pred,truth))
                extra['positive']+=sum(truth)
        unseen=[x for x in test if rank(x) not in once]
        check(len(unseen)==task['unseen'])
        extra['different']+=len(set(map(rank,unseen)))
        print(j,task['op'],task['common'],task['unseen'],
              [task['scores'][m]['hit'] for m in ('old','prefix','nearest','shift','f','b')],
              [task['scores'][m]['net'] for m in ('old','prefix','nearest','shift','f','b')])
    print('secondary',extra)
    print('CPU read-only',time.process_time()-start)
if __name__=='__main__':
    main()
