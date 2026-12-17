"""After-the-fact accounting. Does not call either world or policy."""
from lab import rows, get, put, packed, digest, check_seal, append, require, ROOT
from verify import METHODS,weights,receipt
from exact import LAYOUTS,policy_table
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import groupby,product
import csv,sys,json,gzip,subprocess,shutil
from pathlib import Path

def fixed_replay(data,history,slot):
    # Ex post time-of-purchase envelope holding the primary executor fixed.
    m,u,v,r=data['offer']
    events=history[:]
    z=0
    arms=[]
    for t in range(3,7):
        if t in (3,5):
            if slot!=t: continue
            arm=1
        else:
            a,b=weights(events,t,r)
            mask=data['public'][t-1]['mask']
            arm=int(mask==2 or (mask==3 and 3*b>5*a))
            arms.append(arm)
        age=t-receipt(data,t,arm)['v']
        events.append(dict(arm=arm,t=t,age=age))
        if t in (4,6):
            z+=(u if t==4 else v)*(1-age)
    return dict(net=z-10-8*int(slot>0),arms=arms)

def export(path,arr):
    with path.open('w',encoding='utf-8-sig',newline='') as file:
        out=csv.DictWriter(file,fieldnames=list(arr[0]))
        out.writeheader()
        out.writerows(arr)

