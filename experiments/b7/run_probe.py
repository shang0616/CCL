"""Metered B7. Check, run and audit are separate processes. No historical execution."""
import argparse
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import gzip
import sys
import platform

from workload import (ROOT, M, B4, B5, T, V, ENV, EVENT, APP, BUILD, FULL, RET, words, sources,
                      seed, machine, direct, bind, link, require, variants, verifier)
sys.path.insert(0,str(ROOT))
from experiments.b5 import budget
from experiments.b5.budget import write, read, digest

HERE = Path(__file__).resolve().parent
LIMITS = read(HERE/'contract.json')['limits']
BASE = ROOT/'docs/evidence/b7'
INPUTS = [T,V,M,B4,B5,EVENT,ENV,HERE/'contract.json',HERE/'workload.py',HERE/'preflight.py',
          HERE/'run_probe.py',HERE/'review.py',*(ROOT/'experiments'/p for p in
          ('b2/run.py','b2/reference.py','b2d/oracle.py','b4/review.py','b5/budget.py','e1/v1/meter.py'))]


def manifest():
    return {p.relative_to(ROOT).as_posix():digest(p) for p in INPUTS}


def transact(send,events):
    def build(name,vm,packet):
        out=send(name,vm,packet)
        require(out[0]==out[3]==0 and 4<=out[2]==len(out)-4<=512,name,out[:4])
        return out[4:]

    t=build('seed/T',B5,seed())
    v=build('seed/V',M,machine(t,words(V),BUILD))
    start=send('seed/check',B4,direct(words(V),v,verifier(RET,[4,1,0,0]),[FULL,1,0]))
    require(start[0]==0 and start[2:]==[1,0,1],'seed check')
    for key,(s,data) in sources().items():
        image=build('build/'+key,M,machine(t,s,BUILD))
        for variant,src,img,xs,fuel in variants(key,s,image,data):
            name='case/'+key+'/'+variant
            ticket=bind(src,img,xs,fuel)
            response=send(name+'/V',M,machine(v,verifier(src,img),[fuel,1,0]))
            status=link(bind(src,img,xs,fuel),True,ticket,response)
            event=dict(name=name,status=status,controls=[])
            events.append(event)
            application=None
            if status=='grant':
                if variant=='base':
                    # Each negative has the same successful V receipt and a changed request or grant.
                    for active,req in [(False,ticket),(True,bind(src,img,xs+[1],fuel)),
                                       (True,bind(src,img+img[-4:],xs,fuel)),
                                       (True,bind(src+RET,img,xs,fuel))]:
                        decision=link(req,active,ticket,response)
                        event['controls'].append(dict(request=req,active=active,result=decision))
                        require(decision=='unbound',name,'unbound handoff')
                application=send(name+'/app',M,machine(img,xs,APP))

            # Baseline after the decision. It never serves as a fallback.
            ref=send(name+'/B4',B4,direct(src,img,xs,APP))
            if status=='unresolved':
                require(fuel==1 and ref[0]==0,name,status)
            elif status=='grant':
                require(ref==application and ref[0]!=9,name,'effect disagreement')
            else:
                require(status=='reject' and ref==[9,0,0,0],name,'unexpected refusal')


class Batch:
    def __init__(self,exe,work,meter,log,account):
        sys.path.insert(0,str(ROOT/'experiments/b2'))
        from run import Public,encode
        self.invoke,self.encode=Public.call,encode
        self.work,self.exe,self.meter,self.log,self.account=work,exe,meter,log,account
        self.calls=self.seq=0
        self.prior=Counter()
        self.cost={}

    def send(self,name,vm,packet):
        require(self.calls<77 and name not in self.cost,'call bound')
        home=self.work/('reference' if vm==B4 else 'seed' if vm==B5 else 'machine')
        require(digest(home/vm.name)==digest(vm),'entry change')
        args=[str(self.exe),'run',vm.name,'--no-project','--input','frame.txt','--json',
              '--steps',str(LIMITS['s0_steps_per_call'])]
        wire=self.encode(packet)
        try:
            output,err=self.invoke(self,name,'s0-b7',home,args,{'frame.txt':wire})
        finally:
            self.account['calls']=self.calls
        doc=json.loads(output)
        stats=doc['stats']
        require(not err and doc['fault'] is None and stats['live_bytes']==stats['live_buffers']==0,name)
        result=list(map(int,doc['output']))
        self.cost[name]=dict(steps=stats['steps'],peak=stats['peak_bytes'],fetch=result[1],
                             input_bytes=len(wire),stdout_bytes=len(output),head=result[:4])
        return result


def execute(exe,folder,meter,account):
    require(digest(exe)==read(ENV)['s0'],'unrecognized S0')
    write(folder/'environment.json',dict(s0=digest(exe),os=platform.platform(),python=sys.version))
    events=[]
    with TemporaryDirectory(dir=ROOT/'target',prefix='b7-') as tmp:
        work=Path(tmp)
        for path,vm in [('reference',B4),('seed',B5),('machine',M)]:
            (work/path).mkdir()
            (work/path/vm.name).write_bytes(vm.read_bytes())
        with gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf8') as log:
            batch=Batch(exe,work,meter,log,account)
            try:
                transact(batch.send,events)
                require(digest(exe)==read(ENV)['s0'] and manifest()==read(folder/'sources.json'),'identity')
            finally:
                write(folder/'gates.json',events)
                write(folder/'cost.json',batch.cost)
    # Check intended coverage after the actual chain has finished.
    plan=read(folder.parent/'precheck-02/predictions.json')
    require(list(batch.cost)==plan['jobs'] and all(
            plan['answers'][e['name']]['verdict']==e['status'] for e in events),'coverage')


def main(args):
    base=BASE
    if args.trial is not None:
        require(args.trial.isascii() and args.trial.isalnum(),'trial')
        base=ROOT/'target'/('b7-'+args.trial)
        require(base.resolve().parent==(ROOT/'target').resolve(),'path')
    budget.HERE,budget.BASE=HERE,base
    require(all(LIMITS[k]==v for k,v in read(ROOT/'experiments/b5/contract.json')['limits'].items()
                if k!='scope'),'budget')
    if args.phase!='precheck':
        actions=[json.loads(x) for x in (base/'usage.jsonl').read_bytes().splitlines()]
        need=['precheck-02'] if args.phase=='run' else ['precheck-02','run']
        require([t['action'] for t in actions if t['passed']]==need and
                manifest()==read(base/'precheck-02/sources.json'),'phase or identity')
    phase='precheck-02' if args.phase=='precheck' else args.phase
    with budget.action(phase,77 if args.phase=='run' else 0) as (folder,account,meter):
        write(folder/'sources.json',manifest())
        if args.phase=='precheck':
            from preflight import simulate
            write(folder/'predictions.json',simulate())
        elif args.phase=='run':
            execute(args.ccl.resolve(strict=True),folder,meter,account)
        else:
            from review import review
            result=review(base)
            write(folder/'independent.json',result)
            require([result[k] for k in ('calls','cases','accepted','rejected','unresolved','builds')]==
                    [77,30,10,18,2,4],'audit scope')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('phase',choices=['precheck','run','review'])
    parser.add_argument('--ccl',type=Path,default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    dest=parser.add_mutually_exclusive_group(required=True)
    dest.add_argument('--trial')
    dest.add_argument('--record',action='store_true')
    main(parser.parse_args())
