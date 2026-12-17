"""Offline, read-only review of the three original L0a logs. No solver or CCL invocation."""
from collections import Counter,defaultdict
from pathlib import Path
from hashlib import sha256
import json
import gzip

ROOT=Path(__file__).resolve().parents[3]
BASE=ROOT/'docs/evidence/l0a'
def read(p): return json.loads(p.read_bytes())
def rows(folder,name):
    with gzip.open(folder/(name+'.jsonl.gz')) as f: return list(map(json.loads,f))


def summarize():
    first,main,tail=[BASE/f'public-0{i}' for i in (1,2,3)]
    jobs=[]
    for path in (first,main,tail):
        hashes=read(path/'manifest.json')
        assert hashes=={f.name:sha256(f.read_bytes()).hexdigest() for f in path.iterdir() if f.name!='manifest.json'}
        job=read(path/'ledger.json')['job']
        job.update(batch=path.name,bytes=sum(f.stat().st_size for f in path.iterdir()))
        jobs.append(job)
    jobs.append(dict(batch='total',peak_commit=max(x['peak_commit'] for x in jobs),
                     **{k:sum(x[k] for x in jobs) for k in ('cpu','wall','bytes')}))
    assert all(jobs[-1][k]<=limit for k,limit in read(first/'identity.json')['limits'].items())
    events=rows(main,'events')
    sets=dict(rows(main,'sets'))
    records={(r['world'],r['name']):r for r in events if r['kind']=='sets'}
    assert len(records)==616 and all(r['forward']==r['matching'] and
        len(sets[r['forward']])==r['count_a']==r['count_b'] for r in records.values())
    partial=[r for r in rows(first,'events') if r['kind']=='sets']
    assert len(partial)==154 and all(records[r['world'],r['name']]==r for r in partial)
    worlds={}
    combined=defaultdict(Counter)
    leaked=Counter()
    # Post hoc exposure check. Use the published template order, not the true key.
    # This audit has access to the whole ordered question list, unlike the two solvers.
    public='000 011 101 110 001 010 100 111 000 011 110 101 001 010 100 111'.split()
    for row in events:
        if row['kind']!='views': continue
        w=row['world']
        assert row['visible']==row['mirror']
        v=row['visible']
        sizes={}
        def pool(name): return sets[records[w,name]['forward']]
        for k in range(7):
            masks=[i for i in range(64) if i.bit_count()==k]
            sizes[k]=dict(subsets=len(masks),unique_after_reply=sum(
                len(pool('points+fixed/'+str(i)))==1 for i in masks if i))
        pts=pool('points/63')
        assert len(pts)==2 and pool('equal')==pool('withdraw')==pool('withdraw_source')==pts
        assert pool('reply')==pool('independent')==pool('corrected')==[row['hidden_code']]
        assert len(pool('wrong'))==1 and row['hidden_code'] not in pool('wrong')
        assert not pool('conflict')
        splits=[[len(pool('question/'+str(i)+'/'+op)) for op in ('READ','INSPECT')] for i in range(6)]
        assert splits==[[1,1]]*6
        verdict=next(t for t in events if t['kind']=='word_verdict' and t['world']==w)
        worlds[w]={k:verdict[k] for k in ('prefix','after_points','feedback','scores','status')}
        worlds[w].update(subsets=sizes,partitions=splits)
        a=records[w,'reply']['view']['feedback'][0][-1]
        first_pos=v['questions'].index(v['teaching']['rows'][0][:4])
        flip=int(a=='INSPECT')^int(public[first_pos][0])
        examples=[r for r in events if r['kind']=='predictions' and r['world']==w]
        assert len(examples)==len(v['questions'])==16
        for i,r in enumerate(examples):
            assert v['questions'][i]==r['phrase']
            sequence=list(map(int,public[i]))
            leaked['position_attributes']+=int(sequence[1:]==r['target'][1:])
            leaked['position_whole_without_reply']+=int(sequence==r['target'])
            sequence[0]^=flip
            leaked['position_whole_with_one_reply']+=int(sequence==r['target'])
            leaked['cases']+=1
            tally=combined[r['group']]
            tally['items']+=1
            for method,pred in r['outputs'].items(): tally[method]+=int(pred==r['target'])
            assert r['illegal_bag']==r['target'] and r['illegal_forward'] is None
            assert r['fresh_id'] not in v['teaching']['objects']
    roles={}
    for h in ('0101','0110'):
        obs=[t for t in events if t['kind']=='order_sets' and t['truth']==h]
        assert len(obs)==5 and all(z['forward']==z['inverse'] for z in obs)
        items=[r for r in events if r['kind']=='order_item' and r['world']==h]
        assert len(items)==40
        scores=defaultdict(Counter)
        groups=defaultdict(Counter)
        for r in items:
            op,mark,x,y=r['phrase']
            groups[(r['split'],op,mark,*sorted([x,y]))][tuple(r['gold'])]+=1
            for label in [op,r['split'],'all']:
                tally=scores[label]
                tally['items']+=1
                for method,pred in r['predictions'].items(): tally[method]+=int(pred==r['gold'])
                if op=='difference':
                    tally['first_sign']+=int(r['predictions']['first'][2]==r['gold'][2])
        roles[h]=dict(bag_max=sum(max(vals.values()) for vals in groups.values()),scores=scores,
                      sizes={z['stage']:[len(z['forward']),len(z['shared'])] for z in obs})
    checks=[r for r in events+rows(tail,'events') if r['kind']=='boundary']
    expected=['deny','deny','deny','deny','simulate','commit']
    assert len(checks)==len(expected)
    details=[]
    for r,goal in zip(checks,expected):
        t=r['trace']
        changed=t['before']!=t['after']
        assert changed==(goal=='commit')==bool(t['receipts'])
        if goal=='simulate': assert t['branch']['state']!=t['before'] and t['simulated']
        details.append(dict(case=r['case'],expected=goal,decision=t['decision']['mode'],
                            controller=r['control']['mode'],changed=changed,calls=len(t['ccl'])))
    failures=[d['case'] for d in details if d['decision']!=d['expected']]
    assert failures==['fake_request']
    return dict(decision='NO_L0B',jobs=jobs,partial_checked=len(partial),lexical_checks=len(records),
                distinct_sets=len(sets),worlds=worlds,baselines=combined,ordered=roles,
                posthoc_order_exposure=leaked,permission=details,mismatches=failures)


if __name__=='__main__':
    if not __debug__: raise SystemExit('assertions required')
    print(json.dumps(summarize(),indent=2,sort_keys=True,ensure_ascii=False))
