"""Metered static capture only. Reuse the B2 process recorder, B5 job and B9 readers."""
from argparse import ArgumentParser
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import gzip
import json
import platform
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path[:0]=[str(ROOT/'experiments/b9'),str(ROOT)]
from experiments.b9 import common as old
from experiments.b9.common import need,read,write,digest
sys.path.insert(0,str(ROOT/'experiments/b2'))
from experiments.b2.run import Public,encode

SOURCE=ROOT/'examples/b10/resolve.cclng'
BASE=ROOT/'docs/evidence/b10'
PRIOR=old.BASE
CASES=read(HERE/'cases.json')
LIMIT=read(HERE/'contract.json')['limits']
BASIC=[HERE/k for k in ('capture.py','contract.json','cases.json')]+[
    ROOT/k for k in ('experiments/b2/run.py','experiments/b2/reference.py',
                      'experiments/b5/budget.py','experiments/e1/v1/meter.py')]+[
    old.ENV,old.HERE/'common.py',old.HERE/'review.py',old.HERE/'cases.json',PRIOR/'index.json']


def options(stages):
    parser=ArgumentParser()
    parser.add_argument('stage',choices=stages)
    parser.add_argument('--ccl',type=Path,default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--record',action='store_true')
    mode.add_argument('--trial')
    args=parser.parse_args()
    base=BASE
    key=args.trial
    if key is not None:
        need(key.isascii() and key.isalnum(),'trial')
        base=ROOT/'target'/('b10-'+key)
        need(base.resolve().parent==(ROOT/'target').resolve(),'trial dir')
    ledger=base/'usage.jsonl'
    rows=[json.loads(line) for line in ledger.read_bytes().splitlines()] if ledger.exists() else []
    return args,base,rows


@contextmanager
def phase(args,base,rows,files,count):
    name=args.stage
    if name=='precheck':
        name+=f'-{len(rows):02}'
    need(sum(r['calls'] for r in rows)+count<=LIMIT['ccl_calls'],'no room')
    old.budget.HERE,old.budget.BASE=HERE,base
    with old.budget.action(name,count) as (folder,account,meter):
        write(folder/'sources.json',old.sources(files))
        try:
            if args.stage=='review':
                yield folder,None
            else:
                tools=old.paths() | {'s0':args.ccl.resolve(strict=True)}
                ids={k:digest(v) for k,v in tools.items()}
                need(ids['s0']==read(old.ENV)['s0'],'S0')
                env=dict(paths={k:str(v) for k,v in tools.items()},tools=ids,
                         python=sys.version,os=platform.platform())
                write(folder/'environment.json',env)
                if args.stage!='dry':
                    need(env==read(base/'dry/environment.json'),'tools changed')
                with TemporaryDirectory(dir=ROOT/'target',prefix='b10-') as tmp:
                    work=Path(tmp)
                    if count:
                        (work/SOURCE.name).write_bytes(SOURCE.read_bytes())
                    with gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf8') as log:
                        batch=SimpleNamespace(seq=0,calls=0,meter=meter,prior=Counter(),log=log)
                        def call(key,tool,argv,data):
                            need(tool!='s0' or batch.calls<count,'call plan')
                            role='s0-b10' if tool=='s0' else 'static'
                            try:
                                out,err=Public.call(batch,key,role,work,[tools[tool],*argv],data)
                                need(not err,'diagnostic',err)
                                return (work/'pair.obj').read_bytes() if tool=='as' else out
                            finally:
                                account['calls']=batch.calls
                        yield folder,call
                    if count:
                        need(digest(work/SOURCE.name)==digest(SOURCE),'changed input')
                need(ids=={k:digest(v) for k,v in tools.items()},'tool drift')
            need(old.sources(files)==read(folder/'sources.json') and account['calls']==count,'source or count')
        except BaseException:
            for p in files:
                if p.parent in (HERE,SOURCE.parent):
                    (folder/(p.name+'.txt')).write_bytes(p.read_bytes())
            raise


def assemble(call,key,slot,name,alias):
    need(slot in (0,8) and name.isascii() and name.isalpha() and name.islower(),'input')
    lines=['.section .rdata,"dr"','.p2align 3','.globl slot','slot:']
    if alias:
        lines.extend(['.globl another','another:'])
    if slot:
        lines.append('.quad 0')
    body=('\n'.join(lines+['.quad '+name])+'\n').encode()
    blob=call('as/'+key,'as',['--64','-o','pair.obj','pair.s'],{'pair.s':body})
    dump=call('llvm/'+key,'llvm-readobj',old.FLAGS,{'pair.obj':blob})
    return blob,dump


if __name__=='__main__':
    args,base,rows=options(['dry'])
    need(not rows,'fresh folder')
    with phase(args,base,rows,BASIC,0) as (folder,call):
        for n,q in enumerate([(0,'dry',0),(8,'exampletarget',1)]):
            _,dump=assemble(call,str(n),*q)
            need(dump.count(b'IMAGE_REL_AMD64_ADDR64')==1 and q[1].encode() in dump,'reader')
