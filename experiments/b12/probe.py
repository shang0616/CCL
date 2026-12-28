"""B12. Only a pinned Windows GNU interpreter is invoked. No target loader or linker."""
from argparse import ArgumentParser
from base64 import b64decode
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
from zipfile import ZipFile,ZipInfo
import gzip
import json
import os
import platform
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT),str(ROOT/'experiments/b2')]
from experiments.b2.run import Public,encode
from experiments.b5 import budget
from experiments.b5.budget import digest,read,write
from protocol import CASES,hand,main_batch,need
from delivery import delivery

BASE=ROOT/'docs/evidence/b12'
LIMIT=read(HERE/'contract.json')['limits']
EX=ROOT/'examples'
PROGRAMS=dict(pair=EX/'b12/pair.cclng',leaf=EX/'b8/emit.cclng',coff=EX/'b9/coff.cclng',
              ref=EX/'b11/emit.cclng')
ENV=ROOT/'docs/evidence/b5/public-01/environment.json'
PARENTS=[ROOT/f'docs/evidence/b{n}/index.json' for n in (8,9,10,11)]
FILES=[*PROGRAMS.values(),ENV,*PARENTS,
       *(HERE/name for name in ('contract.json','cases.json','contract-cases.json',
                                'protocol.py','delivery.py','review.py','probe.py')),
       *(ROOT/f'experiments/b{n}/review.py' for n in (8,9,10,11)),
       *(ROOT/'experiments'/p for p in ('b2/run.py','b2/reference.py','b5/budget.py','e1/v1/meter.py'))]


def sources():
    return {p.relative_to(ROOT).as_posix():digest(p) for p in FILES}


def args_for(src):
    return ['run',src+'.cclng','--no-project','--input','frame.txt','--json','--steps',
            str(LIMIT['s0_steps_per_call'])]


def output(data):
    doc=json.loads(data)
    s=doc['stats']
    need(doc['fault'] is None and s['live_bytes']==s['live_buffers']==0,'S0 fault or leak',doc['fault'])
    words=list(map(int,doc['output']))
    need(list(map(str,words))==doc['output'],'integer output')
    return words


def action(folder,exe,account,meter,count,pre):
    need(digest(exe)==read(ENV)['s0'],'S0 version')
    env=dict(s0=str(exe),sha256=digest(exe),path='',python=sys.version,platform=platform.platform())
    write(folder/'environment.json',env)
    if not pre:
        need(env==read(folder.parent/pre_name(folder.parent)/'environment.json'),'environment drift')
    with TemporaryDirectory(dir=ROOT/'target',prefix='b12-') as tmp:
        dirs={k:Path(tmp)/k for k in ('joint','split')}
        for p in dirs.values():
            p.mkdir()
        copies={k:dirs['joint' if k=='pair' else 'split']/(k+'.cclng') for k in PROGRAMS}
        for k,p in copies.items():
            p.write_bytes(PROGRAMS[k].read_bytes())
        with gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf8') as log:
            state=SimpleNamespace(seq=0,calls=0,meter=meter,prior=Counter(),log=log)
            def call(key,src,frame):
                need(state.calls<count,'call bound')
                try:
                    with patch.dict(os.environ,{'SystemRoot':os.environ['SystemRoot'],'PATH':''},clear=True):
                        out,err=Public.call(state,key,'s0-b12',copies[src].parent,[exe,*args_for(src)],
                                            {'frame.txt':encode(frame)})
                    need(not err,'diagnostic',key)
                    return output(out)
                finally:
                    account['calls']=state.calls
            if pre:
                write(folder/'plan.json',hand(call))
            else:
                pairs,report=main_batch(call)
                with ZipFile(folder/'objects.zip','x') as z:
                    for k,blobs in pairs.items():
                        for role,blob in zip(('definition','reference'),blobs,strict=True):
                            z.writestr(ZipInfo(f'{k}/{role}.obj'),blob)
                write(folder/'results.json',report)
        need(all(digest(p)==digest(PROGRAMS[k]) for k,p in copies.items()),'program drift')
        need({p.name for p in dirs['joint'].iterdir()}=={'pair.cclng','frame.txt'},'joint handoff')
    need(digest(exe)==env['sha256'],'S0 changed')


