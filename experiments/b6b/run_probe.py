"""Metered B6b phases. --trial always creates a separate namespace under target."""
import argparse
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path
import platform
import subprocess
import sys
from tempfile import TemporaryDirectory

from protocol import (HERE, ROOT, EX, VM, SPEC, OLD, MA, S0_ENV, check, batch_program,
                      scheduled, dispatch, data_for, parse)
sys.path.insert(0, str(ROOT))
from experiments.b5 import budget
from experiments.b5.budget import read, write, digest

BASE = ROOT/'docs/evidence/b6b'
FILES = [VM, OLD, S0_ENV, MA/'expand.ma', MA/'loop.ma', EX/'a.ma', EX/'b.ma', EX/'window.cclng',
         HERE/'contract.json', HERE/'run_probe.py', HERE/'protocol.py',
         *(ROOT/'experiments'/p for p in ('b5/budget.py','b2/run.py','b2/reference.py',
             'e1/v1/meter.py','b2d/oracle.py','b4/review.py'))]


def sources():
    return {**{p.relative_to(ROOT).as_posix():digest(p) for p in FILES},
            'batch.cclng':sha256(batch_program()).hexdigest()}


def signature(seq):
    return sha256(json.dumps(seq, separators=(',',':')).encode()).hexdigest()


def simulate():
    from experiments.b2d.oracle import assemble, replay
    from experiments.b4.review import source_result
    observed, controls, answers = {}, {}, {}

    def record(name,status,ns):
        check(name not in controls, name)
        controls[name] = status

    def send(name,p):
        group,route,window = name.split('/')
        build = window == 'build'
        first = 10 if build else 4
        offset = first + (p[4] if build else p[0])
        src = p[first:offset]
        image = assemble(src)
        check(image is not None and len(p)<=10000, name)
        results = []
        for _ in range(1 if build else p[2]):
            if build:
                check(p[:4]==[5,8,0,0] and p[6]==p[9]==0 and p[7:9]==[65536,512],
                      'generator envelope')
                fuel,cap = p[7:9]
                data = p[offset:]
                offset = len(p)
            else:
                m, fuel, cap = p[offset:offset+3]
                data = p[offset+3:offset+3+m]
                offset += m + 3
                check(len(data)==m and data[0]==p[1],name)
            out = replay(image,data,8,fuel,cap,0)[0]
            check(out==source_result(src,data,fuel,cap,0),name)
            results.append(out)
        check(len(p)==offset and name not in observed,name)
        flat = [word for receipt in results for word in receipt]
        observed[name] = [signature(p),signature(flat)]
        if not build:
            if window in ('edges','tight'):
                answers[name] = results
            key = (group,window)
            if window!='tight':
                view = [r[:1]+r[2:] for r in results]
                check(answers.setdefault(key,view)==view,name)
        return flat

    dispatch(send,record)
    jobs = scheduled()
    check(list(observed)==jobs and len(jobs)==len(set(jobs))==96, 'coverage')
    check(len(controls)==118 and Counter(controls.values()) ==
          Counter({'pass':88,'wrong':12,'stale':6,'unknown':4,'revoked':4,'invalid':4}), 'gates')
    for route in 'FGH':
        a, b = (answers[k+'2/'+route+'/edges'] for k in 'AB')
        check(a[1][4:]==[1,9,2] and b[1][4:]==[-1,1,2] and a[2][4:]==[9,1,2],route)
        check(a[6][0:3:2]==[3,1] and b[7][0:3:2]==[4,2], 'fault order')
        check(answers['A4/'+route+'/edges'][1][0:3:2]==[3,3], 'short')
    check(answers['A2/H/tight'][1]==[5,13,2,0] and
          answers['A2/G/tight'][0]==[0,10,2,0,1,2] and
          answers['A2/F/tight'][1]==[0,13,2,0,1,2], 'tight')
    return dict(schedule=jobs, predicted=observed, controls=controls,
                hand={k:v for k,v in answers.items() if isinstance(k,str)})


class Run:
    def __init__(self,work,exe,meter,account,log,plan):
        sys.path.insert(0,str(ROOT/'experiments/b2'))
        from run import Public, encode
        self.capture, self.encode = Public.call, encode
        self.account,self.work,self.exe,self.meter,self.log = account,work,exe,meter,log
        self.calls = self.seq = 0
        self.prior = Counter()
        self.plan,self.events,self.cost = plan,[],{}

    def gate(self,name,status,ns):
        self.events.append(dict(name=name,status=status,ns=ns,before=self.calls))
        check(self.plan['controls'][name]==status,name,'gate mismatch')

    def send(self,name,packet):
        check(self.calls < len(self.plan['schedule']) and name==self.plan['schedule'][self.calls],name)
        build = name.endswith('/build')
        code = VM.name if build else 'batch.cclng'
        if not build:
            check(self.events[-1]['name']==name and self.events[-1]['status']=='pass',name,'grant')
        args = [str(self.exe),'run',code,'--no-project','--input','frame.txt','--json',
                '--steps',str(SPEC['limits']['s0_steps_per_call'])]
        payload = self.encode(packet)
        try:
            stdout,err = self.capture(self,name,'s0-b6b',self.work,args,{'frame.txt':payload})
        finally:
            self.account['calls']=self.calls
        doc = json.loads(stdout)
        stats = doc['stats']
        check(not err and doc['fault'] is None and stats['live_bytes']==stats['live_buffers']==0,name)
        out = list(map(int,doc['output']))
        # Compare outside the guest, after recording the actual call. No expected output is fed back.
        check(self.plan['predicted'][name]==[signature(packet),signature(out)],name,'unexpected receipt')
        group, _, window = name.split('/')
        parts = [out] if build else parse(out,data_for(group[0],int(group[1]),window))
        self.cost[name] = dict(steps=stats['steps'],peak=stats['peak_bytes'],input_bytes=len(payload),
                               stdout_bytes=len(stdout),fetch=sum(x[1] for x in parts),
                               source_words=packet[4] if build else packet[0])
        return out


