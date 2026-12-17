"""Inspect the existing runs. Does not start an experiment or write results."""
import time,json,hashlib,base64
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence/gap'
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
    sources=[read(STORE/name/'start.json')['files'] for name in ('dev-01','dev-02','public-01')]
    check(sources[1]==sources[2] and sources[0].items()^sources[1].items()=={
        ('experiments/gap/transfer.py',sources[1]['experiments/gap/transfer.py'])})
    check(sha(STORE/'dev-01/score.json')==sha(STORE/'dev-02/score.json'))
    trace=rows(d/'trace.jsonl')
    calls=rows(d/'calls.jsonl')
    data=read(d/'draw.json')
    check(len(data)==len(v['cases'])==72)
    for family,count in [('calendar',8),('new',4)]:
        g=[v['groups'][family+str(i)] for i in range(6)]
        group=[r for r in v['cases'] if r['domain']==family]
        print(family)
        for mode in ('static','sequential','c','z','upper'):
            stats=Counter()
            for j,x in enumerate(g):
                members=[r['scores'][mode] for r in group if r['g']==j]
                check(len(members)==count)
                for k in ('net','reads','answered'):
                    check(sum(a[k] for a in members)==x[mode][k])
                check(all(a['net']==8*a['answered']-a['reads'] and 0<=a['reads']<=2 for a in members))
                stats.update(x[mode])
            print(mode,dict(stats),[x[mode]['net'] for x in g])
        print('wins by group',sum(x['c']['net']>x['z']['net'] for x in g))
        print('case delta',Counter(r['scores']['c']['net']-r['scores']['z']['net'] for r in group))
        for m in 'cz':
            q=[r for r in trace if r['world'][0]==m and data[int(r['world'][1:])]['family']==family]
            print('decisions, seconds, questions, conflicts',m,len(q),sum(r['decision_ns'] for r in q)/1e9,
                  sum('atom' in r for r in q),sum(r['choice'][2]<0 for r in q))
            check(sum('atom' in r for r in q)==sum(x[m]['reads'] for x in g))
    for role in ('seek','e1'):
        q=[r for r in calls if r['role']==role]
        print(role,len(q),sum(json.loads(base64.b64decode(r['raw'][0]['stdout64']))['stats']['steps']
                            for r in q),round(sum(r['duration'] for r in q),4))
    # Post hoc proof of missed opportunities. No policy execution and no simulated reads.
    # Every surviving row has the same readable premise and one inaccessible link.
    from itertools import product
    missed=[]
    for r,t in zip(v['cases'],data):
        if r['role']!='private':
            continue
        raw=t['raw']
        false={tuple(k) for *k,b in raw['facts'] if b==0}
        known={tuple(k) for *k,b in raw['facts']}
        goals=[]
        for vals in product(*raw['domains']):
            f=lambda i: vals[i-1] if i>0 else -i
            must={(p,f(a),f(b)) for p,a,b in raw['rules']}
            if must.isdisjoint(false):
                goals.append(must-known)
        check(len(goals)==1 and len(goals[0])==2)
        readable=[k for k in goals[0] if any(ok and (p,x)==k[:2] for p,x,o,ok in raw['registry'])]
        check(len(readable)==1 and all(r['scores'][m]['state']==4 for m in 'cz'))
        if list(readable[0])+[0] in raw['reality']:
            missed.append(r['i'])
            check(r['scores']['upper']['net']==7)
    print('private: missed disproof under observed truth',missed)
    # Post hoc semantic check: plain Chinese 'first' and 'second' imply temporal order.
    # Inspect the recorded witnesses. Never change the simulator, query answers or score.
    for m in 'cz':
        backwards=[]
        inspected=[]
        inverted_queries=[]
        for i,case in enumerate(data):
            t=case['raw']
            if case['family']!='calendar' or len(t['rules'])<7:
                continue
            log=[e for e in trace if e['world']==m+str(i)]
            def minute(k):
                return int(t['entities'][str(k)][1:-2])
            for e in log:
                if 'atom' in e and e['atom'][0]==t['rules'][-1][0]:
                    if minute(e['atom'][1])>=minute(e['atom'][2]):
                        inverted_queries.append(i)
            state,code,_,_=log[-1]['choice']
            if state==1:
                inspected.append(i)
                a,b=[minute(t['domains'][j][code//(3**j)%3]) for j in (0,1)]
                if a>=b:
                    backwards.append((i,a,b))
        print('temporal check',m,len(inspected),backwards,'inverted questions',inverted_queries)
    print('check CPU',time.process_time()-start)
if __name__=='__main__':
    main()
