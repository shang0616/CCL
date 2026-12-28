"""B11 static phases. The generator needs only a pinned S0, with no tool lookup."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import gzip
import json
import os
import platform
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT/'experiments/b10'),str(ROOT)]
from capture import old,Public,encode,need,read,write,digest,SOURCE
from protocol import FILES as PREVIOUS
from experiments.b11.review import check

BASE=ROOT/'docs/evidence/b11'
EX=ROOT/'examples/b11'
EMIT=EX/'emit.cclng'
RESOLVE=EX/'resolve.cclng'
PREV=ROOT/'docs/evidence/b10'
FILES=[*PREVIOUS,PREV/'index.json',EMIT,RESOLVE,
       *(HERE/n for n in ('contract.json','cases.json','review.py','record.py','compare.py','probe.py'))]
LIMIT=read(HERE/'contract.json')['limits']
CASES=read(HERE/'cases.json')


def options():
    parser=ArgumentParser()
    parser.add_argument('stage',choices=['precheck','generate','compare','review','supplement','audit'])
    parser.add_argument('--ccl',type=Path,default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--record',action='store_true')
    mode.add_argument('--trial')
    args=parser.parse_args()
    base=BASE
    if args.trial is not None:
        need(args.trial.isascii() and args.trial.isalnum(),'trial')
        base=ROOT/'target'/('b11-'+args.trial)
        need(base.resolve().parent==(ROOT/'target').resolve(),'path')
    ledger=base/'usage.jsonl'
    rows=[json.loads(line) for line in ledger.read_bytes().splitlines()] if ledger.exists() else []
    return args,base,rows


@contextmanager
def phase(args,base,rows,count):
    old.budget.HERE,old.budget.BASE=HERE,base
    stage=args.stage
    label=f'precheck-{len(rows)+1:02}' if stage=='precheck' else stage
    with old.budget.action(label,count) as (folder,account,meter):
        write(folder/'sources.json',old.sources(FILES))
        try:
            if stage=='review':
                yield folder,None
            else:
                tools={'s0':args.ccl.resolve(strict=True)}
                entries={'precheck':[EMIT,RESOLVE], 'generate':[EMIT], 'compare':[SOURCE,RESOLVE], 'supplement':[SOURCE,RESOLVE]}[stage]
                if stage=='compare':
                    tools.update(old.paths())
                ids={k:digest(v) for k,v in tools.items()}
                need(ids['s0']==read(old.ENV)['s0'],'S0')
                env=dict(paths={k:str(v) for k,v in tools.items()},tools=ids,python=sys.version,
                         os=platform.platform(),s0_path='',entries=[p.relative_to(ROOT).as_posix() for p in entries])
                write(folder/'environment.json',env)
                with TemporaryDirectory(dir=ROOT/'target',prefix='b11-') as tmp:
                    work=Path(tmp)
                    # Distinct original and revised reader filenames even in the same directory.
                    copies={p:work/('original.cclng' if p==SOURCE else p.name) for p in entries}
                    for p,q in copies.items():
                        q.write_bytes(p.read_bytes())
                    with gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf8') as log:
                        batch=SimpleNamespace(seq=0,calls=0,meter=meter,prior=Counter(),log=log)
                        def call(key,tool,argv,data):
                            if tool=='s0':
                                need(batch.calls<count and argv[1] in [q.name for q in copies.values()],'bound')
                                # B2 records the command, exact input, streams, resources and exit.
                                with patch.dict(os.environ,{'PATH':'','SystemRoot':os.environ['SystemRoot']},clear=True):
                                    out,err=Public.call(batch,key,'s0-b11',work,[tools[tool],*argv],data)
                            else:
                                out,err=Public.call(batch,key,'static',work,[tools[tool],*argv],data)
                            need(not err,'diagnostic',err)
                            return (work/'pair.obj').read_bytes() if tool=='as' else out
                        try:
                            yield folder,call
                        finally:
                            account['calls']=batch.calls
                    need(all(digest(q)==digest(p) for p,q in copies.items()),'source drift')
                    if stage=='generate':
                        need(set(work.iterdir())=={work/'frame.txt',work/EMIT.name},'extra files')
                need(ids=={k:digest(v) for k,v in tools.items()},'tool drift')
            need(old.sources(FILES)==read(folder/'sources.json') and account['calls']==count,'source or count')
        except BaseException:
            for p in FILES:
                if p.parent in (HERE,EX):
                    (folder/(p.name+'.txt')).write_bytes(p.read_bytes())
            raise


def run(call,key,src,frame):
    entry='original.cclng' if src==SOURCE else src.name
    out=call(key,'s0',['run',entry,'--no-project','--input','frame.txt','--json','--steps',
                        str(LIMIT['s0_steps_per_call'])],{'frame.txt':encode(frame)})
    return old.receipt(out)


class Replay:
    """Read only, verify the exact work submitted to each tool."""
    def __init__(self,folder):
        self.env=read(folder/'environment.json')
        self.rows=list(old.stream(folder/'raw.jsonl.gz'))
        self.index=0
        self.calls={}
        if folder.name=='generate':
            need(self.env['s0_path']=='' and set(self.env['tools'])=={'s0'}
                 and self.env['entries']==['examples/b11/emit.cclng'],'generation boundary')

    def __call__(self,key,tool,argv,data):
        row,raw=self.rows[self.index]
        self.index+=1
        inputs={k:v for k,v in raw.items() if k not in ('stdin','stdout','stderr')}
        need(row['name']==key and row['args']==[self.env['paths'][tool],*argv] and inputs==data
             and row['role']==('s0-b11' if tool=='s0' else 'static'),'replay',key)
        stats=self.calls.setdefault(key.split('/')[0],Counter())
        stats.update(count=1,wall_ns=row['wall_ns'],input_bytes=sum(map(len,inputs.values())))
        if tool=='s0':
            stats.update(steps=json.loads(raw['stdout'])['stats']['steps'])
        if tool=='as':
            need(not raw['stdout'],'assembler output')
            return self.rows[self.index][1]['pair.obj']
        return raw['stdout']

    def end(self):
        need(len(self.rows)==self.index,'extra calls')