def execute(folder,account,meter,plan,exe):
    check(digest(exe)==read(S0_ENV)['s0'], 'S0 identity')
    src = sources()
    write(folder/'sources.json', src)
    write(folder/'environment.json',dict(s0=digest(exe),python=sys.version,os=platform.platform()))
    (folder/'batch.cclng').write_bytes(batch_program())
    with TemporaryDirectory(dir=ROOT/'target', prefix='b6b-') as tmp:
        work = Path(tmp)
        (work/VM.name).write_bytes(VM.read_bytes())
        (work/'batch.cclng').write_bytes((folder/'batch.cclng').read_bytes())
        with gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf8') as log:
            test = Run(work,exe,meter,account,log,plan)
            try:
                dispatch(test.send,test.gate)
                check(list(test.cost)==plan['schedule'] and len(test.events)==len(plan['controls']),
                      'incomplete')
                check(sources()==src and digest(exe)==read(S0_ENV)['s0']
                      and digest(work/VM.name)==digest(VM)
                      and digest(work/'batch.cclng')==src['batch.cclng'], 'identity')
            finally:
                write(folder/'gates.json',test.events)
                write(folder/'cost.json',test.cost)


def main(args):
    base = BASE
    if args.trial is not None:
        check(args.trial.isascii() and args.trial.isalnum(),'trial')
        base = ROOT/'target'/('b6b-'+args.trial)
        check(base.resolve().parent==(ROOT/'target').resolve(),'path')
    budget.HERE, budget.BASE = HERE,base
    check(all(SPEC['limits'][k]==v for k,v in read(ROOT/'experiments/b5/contract.json')['limits'].items()
              if k!='scope'), 'limits')
    if args.phase != 'precheck':
        actions = [json.loads(line) for line in (base/'usage.jsonl').read_bytes().splitlines()]
        need = ['precheck-02'] if args.phase=='run' else ['precheck-02','run']
        check([t['action'] for t in actions if t['passed']]==need,'phase')
        check(sources()==read(base/'precheck-02/sources.json'),'precheck drift')
    jobs = scheduled()
    check(len(jobs)==len(set(jobs))==96,'plan')
    with budget.action(('precheck-02' if args.phase=='precheck' else args.phase),len(jobs) if args.phase=='run' else int(args.phase=='precheck')) as (folder,account,meter):
        if args.phase=='precheck':
            write(folder/'sources.json',sources())
            write(folder/'predictions.json',simulate())
            exe=args.ccl.resolve(strict=True)
            check(digest(exe)==read(S0_ENV)['s0'], 'S0 identity')
            with TemporaryDirectory(dir=ROOT/'target',prefix='b6b-') as tmp:
                (Path(tmp)/'batch.cclng').write_bytes(batch_program())
                cmd=[str(exe),'check','batch.cclng','--no-project','--json']
                account['calls']=1
                proc=subprocess.run(cmd,cwd=tmp,capture_output=True,timeout=15)
                write(folder/'syntax.json',dict(code=proc.returncode, args=cmd, s0=digest(exe),
                      stdout=proc.stdout.decode('utf8'),stderr=proc.stderr.decode('utf8')))
                check(proc.returncode==0,'syntax',proc.stdout[:390],proc.stderr[:390])
        elif args.phase=='run':
            plan = read(base/'precheck-02/predictions.json')
            check(jobs==plan['schedule'],'schedule change')
            execute(folder,account,meter,plan,args.ccl.resolve(strict=True))
        else:
            check(digest(base/'run/batch.cclng')==read(base/'run/sources.json')['batch.cclng'],
                  'batch digest')
            from review import review
            write(folder/'source.json', {'experiments/b6b/review.py':digest(HERE/'review.py')})
            write(folder/'independent.json',review(base))


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('phase',choices=['precheck','run','review'])
    parser.add_argument('--ccl', type=Path, default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    dest=parser.add_mutually_exclusive_group(required=True)
    dest.add_argument('--trial')
    dest.add_argument('--record',action='store_true')
    main(parser.parse_args())
