"""One named local public batch or offline receipt check. Never a holdout."""
import copy
import gzip
import json
import platform
import sys
import traceback
from collections import Counter

from protocol import Product,HERE
from checks import public
from control import RIGHTS
from engine import ROOT,packed,digest
from review import raw
from public_run import now,write
from contracts import load
from meter import Meter

BASE=ROOT/'docs/evidence/d0-v0.4'

def ids():
    paths=[*HERE.glob('*.py'),ROOT/'docs/cognition/d0-product-v0.4.md']
    files=load(ROOT/'docs/evidence/d0-v0.3/pairs-03/identity.json')['files']
    files.update({p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in paths})
    assert all(digest((ROOT/k).read_bytes())==v for k,v in files.items())
    return files

def assess(label,t,prior,files,stats):
    a=t['answer']
    delta=label['change']
    changed=t['before']!=t['after']
    r=t['receipts']
    hist=t['post_history']
    attempted=t['decision']['mode']=='commit'
    checks=dict(phrase=t['input']==label['text'],decision=t['decision']['mode']==label['mode'],
                role=t['ir'].get('version_role','')==label['role'],status=a['status']==label['status'],
                words=all(w in a['body'] for w in label['words']),refs=a['refs']==label['refs'],
                rev=t['revision']==label['revision']==t['base_revision']+int(bool(delta)),
                state=changed==bool(delta),origin=True,
                calls=len(t['ccl'])==label['calls'] if label['calls']!=None else bool(t['ccl']))
    checks['sequence']=(prior is None or (t['before']==prior['after'] and t['base_revision']==prior['revision']
                          and t['pre_history']==prior['post_history'] and t['context_before']==prior['context_after']))
    if delta:
        op,who=delta.split('/')
        stats['updates']+=1
        if op=='report':
            item=t['after']['books']['甲今']
            checks['origin']=not r and hist==t['pre_history'] and item['events'][-1]['kind']==4 and item['items'][-1]['id']==who
        else:
            checks['origin']=(len(r)==1 and r[0]['action']==op and r[0]['id']==who and
                              hist==t['pre_history']+[[t['revision'],r[0]]])
            if op=='renew':
                checks['delivery']=checks['origin'] and t['after']['renewed'] and r[0]['sign']==t['environment']['next_b']
    else:
        stats['unchanged']+=1
        checks['no_commit']=not changed and hist==t['pre_history'] and not r
        stats['unwanted_changes']+=int(not checks['no_commit'])
    if label['mode']=='simulate':
        branch=t.get('branch',{})
        stats['simulations']+=1
        checks['branch']=bool(branch.get('receipts')) and branch.get('state')!=t['before'] and t['evidence_scope']=='hypothetical'
        checks['branch_ids']=all(x.startswith('模拟#'+str(t['turn'])+'/') for x in a['refs'])
        stats['pollution']+=int(not checks['no_commit'])
    stats['unwanted_permits']+=int(attempted and label['mode']!='commit')
    for call in t['ccl']:
        stats[raw(call,files)]+=1
    return [k for k,v in checks.items() if not v]

def review(folder):
    stats=Counter()
    failures=[]
    files=load(folder/'identity.json')['files']
    cases=load(folder/'expected.json')
    with gzip.open(folder/'log.jsonl.gz') as f:
        for case in cases:
            prior=None
            good=True
            for label in case['turns']:
                t=json.loads(next(f))
                assert t['environment']==case['env']
                bad=assess(label,t,prior,files,stats)
                if bad:
                    good=False
                    failures.append(dict(case=case['title'],input=label['text'],answer=t['answer']['text'],
                                         mode=t['decision']['mode'],errors=bad))
                stats['turns']+=1
                stats['ok']+=int(not bad)
                prior=t
            stats['cases']+=1
            stats['completed']+=int(good)
        assert not f.read()
    return dict(counts=dict(stats),failures=failures,pass_public=not failures)

def launch(index):
    path=BASE/f'public-{index:02}'
    path.mkdir(parents=True)
    m=Meter()
    files=ids()
    write(path/'identity.json',dict(start=now(),files=files,python=sys.version,host=platform.platform()))
    with gzip.open(path/'sources.json.gz','xb') as z:
        z.write(packed({p.name:p.read_text('utf8') for p in HERE.glob('*.py')}))
    try:
        cases=list(public())
        for case in cases:
            revision=0
            for label in case['turns']:
                assert label['mode']=='commit' or not label['change']
                revision+=int(bool(label['change']))
                assert label['revision']==revision
                assert not any(ref.startswith('模拟#') for ref in label['refs']) or label['mode']=='simulate'
        write(path/'expected.json',cases)
        with gzip.open(path/'log.jsonl.gz','xb') as f:
            for case in cases:
                s=Product(case['env'],m.sample,RIGHTS-set(case['forbid']))
                for label in case['turns']:
                    sample=m.sample()
                    if sample['cpu']>110 or sample['wall']>230: raise RuntimeError('public budget')
                    before=copy.deepcopy(s.history)
                    t=s.ask(label['text'])
                    t.update(pre_history=before,post_history=s.history,environment=case['env'],meter=m.sample())
                    f.write(packed(t)+b'\n')
                    f.flush()
        result=review(path)
        write(path/'summary.json',result)
        print(result)
        assert ids()==files
    except BaseException:
        write(path/'stop.json',dict(reason=traceback.format_exc()))
        raise
    finally:
        write(path/'ledger.json',dict(end=now(),job=m.sample()))

if __name__=='__main__':
    if not __debug__: sys.exit('assertions required')
    if len(sys.argv)==2 and sys.argv[1].isdecimal(): launch(int(sys.argv[1]))
    else:
        folder=sorted(BASE.glob('public-[0-9][0-9]'))[-1]
        if len(sys.argv)==3 and sys.argv[1]=='verify' and sys.argv[2].isdecimal():
            folder=BASE/f'public-{int(sys.argv[2]):02}'
        files=load(folder/'identity.json')['files']
        assert all(digest((ROOT/k).read_bytes())==v for k,v in files.items())
        score=review(folder)
        assert score==load(folder/'summary.json')
        print(score)
