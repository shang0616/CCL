"""Inspect the existing runs. Does not start an experiment or write results."""
import time,json,hashlib,base64
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence/challenge'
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
    from math import comb
    check(read(d/'start.json')['files']==read(STORE/'dev-01/start.json')['files'])
    verify=STORE/'verify-01'
    check(read(d/'differences.json')==read(verify/'differences.json')==[])
    print('totals',v['scores'],'recommend',v['replace'])
    print('controls',v['controls'])
    expected_hits=expected_cost=0
    for i,g in enumerate(v['groups']):
        f=f"decode{g['group']}.json"
        check(sha(d/f)==sha(verify/f))
        missing=[b for b,y in enumerate(read(d/f)) if b and y is None]
        check(bool(missing)==g['unstable'])
        q=comb(255-len(missing),3)/comb(255,3)
        expected_hits+=1-q**5
        expected_cost+=sum(q**j for j in range(5))+1-q**5
        print(g['group'],len(missing),[(r['cost'],r['witness']) for r in g['paths'][1:]])
        for r in g['paths']:
            check(r['net']==20*r['found']-r['cost']-40*r['fp'])
            if r['witness']:
                check(bool(set(r['witness']).intersection(missing)))
    print('iid ideal random hits,cost,net',expected_hits,expected_cost,20*expected_hits-expected_cost)
    for i,t in enumerate(v['scores']):
        check(all(sum(g['paths'][i][k] for g in v['groups'])==x for k,x in t.items()))
    # Reconstruct R13's 55 expressions over A<=B. A class with no consistent member is not agreement.
    from operator import lt,le,eq,gt,ge,ne
    def values(x):
        a,b,c=x
        old=a<=b
        tests=[op(u,v) for u,v in [(a,b),(a,c),(b,c)] for op in (lt,le,eq,gt,ge,ne)]
        return [old]+tests+[old and t for t in tests]+[old or t for t in tests]
    for root,nrows in [(STORE/'dev-01',2),(d,15)]:
        candidates=[]
        for j in range(nrows):
            points=read(root/f'base{j}.json')['prefix']
            fits={h for h in range(55) if all(values(x)[h]==r[0] for x,r in points)}
            candidates.append(len(fits))
            for trial in rows(root/'paths.jsonl')[4*j:4*j+4]:
                for step in trial['trail']:
                    if 'value' in step:
                        check(all(values(step['output'][2:])[h]==1 for h in fits))
        print('compatible R13 indices (count)',root.name,candidates)
    # Descriptive, not an extra online run. Keep only the first attempt and any required repeat.
    paths=rows(d/'paths.jsonl')
    for mode in (1,2,3):
        count=cost=0
        cases=[]
        for j,g in enumerate(v['groups']):
            trail=paths[4*j+mode]['trail']
            cost+=1
            if trail[0]['value']==0:
                cost+=1
                check(trail[1]['output'][1]==2 and trail[1]['output'][2:]==trail[0]['output'][2:])
                if trail[1]['value']==0:
                    count+=1
                    cases.append(g['group'])
        print('prefix only',mode,cases,cost,20*count-cost)
    print('undefined at maximum', [g['group'] for g in v['groups']
                if read(d/('decode'+str(g['group'])+'.json'))[255] is None])
    calls=rows(d/'calls.jsonl')
    for role in ('challenge','e1'):
        rr=[t for t in calls if t['role']==role]
        print(role,len(rr),sum(json.loads(base64.b64decode(t['raw'][0]['stdout64']))['stats']['steps']
            for t in rr),round(sum(t['duration'] for t in rr),5))
    print('external checks',len(rows(d/'iconv.jsonl')))
    print('CPU read-only',time.process_time()-start)
if __name__=='__main__':
    main()
