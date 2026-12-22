"""Windows x64 public M0 runner. Never reuses an output directory."""
from pathlib import Path
import argparse
import ctypes as c
import gzip
import hashlib
import json
import os
import platform
import random
import subprocess
import sys
import threading
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT/'experiments/e1/v1'))
from meter import Meter
import check
import worker
import world

MIB = 1024**2
CONFIG = json.loads((HERE/'contract.json').read_text('utf-8'))


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, obj):
    path.write_text(dump(obj)+'\n', encoding='utf-8')


def append(path, obj):
    with path.open('a', encoding='utf-8') as f:
        f.write(dump(obj)+'\n')


def pin():
    mask, system = c.c_size_t(), c.c_size_t()
    proc = c.c_void_p(-1)
    kernel = c.windll.kernel32
    if not kernel.GetProcessAffinityMask(proc, c.byref(mask), c.byref(system)):
        raise c.WinError()
    first = mask.value & -mask.value
    if not kernel.SetProcessAffinityMask(proc, c.c_size_t(first)):
        raise c.WinError()
    return first


def plan():
    rng = random.Random(CONFIG['cases']['seed'])
    starts = []
    for shape in CONFIG['cases']['shapes']:
        for size in CONFIG['cases']['sizes']:
            for kind in CONFIG['cases']['per_cell']:
                seed = rng.randrange(2**32)
                public, roles = world.make(seed, shape, size, kind)
                starts.append(dict(shape=shape, size=size, kind=kind, seed=seed,
                                   public=public, private=roles))
    rng.shuffle(starts)
    for i, item in enumerate(starts):
        methods = check.METHODS
        if i//6 % 2:
            methods = methods[::-1]
        item['order'] = methods[i%6:]+methods[:i%6]
    return starts


def coverage(public, gold, roles):
    states, snapshots = gold
    check.require(states[1][2][1] != states[0][2][1], 'no local opportunity')
    check.require(states[3][2][2] != states[0][2][2], 'no shared opportunity')
    check.require(states[3][2][0] != states[0][2][0], 'no propagation')
    if roles['proof']:
        check.require(states[3][2][1] == ([] if roles['alias'] else [4]), 'retraction')
    check.require(states[0][2][-1] == 42 and states[5][2][-1] == ['E_OVERFLOW','1'], 'branch')


def calibrate(out):
    # Disjoint development inputs. Fixed work across methods within a size.
    estimates, raw = {}, []
    for dev, size in ((28,32),(224,256)):
        per = []
        for i, shape in enumerate(CONFIG['cases']['shapes']):
            for kind in ('arithmetic-0', 'proof-independent'):
                public, roles = world.make(100+i+dev, shape, dev, kind)
                gold = world.reference(public, roles)
                coverage(public, gold, roles)
                for method in check.METHODS:
                    check.audit(public, roles, method, gold)
                    sample = worker.batch(method, public, 3)
                    check.require(sample['states'] == gold[0], 'dev timing path mismatch')
                    unit = sample['wall_ns']/3
                    per.append(unit)
                    raw.append([dev, shape, kind, method, unit])
        # Scale to intended size and take 90th percentile of observed wall.
        scale = sorted(per)[int(len(per)*.90)]*size/dev
        repeats = max(1, int(125_000_000/scale))
        estimates[size] = dict(count=repeats, p90_ns=scale)
    projected = sum(v['count']*v['p90_ns']*432 for v in estimates.values())/1e9
    save(out/'calibration.json',dict(raw=raw, estimates=estimates, projection_s=projected))
    check.require(projected < 190, 'too expensive')
    return estimates


def tick():
    last = time.process_time_ns()
    jumps = []
    until = time.perf_counter()+0.16
    while time.perf_counter() < until:
        t = time.process_time_ns()
        if t > last:
            jumps.append(t-last)
            last = t
    check.require(bool(jumps), "process CPU counter unavailable")
    return dict(min_ns=min(jumps), max_ns=max(jumps), observations=len(jumps))


def size(out):
    return sum(p.stat().st_size for p in out.iterdir() if p.is_file())


def bounded(out, meter, margin=0):
    s = meter.sample()
    s['bytes_before_record'] = size(out)
    check.require(s['cpu'] < 300-margin and s['wall'] < 900-margin and
                  s['peak_commit'] <= 512*MIB and s['bytes_before_record'] < 32*MIB-16384,
                  ('resource stop',s))
    return s


