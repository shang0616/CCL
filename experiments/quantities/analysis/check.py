"""Inspect the existing runs. Does not start an experiment or write results."""
import time,json,hashlib,base64
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence/quantities'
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
    check(cpu<420 and wall<900 and peak<512*2**20 and n<1000 and volume<32*2**20)
    before,after=[read(STORE/k/'start.json')['files'] for k in ('dev-01','dev-02')]
    check(after==read(d/'start.json')['files'])
    check({k for k in before.keys()|after.keys() if before.get(k)!=after.get(k)}
          =={'experiments/quantities/audit.py'})
    check('RuntimeError: parents' in (STORE/'dev-01/failure.txt').read_text(encoding='utf8'))
    for key in ('native.json','score.json',*[f'g{i}-comparison.json' for i in range(4)]):
        check(sha(d/key)==sha(STORE/'verify-01'/key))
    calls=rows(d/'calls.jsonl')
    print('public calls',Counter(t['role'] for t in calls))
    steps=[json.loads(base64.b64decode(t['raw'][0]['stdout64']))['stats']['steps'] for t in calls]
    print('steps total/peak',sum(steps),max(steps))
    print('job CPU and elapsed for batches, excluding read-only inspections')
    for f in sorted(STORE.iterdir()):
        print(f.name,read(f/'end.json'))
    for i,task in enumerate(('offset','shorts','second','relay')):
        name=f'g{i}'
        branch=read(d/(name+'-input.json'))
        perm=branch['order']
        score=v['tasks'][task]
        data=read(d/(name+'-comparison.json'))
        n=score['initial']+score['requests']
        xs=[tuple(x[perm.index(i)] for i in range(3)) for x in data['inputs']]
        ys=data['observed']
        check(len(xs)==len(set(xs))==len(ys))
        check(data['observed'][n:]==[r[0] for r in read(d/(name+'-outcomes.json'))])
        if task=='offset':
            archived=read(ROOT/'docs/evidence/localize/review-01/derived/node.json')['x']
            check(not set(xs[n:]).intersection(map(tuple,archived)))
        for method,p in data['predictions'].items():
            m=score['scores'][method]
            check(len(p[n:])==m['n']==len(ys[n:]))
            check(sum(a==b for a,b in zip(p[n:],ys[n:]))==m['correct'])
            check(sum(a<0 for a in p[n:])==m['unknown'])
            check(m['wrong']+m['correct']+m['unknown']==m['n'])
        print(task,score['remaining'],score['rule'],score['scores']['active'],
              'net correct',score['gain'],'cost',score['requests'])
        if task=='relay':
            # Convex certificate using five existing CPython observations.
            # A half-space excluding all four failures must exclude their centroid.
            failed={(253,3,254):8,(1,255,254):19,(77,252,245):28,(113,3,2):1}
            passed=(77,213,245)
            facts=dict(zip(xs[:n],ys[:n]))
            check(facts[passed]==1 and all(facts[x]==0 for x in failed))
            check(all(sum(x[i]*k for x,k in failed.items())==sum(failed.values())*passed[i]
                      for i in range(3)))
            # Separate, equally valid exposure: all four hand-test inputs and the false positive.
            small=read(STORE/'dev-02/g3-comparison.json')
            check(small['inputs'][-1]==[5,4,1] and small['observed'][-1]==0
                  and small['predictions']['active_consensus'][-1]==1)
        else:
            # A larger hypothesis that still fits every experience can fail on a real new input.
            w=score['wider']['wider']
            def predict(x):
                return int(sum(i*j for i,j in zip(w,x))>=w[-1])
            check(list(map(predict,xs[:n]))==ys[:n])
            j=xs.index(tuple(score['wider']['x']))
            check(j>=n and predict(xs[j])!=ys[j])
    print('read-only checker CPU seconds',time.process_time()-start)

if __name__=='__main__':
    main()
