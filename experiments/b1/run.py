"""B1 public engineering probe. Windows x64. Requires two S0 binaries and local GCC."""
from pathlib import Path
import argparse
import base64
import gzip
import hashlib
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import traceback

import cases

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = ROOT/'examples/b1/seed.cclng'
sys.path.insert(0, str(ROOT/'experiments/e1/v1'))
from meter import Meter


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def integers(blob):
    return list(map(int, blob.splitlines()))


def encode(values):
    return ''.join(f'{x}\n' for x in values).encode('ascii')


def b64(b):
    return base64.b64encode(b).decode('ascii')


def bytes_used(out):
    return sum(p.stat().st_size for p in out.rglob('*') if p.is_file())


class Batch:
    def __init__(self, args, out, tmp, meter):
        self.out = out
        self.meter = meter
        self.calls = 0
        self.seeds = [args.release.resolve(strict=True),args.debug.resolve(strict=True)]
        self.paths = []
        for name in ['build-a','build-b','standalone']:
            folder = tmp/name
            folder.mkdir()
            self.paths.append(folder)
            if name != 'standalone':
                shutil.copyfile(SOURCE, folder/'seed.cclng')
        self.native = self.paths[2]/'other.exe'
        self.gcc = shutil.which('gcc')
        require(self.gcc, "missing GCC")
        self.meta = dict(platform=platform.platform(), python=sys.version, gcc=str(self.gcc),
                         gcc_sha256=sha(Path(self.gcc).read_bytes()),
                         seed_sha256=[sha(exe.read_bytes()) for exe in self.seeds],
                         dirs=[p.name for p in self.paths],
                         local_source_sha256=sha(SOURCE.read_bytes()))
        save(out/'identity.json',self.meta)
        self.seq = 0
        self.log = gzip.open(out/'processes.jsonl.gz','wt',encoding='utf-8')

    def call(self, name, role, slot, argv, raw, standalone=False):
        require(self.meter.sample()['cpu']<117 and bytes_used(self.out)<15*1024**2, 'budget')
        cwd = self.paths[slot]
        if slot < 2:
            self.calls += 1
            require(self.calls <= 400, 'CCL call cap')
            (cwd/'request.txt').write_bytes(raw)
        self.seq += 1
        env = {'SystemRoot':os.environ['SystemRoot'], 'PATH':''} if standalone else None
        start = time.perf_counter_ns()
        try:
            proc = subprocess.run(argv,cwd=cwd,input=raw if standalone else b'',
                                  capture_output=True,timeout=12,env=env)
            elapsed = time.perf_counter_ns()-start
            record = dict(code=proc.returncode,stdout=b64(proc.stdout),stderr=b64(proc.stderr))
        except subprocess.TimeoutExpired as exc:
            elapsed = time.perf_counter_ns()-start
            record = dict(code='timeout',stdout=b64(exc.stdout or b''),stderr=b64(exc.stderr or b''))
        row = dict(seq=self.seq, name=name, role=role, dir=cwd.name,
                   args=[str(a) for a in argv],input=b64(raw),wall_ns=elapsed,
                   empty_path=standalone,group=self.meter.sample(),**record)
        self.log.write(json.dumps(row,separators=(',',':'))+'\n')
        self.log.flush()
        if record['code'] != 0:
            raise RuntimeError((name,role,record['code'],base64.b64decode(record['stderr'])[:700],
                                base64.b64decode(record['stdout'])[:500]))
        return proc.stdout

    def prepare(self):
        compiler = self.call('gcc','version',2,[self.gcc,'--version'],b'')
        self.call('gcc','compile',2,[self.gcc,'-std=c99','-O2','-Wall','-Wextra','-Werror',
                                    HERE/'other.c','-o',self.native],b'')
        self.meta.update(compiler=compiler.decode().splitlines()[0],
                         native_sha256=sha(self.native.read_bytes()),native_bytes=self.native.stat().st_size)
        save(self.out/'identity.json',self.meta)

    def seed(self,name,slot,raw,generate):
        cmd = [self.seeds[slot],'run','seed.cclng','--no-project','--input','request.txt',
               '--steps','12000000']
        if not generate:
            cmd.append('--json')
        output = self.call(name,'builder' if generate else 'interpreter',slot,cmd,raw)
        if generate:
            return output
        report = json.loads(output)
        require(report['fault'] is None and report['stats']['live_buffers']==0,
                (name,'outer fault or leak'))
        return [int(i) for i in report['output']]

    def build(self,name,inputs):
        data = encode(inputs)
        first, second = [self.seed(name,j,data,True) for j in range(2)]
        require(first==second, (name,'different generated bytes'))
        return first

    def execute(self,name,frame):
        # Pass the producer's original stdout bytes unchanged, no semantic rewrite.
        a = self.seed(name,0,frame,False)
        b = self.seed(name,1,frame,False)
        c = integers(self.call(name,'independent',2,[self.native],frame,True))
        require(a==b==c, (name,'trace mismatch',a[-4:],b[-4:],c[-4:]))
        require(len(a)>=4 and len(a)-4==a[-1], (name,'invalid receipt'))
        return a


def record(log,name,frame,trace,group):
    code = integers(frame)
    log.append(dict(name=name,group=group,frame_sha256=sha(frame),
                    code_words=code[2] if len(code)>2 else None,
                    status=trace[-4],value=trace[-3],pc=trace[-2],steps=trace[-1]))