def measure(out, meter, i, p, method, count, expected, counts):
    start = time.perf_counter_ns()
    args = [sys.executable, '-B','-X','utf8',HERE/'worker.py',method,str(count)]
    with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, env=dict(os.environ,PYTHONHASHSEED='0')) as proc:
        try:
            proc.stdin.write((dump(p)+'\n').encode())
            proc.stdin.flush()
            for b in range(6):
                if b:
                    proc.stdin.write(b'go\n')
                    proc.stdin.flush()
                line = proc.stdout.readline()
                if not line:
                    raise RuntimeError(proc.stderr.read().decode(errors='replace'))
                row = json.loads(line)
                if b == 0:
                    row['launch_to_start_ns'] = row['begin']-start
                append(out/'batches.jsonl', dict(instance=i, method=method, repeats=count, **row))
                check.require(row['index']==b and row['states']==expected and row['counts']==counts,
                              ('timed mismatch', i,method,b))
                bounded(out, meter, 2)
            check.require(proc.wait(timeout=4)==0, "worker failed")
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()


def execute(out, exe, meter, pre_only):
    mask = pin()
    versions = {str(p.relative_to(ROOT)):sha(p) for p in [
        *HERE.glob('*.py'), HERE/'contract.json', ROOT/'experiments/e1/v1/meter.py',
        ROOT/'docs/planning/m0.md', ROOT/'SPEC.md']}
    meta = dict(versions=versions, python=sys.version, platform=platform.platform(),
                cpu=os.environ.get('PROCESSOR_IDENTIFIER'), affinity=mask,
                timer=tick(), s0_sha256=sha(exe))
    save(out/'identity.json',meta)
    print('identity', meta['timer'],flush=True)
    controls = check.controls()
    save(out/'controls.json',controls)
    check.s0(exe, out)
    estimates = calibrate(out)
    print('dev',estimates,meter.sample(),flush=True)
    if pre_only:
        return "development only"
    starts = plan()
    save(out/'starts.json',starts)
    expected, cost = [], {}
    with gzip.open(out/'audit.jsonl.gz','wt',encoding='utf-8') as log:
        for i, item in enumerate(starts):
            public, roles = item['public'], item['private']
            gold = world.reference(public, roles)
            coverage(public, gold, roles)
            expected.append(gold[0])
            for method in item['order']:
                report = check.audit(public, roles, method, gold)
                cost[i,method] = report['counts']
                log.write(dump(dict(instance=i, method=method, **report))+'\n')
            bounded(out,meter,10)
    save(out/'oracle.json', expected)
    pre = bounded(out,meter,200)
    save(out/'preflight.json',dict(starts_sha256=sha(out/'starts.json'), versions=versions,
                                   passed=True, resources=pre, estimates=estimates))
    print('preflight',pre,flush=True)
    for i, item in enumerate(starts):
        for method in item['order']:
            bounded(out,meter,5)
            measure(out,meter,i,item['public'],method,estimates[item['size']]['count'],
                    expected[i],cost[i,method])
        append(out/'resources.jsonl',dict(instance=i,**bounded(out,meter)))
        print('instance',i,meter.sample(),flush=True)
    check.require(all(sha(ROOT/n)==v for n,v in versions.items()), 'source drift')
    import analyze
    summary = analyze.audit(out)
    save(out/'results.json',summary)
    return 'public complete'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batch')
    parser.add_argument('--ccl',required=True,type=Path)
    parser.add_argument('--pre-only',action='store_true')
    args = parser.parse_args()
    if not args.batch.isascii() or not args.batch.replace('-','').isalnum():
        parser.error('choose a new simple batch name')
    out = ROOT/'docs/evidence/m0'/args.batch
    out.mkdir(parents=True,exist_ok=False)
    meter = Meter()
    end = threading.Event()
    def watch():
        while not end.wait(.25):
            try:
                bounded(out,meter,.75)
            except Exception:
                save(out/'resource-stop.json',dict(failure=traceback.format_exc(),**meter.sample()))
                os._exit(3)
    threading.Thread(target=watch,daemon=True).start()
    status = 'failed'
    try:
        status = execute(out,args.ccl.resolve(strict=True),meter,args.pre_only)
    except BaseException:
        save(out/'failure.json',dict(reason=traceback.format_exc(),**meter.sample()))
        raise
    finally:
        end.set()
        save(out/'final.json',dict(status=status,**meter.sample(),bytes_before_final=size(out)))
        print(status,meter.sample(),size(out))


if __name__ == '__main__':
    main()
