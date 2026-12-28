"""Static B8. All target artifacts remain data, including both GCC objects."""
import argparse
from collections import Counter
import gzip
import importlib.util
import json
from pathlib import Path
import platform
import shutil
import sys
from tempfile import TemporaryDirectory

from audit import (BASE, ROOT, HERE, CASES, PAIRS, check, audit, hand, listing,
                   interpret, need, math_value, packets)
sys.path.insert(0,str(ROOT))
from experiments.b5 import budget
from experiments.b5.budget import digest, read, write

EX=ROOT/'examples/b8'
NATIVE=ROOT/'experiments/native-core/v2'
ENV=ROOT/'docs/evidence/b5/public-01/environment.json'
FILES=[HERE/n for n in ('run_probe.py','review.py','audit.py','contract.json','cases.json','leaf.c')]
FILES+=[EX/'direct.cclng',EX/'emit.cclng',ENV]
FILES+=[NATIVE/n for n in ('runtime.h','host_input.h','emit_c.py')]
FILES+=[ROOT/'experiments'/n for n in ('b2/run.py','b2/reference.py','b5/budget.py','e1/v1/meter.py')]
STAGES={'precheck':3,'run':64,'review':0}


def manifest():
    return {p.relative_to(ROOT).as_posix():digest(p) for p in FILES}


class Batch:
    def __init__(self,folder,work,exe,log,meter,account):
        sys.path.insert(0,str(ROOT/'experiments/b2'))
        from run import Public,encode
        self.invoke,self.encode=Public.call,encode
        self.folder,self.work,self.exe,self.log,self.meter,self.account=folder,work,exe,log,meter,account
        self.calls=self.seq=0
        self.prior=Counter()
        self.gcc=Path(shutil.which('gcc')).resolve(strict=True)
        self.objdump=Path(shutil.which('objdump')).resolve(strict=True)
        need(digest(exe)==read(ENV)['s0'],'S0 identity')
        self.identity={str(k):digest(k) for k in (exe,self.gcc,self.objdump)}
        write(folder/'environment.json',dict(tools=self.identity,os=platform.platform(),python=sys.version))
        for name in ('direct.cclng','emit.cclng'):
            (work/name).write_bytes((EX/name).read_bytes())

    def call(self,name,args,inputs=None):
        role='s0-b8' if args[0]==self.exe else 'static'
        if role=='s0-b8':
            need(self.calls<STAGES[self.account['action']],'unexpected S0 call')
        try:
            return self.invoke(self,name,role,self.work,list(map(str,args)),inputs or {})[0]
        finally:
            self.account['calls']=self.calls

    def disassemble(self,blob):
        args=[self.objdump,'-D','-z','-w','-b','binary','-m','i386:x86-64','-M','intel','leaves.bin']
        return self.call('decode',args,{'leaves.bin':blob})

    def objects(self):
        # The S0 frontend and established v2 lowerer produce the actual direct-program C.
        ir=self.call('IR',[self.exe,'emit-ir','direct.cclng','--no-project'])
        spec=importlib.util.spec_from_file_location('b8_native_control',NATIVE/'emit_c.py')
        lower=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lower)
        generated=lower.lower(json.loads(ir)).encode()
        result={}
        for stem,source in (('direct',generated),('leaf',(HERE/'leaf.c').read_bytes())):
            # -c only. Neither object is linked or loaded.
            self.call(stem+'/gcc',[self.gcc,'-std=c11','-O2','-fno-fast-math','-ffp-contract=off',
                      '-fexcess-precision=standard','-I',NATIVE,'-c',stem+'.c','-o',stem+'.o'],
                      {stem+'.c':source})
            blob=(self.work/(stem+'.o')).read_bytes()
            need(blob[:2]==b'\x64\x86',stem,'COFF machine')
            report=self.call(stem+'/object',[self.objdump,'-h','-d','-w','-M','intel',stem+'.o'],
                             {stem+'.o':blob})
            need(b'pe-x86-64' in report and (stem!='leaf' or b'<leaf>:' in report),stem,'object')
            result[stem]=dict(c_bytes=len(source),object_bytes=len(blob))
        return result

    def precheck(self):
        probe=hand()
        for entry in ('direct.cclng','emit.cclng'):
            self.call('check/'+entry,[self.exe,'check',entry,'--no-project','--json'])
        probe['tool_versions']={}
        for path in (self.gcc,self.objdump):
            probe['tool_versions'][path.name]=self.call(path.name,[path,'--version']).decode().splitlines()[0]
        triple=self.call('machine',[self.gcc,'-dumpmachine']).decode().strip()
        need(triple=='x86_64-w64-mingw32',triple)
        probe['target']=triple
        example=bytes.fromhex(probe['accepted'])
        asm=listing(self.disassemble(example),example)
        for x,y in PAIRS:
            need(interpret(asm,0,len(example),x,y)==math_value(probe['program'],x,y),'hand decode')
        wide=bytes.fromhex('89 c8 05 00 00 00 80 70 03 48 98 c3 b8 01 00 00 80 c3')
        check([0,1,2,-2147483648],wide)
        check([0,1,2,-2147483648],wide[:2]+b'\x81\xc0'+wide[3:])
        probe['objects']=self.objects()
        probe['jobs']=[k for k,_,_ in packets()]
        need(len(set(probe['jobs']))==len(probe['jobs'])==64,'plan')
        write(self.folder/'plan.json',probe)

    def run(self):
        need(self.identity==read(self.folder.parent/'precheck/environment.json')['tools'],'identity')
        jobs=read(self.folder.parent/'precheck/plan.json')['jobs']
        blobs=[]
        for expected,(name,entry,frame) in zip(jobs,packets(),strict=True):
            need(name==expected,name)
            args=[self.exe,'run',entry,'--no-project','--input','frame.txt','--json','--steps','24000000']
            doc=json.loads(self.call(name,args,{'frame.txt':self.encode(frame)}))
            need(doc['fault'] is None and doc['stats']['live_bytes']==doc['stats']['live_buffers']==0,name)
            out=list(map(int,doc['output']))
            if entry=='direct.cclng':
                p=frame[1:1+frame[0]]
                need(out==[math_value(p,x,y) for x,y in PAIRS],name)
            elif name.startswith('bad'):
                need(out==[-1],name)
            else:
                blob=bytes(out)
                check(frame[1:],blob)
                blobs.append(blob)
        need(len(blobs)==32,'outputs')
        self.disassemble(b''.join(blobs))


