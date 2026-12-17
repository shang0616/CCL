"""Public runs only. Existing inputs are read as ordinary regression data."""
import datetime
import gzip
import json
from pathlib import Path
import platform
import sys
import traceback

import bootstrap
from bootstrap import ROOT
from contracts import OLD,load,preflight
from conversation import Conversation
from engine import packed,digest
from meter import Meter

OUT=ROOT/'docs/evidence/d0-v0.3'
HERE=Path(__file__).parent
GROUPS=('P','edges','H-old')
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()

def write(p,obj):
    with p.open('xb') as f: f.write(packed(obj)+b'\n')

def identity():
    historical=load(OLD/'lock-01/application.json')['files']
    for f,sha in historical.items():
        if digest((ROOT/f).read_bytes())!=sha: raise ValueError(f)
    for f,sha in load(ROOT/'docs/reports/d0-evidence-sha256.json').items():
        if digest((OLD/f).read_bytes())!=sha: raise ValueError(f)
    paths=[HERE/(n+'.py') for n in ('bootstrap','meaning','control','conversation','contracts','public_run')]
    paths+=[ROOT/'docs/cognition/d0-protocol-v0.3.md']
    return {**historical,**{p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in paths}}

def launch(name):
    meter=Meter()
    out=OUT/name
    out.mkdir(parents=True)
    files=identity()
    write(out/'identity.json',dict(start=now(),files=files,python=sys.version,host=platform.platform()))
    with gzip.open(out/'sources.json.gz','xb') as f:
        f.write(packed({k:(ROOT/k).read_text('utf8') for k in files if k.startswith('experiments/d0/v03/')}))
    stats={}
    try:
        prepared={}
        for group in GROUPS:
            cases,issues=preflight(group)
            prepared[group]=cases
            with gzip.open(out/(group+'-contracts.json.gz'),'xb') as f:
                f.write(packed(cases))
            write(out/(group+'-preflight.json'),dict(utc=now(),issues=issues,dialogs=len(cases),turns=sum(len(c['turns']) for c in cases)))
        for group,cases in prepared.items():
            start=meter.sample()
            item=stats[group]=dict(dialogs=0,turns=0,calls=0,nonzero=0,timeouts=0,call_wall=0,call_cpu=0)
            with gzip.open(out/(group+'.jsonl.gz'),'xb') as f:
                for case in cases:
                    s=Conversation(case['env'],meter.sample)
                    for text in case['turns']:
                        sample=meter.sample()
                        if sample['wall']>1170 or sample['cpu']>570 or sum(p.stat().st_size for p in out.iterdir())>55*1024**2:
                            raise RuntimeError('resource stop')
                        t=s.ask(text)
                        for c in t['ccl']:
                            item['calls']+=1
                            item['call_wall']+=c['wall']
                            item['call_cpu']+=c['job_cpu']
                            item['nonzero']+=int(c.get('exit')!=0)
                            item['timeouts']+=int(c['timeout'])
                        f.write(packed(dict(family=case['family'],variant=case['variant'],trace=t,meter=meter.sample()))+b'\n')
                        f.flush()
                        item['turns']+=1
                    item['dialogs']+=1
            end=meter.sample()
            item.update(wall=end['wall']-start['wall'],cpu=end['cpu']-start['cpu'],peak_job_to_date=end['peak_commit'])
            print(group,item,flush=True)
        assert files==identity()
    except BaseException:
        write(out/'stop.json',dict(error=traceback.format_exc()))
        raise
    finally:
        write(out/'ledger.json',dict(end=now(),sets=stats,total=meter.sample()))

if __name__=='__main__':
    if not __debug__ or not sys.argv[1].isdecimal(): sys.exit('requires numeric new batch index')
    launch(f'public-{int(sys.argv[1]):02}')