def suite(batch):
    batch.prepare()
    log = []
    frame = batch.build('self',[1])
    (batch.out/'self-frame.txt').write_bytes(frame)
    trace = batch.execute('self',frame)
    h, fuel, words, *body = integers(frame)
    program = body[:words]
    require((h,fuel)==(3,8192) and program==body[words:] and cases.structural(program)
            and trace[-4:-2]==[0,1],'checker must accept its own exact body')
    record(log,'self',frame,trace,'self')
    print('self', words//4, 'instructions, steps',trace[-1],flush=True)

    variants = list(cases.checker_cases())
    corrupt = program.copy()
    corrupt[-1] = 1
    variants.append(('self-bad-padding',corrupt,0))
    variants.append(('self-truncated',program[:-1],0))
    for key,data,label in variants:
        name = 'check-'+key
        require(cases.structural(data)==bool(label), (name,'hand label'))
        frame = batch.build(name,[4,*data])
        resp = batch.execute(name,frame)
        require(integers(frame)==[3,8192,words,*program,*data], (name,'constant checker body'))
        require(resp[-4:-2]==[0,label],(name,'checker disagreement',resp[-4:]))
        record(log,name,frame,resp,'check')
    # A wrong checker can still be well-formed. Challenge both false acceptance and false rejection.
    for key,bad,change,expected in [('accept',[4,0,0,1],-11,1),('reject',cases.RET,-3,0)]:
        broken = program.copy()
        require(broken[change-1]==4, 'mutation is not RET')
        broken[change]=2 if expected else 1
        require(cases.structural(broken) and cases.structural(bad)!=bool(expected),'ineffective control')
        name = 'mutant-'+key
        frame = encode([3,8192,words,*broken,*bad])
        trace = batch.execute(name,frame)
        require(trace[-4:-2]==[0,expected], (name,'control did not demonstrate wrong verdict'))
        record(log,name,frame,trace,'negative-control')
    print('checker controls complete',batch.calls,batch.meter.sample(),flush=True)

    for key,request,positions,data in cases.sum_cases():
        group = 'loop' if request[0]==5 else 'unroll'
        name = group+'-'+key
        frame = batch.build(name,request)
        got = batch.execute(name,frame)
        raw = integers(frame)
        n = raw[2]
        require(cases.structural(raw[3:n+3]) and raw[n+3:]==data and
                n==(32 if group=='loop' else 4*(3*len(positions)+1)), (name,'generation'))
        require(tuple(got[-4:-2]) == cases.expected_sum(positions,data), (name,'math',got[-4:]))
        record(log,name,frame,got,group)
    for key,inputs,(status,value,pc,path) in cases.direct():
        name = 'direct-'+key
        frame = encode(inputs)
        got = batch.execute(name,frame)
        require(got == [*path,status,value,pc,len(path)], (name,'hand trace',got[-4:]))
        record(log,name,frame,got,'direct')
    for i,inputs in enumerate(cases.invalid_builds()):
        output = batch.build('bad-request-'+str(i),inputs)
        require(integers(output)==[1,0,-1,0], 'invalid request accepted')
    save(batch.out/'rows.json',log)
    print('completed',len(log),'frames',batch.calls,'CCL invocations',flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batch')
    for flag in ('--release','--debug'):
        parser.add_argument(flag, required=True,type=Path)
    args = parser.parse_args()
    if not args.batch.isascii() or not args.batch.replace('-','').isalnum():
        parser.error('new alphanumeric batch name required')
    out = ROOT/'docs/evidence/b1'/args.batch
    out.mkdir(parents=True,exist_ok=False)
    meter = Meter()
    done = threading.Event()
    def monitor():
        while not done.wait(.2):
            state = meter.sample()
            if state['cpu']>=119 or state['wall']>=359 or bytes_used(out)>=16*1024**2-8192:
                save(out/'resource-stop.json',state)
                os._exit(2)
    threading.Thread(target=monitor,daemon=True).start()
    verdict = 'failed'
    batch = None
    try:
        manifest = {}
        for p in (SOURCE,HERE/'contract.json',HERE/'cases.py',HERE/'run.py',HERE/'other.c',
                  ROOT/'experiments/e1/v1/meter.py'):
            dest = out/'snapshot'/(p.name+'.txt')
            dest.parent.mkdir(exist_ok=True)
            shutil.copyfile(p,dest)
            manifest[p.relative_to(ROOT).as_posix()] = sha(dest.read_bytes())
        save(out/'inputs.json',manifest)
        with tempfile.TemporaryDirectory(prefix='b1-',dir=ROOT/'target') as tmp:
            batch = Batch(args,out,Path(tmp),meter)
            try:
                suite(batch)
            finally:
                batch.log.close()
        require(all(sha((ROOT/p).read_bytes())==s for p,s in manifest.items()),'source drift')
        verdict = 'public-complete'
    except BaseException:
        save(out/'failure.json',dict(error=traceback.format_exc(),**meter.sample()))
        raise
    finally:
        done.set()
        final = dict(verdict=verdict,ccl_calls=batch.calls if batch else 0,
                     bytes_before_final=bytes_used(out),**meter.sample())
        save(out/'final.json',final)
        print(final)


if __name__=='__main__':
    main()
