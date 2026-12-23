"""Execute under a local fixed job grant. Candidate sees only the packet, not the evaluator."""
from collections import Counter
import argparse
import gzip
import json
import platform
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

from budget import action, BASE, HERE, ROOT, read, write, digest
from cases import plan, GRID
from semantics import check
sys.path.insert(0,str(ROOT/'experiments/b2'))
from run import Public, encode

PROGRAM = ROOT/'examples/b5/chain.cclng'
OLD = ROOT/'examples/b4/verify_run.cclng'
DEMO = ROOT/'examples/b5/events.txt'
STEPS = '24000000'


class Permit:
    """One in-flight result. The launcher retains the handle, never the VM."""
    def __init__(self,packet,epoch):
        self.grant = (tuple(packet),epoch)
        self.handle = object()

    def accept(self,handle,packet,epoch,authorized,trace):
        if self.handle is None or self.handle is not handle:
            return None
        self.handle = None
        if not authorized or (tuple(packet),epoch)!=self.grant:
            return None
        count = {2:2,3:3,4:3,5:1}.get(packet[0],0)
        split = 4*count
        if (not count or len(trace)<split or any(trace[i] or trace[i+3] for i in range(0,split,4))
                or len(trace)-split!=trace[split-2] or not 0<=trace[split-2]<=packet[8]):
            return None
        return trace[split:]


class Test(Public):
    def __init__(self,folder,work,exe,account,meter):
        self.folder,self.work,self.exe = folder,work,exe
        self.account,self.meter = account,meter
        self.calls = self.seq = 0
        self.prior = Counter()
        self.log = gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf8')
        self.rows = {}

    def run_one(self,name,packet,old=False):
        prog = OLD if old else PROGRAM
        role = 's0-split' if old else 's0-chain'
        args = [self.exe,'run',prog.name,'--no-project','--input','frame.txt','--json','--steps',STEPS]
        check(name not in self.rows and self.calls<87,name,'planned')
        try:
            report = json.loads(self.call(name,role,self.work,args,{'frame.txt':encode(packet)})[0])
        finally:
            self.account['calls'] = self.calls
        stats = report['stats']
        check(report['fault'] is None and not stats['live_buffers'] and not stats['live_bytes'],name,'S0')
        out = list(map(int,report['output']))
        self.rows[name] = dict(trace=out,steps=stats['steps'],peak=stats['peak_bytes'])
        return out

    def split(self,key,p):
        # Construct a B4 request from the actual preceding job output, never from the oracle.
        mode,_,s,i,a,n,b,f,c,m = p[:10]
        start = 10 if mode==2 else 12
        src = p[start:start+s]
        image = p[start+s:start+s+i]
        app = p[start+s+i:start+s+i+a]
        data = p[start+s+i+a:]
        check(mode in (2,3) and len(data)==n,key)
        todo = [(app,b,512,300),(data,f,c,m)]
        if mode==3:
            todo.insert(0,(src,p[10],512,300))
        combined = []
        for j,(values,fuel,cap,slots) in enumerate(todo):
            packet = (1,8,len(src),len(image),len(values),fuel,cap,slots)+src+image+values
            reply = self.run_one(f'split/{key}/{j}',packet,True)
            combined.extend(reply[:4])
            if reply[0]:
                check(len(reply)==4,key,'leak')
                break
            check(len(reply)==4+reply[2],key,'length')
            if j==len(todo)-1:
                combined.extend(reply[4:])
            else:
                src,image = values,tuple(reply[4:])
        return combined

    def run(self,jobs):
        expected = read(BASE/'precheck/predictions.json')
        check(set(expected)==set(jobs) and DEMO.read_bytes()==encode(jobs['events/4']),'test set')
        for epoch,(key,packet) in enumerate(jobs.items(),1):
            permit = Permit(packet,epoch)
            local = permit.handle
            trace = self.run_one(key,packet)
            body = permit.accept(local,packet,epoch,True,trace)
            self.rows[key]['delivered'] = body
            check(trace==expected[key],key,'disagreement',trace[:16],expected[key][:16])
            check(permit.accept(local,packet,epoch,True,trace) is None,'duplicate')
            if key=='events/4':
                controls = {}
                for name in ('revoked','epoch','packet','other-call'):
                    alt = Permit(packet,epoch)
                    grant = packet if name!='packet' else jobs['one-root/4']
                    origin = local if name=='other-call' else alt.handle
                    controls[name] = alt.accept(origin,grant,epoch+(name=='epoch'),name!='revoked',trace) is None
                write(self.folder/'policy.json',controls)
                check(all(controls.values()),'reception')
            if key.split('/')[0] in GRID and packet[0] in (2,3):
                check(self.split(key,packet)==trace,key,'split')
        check(self.calls==87,'coverage')


def main(batch,exe):
    check(batch.startswith('public-') and batch[7:].isdigit(),'new batch')
    exe = exe.resolve(strict=True)
    with action(batch,87) as (folder,account,meter):
        inputs = read(BASE/'precheck/inputs.json')
        check(all(digest(ROOT/k)==v for k,v in inputs.items()),'precheck drift')
        for p in [PROGRAM,OLD,DEMO,HERE/'runner.py',ROOT/'experiments/b2/run.py',
                  ROOT/'experiments/b2/reference.py',ROOT/'experiments/e1/v1/meter.py',
                  BASE/'precheck/predictions.json',BASE/'precheck/inputs.json']:
            inputs[p.relative_to(ROOT).as_posix()] = digest(p)
        write(folder/'sources.json',inputs)
        with zipfile.ZipFile(folder/'snapshot.zip','x',compression=zipfile.ZIP_DEFLATED) as z:
            for path in inputs:
                z.write(ROOT/path,path)
        write(folder/'environment.json',dict(s0=digest(exe),python=sys.version,os=platform.platform()))
        with tempfile.TemporaryDirectory(dir=ROOT/'target',prefix='b5-') as tmp:
            work = Path(tmp)
            for p in [PROGRAM,OLD]:
                shutil.copyfile(p,work/p.name)
            tester = Test(folder,work,exe,account,meter)
            try:
                tester.run(dict(plan()))
                check(all(digest(ROOT/p)==v for p,v in inputs.items()),'drift')
                check(set(x.name for x in work.iterdir())=={PROGRAM.name,OLD.name,'frame.txt'},'files')
            finally:
                tester.log.close()
                write(folder/'rows.json',tester.rows)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('batch')
    parser.add_argument('--ccl',type=Path,required=True)
    args = parser.parse_args()
    main(args.batch,args.ccl)
