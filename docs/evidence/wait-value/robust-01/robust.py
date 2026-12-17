"""Post hoc sensitivity only. Read sealed choices, never draw or query a new world."""
from pathlib import Path
import sys,traceback,time,shutil
sys.path.insert(0,str(Path(__file__).parent/'v1'))
from lab import STORE,get,put,rows,check_seal,hashes,size,require,Meter
from collections import Counter,defaultdict
from fractions import Fraction as F
from aggregate import fixed_replay

def challenge(out):
    d=STORE/'public-01'
    data=get(d/'score.json')
    envelopes=get(STORE/'analysis-01/envelope.json')
    assert len(data)==1280
    subsets={}
    for s in [0,1]:
        def rank(skip=-1,stress=True):
            v=Counter()
            for z in data:
                if z['strict']==s and z['block']!=skip and (stress or z['label'] not in ['shock','shared']):
                    v[z['method']]+=z['net']
            dp=v.pop('DP')
            top=max(v.values())
            return dict(total=dp,leaders=[m for m in v if v[m]==top],gap=dp-top)
        subsets[s]=dict(full=rank(),omitting_each_block=[rank(b) for b in range(8)],known_model_only=rank(stress=False))
    warm=[]
    for b in range(8):
        obs=get(d/f'warm{b}.json')
        env=get(d/f'{b}-early.json')
        warm.append(dict(block=b,A=obs[1]['age'],B=obs[0]['age'],
            old=env['hidden'][0]['high'],now=env['hidden'][2]['high'],draw=env['hidden'][1]['raw'][0]))
    # Compare strict and optional costs exactly, using path IDs fixed by the protocol.
    effects=Counter()
    diff_by_rule=defaultdict(Counter)
    same=Counter()
    z0={(z['block'],z['label']):z for z in data if not z['strict'] and z['method']=='DP'}
    z1={(z['block'],z['label']):z for z in data if z['strict'] and z['method']=='DP'}
    for (b,f),z in z0.items():
        w=f'{b}-{f}'
        env=get(d/(w+'.json'))
        fee=z1[b,f]['cost']-z['cost']
        value=z['gross']-z1[b,f]['gross']
        effects.update(fee_saved=fee,gross=value,net=fee+value)
        if fee:
            effects['skip_helped' if value>0 else 'skip_hurt' if value<0 else 'skip_equal']+=1
        assert z1[b,f]['slot']==('late' if z['slot']!='now' else 'now')
        for rule in ['0','3','5']:
            delta=z['net']-envelopes[w][rule]['net']
            diff_by_rule[rule].update(net=delta)
            diff_by_rule[rule]['win' if delta>0 else 'loss' if delta<0 else 'tie']+=1
        if f in ('shared','shock'):
            ref='early' if f=='shared' else 'partial'
            refworld=get(d/f'{b}-{ref}.json')
            assert env['public']==refworld['public'] and env['offer']==refworld['offer']
            assert z['slot']==z0[b,ref]['slot']
            same[f+'_pay_match']+=1
            same[f+'_gross_change']+=int(z['gross']!=z0[b,ref]['gross'])
            same[f+'_arm_change']+=int(z['arm2']!=z0[b,ref]['arm2'])
            same[f+'_changed_exogenous']+=int([a['due'] for a in env['hidden']]!=[a['due'] for a in refworld['hidden']])
        if f=='early':
            base=envelopes[w]['0']
            same['early_first_changed']+=int(z['arm1']!=base['arms'][0])
            same['new_opportunity']+=int(not warm[b]['old'] and warm[b]['now'])
            same['switched_from_A_to_stronger_B']+=int(not warm[b]['old'] and warm[b]['now'] and
                            base['arms'][0]==0 and z['arm1']==1)
    assert sum(x['A'] for x in warm)==0
    # Same primary executor after choosing the same slot.
    for z in data:
        if z['method'] not in ('nativeKG','decay','decay_fail'):
            w=f"{z['block']}-{z['label']}"
            ref=envelopes[w][{'now':'3','late':'5'}.get(z['slot'],'0')]
            assert z['net']==ref['net'] and [z['arm1'],z['arm2']]==ref['arms']
    put(out/'sensitivity.json',dict(leave_one_out=subsets,warm=warm,probability_A_all_success=str(F(3,5)**8),
                budget_vs_strict=effects,common_vs_always=diff_by_rule,paired=same))
    import subprocess
    view=Path(__file__).parent/'view.py'
    for b in range(8):
        if warm[b]['old']==0 and warm[b]['now']==1 and z0[b,'early']['arm1']==1 and envelopes[f'{b}-early']['0']['arms'][0]==0:
            with (out/'discovery.txt').open('xb') as f:
                subprocess.run([sys.executable,'-B','-X','utf8',str(view),f'{b}-early','0'],
                                check=True,stdout=f,stderr=subprocess.STDOUT,timeout=8)
            break
    for z in z0.values():
        if z['slot']=='late' and z['label']=='natural':
            with (out/'conditional.txt').open('xb') as f:
                subprocess.run([sys.executable,'-B','-X','utf8',str(view),str(z['block'])+'-natural','0'],
                                 check=True,stdout=f,stderr=subprocess.STDOUT,timeout=8)
            break

def main():
    job=Meter()
    budgets=[]
    for folder in STORE.iterdir():
        check_seal(folder)
        budgets.append(get(folder/'end.json'))
    require(not sys.flags.optimize and sum(v['cpu'] for v in budgets)<850 and
            sum(v['wall'] for v in budgets)<1720 and size(STORE)<56*2**20,'budget')
    d=STORE/'robust-01'
    d.mkdir()
    status='error'
    try:
        shutil.copyfile(__file__,d/'robust.py')
        challenge(d)
        status='ok'
    except BaseException:
        (d/'failure.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
    finally:
        end=dict(**job.sample(),calls=0,status=status,finish=time.time())
        put(d/'end.json',end)
        put(d/'seal.json',hashes(d))
        print(end)
if __name__=='__main__':
    main()