def main(args):
    base=BASE
    if args.trial is not None:
        need(args.trial.isascii() and args.trial.isalnum(),'trial')
        base=ROOT/'target'/('b8-'+args.trial)
        need(base.resolve().parent==(ROOT/'target').resolve(),'path')
    budget.HERE,budget.BASE=HERE,base
    limits=read(HERE/'contract.json')['limits']
    need(all(limits[k]==v for k,v in read(ROOT/'experiments/b5/contract.json')['limits'].items()
             if k!='scope'),'limits')
    phase=args.phase
    if phase!='precheck':
        ledger=[json.loads(line) for line in (base/'usage.jsonl').read_bytes().splitlines()]
        need([r['action'] for r in ledger if r['passed']]==list(STAGES)[:list(STAGES).index(phase)]
             and manifest()==read(base/'precheck/sources.json'),'previous phase')
    with budget.action(phase,STAGES[phase]) as (folder,account,meter):
        write(folder/'sources.json',manifest())
        if phase=='review':
            write(folder/'report.json',audit(base))
        else:
            with TemporaryDirectory(dir=ROOT/'target',prefix='b8-') as tmp:
                with gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf8') as log:
                    batch=Batch(folder,Path(tmp),args.ccl.resolve(strict=True),log,meter,account)
                    if phase=='precheck':
                        batch.precheck()
                    else:
                        batch.run()
                    need(all(digest(Path(k))==h for k,h in batch.identity.items()),'tool change')
        need(account['calls']==STAGES[phase] and manifest()==read(folder/'sources.json'),'inputs')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('phase',choices=list(STAGES))
    parser.add_argument('--ccl',type=Path,default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    dest=parser.add_mutually_exclusive_group(required=True)
    dest.add_argument('--trial')
    dest.add_argument('--record',action='store_true')
    main(parser.parse_args())
