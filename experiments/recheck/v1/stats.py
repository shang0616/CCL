"""Offline aggregation, including isolated one-feedback deletion probes after scoring."""
from collections import defaultdict,Counter
from itertools import groupby
import gzip,json,csv
from lab import rows,get,put,packed,check_seal,digest,Session
from judge import METHODS,FAMILIES,stats,reference,h
from live import kg

def statline(s,world,name,paid,seq,out,proofs):
    block,f=world.split('-')
    old=int(block)%2
    hidden=seq[0][1]['onset']
    hist=get(s.dir.parent/'public-01'/f'warm{old}.json')
    headscore=Counter()
    signals=[]
    switches=[]
    clues=[]
    pending=None
    active=[]
    for i,(r,l) in enumerate(seq):
        q=r['q']
        t=q['t']
        v=q['V']
        arm=l['arm']
        x=r['choice']
        prior=(500+x['strong'][old])/2000 if name=='KG' else x['rate'][old]
        available=[z for z in range(2) if q['mask']&(1<<z)]
        p=l['p']
        best=l['law']
        mistakes=p[best]-p[arm]
        fee=l['price']
        elapsed=r['choice']['wall']+(r['probe']['wall'] if paid else 0)
        headscore.update(answer=l['ok'],unknown=1-l['ok'],missed=l['union']-l['ok'],
            regret100=mistakes*v,bad=int(mistakes>0),value=l['ok']*v,queries=1+int(fee>0),
            cost=5+fee,net=l['net'],buys=int(fee>0),cheap=int(fee==3),dear=int(fee==18),
            stable_buys=int(fee>0 and f=='stable'),decision_s=elapsed)
        if f!='stable' and t>=hidden:
            headscore.update(post_bad=int(mistakes>0),post_regret100=mistakes*v,
                             reported_post_failure=int(not l['ok']))
        if name=='KG':
            cold=reference(hist[6:],q)[-1]
            if cold!=arm:
                headscore.update(warm_changed=1,warm_loss100=v*max(0,p[cold]-p[arm]),
                                 warm_gain100=v*max(0,p[arm]-p[cold]))
            if pending:
                # Hold the spent credit constant. Remove only the observation, never re-query.
                shorter=hist[:-1]
                outkey='drop/'+r['key']
                shadow=kg(s,outkey,shorter,q)
                assert [shadow['refs'],*shadow['strong'],*shadow['outcomes'],*shadow['info'],
                     *shadow['score'],shadow['arm']]==reference(shorter,q)
                influence=arm!=shadow['arm']
                headscore.update(no_switch=int(not influence),switch=int(influence))
                pending.update(next_key=r['key'],without=shadow,with_feedback=x,
                    changed=influence,actual_ok=l['ok'],shadow_ok=int(l['available'][shadow['arm']]['v']==t),
                    next_q=q,actual_primary=r['primary'])
                proofs.append(pending)
                pending=None
        # Compare the next action at equal credit for all rules, using the same recorded prefix.
        if name!='KG' and hist[-1]['extra']:
            from judge import base
            absent=base(name,hist[:-1],q,-1)[0]
            headscore.update(no_switch=int(absent==arm),switch=int(absent!=arm))
        if name=='KG' and fee:
            pending=dict(key=r['key'],q=q,history=hist[:],choice=x,primary=r['primary'],
                         decision=r['probe'],result=r['extra'],head=r['head'])
        hist.append(r['primary'])
        if fee: hist.append(r['extra'])
        # For all rules report signed reliability crossings. CUSUM's internal alarm is distinct.
        if name in ('KG','greedy'):
            after=(500+stats(hist,t)[old])/2000
        else:
            z=[e for e in hist if e['arm']==old]
            if name in ('recent','short'): z=z[-(1 if name=='recent' else 3):]
            w=[2**(e['t']-t) if name=='decay' else 1 for e in z]
            after=(1+sum(j for j,e in zip(w,z) if e['age']==0))/(2+sum(w))
        if prior>=.5 and after<.5:
            signals.append(t)
            if f=='stable' or t<hidden: headscore['false_alarm']+=1
        valid=p[1-old]>p[old]
        # state ledger shows pre-forced choice, real legal arm and an offline truth comparison
        if valid:
            if not active: start=t
            active.append(t)
            if arm==1-old and len(available)==2: switches.append(t)
            sub=[[e['age'] for e in hist if e['arm']==a and e['t']>=max(start,t-2)] for a in (old,1-old)]
            if all(sub) and sum(sub[0])*len(sub[1])>sum(sub[1])*len(sub[0]):
                clues.append(t)
        if name=='KG':
            out.append(dict(key=r['key'],prior_old=prior,posterior_old=after,
                signal=t in signals,fresh_contrast=t in clues,truth_shift=valid,arm=arm,
                forecast=(500+x['strong'][arm])/2000,innovation=l['ok']-(500+x['strong'][arm])/2000,
                ok=l['ok'],fee=fee,head=r['head'],supports=[e['proof']['binding'] for e in hist
                    if e['t']<t and not e['revoked']]))
    assert pending is None and headscore['switch']+headscore['no_switch']==headscore['buys']
    alert=next((t-hidden for t in signals if t>=hidden),None) if f!='stable' else None
    clue=min(clues)-active[0] if clues else None
    recovery=next((t-active[0] for t in switches if t+1 in switches),None)
    return dict(block=int(block),family=f,name=name,paid=paid,**headscore,signals=signals,
                alert=alert,clue=clue,recovery=recovery,eligible=bool(active))