class Replay:
    def __init__(self,folder):
        self.env=read(folder/'environment.json')
        with gzip.open(folder/'raw.jsonl.gz') as log:
            self.rows=list(map(json.loads,log))
        self.receipts={}
        self.metrics={}
        self.seen=set()

    def __call__(self,key,src,frame):
        seq=len(self.receipts)+1
        row=self.rows[seq-1]
        data={k:b64decode(v,validate=True) for k,v in row['raw'].items()}
        work='joint' if src=='pair' else 'split'
        need(row['seq']==seq and row['name']==key and key not in self.receipts and row['code']==0
             and row['role']=='s0-b12' and row['cwd']==work and row['args']==[self.env['s0'],*args_for(src)]
             and data['frame.txt']==encode(frame) and not data['stderr'] and not data['stdin'],'trace',key)
        out=output(data['stdout'])
        self.receipts[key]=(seq,data['frame.txt'],out)
        stats=json.loads(data['stdout'])['stats']
        group='invalid' if key.endswith('/invalid') else work
        totals=self.metrics.setdefault(group,Counter())
        totals.update(calls=1,steps=stats['steps'],wall_ns=row['wall_ns'],input_bytes=len(data['frame.txt']),
                      output_words=len(out),stdout_bytes=len(data['stdout']))
        totals['peak_buffer']=max(totals['peak_buffer'],stats['peak_bytes'])
        signature=(src,data['frame.txt'])
        if signature not in self.seen:
            totals.update(unique_calls=1,unique_steps=stats['steps'])
        self.seen.add(signature)
        return out

    def finish(self):
        need(len(self.receipts)==len(self.rows),'unaccounted calls')


def audit(base,pre):
    dry=Replay(base/pre)
    need(hand(dry)==read(base/pre/'plan.json'),'precheck')
    dry.finish()
    replay=Replay(base/'run')
    need(dry.env==replay.env and dry.env['sha256']==read(ENV)['s0'],'S0 drift')
    pairs,report=main_batch(replay)
    replay.finish()
    need(report==read(base/'run/results.json'),'delivery drift')
    with ZipFile(base/'run/objects.zip') as z:
        expected={f'{k}/{role}.obj':blob for k,blobs in pairs.items()
                  for role,blob in zip(('definition','reference'),blobs,strict=True)}
        need(z.namelist()==list(expected) and all(z.read(k)==v for k,v in expected.items()),'handoff')
    return dict(count=len(pairs),distinct=len(set(pairs.values())),bytes=sum(map(len,expected.values())),
                costs=replay.metrics,precheck=dry.metrics,**delivery(replay.receipts,encode))


def usage(base):
    log=base/'usage.jsonl'
    return [json.loads(r) for r in log.read_bytes().splitlines()] if log.exists() else []


def pre_name(base):
    return next(r['action'] for r in usage(base) if r['passed'] and r['action'].startswith('precheck-'))


def main():
    parser=ArgumentParser()
    parser.add_argument('stage',choices=['precheck','run','review','audit'])
    parser.add_argument('--ccl',type=Path,default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--record',action='store_true')
    mode.add_argument('--trial')
    args=parser.parse_args()
    base=BASE
    if args.trial is not None:
        need(args.trial.isascii() and args.trial.isalnum(),'trial')
        base=ROOT/'target'/('b12-'+args.trial)
        need(base.resolve().parent==(ROOT/'target').resolve(),'trial dir')
    budget.HERE,budget.BASE=HERE,base
    stage=args.stage
    rows=usage(base)
    passed=[r['action'] for r in rows if r['passed']]
    current=sources()
    for parent in PARENTS:
        for path,sha in read(parent)['sha256'].items():
            if path in current:
                need(current[path]==sha,'historical dependency',path)
    if stage=='precheck':
        need(not passed,'precheck order')
        stage=f'precheck-{len(rows)+1:02}'
        count=7
    else:
        pre=pre_name(base)
        order=['run','review','audit']
        need(passed==[pre]+order[:order.index(stage)],'phase order')
        need(all(current==read(base/k/'sources.json') for k in passed),'dependency drift')
        if stage=='audit':
            report=audit(base,pre)
            need(report==read(base/'review/report.json'),'report drift')
            print(json.dumps({k:v for k,v in report.items() if k not in ('tickets','trials')}))
            return
        count=read(base/pre/'plan.json')['planned'] if stage=='run' else 0
    with budget.action(stage,count) as (folder,account,meter):
        write(folder/'sources.json',current)
        try:
            if stage=='review':
                write(folder/'report.json',audit(base,pre))
            else:
                action(folder,args.ccl.resolve(strict=True),account,meter,count,stage.startswith('precheck-'))
            need(current==sources() and account['calls']==count,'input drift or count')
        except BaseException:
            for p in FILES:
                if p.parent in (HERE,EX/'b12'):
                    (folder/(p.name+'.txt')).write_bytes(p.read_bytes())
            raise


if __name__=='__main__':
    main()