def summarize(d,o):
    check_seal(d)
    previous=get(o.parent/'pre-01'/'previous.json')
    score=get(d/'score.json')
    details=rows(d/'rounds.jsonl')
    assert len(details)==4*len(score)==5120
    names=['now','late','wait_skip','stop']
    total=defaultdict(Counter)
    by={}
    proof={}
    example=[]
    for j,y in enumerate(score):
        b,f,m,s=[y[k] for k in ('block','label','method','strict')]
        w=f'{b}-{f}'
        seq=details[4*j:4*j+4]
        assert seq[0]['key']==f'{w}/{s}/{m}/3'
        fees=sum(x['event']['price'] for x in seq if x['event'])
        gross=sum((x['event']['proof']['answer'] is not None)*x['q'][k] for k,x in zip(('v1','v2'),seq[1::2]))
        assert y['net']==gross-fees and fees in ([18] if s else [10,18])
        by[b,f,m,s]=y
        total[m,s].update(hits=y['hits'],cost=fees,gross=gross,net=y['net'],
                        queries=2+int(fees==18),wall=y['wall'],choice=sum(x['decision']['wall'] for x in seq))
        total[m,s][y['slot']]+=1
        if w not in proof:
            env=get(d/(w+'.json'))
            proof[w]={str(t):fixed_replay(env,get(d/f'warm{b}.json'),t) for t in (0,3,5)}
        if m in METHODS[:9]:
            path=proof[w][{'now':'3','late':'5'}.get(y['slot'],'0')]
            assert path==dict(net=y['net'],arms=[y['arm1'],y['arm2']])
        if m=='DP':
            early,one,late,two=seq
            def values(a):
                return [float(F(v,a['decision']['scale'])) for v in a['decision']['values']]
            n,wait,stop=values(early)
            ln,_,ls=values(late)
            example.append(dict(block=b,world=w,strict=s,armA_warm=y['warmA'],armB_warm=y['warmB'],
                early=n,wait=wait,stop=stop,slot=y['slot'],first=y['arm1'],
                normal_hit=1-one['event']['age'],late_value=ln,skip_value=ls,last=y['arm2'],
                final_hit=1-two['event']['age'],net=y['net'],first_call=early['decision']['call']))
    export(o/'decisions.csv',example)
    export(o/'paths.csv',score)
    put(o/'envelope.json',proof)
    gates={}
    tab=[]
    per=[]
    for s in (1,0):
        group=METHODS[:8] if s else METHODS
        best=max(total[m,s]['net'] for m in group if m!='DP')
        rivals=[m for m in group if m!='DP' and total[m,s]['net']==best]
        def margin(m,f,b):
            return by[b,f,'DP',s]['net']-by[b,f,m,s]['net']
        diff={m:[sum(margin(m,f,b) for f in LAYOUTS) for b in range(8)] for m in rivals}
        cap=sum(max(v['net'] for k,v in opt.items() if not s or k!='0') for opt in proof.values())
        gates[s]=dict(rivals=diff,maximum_fixed_executor=cap,
                    pass_gate=total['DP',s]['net']>best and all(sum(x>0 for x in v)>=6 for v in diff.values()))
        for m in group:
            x=total[m,s]
            tab.append(dict(strict=s,method=m,**{k:x[k] for k in names},hits=x['hits'],unknown=128-x['hits'],
                   queries=x['queries'],cost=x['cost'],gross=x['gross'],net=x['net'],after_warm=x['net']-640,
                   wall=round(x['wall'],6),decisions_s=round(x['choice'],6)))
            for f in LAYOUTS:
                subset=[by[b,f,m,s] for b in range(8)]
                per.append(dict(strict=s,method=m,label=f,**{k:sum(y['slot']==k for y in subset) for k in names},
                   hits=sum(y['hits'] for y in subset),cost=sum(y['cost'] for y in subset),
                   net=sum(y['net'] for y in subset),dp_minus=sum(margin(m,f,b) for b in range(8))))
    export(o/'totals.csv',tab)
    export(o/'families.csv',per)
    put(o/'gate.json',gates)
    challenge=Counter()
    for j in example:
        if j['strict']: continue
        w=j['world']
        if j['armA_warm']:
            challenge['success_prefix']+=1
            challenge['now_after_success']+=int(j['slot']=='now')
        if j['world'].endswith(('-early','-shared')):
            data=get(d/(w+'.json'))
            # A was timely. Compare immediate B identification and first action when withholding.
            if j['armA_warm'] and data['hidden'][2]['high']:
                challenge['opportunities']+=1
                challenge['switch_to_b']+=int(proof[w]['0']['arms'][0]==0 and j['first']==1)
                challenge['uses_b']+=j['first']
        if j['slot']=='late':
            challenge['late_changes_final']+=int(j['last']!=proof[w]['0']['arms'][1])
        mask,v1,v2,r=LAYOUTS[w.split('-')[1]]
        schedule=3 if mask==3 and v1>v2 else 5
        challenge['posthoc_calendar_agrees']+=int(by[j['block'],w.split('-')[1],'DP',1]['slot']==('now' if schedule==3 else 'late'))
        challenge['posthoc_calendar_net']+=proof[w][str(schedule)]['net']
        challenge['hypothetical_never_buy_net']+=proof[w]['0']['net']
    put(o/'challenge.json',challenge)

    # Negative control for the warm record: keep the A success, change legal evidence about B.
    # Check which DP proposals depend on a historical feedback for each offered schedule.
    sensitivity=[]
    for f,offer in LAYOUTS.items():
        for b in range(8):
            w=f'{b}-{f}'
            data=get(d/(w+'.json'))
            base=get(d/f'warm{b}.json')
            alt=[dict(base[0],age=1-base[0]['age']),base[1]]
            def act(h):
                p=policy_table(1-h[0]['age'],offer)
                later=max(v for k,v in p.items() if k!='now')
                return 'now' if p['now']>later else ('wait' if later>p['00'] else 'stop')
            orig=by[b,f,'DP',0]
            tag='wait' if orig['slot'] in ('late','wait_skip') else orig['slot']
            assert act(base)==tag
            sensitivity.append(dict(world=w,history=tag,changed_B=act(alt),
                 first_without_B_probe=proof[w]['0']['arms'][0],
                 actual_first=orig['arm1'],early_probe_hit=int(data['hidden'][2]['due'][1]==3),
                 actual_net=orig['net'],without_net=proof[w]['0']['net']))
    export(o/'sensitivity.csv',sensitivity)
    with gzip.open(o/'calls.jsonl.gz','wb') as file:
        n=0
        for batch in sorted(d.parent.iterdir()):
            if (batch/'calls.jsonl').is_file():
                for row in rows(batch/'calls.jsonl'):
                    file.write(packed(dict(batch=batch.name,**row))+b'\n')
                    n+=1
    with gzip.open(o/'calls.jsonl.gz','rb') as file:
        assert sum(1 for _ in file)==n==get(o/'start.json')['prior']['calls']
    src=Path(__file__).resolve().parent.parent/'view.py'
    shutil.copyfile(src,o/'view.py')
    with (o/'demo.txt').open('xb') as handle:
        subprocess.run([sys.executable,'-B','-X','utf8',str(src)],stdout=handle,
                     stderr=subprocess.STDOUT,check=True,timeout=12)
