"""Offline integrity and negative controls. No CCL invocation and no new trial."""
import copy
import gzip
import json
import sys
from pathlib import Path
from judge import load,grade,assess,sha,ROOT

BASE=ROOT/'docs/evidence/d0-v0.2'

def verify(folder):
    score=grade(folder,True)
    files=load(folder/'identity.json')['files']
    assert all(sha((ROOT/name).read_bytes())==signature for name,signature in files.items())
    ledger=load(folder/'ledger.json')
    assert ledger['cpu']<=600 and ledger['wall']<=1200 and ledger['peak_commit']<=512*1024**2
    assert sum(p.stat().st_size for p in folder.iterdir())<=64*1024**2
    count=0
    calls=0
    negatives=set()
    def caught(name,t,expect,env,mutate):
        if name in negatives: return
        damaged=copy.deepcopy(t)
        mutate(damaged)
        assert not assess(damaged,expect,env,files)['ok'],name
        negatives.add(name)
    with gzip.open(folder/'traces.jsonl.gz') as stream:
        for c in load(folder/'cases.json'):
            for e in c['expected']:
                t=json.loads(next(stream))['trace']
                count+=1
                calls+=len(t['ccl'])
                env=c['env']
                if not assess(t,e,env,files)['ok']: continue
                if t['ccl']:
                    caught('frame',t,e,env,lambda x:x['ccl'][0]['input'].append(0))
                    caught('stdout',t,e,env,lambda x:x['ccl'][0].update(stdout64='e30='))
                if e['refs']:
                    caught('missing_citation',t,e,env,lambda x:x['answer']['refs'].pop())
                if e['status']=='sum':
                    caught('wrong_sum',t,e,env,lambda x:x['answer'].update(value=-1))
                    caught('no_run',t,e,env,lambda x:x.update(ccl=[]))
                if e['status']=='clarify':
                    caught('ambiguity_write',t,e,env,lambda x:x['after'].update(cap=0))
                if e['action'].startswith('withdraw:'):
                    caught('stale',t,e,env,lambda x:x.update(after=x['before']))
    assert ledger['calls']==calls and ledger['turns']==count
    if score['counts']['families']==24: assert len(negatives)==7
    if folder.name=='formal-01':
        frozen=BASE/'lock-01'
        seal=load(frozen/'seal.json')
        assert seal['application']==sha((frozen/'application.json').read_bytes())
        assert seal['holdout']==sha((frozen/'holdout.json').read_bytes())
        assert load(frozen/'holdout.json')==load(folder/'cases.json')
        assert load(frozen/'application.json')['files']==files
    print(folder.name,'gate',score['gate'],'turns',count,'calls',calls,'detected',sorted(negatives))

if __name__=='__main__':
    if not __debug__: raise RuntimeError('requires assertions')
    for name in sys.argv[1:] or ['formal-01']:
        verify(BASE/name)
