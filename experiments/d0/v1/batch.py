"""Serial runner. Only the environment and the current utterance are sent to Session."""
import argparse
import datetime
import gzip
import json
import platform
import sys
from pathlib import Path

from dialog import Session
from archive import SOURCES
from engine import ROOT,BIN,Q,E1,packed,digest
from labels import public,edges
sys.path.insert(0,str(ROOT/'experiments/e1/v1'))
from meter import Meter

BASE=ROOT/'docs/evidence/d0-v0.2'
HERE=Path(__file__).resolve().parent
def timestamp():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()

def write(path,data):
    with path.open('xb') as f:
        f.write(packed(data)+b'\n')

def identity():
    paths=[BIN,Q,E1,ROOT/'experiments/e1/v1/oracle.py',ROOT/'experiments/e1/v1/meter.py',
           ROOT/'docs/cognition/d0-cases-v0.1.md',ROOT/'docs/cognition/d0-review-v0.2.md']
    paths+=[ROOT/d[0] for d in SOURCES.values()]
    paths+=sorted(HERE.glob('*.py'))
    return {p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in paths}

def load(path):
    return json.loads(path.read_bytes())

def check_cases(cases):
    assert len(cases)==72 and {c['family'] for c in cases}==set(range(1,25))
    assert len({(c['family'],c['variant']) for c in cases})==72
    assert all(3<=len(c['turns'])<=8 and len(c['expected'])==len(c['turns']) for c in cases)
    assert all(sum(t['family']==i for t in cases)==3 for i in range(1,25))

def checked_h():
    lock=BASE/'lock-01'
    assert load(lock/'application.json')['files']==identity()
    cases=load(lock/'holdout.json')
    check_cases(cases)
    prior={u for r in [*public(),*edges()] for u in r['turns']}
    from unicodedata import normalize
    import re
    canon=lambda s:re.sub(r'[\W_]','',normalize('NFKC',s).lower())
    repeated={canon(s) for s in prior}&{canon(u) for c in cases for u in c['turns']}
    assert not repeated,repeated
    assert len({tuple(c['turns']) for c in cases})==72
    return cases

def budget(meter,out):
    sample=meter.sample()
    if (sample['cpu']>580 or sample['wall']>1180 or sample['peak_commit']>500*1024**2 or
        sum(p.stat().st_size for p in out.iterdir())>55*1024**2):
        raise RuntimeError('envelope stop')
    return sample

def run(out,cases,formal=False):
    out.mkdir()
    meter=Meter()
    start=timestamp()
    files=identity()
    write(out/'identity.json',dict(start=start,files=files,host=platform.platform(),python=sys.version))
    write(out/'cases.json',cases)
    if not formal:
        with gzip.open(out/'development-source.json.gz','xb') as z:
            z.write(packed({p.name:p.read_text('utf8') for p in [*HERE.glob('*.py'),Q]}))
    stats=dict(turns=0,dialogs=0,calls=0,call_wall=0,call_cpu=0,timeouts=0,nonzero=0)
    try:
        with gzip.open(out/'traces.jsonl.gz','xb') as z:
            for c in cases:
                s=Session(c['env'],meter.sample)
                for phrase in c['turns']:
                    budget(meter,out)
                    t=s.ask(phrase)
                    for call in t['ccl']:
                        stats['calls']+=1
                        stats['call_wall']+=call['wall']
                        stats['call_cpu']+=call['job_cpu']
                        stats['timeouts']+=call['timeout']
                        stats['nonzero']+=int(call['exit']!=0)
                    stats['turns']+=1
                    z.write(packed(dict(family=c['family'],variant=c['variant'],trace=t,meter=meter.sample()))+b'\n')
                    z.flush()
                stats['dialogs']+=1
        if files!=identity(): raise RuntimeError('identity changed')
        budget(meter,out)
        from judge import grade
        grade(out)
        budget(meter,out)
    except BaseException as error:
        write(out/'stop.json',dict(error=repr(error),stats=stats))
        raise
    finally:
        stats.update(meter.sample())
        stats.update(end=timestamp(),bytes_before_ledger=sum(p.stat().st_size for p in out.iterdir()))
        write(out/'ledger.json',stats)
        print(out,stats)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('mode',choices=['dev','edge','lock','seal','formal'])
    p.add_argument('index',nargs='?',type=int,default=1)
    args=p.parse_args()
    lock=BASE/'lock-01'
    if args.mode in ('dev','edge'):
        cases=list(public() if args.mode=='dev' else edges())
        if args.mode=='dev': check_cases(cases)
        run(BASE/f'{args.mode}-{args.index:02}',cases)
    elif args.mode=='lock':
        inputs={}
        for name in ('dev','edge'):
            folder=BASE/f'{name}-{args.index:02}'
            assert load(folder/'identity.json')['files']==identity()
            assert load(folder/'score.json')['gate'] and not (folder/'stop.json').exists()
            inputs[folder.name]=digest((folder/'score.json').read_bytes())
        lock.mkdir()
        write(lock/'application.json',dict(utc=timestamp(),files=identity(),admission=inputs,
              seconds_cpu=600,seconds_wall=1200,MiB=64,job_MiB=512))
    elif args.mode=='seal':
        cases=checked_h()
        write(lock/'seal.json',dict(utc=timestamp(),application=digest((lock/'application.json').read_bytes()),
              holdout=digest((lock/'holdout.json').read_bytes()),dialogs=len(cases),
              turns=sum(len(c['turns']) for c in cases),public_overlap=0))
    else:
        seal=load(lock/'seal.json')
        assert seal['application']==digest((lock/'application.json').read_bytes())
        assert seal['holdout']==digest((lock/'holdout.json').read_bytes())
        run(BASE/'formal-01',checked_h(),True)

if __name__=='__main__':
    if not __debug__: raise RuntimeError('run without -O')
    main()
