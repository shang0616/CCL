"""Read-only R4 diagnostics, after scoring. No new outcomes or policy calls."""
from pathlib import Path
from hashlib import sha256
from collections import Counter
from statistics import mean
import sys,json

ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence/sharing'
D=STORE/'public-01'
def read(f):
    return json.loads(f.read_bytes())

def digest(p):
    return sha256(p.read_bytes()).hexdigest()

def tables():
    assert digest(D/'seal.json')=='313741a9f26b7eb765aba79b9c0f06be19b5e58ff5942bf9b7008b7b927fd635'
    total=Counter()
    peak=0
    sizes=0
    for folder in STORE.iterdir():
        seal=folder/'seal.json'
        files=[p for p in folder.rglob('*') if p.is_file()]
        assert read(seal)=={p.relative_to(folder).as_posix():digest(p) for p in files if p!=seal}
        costs=read(folder/'end.json')
        assert costs['status']=='ok'
        total.update({k:costs[k] for k in ['cpu','wall','calls']})
        peak=max(peak,costs['peak_commit'])
        sizes+=sum(p.stat().st_size for p in files)
    for name in ('score.json','dependencies.json'):
        assert digest(D/name)==digest(STORE/'verify-01'/name)
    print('budget',dict(total),peak,sizes)
    s=read(D/'score.json')
    plans={item['key']:item for item in map(json.loads,(D/'plans.jsonl').read_bytes().splitlines())}
    records=list(map(json.loads,(D/'calls.jsonl').read_bytes().splitlines()))
    by_role=Counter()
    for row in records:
        by_role[row['role']]+=1
    print('roles',dict(by_role))
    for kind,(h,m) in read(D/'model.json').items():
        # Recover the donor audit bank from the CCL wire. Count independent sources separately.
        frame=records[plans[kind+'-0/cold']['call']-1]['raw'][0]['input']
        assert frame[:3]==[2,h,m]
        data=[frame[i:i+3] for i in range(6,174,3)]
        match=[(x,int(((x>>(h-2))&1)==y)) for g,x,y in data]
        def rate(items):
            return (1+sum(items))/(2+len(items))
        def subset(key):
            return [v for x,v in match if x&m==key]
        err=[]
        cells=Counter()
        stat=Counter()
        for i in range(8):
            w=kind+'-'+str(i)
            source=read(D/(w+'.json'))
            cold=plans[w+'/cold']['rows']
            first=plans[w+'/first']['rows']
            final=plans[w+'/four']['rows']
            for j,(cost,z,row) in enumerate(zip(source['loss'],source['rows'][4:],cold)):
                key=z[2]&m
                truth=int(row[0]==z[3])
                right=subset(key)
                wrong=subset(m-key)
                assert [sum(right),len(right)-sum(right)]==row[1:3]
                prob=[rate([v for x,v in match]),rate(right),rate(wrong),
                      rate([v for x,v in match if x==z[2]])]
                err.append([(p-truth)**2 for p in prob])
                cells[key,truth]+=1
                stat['wrong_no_support']+=not wrong
                stat['same_output']+=row[12]==row[14]
                stat['different_rate']+=prob[1]!=prob[2]
                stat['first_half']+=first[j][5]==1
                stat['first_live_diff']+=first[j][12]!=first[j][13]
                stat['recovered_weight']+=first[j][5]==1 and final[j][5]==2
                if row[12]<0:
                    stat['lost_points' if truth else 'saved_points']+=4 if truth else cost
        print(kind,'MSE domain/selected/wrong/exact',*[round(mean(v),6) for v in zip(*err)],dict(stat))
        for key in sorted({x for x,b in cells}):
            values=subset(key)
            print(key,'old correct,total,source count',sum(values),len(values),
                  len({i//7 for i,(x,v) in enumerate(match) if x&m==key}),
                  'new correct,total',cells[key,1],cells[key,0]+cells[key,1],
                  'opposite correct,total',sum(subset(m-key)),len(subset(m-key)))
    for stage in ['cold','warm','shift']:
        per=s['results'][stage]['per_source']
        diffs=[z['exact'][-1]-z['direct'][-1] for z in per.values()]
        print(stage,'exact vs direct',sum(diffs),sum(v>0 for v in diffs),diffs.count(0),sum(v<0 for v in diffs))
    print('unchanged score / dependencies',digest(D/'score.json'),digest(D/'dependencies.json'))

if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('assertions required')
    sys.path.append(str(ROOT/'experiments/e1/v1'))
    from meter import Meter
    job=Meter()
    tables()
    print('offline reader',job.sample())
