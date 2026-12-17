"""Offline falsification checks. Only sealed data, no world calls, no policy invocation."""
import sys, json, traceback, time, shutil
from pathlib import Path
from collections import Counter,defaultdict
sys.path.insert(0,str(Path(__file__).parent/'v1'))
from lab import STORE, Meter, check_seal, size, get, rows, put, hashes, digest, require

def check(out):
    d=STORE/'public-01'
    analysis=STORE/'analysis-01'
    orig=get(STORE/'pre-01'/'exact.json')
    fix=get(STORE/'pre-02'/'exact.json')
    assert orig.pop('oracle_expected')==135 and fix.pop('oracle_expected')==150 and orig==fix
    primary=rows(d/'rounds.jsonl')
    labels=get(d/'state.json')
    effects=get(analysis/'effects.json')
    index={r['key']:r for r in primary}
    blocks=defaultdict(list)
    by_path=defaultdict(int)
    leaderboard=defaultdict(Counter)
    aggregate=Counter()
    test=Counter()
    for r,x in zip(primary,labels):
        assert r['key']==x['key']
        world,mode,buy,t=x['key'].split('/')
        b,f=world.split('-')
        rwd=r['q']['V']*int(r['primary']['proof']['answer'] is not None)
        probe_cost=r['q']['fee'] if r['extra'] else 0
        assert x['net']==rwd-5-probe_cost
        by_path[(world,mode,buy)]+=x['net']
        leaderboard[(mode,buy)].update(net=x['net'],answer=x['ok'],cost=probe_cost+5)
        if mode!='KG': continue
        v=r['choice']
        y=v['strong']
        naive=(y[1]>y[0]) if r['q']['mask']==3 else r['q']['mask']-1
        aggregate['immediate_diff_'+buy]+=int(v['arm']!=naive)
        if buy=='0':
            assert index[f'{world}/greedy/0/{t}']['choice']['arm']==v['arm']
            continue
        if r['extra']:
            aggregate['after_unknown' if r['primary']['age'] else 'after_hit']+=1
        if not r['extra'] and r['q']['mask']==3 and r['q']['left'] and r['q']['H']:
            aggregate['legal_declined']+=1
        if v['arm']==x['law'] or x['p'][0]==x['p'][1]:
            aggregate['lawful_high']+=1
        if f=='stable':
            test['stable_purchases']+=int(bool(r['extra']))
        # A-only visible metadata and public warm orientation cannot distinguish paired families.
        data=get(d/(world+'.json'))
        p=data['public'][int(t)-1]
        blocks[(b,t)].append([p,data['old']])
        high=max(x['p'][z] for z in range(2) if p['mask']&(1<<z))
        for label,arm in [('position',p['order'][0]),('id',p['item']%2),('time',int(t)%2),
                          ('warm',data['old']),('fee',int(p['fee']==18))]:
            arm=arm if p['mask']==3 else p['mask']-1
            test[label+'_suboptimal']+=int(x['p'][arm]<high)
            test[label+'_ok']+=int(x['available'][arm]['v']==int(t))
    for items in blocks.values():
        assert len(items)==6 and all(p==items[0] for p in items)
    leaders=get(analysis/'totals.json')
    for key,group in leaderboard.items():
        assert all(leaders['/'.join(key)][k]==v for k,v in group.items())
    worlds=sorted(get(d/'worlds.json'))
    profits={w:by_path[w,'KG','1']-by_path[w,'KG','0'] for w in worlds}
    cause=Counter()
    for item in effects:
        name=item['key'].split('/')[0]
        diff=item['actual_ok']-item['shadow_ok']
        cause['improve' if diff>0 else 'hurt' if diff<0 else 'same']+=1
        cause['changed_equal']+=int(diff==0 and item['changed'])
        cause['on_no_net_gain']+=int(profits[name]<=0)
    assert len(effects)==20
    put(out/'cross.json',dict(by_world=profits,kg=aggregate,drop=cause,blind=test,
        matched_views=len(blocks),preflight_except_constant='identical',
        public_identity=digest((d/'seal.json').read_bytes())))
    for k in ('public-01','dev-01'):
        f=STORE/k
        for path,value in get(f/'start.json')['files'].items():
            if not path.endswith('.exe'):
                assert digest((f/'snapshot'/path).read_bytes())==value

def main():
    job=Meter()
    summaries=[]
    for d in STORE.iterdir():
        check_seal(d)
        summaries.append(get(d/'end.json'))
    require(sum(x['cpu'] for x in summaries)<865 and sum(x['wall'] for x in summaries)<1760
            and size(STORE)<55*2**20 and not sys.flags.optimize,'limits')
    out=STORE/'challenge-01'
    out.mkdir()
    status='error'
    try:
        shutil.copyfile(__file__,out/'challenge.py')
        check(out)
        status='ok'
    except BaseException:
        (out/'failure.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
    finally:
        result=dict(**job.sample(),status=status,calls=0,finish=time.time())
        put(out/'end.json',result)
        put(out/'seal.json',hashes(out))
        print(result)
if __name__=='__main__':
    main()
