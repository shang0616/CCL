"""B5 follow-up, separate from the primary comparison. Seven calls, same total cap.

Give the S0 child an empty PATH and only a copied executable, source and frame
in a fresh working directory. No assertion about system libraries or sandboxing.
Use two different historical algorithms in both directions. Require an exact
source-level match including resource stops, and no accepted prefix at two
forced S0 interruptions. Stop at the first unexplained difference.
"""
import argparse
import base64
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time

from budget import action, BASE, ROOT, HERE, digest, read, write
from cases import T, Job
from semantics import expected, check

PREFIX = ROOT/'examples/b2d/prefix.ma'
PROGRAM = ROOT/'examples/b5/chain.cclng'
DEMO = ROOT/'examples/b5/events.txt'
FULL = 24000000


def scenarios(full_steps):
    p = tuple(map(int,PREFIX.read_bytes().split()))
    yield 'demo',DEMO.read_bytes(),FULL
    for name,seed,other in [('P-P',p,()),('P-T',p,T),('T-P',T,p)]:
        job = Job(producer=seed,replacement=other,data=(2,2,-2,1,2,-1,2,-2))
        yield name,''.join(f'{x}\n' for x in job.request()).encode(),FULL
    yield 'during-build',DEMO.read_bytes(),full_steps-100000
    yield 'during-output',DEMO.read_bytes(),full_steps-5
    yield 'restart',DEMO.read_bytes(),FULL


def accepted(code,report):
    if code!=0 or report.get('fault',True) is not None or 'output' not in report:
        return None
    trace = list(map(int,report['output']))
    if len(trace)<12 or any(trace[i] for i in (0,3,4,7,8,11)) or len(trace)!=12+trace[10]:
        return None
    return trace[12:]


def run(exe,folder,account,meter):
    primary = BASE/'public-01'
    check(read(primary/'environment.json')['s0']==digest(exe),'executable')
    full_steps = read(primary/'rows.json')['events/4']['steps']
    write(folder/'sources.json',{p.relative_to(ROOT).as_posix():digest(p)
          for p in (PREFIX,PROGRAM,DEMO,HERE/'isolation.py',HERE/'cases.py',HERE/'semantics.py')})
    rows = {}
    for key,wire,limit in scenarios(full_steps):
        prediction,_ = expected(tuple(map(int,wire.split())))
        with tempfile.TemporaryDirectory(dir=ROOT/'target',prefix='minimal-') as tmp:
            root = Path(tmp)
            worker = root/'ccl.exe'
            shutil.copyfile(exe,worker)
            shutil.copyfile(PROGRAM,root/PROGRAM.name)
            (root/'request.txt').write_bytes(wire)
            files = {p.name:digest(p) for p in root.iterdir()}
            args = [worker,'run',PROGRAM.name,'--no-project','--input','request.txt',
                    '--json','--steps',str(limit)]
            account['calls'] += 1
            start = time.perf_counter_ns()
            res = subprocess.run(args,input=b'',capture_output=True,timeout=45,cwd=root,
                env={'SystemRoot':os.environ['SystemRoot'],'PATH':''})
            dt = time.perf_counter_ns()-start
            raw = {k:base64.b64encode(v).decode() for k,v in
                   dict(request=wire,stdout=res.stdout,stderr=res.stderr).items()}
            post = {p.name:digest(p) for p in root.iterdir()}
            write(folder/(key+'.json'),dict(raw=raw,files=files,post=post,argv=args[1:],code=res.returncode,
                                            wall_ns=dt,meter=meter.sample()))
            report = json.loads(res.stdout)
            body = accepted(res.returncode,report)
            out = list(map(int,report.get('output',[])))
            rows[key] = dict(limit=limit,observed=out,accepted=body,steps=report.get('stats',{}).get('steps'),
                             status=report.get('status'),fault=report.get('fault'))
            check(files==post and files['ccl.exe']==digest(exe),key,'files')
            if limit==FULL:
                check(res.returncode==0 and not report.get('fault') and out==prediction,key,'behavior')
                check(body==(prediction[12:] if len(prediction)>=12 and not prediction[8] else None),key,'delivery')
            else:
                check(body is None and res.returncode!=0 and 'E_STEPS' in str(report),key,'fault')
    write(folder/'summary.json',rows)
    print({k:(v['steps'],v['observed'][:12],v['accepted']) for k,v in rows.items()})


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--ccl',type=Path,required=True)
    args = parser.parse_args()
    with action('minimal',7) as context:
        run(args.ccl.resolve(strict=True),*context)
