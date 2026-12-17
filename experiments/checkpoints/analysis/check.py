"""Inspect the existing runs. Does not start an experiment or write results."""
from itertools import combinations,product
import time,json,hashlib,base64
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence/checkpoints'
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
    check(read(d/'start.json')['files']==read(STORE/'dev-03/start.json')['files'])
    check(sha(d/'native.json')==sha(STORE/'verify-01/native.json'))
    initial=rows(STORE/'dev-01/calls.jsonl')[0]['raw'][0]
    check(json.loads(base64.b64decode(initial['stdout64']))['diagnostic']['code']=='E_NAME')
    calls=rows(d/'calls.jsonl')
    costs=Counter()
    print('public',Counter(t['role'] for t in calls))
    for t in calls:
        key=t['key'].split('/')[0]
        cost=json.loads(base64.b64decode(t['raw'][0]['stdout64']))['stats']['steps']
        costs[key[-1] if key.startswith('g') else 'challenge']+=cost
    print('public CCL steps including E1, 0=end, 1=simple, 2=joint',dict(costs))
    tests=read(d/'requests.json')
    traces={}
    summary={i:Counter() for i in range(3)}
    for f,r in product(range(2),repeat=2):
        key=f'w{f}{r}'
        info=v['worlds'][key]
        raw=read(d/(key+'-outcomes.json'))
        stage=[2 if y else len(path)-1 for y,path in raw]
        check(len(raw)==len(tests)==125)
        # Check the post hoc fixed probes only against already recorded operations.
        def ranks(x):
            return tuple(sorted(set(x)).index(j)+1 for j in x)
        seen={}
        for x,y in zip(tests,stage):
            signature=(int(y==2),int(y!=0))
            check(seen.setdefault(ranks(x),signature)==signature)
        check(len(seen)==13)
        traces[key]=seen
        shared=read(d/(key+'.json'))
        if not f:
            check([i for n,i in shared['revision']]==[10,-1,10])
        for m,method in enumerate(('end','simple','joint')):
            name='g'+key[1:]+str(m)
            rec=info['methods'][method]
            decisions=read(d/(name+'-commit.json'))
            outputs=read(d/(name+'-answers.json'))
            check(outputs['live']['answers']==outputs['restored']['answers'])
            pred=outputs['live']['answers'][1::2]
            final=outputs['live']['answers'][::2]
            check(len(pred)==125 and len(final)==125)
            ok=sum(y==z for y,z in zip(stage,pred))
            unknown=sum(z<0 for z in pred)
            check(ok==rec['stage']['correct'] and unknown==rec['stage']['unknown'])
            check(sum(int(y==2)==z for y,z in zip(stage,final))==rec['final']['correct'])
            paid=[o['read'] for o in decisions[:-1]]
            first=[o['fact'][1:4] for o in paid if o['fact'][0]]
            check(rec['intermediate']==len(first) and len(paid)==rec['queries'])
            actions=sum(len(o['effect'][1]) for o in paid)
            check(actions==rec['actions'])
            check(ok-(125-ok-unknown)-len(paid)-int(not f)==rec['net'])
            summary[m].update(correct=ok,unknown=unknown,wrong=125-ok-unknown,net=rec['net'],
                final=rec['final']['correct'],lost=rec['lost'],first=len(first),reads=len(paid),
                primitive=actions,forced=rec['forced']['correct'],masked=rec['masked']['correct'])
            if m==1:
                check(first==[[1,1,2]])
    for m,total in summary.items():
        print(m,dict(total))
    print('Shared charges per policy: 2 challenge reads, 3 primitives')
    # Post hoc analysis only. No selection, environment or score changes.
    # Restrict alternative explanations to the same CCL banks at step zero.
    # Use recorded traces to reconstruct each fixed panel's responses.
    groups=sorted(traces['w00'])
    probes=[(k,x) for k in (0,1) for x in groups]
    common=[x for x in groups if all(traces[f'w{f}0'][x][1]!=traces[f'w{f}1'][x][1] for f in (0,1))]
    print('fixed prefix separates both pairs after learning the terminal map',len(common),common)
    def value(rel,x):
        a,b=((0,1),(0,2),(1,2))[rel//6]
        u,v=x[a],x[b]
        return (u<v,u<=v,u==v,u>v,u>=v,u!=v)[rel%6]
    def response(h,k,x):
        first=value(h//18,x)
        return int(first and (k==1 or value(h%18,x)))
    needed=0
    coverage=[0]*len(probes)
    for key,real in traces.items():
        active=read(d/('g'+key[1:]+'0-commit.json'))[0]['bank']
        matches=0
        for h in active:
            diffs=[i for i,(k,x) in enumerate(probes) if real[x][k]!=response(h,k,x)]
            if not diffs:
                matches+=1
                continue
            marker=1<<needed
            needed+=1
            for i in diffs:
                coverage[i]|=marker
        check(matches>0)
    for size in range(1,5):
        solutions=[]
        for indices in combinations(range(len(probes)),size):
            union=0
            for i in indices:
                union|=coverage[i]
            if union==(1<<needed)-1:
                solutions.append([probes[i] for i in indices])
        if solutions:
            print('shortest common fixed panels, size/count/example',size,len(solutions),solutions[0])
            break
    print('read-only CPU',time.process_time()-start)

if __name__=='__main__':
    main()