def summarize(d,out):
    assert get(d/'review.json')['all_matched']
    s=Session(out,'diagnosis')
    trace=rows(d/'rounds.jsonl')
    state=get(d/'state.json')
    assert len(trace)==len(state)==5280
    attribution,proofs,detail=[],[],[]
    totals=defaultdict(Counter)
    costs=rows(d/'cost.jsonl')
    for j,(k,pairs) in enumerate(groupby(zip(trace,state),lambda pair:pair[0]['key'].rsplit('/',1)[0])):
        w,m,b=k.split('/')
        seq=list(pairs)
        assert len(seq)==10 and all(r['key']==l['key'] for r,l in seq)
        z=statline(s,w,m,int(b),seq,attribution,proofs)
        cc=costs[j]
        assert cc['world']==w and cc['method']==m and cc['paid']==int(b) and cc['queries']==z['queries']
        z.update(wall=cc['wall'],host_cpu=cc['host_cpu'])
        detail.append(z)
        for fld,x in z.items():
            if fld not in ('block','paid','eligible','clue','alert','recovery') and isinstance(x,(float,int)):
                totals[k.rsplit('/',2)[1]+'/'+b][fld]+=x
    assert len(proofs)==get(d/'review.json')['kg_probes']
    assert len(proofs)==s.count
    if proofs:
        calls=rows(out/'calls.jsonl')
        import base64
        for p,c in zip(proofs,calls):
            raw,=c['raw']
            assert raw['exit']==0 and c['id']==p['without']['call']
            assert raw['input'][9:]==[e[k] for e in p['history']+[p['primary']] for k in ['t','arm','age','revoked']]
            lines=json.loads(base64.b64decode(raw['stdout64']))['output']
            assert list(map(int,lines))==reference(p['history']+[p['primary']],p['next_q'])
    put(out/'effects.json',proofs)
    put(out/'attribution.json',attribution)
    put(out/'detail.json',detail)
    put(out/'totals.json',totals)

    with (out/'paths.csv').open('w',encoding='utf-8-sig',newline='') as dst:
        fields=sorted(set.union(*(set(z) for z in detail)))
        tab=csv.DictWriter(dst,fields,restval=0)
        tab.writeheader()
        tab.writerows(detail)
    fair=[k for k in totals if k.endswith('/1') and not k.startswith('KG')]
    top=max(totals[k]['net'] for k in fair)
    competitors=[k.split('/')[0] for k in fair if totals[k]['net']==top]
    def value(m,b,block=None,f=None):
        return sum(z['net'] for z in detail if z['name']==m and z['paid']==b
            and (block==None or z['block']==block) and (f==None or z['family']==f))
    def contrast(name,b):
        return dict(total=value('KG',1)-value(name,b),
             by_block=[value('KG',1,j)-value(name,b,j) for j in range(4)],
             by_family={f:value('KG',1,f=f)-value(name,b,f=f) for f in FAMILIES})
    comp={k:contrast(k,1) for k in competitors}
    comp['no_buy']=contrast('KG',0)
    gate=all(x['total']>0 and sum(j>0 for j in x['by_block'])>=3 for x in comp.values()) and comp['no_buy']['by_family']['stable']>=0
    # Same hidden tape for all readers. Count the opportunity once.
    opp=Counter()
    for r,l in zip(trace,state):
        if '/KG/0/' not in r['key']: continue
        v=r['q']['V']
        a=l['law']
        timely=l['available'][a]['v']==r['q']['t']
        opp.update(law_hits=int(timely),law_net=v*int(timely)-5,
             law_expectation100=v*l['p'][a]-500,union_hits=l['union'],union_net=v*l['union']-5)
    put(out/'gate.json',dict(competitors=comp,meets=gate,opportunity=opp,
        fixed_leaders=[m for m in METHODS if totals[m+'/0']['answer']==max(totals[j+'/0']['answer'] for j in METHODS)]))
    with (out/'families.csv').open('w',encoding='utf-8-sig',newline='') as dst:
        tab=csv.writer(dst)
        tab.writerow(['method','paid','family','hits','unknown','fee','net','buys','silent_next',
            'expected_loss','incorrect_preference','false_crossings','alert_delay','clue_delay','recovered_from'])
        for m in METHODS:
            for b in [0,1]:
                for f in FAMILIES:
                    sample=[z for z in detail if (z['name'],z['paid'],z['family'])==(m,b,f)]
                    def col(k): return sum(z.get(k,0) for z in sample)
                    def delay(k): return ' '.join('-' if z[k]==None else str(z[k]) for z in sample)
                    tab.writerow([m,b,f,col('answer'),col('unknown'),col('cost'),col('net'),col('buys'),col('no_switch'),
                                 col('regret100')/100,col('bad'),col('false_alarm'),delay('alert'),delay('clue'),delay('recovery')])
    with gzip.open(out/'all-calls.jsonl.gz','wb') as dst:
        for path in sorted(d.parent.iterdir()):
            if (path/'calls.jsonl').is_file():
                for call in rows(path/'calls.jsonl'):
                    dst.write(packed(dict(batch=path.name,**call))+b'\n')
    s.checkpoint()

    import subprocess,sys,shutil
    from pathlib import Path
    source=Path(__file__).resolve().parent.parent/'view.py'
    shutil.copyfile(source,out/'view.py')
    with (out/'demo.txt').open('xb') as f:
        subprocess.run([sys.executable,'-B','-X','utf8',str(source)],stdout=f,stderr=subprocess.STDOUT,timeout=10,check=True)
    with gzip.open(out/'all-calls.jsonl.gz','rb') as src:
        assert sum(1 for _ in src)==s.prev['calls']+s.count
    assert h(state)==get(d/'review.json')['states_hash']
    assert len(trace)==len({r['key'] for r in trace})
    assert all(v['buys']==v['no_switch']+v['switch'] for v in totals.values())
    s.checkpoint()
