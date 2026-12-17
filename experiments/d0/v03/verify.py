"""Read-only replay of checks on final public evidence. Never invokes the interpreter."""
from collections import Counter
from copy import deepcopy
import hashlib
import gzip
import json
import sys

from bootstrap import ROOT
from contracts import advance,preflight,load,projection
from review import grade,raw

BASE=ROOT/'docs/evidence/d0-v0.3'
def verify_files(table,base):
    for name,digest in table.items():
        assert hashlib.sha256((base/name).read_bytes()).hexdigest()==digest,name

def verify_labels():
    checks=0
    for group in ('P','H-old','edges'):
        cases,issues=preflight(group)
        folder=BASE/'public-02'
        assert cases==json.loads(gzip.decompress((folder/(group+'-contracts.json.gz')).read_bytes()))
        assert issues==load(folder/(group+'-preflight.json'))['issues']
        checks+=sum(len(c['turns']) for c in cases)
    c=next(c for c in preflight('P')[0] if c['family']==13)
    for patch in (dict(action='withdraw:O1 O2'),dict(action='withdraw:O77'),dict(refs=['O77']),dict(value=400)):
        try: advance(c['env'],c['contracts'][0]['pre'],{**c['expected'][0],**patch})
        except AssertionError: continue
        raise ValueError('missed malformed label')
    return checks

def verify_pairs():
    folder=BASE/'pairs-03'
    files=load(folder/'identity.json')['files']
    verify_files(files,ROOT)
    counts=Counter()
    with gzip.open(folder/'turns.jsonl.gz') as f:
        for case in load(folder/'expected.json'):
            previous=None
            for e in case['turns']:
                row=json.loads(next(f))
                tr=row['trace']
                assert row['case']==case['label'] and tr['input']==e['text']
                assert all(row['checks'].values())
                assert tr['ir']['intent']==e['intent'] and tr['decision']['mode']==e['mode']
                assert tr['answer']['status']==e['status'] and set(tr['answer']['refs'])==set(e['refs'])
                assert tr['answer']['value']==e['value'] and all(w in tr['answer']['body'] for w in e['words'])
                assert projection(tr)==e['rule']['post']
                if previous is not None: assert tr['before']==previous
                previous=tr['after']
                if e['mode']!='commit':
                    assert not tr['receipts'] and tr['before']==tr['after'] and tr['revision']==tr['base_revision']
                if e['mode']=='simulate':
                    assert tr['branch']['state']!=tr['before'] and tr['branch']['receipts']
                for call in tr['ccl']: counts[raw(call,files)]+=1
                counts['turns']+=1
        assert f.read()==b''
    for x in load(folder/'controls.json'):
        t=x['trace']
        if x['name']=='authorized_positive':
            assert t['revision']==1 and t['answer']['value']==4
        else:
            assert t['before']==t['after'] and not t['receipts']
            assert t['answer']['status']==('fault' if x['name']=='injected_host_failure' else 'deny')
        for call in t['ccl']: counts[raw(call,files)]+=1
        counts['additional_controls']+=1
    assert all(load(folder/'summary.json')['counts'][k]==v for k,v in counts.items())
    return counts

if __name__=='__main__':
    if not __debug__: sys.exit('assertions required')
    for version in ('d0-v0.2','e1-v0.1','d0-v0.3'):
        idx=version if version.endswith('0.3') else version.split('-')[0]
        table=load(ROOT/f'docs/reports/{idx}-evidence-sha256.json')
        verify_files(table,ROOT/'docs/evidence'/version)
        print(version,'verified',len(table))
    print('labels',verify_labels(),'malformed controls',4)
    folder=BASE/'public-02'
    verify_files(load(folder/'identity.json')['files'],ROOT)
    for group in ('P','edges','H-old'):
        summary,results=grade(folder,group)
        assert json.loads(json.dumps(summary))==load(folder/(group+'-score.json'))
        assert results==load(folder/(group+'-rows.json'))
        assert sum(summary['receipts'].values())==load(folder/'ledger.json')['sets'][group]['calls']
        print(group,summary['counts']['tasks'],summary['gate'])
    print('pairs',verify_pairs())
