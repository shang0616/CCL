"""B16. B5 metering and B15 replay conventions, with checked S0 fault outcomes."""
from argparse import ArgumentParser
from base64 import b64encode, b64decode
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import gzip
import json
import os
import platform
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.b5 import budget
from experiments.b5.budget import digest, read, write
from experiments.b16.protocol import EX, OLD, TOOLS, hand, main_batch, need, inputs, harness

BASE = ROOT/'docs/evidence/b16'
LIMIT = read(HERE/'contract.json')['limits']
ENV = ROOT/'docs/evidence/b5/public-01/environment.json'
PROGRAMS = {k:EX/'b16'/(k+'.cclng') for k in ('lower','apply')}
PARENTS = [ROOT/f'docs/evidence/b{i}/index.json' for i in (10,14,15)]
ADAPTER = EX/'b16/unpack.cclng'
FILES = [ADAPTER, HERE/'transport.json', *PROGRAMS.values(), *TOOLS.values(), ENV, *PARENTS, OLD/'raw.jsonl.gz', OLD/'environment.json',
         *(HERE/name for name in ('contract.json','cases.json','review.py','protocol.py','probe.py')),
         ROOT/'experiments/b5/budget.py', ROOT/'experiments/e1/v1/meter.py']


def programs():
    packed = PROGRAMS['lower'].read_bytes().replace(b'    let d = read_ints()\n',ADAPTER.read_bytes())
    return {'packed':packed,**{k:p.read_bytes() for k,p in PROGRAMS.items()},
            **{k:harness(s,n) for k,(s,n,_) in inputs().items()}}


def fingerprints():
    return {k:sha256(v).hexdigest() for k,v in programs().items()}


def encode(frame):
    return ''.join(f'{v}\n' for v in frame).encode()


def sources():
    return {p.relative_to(ROOT).as_posix():digest(p) for p in FILES}


def argv(src):
    return ['run', src+'.cclng', '--no-project', '--input', 'frame.txt',
            '--json', '--steps', str(LIMIT['s0_steps_per_call'])]


def parse(code, out, err):
    need(not err and code in (0,1), 'process',code,err[:200])
    doc = json.loads(out)
    need('stats' in doc,'compile',doc.get('diagnostic'))
    stats = doc['stats']
    fault = doc['fault']
    status = fault['code'] if fault else 'OK'
    need(code == int(bool(fault)) and status in ('OK','E_OVERFLOW','E_BOUNDS')
         and stats['live_bytes'] == stats['live_buffers'] == 0, 'unexpected S0 result',doc)
    words = list(map(int,doc['output']))
    need(list(map(str,words)) == doc['output'], 'integer output')
    return (status,words), stats


def execute(folder, exe, account, meter, count, pre):
    need(digest(exe) == read(ENV)['s0'], 'wrong S0')
    env = dict(s0=str(exe), sha256=digest(exe), path='', python=sys.version,
               platform=platform.platform(), programs=fingerprints())
    write(folder/'environment.json',env)
    if not pre:
        need(compatible(read(folder.parent/pre_name(folder.parent)/'environment.json'),env), 'environment')
    with TemporaryDirectory(dir=ROOT/'target', prefix='b16-') as tmp:
        paths = {}
        with gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf8') as log:
            def call(key, src, frame):
                need(account['calls'] < count, 'call bound')
                if src not in paths:
                    wd = Path(tmp)/src
                    wd.mkdir()
                    paths[src] = wd/(src+'.cclng')
                    paths[src].write_bytes(programs()[src])
                wd = paths[src].parent
                args = [str(exe),*argv(src)]
                data = encode(frame)
                begin = perf_counter_ns()
                (wd/'frame.txt').write_bytes(data)
                start = perf_counter_ns()
                account['calls'] += 1
                try:
                    result = subprocess.run(args,cwd=wd,input=b'',capture_output=True,timeout=30,
                                            env=dict(SystemRoot=os.environ['SystemRoot'], PATH=''))
                    code,out,err = result.returncode,result.stdout,result.stderr
                except subprocess.TimeoutExpired as exc:
                    code,out,err = 'timeout',exc.stdout or b'',exc.stderr or b''
                row = dict(seq=account['calls'],name=key,role='s0-b16',code=code,cwd=src,args=args,
                           wall_ns=perf_counter_ns()-start,write_ns=start-begin,meter=meter.sample(),
                           raw={k:b64encode(v).decode() for k,v in
                                {'frame.txt':data,'stdin':b'','stdout':out,'stderr':err}.items()})
                print(json.dumps(row,separators=(',',':')),file=log,flush=True)
                return parse(code,out,err)[0]

            if pre:
                write(folder/'plan.json',hand(call))
            else:
                write(folder/'results.json',collect(folder.parent,call)[0])
        for src,path in paths.items():
            need({p.name for p in path.parent.iterdir()} == {path.name,'frame.txt'} and
                 digest(path) == env['programs'][src], 'program drift or extra input')
    need(digest(exe) == env['sha256'], 'S0 changed')


