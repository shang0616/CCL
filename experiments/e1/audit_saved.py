"""Post-run integrity and accounting. No subprocesses, no candidate imports or writes.
Run at repository root with python -B -X utf8 experiments/e1/audit_saved.py.
"""
from pathlib import Path
from collections import Counter
import base64
import hashlib
import json

ROOT = Path('docs/evidence/e1-v0.1')
SEAL = 'b561390cdb3d6c34286a7a19e17ec88c325e60af3336e5d6f908bfe1cf0413d4'

def verify(condition, key):
    if not condition:
        raise ValueError(str(key))

def hashfile(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_bytes())

def rows(path):
    return list(map(json.loads, path.read_bytes().splitlines()))

def check_answer(spec, prefix, item, output):
    """Reconstruct a canonical stdout from the sealed trial's saved expected nodes."""
    expect = item['expected']
    if spec['inject']:
        verify(output['fault']['code']=='E_STEPS' and not output['output'], 'fault')
        return
    verify(output['fault'] is None, 'unexpected fault')
    if expect.get('reject'):
        verify(output['output']==['900'], 'reject')
        return
    lines = []
    roots = {}
    targets = []
    for node in expect['nodes']:
        i,slot,version,u,kind,q,s,a,b = node
        f = prefix[i-1]
        verify([slot,version,u,kind,q]==[f[k] for k in ('slot','version','source','kind','prop')],i)
        verify(not any(r['slot']==slot for r in prefix[i:]), 'revoked')
        verify(i<=spec['query'][3], 'outside scan')
        verify((a,b)==((f['a'],f['b']) if kind in (3,8) else (0,0)), 'parents')
        roots[i] = set().union(*(roots[p] for p in (a,b) if p)) if a else {i}
        if q==spec['query'][2]:
            targets.append(('+' if s==1 else '-')+str(i)+':'+'.'.join(map(str,sorted(roots[i]))))
        lines.extend([110,*node])
    lines.extend([200,*expect['answer'],expect['text']])
    verify(output['output']==list(map(str,lines)), 'raw mismatch')
    if len(prefix)==len(spec['rows']):
        _,_,_,pol,cut,license = expect['answer']
        hand = ('cut' if cut else 'done')+f'/{pol}/{license}'
        if targets:
            hand += ' '+','.join(targets)
        verify(spec['hand']==hand, 'manual label')
        verify(not license or (license in (1,2) and pol==license and not cut), 'license')

def main():
    inventory = Path('docs/reports/e1-evidence-sha256.json')
    verify(hashfile(inventory)=='483348c8ae0ad9d6bc57427d8a0f338d1b4c0222438161f758365bb8fb65b75b','inventory')
    verify({p.relative_to(ROOT).as_posix():hashfile(p) for p in ROOT.rglob('*')
            if p.is_file()} == read(inventory), 'evidence changed')
    freeze = ROOT/'freeze'
    manifest = freeze/'manifest.json'
    verify(hashfile(manifest)==SEAL,'seal')
    for name,digest in read(manifest).items():
        verify(hashfile(freeze/name)==digest,name)
    for name,digest in read(freeze/'identity.json')['files'].items():
        if not name.endswith('.exe'):
            verify(hashfile(Path(name))==digest,name)
    specs = read(freeze/'cases.json')
    stages = {}
    outputs = {}
    for path in sorted(ROOT.iterdir()):
        if not path.is_dir():
            continue
        summary = read(path/'summary.json')
        stats = {k:summary[k] for k in ('cpu','wall','passed')}
        stats['peak_commit'] = summary.get('peak_commit')
        stats['measured'] = summary.get('measured',True)
        stages[path.name]=stats
        if not (path/'calls.jsonl').exists():
            continue
        calls = rows(path/'calls.jsonl')
        stats['calls']=len(calls)
        stats['roles']={}
        for rec in calls:
            key=rec['key']
            data=path/(key+'.txt')
            verify(hashfile(data)==rec['input_sha'],key)
            raw=base64.b64decode(rec['stdout64'],validate=True)
            verify(not rec['stderr64'] and not rec['timeout'],key)
            got=json.loads(raw)
            verify(rec['exit']==int(got['fault'] is not None),key)
            role='legacy' if key.endswith('mini') or key=='legacy-demo' else 'candidate'
            group=stats['roles'].setdefault(role,Counter())
            group.update(calls=1,cpu=rec['job_cpu_delta'],wall=rec['wall'],
                         steps=got['stats']['steps'],faults=int(bool(got['fault'])))
            if path.name=='formal':
                verify(key not in outputs,key)
                outputs[key]=(got,data)
        stats['non_call_cpu']=stats['cpu']-sum(g['cpu'] for g in stats['roles'].values())
        stats['non_call_wall']=stats['wall']-sum(g['wall'] for g in stats['roles'].values())
    results=rows(ROOT/'formal/results.jsonl')
    verify(len(specs)==len(results)==48,'case count')
    verify(read(ROOT/'formal/identity.json')==read(freeze/'identity.json'),'identity')
    counts=Counter()
    diffs=Counter()
    totals=Counter()
    outputs.pop('legacy-demo')
    for j,(spec,r) in enumerate(zip(specs,results)):
        key=f'{j//4+1:02d}-{j%4+1}'
        verify(key==r['id'] and r['label']==spec['hand'] and r['passed'],key)
        verify(len(r['trace'])==len(spec['rows']),key)
        counts[r['label'].split()[0]]+=1
        for n,item in enumerate(r['trace'],1):
            got,data=outputs.pop(f'{key}-{n:02d}')
            values=list(map(int,data.read_bytes().splitlines()))
            prefix=spec['rows'][:n]
            verify(values[:8]==[n,*spec['query']] and len(values)==8+11*n,key)
            for i,row in enumerate(prefix):
                fields='kind slot version source world begin end prop sign a b'.split()
                verify(values[8+11*i:19+11*i]==[row[k] for k in fields],key)
            check_answer(spec,prefix,item,got)
            totals.update(prefixes=1,oracle_wall=item['oracle_wall'],oracle_cpu=item['oracle_cpu'])
        if 'controls' in r:
            mini,_=outputs.pop(key+'-mini')
            vals=list(map(int,mini['output']))
            states=[]
            while vals:
                if vals[0]==200:
                    states.append(vals[7])
                vals=vals[2+vals[1]:]
            verify(states==[r['controls']['row_only']],key)
            totals.update(controls=1,projection_wall=r['controls']['projection_wall'],
                          projection_cpu=r['controls']['projection_cpu'])
            for k in ('last','ignore','row_only','refuse'):
                diffs[k]+=int(r['controls'][k]!=r['trace'][-1]['expected']['answer'][3])
    verify(not outputs,'extra calls')
    print(json.dumps(dict(stages=stages,states=counts,differences=diffs,totals=totals,
                          files=sum(f.is_file() for f in ROOT.rglob('*')),
                          evidence_bytes=sum(f.stat().st_size for f in ROOT.rglob('*') if f.is_file())),
                     ensure_ascii=False,indent=2))

if __name__=='__main__':
    main()
