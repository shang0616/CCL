"""Only reads reconstructed records after all decisions. Scores by mirror pair."""
from run import rows,get,put
from collections import Counter,defaultdict

def probe_review(a):
    d = a.d
    probes = rows(d/'probes.jsonl')
    assert len(probes)==22
    for x in probes:
        a.choice(x['key'],x['choice'],x['request'],x['history'])
        if 'event' in x:
            assert x['event']['arm']==x['choice']['arm']
            a.fact(x['key'],x['request'],x['event'],x['proof'])
    for x in rows(d/'exceptions.jsonl'):
        a.fact(x['key'],x['request'],x['event'],x['proof'])
        if 'withdrawn' in x:
            a.fact(x['key']+'/withdraw',x['request'],x['event'],x['withdrawn'],True)
    denied = get(d/'denials.json')
    assert len(denied)==13
    assert [bool(r['ticket']) for r in denied[:9]]==[False,False,False,True]+[False]*5
    assert all(x['rejected'] for x in denied[9:])
    from audit import rebuild
    change = get(d/'change-clock.json')
    hist = []
    arms = []
    for j,x in enumerate(rows(d/'change.jsonl')):
        q = x['request']
        assert x['event']['arm']==j%2
        assert x['event']['receipt']==rebuild(change,q,j%2)
        a.fact(x['key'],q,x['event'],x['proof'])
        hist.append(x['event'])
        a.choice(x['key'],x['update'],q,hist,role='update')
        arms.append(x['update']['arm'])
    assert len(arms)==20
    return dict(probes=len(probes),permissions=len(denied),post_change=arms[8:],
                first_B_after=next((i+1 for i,x in enumerate(arms[8:]) if x),None))

def summary(state,dev):
    pairs = defaultdict(list)
    for x in state:
        pairs[int(x['world'][1])].append(x)
    scores = []
    shortcut = {}
    for k,group in pairs.items():
        n = len(group)//2
        assert n==(2 if dev else 8)
        if k!=5:
            for x,y in zip(group[:n],group[n:]):
                assert x['public']==y['public'] and x['high']!=y['high']
                for name in ['A','B','load','reverse','uniform','time','first','schedule','parity','metadata']:
                    assert x['offline'][name]==y['offline'][name]
            shortcut[k] = {name:sum(x['offline'][name]==x['high'] for x in group)
                         for name in group[0]['offline']}
        counts = Counter()
        for x in group:
            counts.update(x['points'])
        scores.append(dict(pair=k,n=len(group),wins=counts))
    main = [x for x in state if int(x['world'][1])<4]
    totals = {m:sum(x['points'][m] for x in main) for m in main[0]['points']}
    hits = {m:sum(x['arms'][m]==x['high'] for x in main) for m in main[0]['arms']}
    high = {m:sum(x['offline'][m]==x['high'] for x in main) for m in main[0]['offline']}
    result = dict(n=len(main),scores=scores,primary=totals,high=hits,offline_high=high,
                  pair_high=shortcut,patterns=Counter(''.join(map(str,x['ok'])) for x in main),
                  stale_equal=sum(x['truth']==x['available'][x['arms']['conditional']]['value']
                            and not x['points']['conditional'] for x in main))
    if not dev:
        assert len(main)==64 and len(state)==96 and len(scores)==6
        def gate(m):
            win = totals[m]
            positives = sum(r['wins'][m]>r['wins']['global'] for r in scores[:4])
            return dict(global_gain=win-totals['global'],empty_gain=win-totals['empty'],
                        wrong_gain=win-totals['wrong'],positive_pairs=positives,
                        meets=win-totals['global']>=7 and win-totals['empty']>=7 and
                        win>totals['wrong'] and positives>=3)
        result['gates']={m:gate(m) for m in ['conditional','law','union']}
        result['reject_default']=scores[4]['wins']['global']-scores[4]['wins']['conditional']>2
        result['best_constant']=max(totals['A'],totals['B'])
    return result