class Replay:
    def __init__(self, folder):
        self.env = read(folder/'environment.json')
        with gzip.open(folder/'raw.jsonl.gz') as log:
            self.rows = list(map(json.loads, log))
        self.seen = set()
        self.costs = {}

    def __call__(self, key, src, frame):
        seq = len(self.seen) + 1
        row = self.rows[seq-1]
        data = {k:b64decode(v,validate=True) for k,v in row['raw'].items()}
        need(row['seq'] == seq and row['name'] == key and key not in self.seen
             and row['role'] == 's0-b16' and row['cwd'] == src
             and row['args'] == [self.env['s0'],*argv(src)] and data['frame.txt'] == encode(frame)
             and not data['stderr'] and not data['stdin'], 'trace', key)
        self.seen.add(key)
        words, stats = parse(row['code'],data['stdout'],data['stderr'])
        lane = key.split('/')[0]
        cost = self.costs.setdefault(lane, Counter())
        cost.update(calls=1,steps=stats['steps'],input_bytes=len(data['frame.txt']),
                    stdout_bytes=len(data['stdout']),write_ns=row['write_ns'],process_ns=row['wall_ns'])
        cost['buffer'] = max(cost['buffer'],stats['peak_bytes'])
        return words

    def finish(self):
        need(len(self.seen) == len(self.rows), 'extra calls')


def batch_name(base):
    return 'transport' if base == BASE else 'run'


def compatible(old, new):
    return old == new or {**old,'programs':{**old['programs'],'packed':new['programs']['packed']}} == new


def check_interruption(base,pre,current):
    initial = read(base/pre/'sources.json')
    after = read(base/'supplement/sources.json')
    need(initial == read(base/'run/sources.json') and initial.keys() == after.keys()
         and set(current)-set(initial) == {'examples/b16/unpack.cclng','experiments/b16/transport.json'}
         and {k for k in initial if initial[k]!=after[k]} ==
             {'experiments/b16/probe.py','experiments/b16/protocol.py'}
         and [k for k in after if after[k]!=current[k]] == ['experiments/b16/probe.py']
         and 'not enough values to unpack' in read(base/'run/error.json')['traceback']
         and 'E_INPUT_ELEMENTS' in read(base/'supplement/error.json')['traceback']
         and not Replay(base/'run').rows
         and [(r['action'],r['calls']) for r in history(base) if not r['passed']] ==
             [('run',0),('supplement',43)], 'interruption')
    for stage,hashes in [('run',initial),('supplement',after)]:
        failed = base/stage
        need(read(base/pre/'environment.json') == read(failed/'environment.json')
             and not (failed/'results.json').exists(),'failed stage')
        for p,h in hashes.items():
            if '/b16/' in p:
                need(h == digest(failed/(Path(p).name+'.txt')), 'snapshot',p)


def prefix_log(base):
    log = Replay(base/'supplement')
    need(len(log.rows) == 43,'prefix length')
    r = log.rows.pop()
    raw = {k:b64decode(v,validate=True) for k,v in r['raw'].items()}
    src,name,_ = inputs()['driver']
    doc = json.loads(raw['stdout'])
    need(r['seq'] == 43 and r['code'] == 1 and r['role'] == 's0-b16'
         and r['name'] == 'lower/driver' and r['cwd'] == 'lower'
         and r['args'] == [log.env['s0'],*argv('lower')]
         and not raw['stderr'] and not raw['stdin']
         and raw['frame.txt'] == encode([len(name),*name.encode(),*src])
         and doc['output'] == [] and doc['fault']['code'] == 'E_INPUT_ELEMENTS'
         and doc['fault']['input']['line'] == 10001,'wire fault')
    return log


