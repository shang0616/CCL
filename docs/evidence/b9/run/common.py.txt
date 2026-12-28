"""Shared inputs and process capture for B9. No compiler, linker or image loader here."""
from collections import Counter
from pathlib import Path
from base64 import b64decode
from contextlib import contextmanager
from importlib.util import module_from_spec, spec_from_file_location
from tempfile import TemporaryDirectory
import sys
import gzip
import json
import platform
import shutil
from review import check

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.b5 import budget
from experiments.b5.budget import digest,read,write

BASE=ROOT/'docs/evidence/b9'
OLD=ROOT/'docs/evidence/b8'
B8=ROOT/'experiments/b8'
EX=ROOT/'examples'
SOURCE=EX/'b9/coff.cclng'
EMIT=EX/'b8/emit.cclng'
ENV=ROOT/'docs/evidence/b5/public-01/environment.json'
PACK=read(HERE/'cases.json')
SPEC=read(HERE/'contract.json')
LIMITS=SPEC['limits']
OLD_RAW=OLD/'run/raw.jsonl.gz'
FILES=[SOURCE,EMIT,ENV,OLD_RAW,OLD/'index.json',B8/'cases.json',B8/'review.py',
       *(HERE/n for n in ('common.py','cases.json','contract.json','review.py','hand.py')),
       *(ROOT/'experiments'/n for n in ('b2/run.py','b2/reference.py','e1/v1/meter.py','b5/budget.py'))]
spec=spec_from_file_location('b8_check',B8/'review.py')
leaf=module_from_spec(spec)
spec.loader.exec_module(leaf)


def need(ok,*where):
    if not ok:
        raise ValueError(*where)


def sources(files):
    return {p.relative_to(ROOT).as_posix():digest(p) for p in files}


def stream(path):
    with gzip.open(path,'rb') as log:
        for i,line in enumerate(log,1):
            row=json.loads(line)
            raw={k:b64decode(v,validate=True) for k,v in row['raw'].items()}
            need(row['seq']==i and row['code']==0 and not raw['stdin'] and not raw['stderr'],i)
            yield row,raw


def receipt(stdout):
    doc=json.loads(stdout)
    stats=doc['stats']
    need(doc['fault'] is None and stats['live_bytes']==stats['live_buffers']==0,'S0')
    numbers=list(map(int,doc['output']))
    need(list(map(str,numbers))==doc['output'],'decimal words')
    return numbers


def history():
    # Rebind the archived integer descriptor and measured bytes. Never call B8 again.
    sources8=read(OLD/'index.json')['sha256']
    for path in (OLD_RAW,B8/'review.py',B8/'cases.json',EMIT):
        need(digest(path)==sources8[path.relative_to(ROOT).as_posix()],'B8 source',path)
    programs=read(B8/'cases.json')['programs']
    wanted={key for pair in PACK['pairs'].values() for _,key in pair if key not in PACK['fresh']}
    result={}
    for row,raw in stream(OLD_RAW):
        name=row['name']
        if name not in wanted:
            continue
        key,mode=name.split('/')
        p=programs[key]
        need(name not in result and row['args'][2]=='emit.cclng' and
             list(map(int,raw['frame.txt'].split()))==[int(mode)]+p,'input',name)
        blob=bytes(receipt(raw['stdout']))
        leaf.check(p,blob)
        result[name]=blob
    need(set(result)==wanted,'missing archive')
    return result


def manifest(key,leaves):
    return [(name,leaves[k]) for name,k in PACK['pairs'][key]]


def frame(pair):
    return [v for name,blob in pair for v in (len(name),*name.encode('ascii'),len(blob),*blob)]


def invalid(pair):
    (a,x),(b,y)=pair
    packet=frame(pair)
    return dict(empty=[],missing=frame([pair[0]]),duplicate=frame([(a,x),(a,y)]),
                short=packet[:-1],extra=packet+[0],empty_name=frame([('',x),(b,y)]),
                long_name=frame([('a'*25,x),(b,y)]),alphabet=frame([('A',x),(b,y)]),
                empty_body=frame([(a,b''),(b,y)]),long_body=frame([(a,bytes(65)),(b,y)]),
                high=packet[:-1]+[256],negative=packet[:-1]+[-1])


def paths():
    return {n:Path(shutil.which(n)).resolve(strict=True) for n in ('as','llvm-readobj')}


FLAGS=['--file-headers','--sections','--section-data','--symbols','--relocations','pair.obj']


class Batch:
    def __init__(self,exe,work,log,meter,account,cap):
        sys.path.insert(0,str(ROOT/'experiments/b2'))
        from run import Public,encode
        self.invoke,self.encode=Public.call,encode
        self.work,self.exe,self.log,self.meter,self.account=work,exe,log,meter,account
        self.calls=self.seq=0
        self.prior=Counter()
        self.cap=cap
        self.tools=paths()

    def call(self,name,entry,args,inputs=None):
        s0=entry=='s0'
        if s0:
            need(self.calls<self.cap,'plan bound')
        cmd=[str(self.exe if s0 else self.tools[entry]),*args]
        try:
            return self.invoke(self,name,'s0-b9' if s0 else 'static',self.work,cmd,inputs or {})[0]
        finally:
            self.account['calls']=self.calls

    def llvm(self,name,blob):
        return self.call(name,'llvm-readobj',FLAGS,{'pair.obj':blob})

    def generate(self,key,source,inputs):
        args=['run',source.name,'--no-project','--input','frame.txt','--json','--steps',str(LIMITS['s0_steps_per_call'])]
        return receipt(self.call(key,'s0',args,{'frame.txt':self.encode(inputs)}))


@contextmanager
def phase(base,name,cap,files,exe=None):
    budget.HERE,budget.BASE=HERE,base
    need(all(LIMITS[k]==v for k,v in read(ROOT/'experiments/b5/contract.json')['limits'].items()
             if k!='scope'),'meter limits')
    with budget.action(name,cap) as (folder,account,meter):
        write(folder/'sources.json',sources(files))
        try:
            if exe is None:
                yield folder,None
            else:
                need(digest(exe)==read(ENV)['s0'],'S0 version')
                tools={str(p):digest(p) for p in [exe,*paths().values()]}
                write(folder/'environment.json',dict(tools=tools,python=sys.version,os=platform.platform()))
                with TemporaryDirectory(dir=ROOT/'target',prefix='b9-') as tmp:
                    work=Path(tmp)
                    for entry in (SOURCE,EMIT):
                        (work/entry.name).write_bytes(entry.read_bytes())
                    with gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf8') as log:
                        yield folder,Batch(exe,work,log,meter,account,cap)
                    need(all(digest(work/e.name)==digest(e) for e in (EMIT,SOURCE)),'entry drift')
                need(all(digest(Path(k))==v for k,v in tools.items()),'tool drift')
            need(sources(files)==read(folder/'sources.json') and cap==account['calls'],'drift or count')
        except BaseException:
            # A failed preflight may be followed by a separately named correction.
            for f in files:
                if f.parent in (HERE,SOURCE.parent):
                    (folder/(f.name+'.txt')).write_bytes(f.read_bytes())
            raise


def options(parser):
    parser.add_argument('--ccl',type=Path,default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    dest=parser.add_mutually_exclusive_group(required=True)
    dest.add_argument('--trial')
    dest.add_argument('--record',action='store_true')
    args=parser.parse_args()
    base=BASE
    if args.trial is not None:
        need(args.trial.isascii() and args.trial.isalnum(),'trial')
        base=ROOT/'target'/('b9-'+args.trial)
        need(base.resolve().parent==(ROOT/'target').resolve(),'path')
    return args,base
