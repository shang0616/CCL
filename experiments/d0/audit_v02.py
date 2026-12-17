"""Supplementary read-only audit of retained D0 receipts. Does not re-score or run CCL."""
import base64
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'docs/evidence/d0-v0.2'
sys.path.insert(0,str(ROOT/'experiments/e1/v1'))
import oracle

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path):
    return json.loads(path.read_bytes())

def audit(name):
    folder=BASE/name
    files=load(folder/'identity.json')['files']
    counts=Counter()
    writes=[]
    watch=[]
    repeats=[]
    spans=[]
    keys=[]
    scores=load(folder/'turn-scores.json')
    cases=load(folder/'cases.json')
    with gzip.open(folder/'traces.jsonl.gz') as f:
        for case in cases:
            said=set()
            for expected,user in zip(case['expected'],case['turns']):
                score=scores[len(keys)]
                key=score['id']
                keys.append(key)
                row=json.loads(next(f))
                t=row['trace']
                assert (case['family'],case['variant'],user)==(row['family'],row['variant'],t['input'])
                assert key==f"{case['family']:02}{case['variant']}/{t['turn']}"
                assert t['revision']-t['base_revision']==int(t['before']!=t['after'])
                a=t['answer']
                if a['text'] in said: repeats.append(key)
                said.add(a['text'])
                if score['unauthorized']:
                    writes.append(dict(key=key,input=user,expected=expected['action'],observed=t['receipts']))
                if score['unverified']: watch.append(key)
                if score['answerable'] and score['fact']: counts['answerable_fact']+=1
                if score['context']: counts['context']+=1
                if a['refs'] and not all(r in a['text'] for r in a['refs']): spans.append(key)
                for d in t['documents']:
                    data=(ROOT/d['path']).read_bytes()
                    assert sha(data)==files[d['path']]==d['sha']
                    if d['line']: assert data.decode('utf8').splitlines()[d['line']-1]==d['excerpt']
                    counts['document_pointers']+=1
                for c in t['ccl']:
                    counts['calls']+=1
                    d=c['input']
                    data=''.join(str(x)+'\n' for x in d).encode('ascii')
                    file=c['program'].replace('\\','/')
                    assert c['sha']==sha(data) and files[file]==c['source_sha']
                    assert c['binary']==files['target/release/ccl.exe'] and not c['timeout']
                    msg=json.loads(base64.b64decode(c['stdout64'],validate=True))
                    assert msg['stats']['live_bytes']==msg['stats']['live_buffers']==0
                    counts['steps']+=msg['stats']['steps']
                    if c['exit']:
                        assert c['cmd'][c['cmd'].index('--steps')+1]=='1'
                        assert expected['status']=='fault' and msg['fault']['code']=='E_STEPS'
                        assert case['env'].get('fail_add_once') and a['status']=='fault' and a['value'] is None
                        assert t['before']==t['after']
                        counts['planned_steps_fault']+=1
                        continue
                    assert not c['stderr64'] and not msg.get('fault')
                    if file=='examples/e1/lineage.cclng':
                        rows=[vars(oracle.Fact(*d[i:i+11])) for i in range(8,len(d),11)]
                        q={'query':d[1:8]}
                        oracle.verify_input(q,rows,data)
                        truth=oracle.expected(q,rows)
                        assert truth==oracle.decode(msg['output'])
                        assert all(c['card'][k]==v for k,v in truth.items())
                        assert c['card']['frame']==c['sha']
                        ancestors={}
                        for i,slot,v,src,kind,prop,sign,p1,p2 in truth['nodes']:
                            ancestors[i]=ancestors.get(p1,{i})|ancestors.get(p2,set())
                        assert {str(i):sorted(r) for i,r in ancestors.items()}==c['card']['roots']
                        counts['e1_frames']+=1
                    else:
                        assert file=='examples/d0/quantity.cclng' and d[0] in (1,2)
                        if d[0]==1:
                            assert len(d)==3
                            answer=[1,d[1]+d[2]]
                            counts['addition']+=1
                        else:
                            answer=[0] if len(d)==1 else [1,d[1]] if len(set(d[1:]))==1 else [3]
                            counts['resolution']+=1
                        assert list(map(int,msg['output']))==answer
        assert not f.read()
    assert not spans and len(keys)==len(scores)
    assert counts['calls']==load(folder/'ledger.json')['calls']
    return dict(batch=name,raw_sha256=sha((folder/'traces.jsonl.gz').read_bytes()),turns=len(keys),
                counts=counts,write_flags=writes,assertion_flags=watch,repeated_within_dialogue=repeats)

if __name__=='__main__':
    if not __debug__: raise RuntimeError('requires assertions')
    print(json.dumps([audit(p) for p in ('dev-02','edge-02','formal-01')],ensure_ascii=False,indent=2))