def collect(base,call):
    # Replay only the 42 completed records. The refused attempt stays separate.
    prefix = prefix_log(base) if base == BASE else None
    packed = {}

    def route(key,src,frame):
        if prefix is not None and len(prefix.seen)<len(prefix.rows):
            return prefix(key,src,frame)
        if src == 'lower' and len(frame)>10000:
            data = bytes(frame)
            wire = [len(data),*(int.from_bytes(data[j:j+4],'little') for j in range(0,len(data),4))]
            check = [v >> shift & 255 for v in wire[1:] for shift in (0,8,16,24)]
            need(check[:wire[0]] == frame and not any(check[wire[0]:]), 'wire roundtrip')
            packed[key] = [len(frame),len(wire)]
            return call(key,'packed',wire)
        return call(key,src,frame)

    result = main_batch(route)
    if prefix is not None:
        prefix.finish()
    need(set(packed) == {'lower/driver','reject/dupe'},'oversize frames')
    return result, packed, prefix.costs if prefix is not None else {}


def audit(base, pre):
    dry = Replay(base/pre)
    need(hand(dry) == read(base/pre/'plan.json'), 'hand check')
    dry.finish()
    replay = Replay(base/batch_name(base))
    need(compatible(dry.env,replay.env) and dry.env['sha256'] == read(ENV)['s0']
         and replay.env['programs'] == fingerprints(), 'identity')
    result, packed, prefix_costs = collect(base,replay)
    replay.finish()
    need(result == read(base/batch_name(base)/'results.json'), 'answer drift')
    totals,template = Counter(),Counter()
    for key,r in result['results'].items():
        totals[r['status']] += 1
        t,v = r['template']
        classification = 'outside' if t == 'OUTSIDE' else 'match' if (
            t == r['status'] and (t != 'OK' or [v] == r['value'])) else 'different'
        template[classification] += 1
    return dict(tables=len(result['tables']), trials=len(result['results']), outcomes=totals,
                template=template, rejected=len(result['rejected']),packed=packed,
                prefix_costs=prefix_costs,costs=replay.costs)


def history(base):
    log = base/'usage.jsonl'
    return [json.loads(r) for r in log.read_bytes().splitlines()] if log.exists() else []


def pre_name(base):
    return next(r['action'] for r in history(base) if r['passed'] and r['action'].startswith('precheck-'))


def main():
    parser = ArgumentParser()
    parser.add_argument('stage', choices=['precheck','run','transport','review','audit'])
    parser.add_argument('--ccl', type=Path, default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--record', action='store_true')
    mode.add_argument('--trial')
    args = parser.parse_args()
    base = BASE
    if args.trial is not None:
        need(args.trial.isascii() and args.trial.isalnum(), 'trial')
        base = ROOT/'target'/('b16-'+args.trial)
        need(base.resolve().parent == (ROOT/'target').resolve(), 'trial dir')
    budget.HERE, budget.BASE = HERE, base
    rows = history(base)
    passed = [r['action'] for r in rows if r['passed']]
    current = sources()
    for parent in PARENTS:
        for path,h in read(parent)['sha256'].items():
            if path in current:
                need(current[path] == h, 'historical dependency', path)
    stage = args.stage
    if stage == 'precheck':
        need(not passed, 'precheck order')
        stage = f'precheck-{len(rows)+1:02}'
        count = 10
    else:
        pre = pre_name(base)
        order = [batch_name(base),'review','audit']
        need(stage in order, 'transport only for recorded interruptions')
        need(passed == [pre]+order[:order.index(stage)], 'phase order')
        if base == BASE:
            check_interruption(base,pre,current)
        need(all(current == read(base/k/'sources.json') for k in passed if k != pre or base != BASE),
             'dependency drift')
        if stage == 'audit':
            report = audit(base,pre)
            need(report == read(base/'review/report.json'), 'report drift')
            print(json.dumps(report))
            return
        count = read(base/pre/'plan.json')['planned'] if stage == batch_name(base) else 0
        if stage == 'transport':
            count -= 42
    with budget.action(stage,count) as (folder,account,meter):
        write(folder/'sources.json',current)
        try:
            if stage == 'review':
                write(folder/'report.json',audit(base,pre))
            else:
                execute(folder,args.ccl.resolve(strict=True),account,meter,count,stage.startswith('precheck-'))
            need(current == sources() and account['calls'] == count, 'input drift or count')
        except BaseException:
            for p in FILES:
                if p.parent in (HERE,EX/'b16'):
                    (folder/(p.name+'.txt')).write_bytes(p.read_bytes())
            raise


if __name__ == '__main__':
    main()
