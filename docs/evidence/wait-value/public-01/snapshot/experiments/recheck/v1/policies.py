"""Online host baselines. Only the caller's own receipts, no world handle."""
from math import log,sqrt
NAMES='full recent short decay period fail2 random cusum ucb greedy KG'.split()

def baseline(name,h,q,first=-1):
    t=q['t']
    live=[e for e in h if not e['revoked']]
    samples=[[(e['t'],int(e['age']==0)) for e in live if e['arm']==a] for a in range(2)]
    rate=[]
    for seq in samples:
        take=seq[-1:] if name=='recent' else seq[-3:] if name=='short' else seq
        weights=[2.0**(tick-t+1) if name=='decay' else 1 for tick,_ in take]
        rate.append((1+sum(w*y for w,(_,y) in zip(weights,take)))/(2+sum(weights)))
    if name=='greedy':
        for a in range(2):
            x=500
            by=dict(samples[a])
            for u in range(1,t+1):
                x=100+8*x//10
                if u in by:
                    x=3000*x//(1000+2*x) if by[u] else 1000*x//(3000-2*x)
            rate[a]=(500+x)/2000
    best=int(rate[1]>rate[0])
    alarm=0
    if name=='ucb':
        index=[sum(v for _,v in seq)/len(seq)+sqrt(2*log(len(live))/len(seq)) if seq else 10
               for seq in samples]
        best=int(index[1]>index[0])
    if name in ('fail2','cusum'):
        best=int(sum(y for u,y in samples[1] if u<=6)>sum(y for u,y in samples[0] if u<=6))
        acc=0
        for e in live:
            if e['t']<=6 or e['extra'] or e['arm']!=best:
                continue
            alarm=0
            acc=acc+1 if e['age'] else max(0,acc-1) if name=='cusum' else 0
            if acc>=(3 if name=='cusum' else 2):
                best=1-best
                alarm=int(e['t']==t)
                acc=0
        # Last optional verification checks whether to keep a proposed switch.
        if live and live[-1]['extra'] and live[-1]['arm']==best and live[-1]['age']:
            best=int(rate[1]>rate[0])
    explore=(name=='period' and (t-6)%3==0) or (name=='random' and q['coin']==0)
    can=q['left']>0 and q['H']>0 and q['mask']==3
    if first<0:
        if explore and not can:
            best=1-best
        arm=best if q['mask']&(1<<best) else 1-best
    else:
        arm=1-first if can and (alarm or explore) else -1
    return dict(arm=arm,rate=rate,alarm=alarm)
