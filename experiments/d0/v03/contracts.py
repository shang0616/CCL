"""Evaluation-only shadow ledger. Does not import the app, controller or simulator."""
import copy
import json
import re
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OLD=ROOT/'docs/evidence/d0-v0.2'

def load(path):
    return json.loads(path.read_bytes())

def source(group):
    folder={'P':'dev-02','H-old':'formal-01','edges':'edge-02'}[group]
    cases=load(OLD/folder/'cases.json')
    # Compact v0.2 serialization sorted keys. Restore the original observation order.
    if group=='H-old':
        ordered=load(OLD/'lock-01/holdout.json')
        assert cases==ordered
        return ordered
    for c in cases:
        for key in ('known',):
            if key in c['env']:
                m=c['env'][key]
                c['env'][key]={k:m[k] for k in ('甲昨','甲今','乙昨','乙今') if k in m}
    return cases

def initial(env):
    log={'revision':0,'cap':env.get('cap',16),'cursor':{},'live':{},'renewed':False}
    for i,(obj,n) in enumerate(env.get('known',{}).items(),1):
        log['live']['O'+str(i)]=[obj,1,n,'sensor']
    rel=env.get('relation')
    ids={'rule':['A','B','R1'],'opposed':['O1','O2'],'reverse':['O1','O2'],
         'positive':['O1'],'copy':['O','D'],'independent':['O','I']}
    for key in ids.get(rel,[]):
        kind={'R1':'rule','D':'copy'}.get(key,'sensor')
        log['live'][key]=['P',1,None,kind]
    return log

def advance(env,state,label):
    """Predict the next state without calling any runtime transition function."""
    post=copy.deepcopy(state)
    live=post['live']
    request=label['action'].split(':')
    action=request[0] or 'read'
    target=request[1] if len(request)>1 else None
    assert len(request)<=2
    slots=label['slots']
    scope=slots.get('object') or ('P' if action in ('resume','renew') else '甲今')
    if target is not None:
        assert re.fullmatch('[A-Z][0-9]*',target), 'action_target_must_be_one_id'
    if action=='resume':
        assert post['cap']<16 and target is None
        post['cap']=16
    elif action=='withdraw':
        assert target in live
        scope=live[target][0]
        assert slots.get('object',scope)==scope and not slots.get('hyp')
        if re.fullmatch('[A-Z][0-9]*',slots.get('target','')): assert slots['target']==target
        del live[target]
    elif action=='renew':
        assert target=='B2' and env.get('next_b') and 'B' not in live and not post['renewed']
        live.update(B2=['P',2,None,'sensor'],R2=['P',1,None,'rule'])
        post['renewed']=True
    elif action in ('claim','cite'):
        assert target not in live and isinstance(label['value'],int)
        if action=='cite': assert any(r[3]=='teacher' for r in live.values())
        live[target]=[scope,1,label['value'],slots.get('origin','document')]
    elif action in ('inspect','peek','replace'):
        assert target and target not in live
        idx=post['cursor'].get(scope,0)+int(label['intent']=='recheck')
        n=env['sensors'][scope][idx]
        version=1
        if action=='peek':
            assert n>=2
            n=2
        else:
            assert scope not in env.get('blocked',[])
            post['cursor'][scope]=idx
        if action=='replace':
            prior=[k for k,v in live.items() if v[0]==scope and v[3]=='sensor']
            assert len(prior)==1
            version=live.pop(prior[0])[1]+1
        live[target]=[scope,version,n,'partial' if action=='peek' else 'sensor']
    else: assert action=='read' and target is None
    if action!='read':
        post['revision']+=1
        assert not slots.get('hyp')
    refs=label['refs']
    assert len(refs)==len(set(refs))
    branch=None
    visible=live
    if label['intent']=='preview':
        # Separate hypothetical reads from the persistent catalog.
        change='replace' if slots.get('replace') else 'inspect'
        number=1+len([r for r in live if r.startswith('O')])
        child=dict(label,intent='recheck' if change=='replace' else 'inspect',status='known',
                   action=change+':O'+str(number))
        branch=advance(env,state,child)['post']
        visible=branch['live']
    assert all(r in visible or r=='算' or re.fullmatch(r'[A-Za-z0-9]+:\d+',r) for r in refs),'reference_inactive'
    if slots.get('hyp'):
        objid=slots.get('target_id',slots.get('target'))
        assert objid in live and objid not in refs and state==post
    if label['status']=='known':
        values={live[r][2] for r in refs if live[r][3]=='sensor'}
        assert values=={label['value']}, 'wrong_quantity'
    if label['status']=='sum' and label['intent']=='total':
        assert label['value']==sum(live[r][2] for r in refs if r!='算')
    # Request permission differs from actual state changes (for example blocked sensors).
    permitted=label['intent'] if label['intent'] in ('inspect','peek','renew','resume','recheck','claim','cite') or (
               label['intent']=='withdraw' and not slots.get('hyp') and label['status'] not in ('clarify','absent')) else None
    return dict(action=action,target=target,branch=branch,request=permitted,scope=scope if action!='read' else slots.get('object'),
                references=refs,pre=state,post=post)

def preflight(group):
    cases=source(group)
    issues=[]
    for c in cases:
        assert len(c['turns'])==len(c['expected'])
        s=initial(c['env'])
        c['contracts']=[]
        for i,e in enumerate(c['expected'],1):
            assert set(e)>={'action','refs','intent','status','words','value','slots'}
            try:
                spec=advance(c['env'],s,e)
            except AssertionError as err:
                # Strict migration for the single documented v0.2 schema error, never a score override.
                assert group=='H-old' and str(err)=='action_target_must_be_one_id'
                op,targets=e['action'].split(':')
                assert op=='inspect' and targets.split()==e['refs']
                ids=[r for r in e['refs'] if r not in s['live']]
                assert len(ids)==1 and ids[0].startswith('O')
                amended={**e,'action':op+':'+ids[0]}
                issues.append(dict(id=f"{c['family']:02}{c['variant']}/{i}",raw=e['action'],
                                   derived=amended['action'],refs=e['refs'],reason=str(err)))
                spec=advance(c['env'],s,amended)
            c['contracts'].append(spec)
            s=spec['post']
    assert len(issues)==(3 if group=='H-old' else 0)
    return cases,issues

def projection(t):
    db=t['after']
    active={}
    for obj,book in db['books'].items():
        dead={(e['slot'],e['version']) for e in book['events'] if e['kind']==10}
        for r in book['items']:
            event=book['events'][r['n']-1]
            if (event['slot'],event['version']) not in dead:
                active[r['id']]=[obj,event['version'],r['value'],r['origin']]
    return dict(revision=t['revision'],live=active,cursor=db['cursor'],cap=db['cap'],renewed=db['renewed'])
