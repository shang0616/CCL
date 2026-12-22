"""B2c. One supervised build, then Windows command files with local inputs only."""
import argparse
from pathlib import Path
import json
import os
import shutil
import subprocess
import tempfile
import time
import traceback

from run import ROOT, BASE, EX, HERE, Meter, check, digest, encode, parse, put, size
import reference as ref

TASK=[-2147483648,9,-4,9,0,2147483647,11]


def run(out,folder,prior):
    guest=folder/'guest.exe'
    gcc=shutil.which('gcc')
    args=[gcc,'-std=c99','-O2','-Wall','-Wextra','-Werror',str(HERE/'runner.c'),'-o',str(guest)]
    build=subprocess.run(args,timeout=20,capture_output=True)
    put(out/'build.json',dict(argv=args,code=build.returncode,gcc=digest(Path(gcc)),
                              stderr=build.stderr.decode(errors='replace'),stdout=build.stdout.decode(errors='replace')))
    check(build.returncode==0,'compiler')
    images=[HERE/'clean.py',HERE/'chain.json',HERE/'chain.cmd',HERE/'runner.c',EX/'assembler.ma',
            EX/'reverse.ma',prior/'g2.txt']
    cmd=Path(os.environ['SystemRoot'])/'System32/cmd.exe'
    put(out/'inputs.json',dict(required={p.relative_to(ROOT).as_posix():digest(p) for p in images},
                               guest_sha256=digest(guest),guest_bytes=guest.stat().st_size,
                               cmd_sha256=digest(cmd),command='cmd.exe /d /q /v:off /c chain.cmd',
                               env=['SystemRoot','ComSpec','PATH=']))
    small=(EX/'reverse.ma').read_bytes()
    padded=encode(parse(small)[:-4]+[x for label in range(1000,1100) for x in [0,label,0,0]]
                  +parse(small)[-4:])
    check(ref.translate(parse(padded))==ref.translate(parse(small)) is not None,'dead labels')
    seed=(prior/'g2.txt').read_bytes()
    data=encode(TASK)
    for key in ('normal','damage','padding','recovery'):
        cwd=folder/key
        cwd.mkdir()
        dest=out/key
        dest.mkdir()
        shutil.copyfile(guest,cwd/'guest.exe')
        shutil.copyfile(HERE/'chain.cmd',cwd/'chain.cmd')
        shutil.copyfile(EX/'assembler.ma',cwd/'assembler.ma')
        (cwd/'original.words').write_bytes(seed if key!='damage' else encode([99]+parse(seed)[1:]))
        (cwd/'data.txt').write_bytes(data)
        (cwd/'reverse.ma').write_bytes(padded if key=='padding' else small)
        before={f.name:digest(f) for f in cwd.iterdir()}
        start=time.perf_counter_ns()
        proc=subprocess.run([cmd,'/d','/q','/v:off','/c','chain.cmd'],cwd=cwd,capture_output=True,
                            env={'SystemRoot':os.environ['SystemRoot'],'ComSpec':str(cmd),'PATH':''},
                            timeout=15)
        elapsed=time.perf_counter_ns()-start
        for p in cwd.iterdir():
            if p.name not in ('guest.exe','chain.cmd','assembler.ma'):
                shutil.copyfile(p,dest/p.name)
        put(dest/'job.json',dict(code=proc.returncode,ns=elapsed,before=before,
                                 stdout=proc.stdout.decode(errors='replace'),stderr=proc.stderr.decode(errors='replace')))
        check(all(digest(cwd/k)==v for k,v in before.items()),key,'mutated input')
        print(key,proc.returncode,elapsed,flush=True)
        for i,stage in enumerate(('g3','g4','task','result')):
            body=(dest/(stage+'.words')).read_bytes()
            status=parse((dest/(stage+'.status')).read_bytes())
            check(len(status)==9,key,stage,'missing receipt')
            if status[0]:
                check(not body and ((key=='damage' and i==0 and status[0]==2) or
                      (key=='padding' and i==2 and status[0]==5)),key,stage,'failure',status)
                check(proc.returncode==11+i and not (dest/('g4' if i==0 else 'result')).with_suffix('.words').exists(),
                      key,'continued on failure')
                break
            if i<2:
                check(body==seed,key,stage,'rebuild')
            if i==2:
                check(parse(body)==ref.translate(parse(small)),'task')
            if i==3:
                check(proc.returncode==0 and parse(body)==TASK[::-1] and key!='damage','result')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('batch')
    args=parser.parse_args()
    check(args.batch.isascii() and args.batch.replace('-','').isalnum(),'batch')
    prior=BASE/'public-01'
    check(json.loads((prior/'final.json').read_bytes())['verdict']=='public-complete','prior')
    out=BASE/args.batch
    out.mkdir(parents=True,exist_ok=False)
    m=Meter()
    verdict='failed'
    try:
        costs=[json.loads(p.read_bytes()) for p in BASE.glob('*/final.json')]
        check(sum(c['cpu'] for c in costs)<140 and sum(c['wall'] for c in costs)<435
              and size(BASE)<16*1024**2,'reserve')
        with tempfile.TemporaryDirectory(dir=ROOT/'target',prefix='b2c-') as temp:
            run(out,Path(temp),prior)
        verdict='complete'
    except BaseException:
        put(out/'failure.json',dict(error=traceback.format_exc()))
        raise
    finally:
        report=dict(verdict=verdict,calls=0,**m.sample())
        put(out/'final.json',report)
        print(report)
