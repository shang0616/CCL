"""Fresh, bounded S0 calls. Reuse the existing E1 Windows job and B25 interpreter."""
import json
import os
from base64 import b64encode
from contextlib import contextmanager
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.b5.budget import Meter, digest, read, write

LIMIT = read(HERE/'contract.json')['limits']
ENV = read(ROOT/'docs/evidence/b25/integration/environment.json')
TOOLS = dict(use='reuse/use', watch='reuse/watch', ask='reuse/ask',
             memory='e1/lineage', stats='bound-input/statistics-en')


def need(ok, *details):
    if not ok:
        raise ValueError(details)


def files():
    sources = [*HERE.glob('*.py'), HERE/'contract.json', ROOT/'experiments/e1/v1/meter.py',
               ROOT/'experiments/b5/budget.py', ROOT/'docs/evidence/b25/integration/environment.json']
    for name in TOOLS.values():
        path = ROOT/f'examples/{name}.cclng'
        if path.is_file():
            sources.append(path)
    return {p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(sources)}


@contextmanager
def batch(base, name, exe):
    meter = Meter()
    folder = base/name
    folder.mkdir(parents=True, exist_ok=False)
    log = base/'usage.jsonl'
    prev = [json.loads(line) for line in log.read_bytes().splitlines()] if log.exists() else []
    meta = dict(stage=name, pid=os.getpid(), python=sys.version, windows=list(sys.getwindowsversion()),
                calls=0, passed=False, exe=str(exe), sources=files())
    def guard():
        used = meter.sample()
        for field in ('cpu', 'wall'):
            need(sum(p[field] for p in prev)+used[field] < LIMIT[field+'_s']-8, field)
        need(used['peak_commit'] <= LIMIT['peak_mib']*2**20, 'memory')
        need(sum(f.stat().st_size for f in base.rglob('*') if f.is_file()) <
             (LIMIT['output_mib']-1)*2**20, 'bytes')
    try:
        meta['s0'] = digest(exe)
        need(meta['s0'] == ENV['sha256'], 'S0 identity')
        guard()
        (ROOT/'target').mkdir(exist_ok=True)
        with TemporaryDirectory(dir=ROOT/'target', prefix='reuse-') as tmp, (folder/'raw.jsonl').open('xb') as raw:
            wd = Path(tmp)
            args = [str(exe),'run','unit.cclng','--no-project','--input','frame.txt',
                    '--json','--steps',str(LIMIT['steps_per_call'])]
            def call(key, tool, frame):
                guard()
                need(meta['calls'] + sum(p['calls'] for p in prev) < LIMIT['calls'], 'calls')
                program = ROOT/f'examples/{TOOLS[tool]}.cclng'
                need(digest(program) == meta['sources'][program.relative_to(ROOT).as_posix()], 'source')
                started = time.perf_counter_ns()
                data = ''.join(f'{v}\n' for v in frame).encode()
                (wd/'unit.cclng').write_bytes(program.read_bytes())
                (wd/'frame.txt').write_bytes(data)
                tick = time.perf_counter_ns()
                meta['calls'] += 1
                try:
                    child = subprocess.run(args,cwd=wd,input=b'',capture_output=True,timeout=6,
                                           env=dict(SystemRoot=os.environ['SystemRoot'],PATH=''))
                    code, out, err = child.returncode, child.stdout, child.stderr
                except subprocess.TimeoutExpired as exc:
                    code, out, err = 'timeout', exc.stdout or b'', exc.stderr or b''
                row = dict(key=key, tool=tool, frame=frame, args=args, code=code,
                           ns=time.perf_counter_ns()-tick, write_ns=tick-started,
                           out=b64encode(out).decode(), err=b64encode(err).decode())
                raw.write((json.dumps(row, separators=(',',':'))+'\n').encode())
                raw.flush()
                need((wd/'frame.txt').read_bytes()==data and digest(wd/'unit.cclng')==digest(program)
                     and len(list(wd.iterdir()))==2, 'workspace')
                need(code in (0,1) and not err, key, code, err[:220])
                doc = json.loads(out)
                need('stats' in doc, key, doc)
                stats = doc['stats']
                need(stats['live_buffers']==stats['live_bytes']==0, key, 'live')
                if doc['fault']:
                    need(tool=='use' and doc['fault']['code']=='E_BOUNDS' and code==1, key, doc)
                    return ['E_BOUNDS']
                need(code==0, key, doc)
                return doc['output']
            yield folder, call
        need(meta['sources']==files() and digest(exe)==meta['s0'], 'drift')
        guard()
        meta['passed'] = True
    except BaseException:
        (folder/'failure.txt').write_bytes(traceback.format_exc().encode())
        write(folder/'snapshot.json',{p:(ROOT/p).read_text('utf8') for p in meta['sources']})
        raise
    finally:
        meta.update(meter.sample())
        with log.open('ab') as stream:
            stream.write((json.dumps(meta)+'\n').encode())
        print({k:v for k,v in meta.items() if k!='sources'})
