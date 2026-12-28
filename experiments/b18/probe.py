"""B18. B5 limits and B17 recorded S0 subprocesses. Replay is read-only."""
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
from experiments.b18.protocol import TOOLS,hand,main_batch
from experiments.b18.link import B16,EX,need,programs

BASE = ROOT/'docs/evidence/b18'
LIMIT = read(HERE/'contract.json')['limits']
ENV = ROOT/'docs/evidence/b5/public-01/environment.json'
PARENTS = [ROOT/f'docs/evidence/b{i}/index.json' for i in (10,14,16)]
FILES = [*(EX/'b18'/p for p in ('build.cclng','machine.cclng','compact.cclng')),B16,*TOOLS,ENV,*PARENTS,
         *(HERE/name for name in ('contract.json','cases.json','review.py','protocol.py','link.py','probe.py')),
         ROOT/'experiments/b5/budget.py',ROOT/'experiments/e1/v1/meter.py',ROOT/'experiments/b16/review.py']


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
        need(read(folder.parent/pre_name(folder.parent)/'environment.json') == env, 'environment')
    with TemporaryDirectory(dir=ROOT/'target', prefix='b18-') as tmp:
        generated = programs()
        paths = {}
        with gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf8') as log:
            def call(key, src, frame):
                need(account['calls'] < count, 'call bound')
                if src not in paths:
                    wd = Path(tmp)/src
                    wd.mkdir()
                    paths[src] = wd/(src+'.cclng')
                    paths[src].write_bytes(generated[src])
                wd = paths[src].parent
                args = [str(exe),*argv(src)]
                data = encode(frame)
                need(len(frame)<=10000 and len(data)<=1048576,'input bound')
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
                row = dict(seq=account['calls'],name=key,role='s0-b18',code=code,cwd=src,args=args,
                           wall_ns=perf_counter_ns()-start,write_ns=start-begin,meter=meter.sample(),
                           raw={k:b64encode(v).decode() for k,v in
                                {'frame.txt':data,'stdin':b'','stdout':out,'stderr':err}.items()})
                print(json.dumps(row,separators=(',',':')),file=log,flush=True)
                return parse(code,out,err)[0]

            if pre:
                write(folder/'plan.json',hand(call))
            else:
                write(folder/'results.json',main_batch(call))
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
             and row['role'] == 's0-b18' and row['cwd'] == src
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


def checked(replayed,folder,name):
    saved = read(folder/name)
    measured = saved.pop('verification_ns')
    replayed.pop('verification_ns')
    need(replayed==saved and measured.keys()==saved['gates'].keys()
         and all(type(n) is int and n>=0 for n in measured.values()),'ledger drift',name)
    return sum(measured.values())


def audit(base,pre):
    dry = Replay(base/pre)
    initial = checked(hand(dry),base/pre,'plan.json')
    dry.finish()
    replay = Replay(base/'run')
    need(dry.env==replay.env and dry.env['sha256']==read(ENV)['s0']
         and replay.env['programs']==fingerprints(),'identity')
    result = main_batch(replay)
    replay.finish()
    elapsed = checked(result,base/'run','results.json')
    gates = result['gates']
    downstream = result['downstream']
    accepted = [k for k,g in gates.items() if g['identity'] and g['semantic']]
    refused = [k for k in gates if k not in accepted]
    need(all(k.startswith('deny/') for k in refused),'gate')
    return dict(checked=len(gates),approved=len(accepted),refused=refused,precheck_ns=initial,verification_ns=elapsed,
                distinct_approved=len({tuple(gates[k]['tape']) for k in accepted}),
                probes=len(result['probes']),downstream=len(downstream),
                predicates=sum(r['invocations'] for r in downstream.values()),
                comparisons=sum(r['reads'] for r in downstream.values()),
                outcomes=Counter(str(r['result'][0]) for r in downstream.values()),
                again=result['again'],restored=result['restored'],costs=replay.costs)


def history(base):
    log = base/'usage.jsonl'
    return [json.loads(r) for r in log.read_bytes().splitlines()] if log.exists() else []


def pre_name(base):
    return next(r['action'] for r in history(base) if r['passed'] and r['action'].startswith('precheck-'))


def main():
    parser = ArgumentParser()
    parser.add_argument('stage', choices=['precheck','run','review','audit'])
    parser.add_argument('--ccl', type=Path, default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--record', action='store_true')
    mode.add_argument('--trial')
    args = parser.parse_args()
    base = BASE
    if args.trial is not None:
        need(args.trial.isascii() and args.trial.isalnum(), 'trial')
        base = ROOT/'target'/('b18-'+args.trial)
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
        count = 14
    else:
        pre = pre_name(base)
        order = ['run','review','audit']
        need(passed == [pre]+order[:order.index(stage)],'phase order')
        need(all(current == read(base/k/'sources.json') for k in passed),'dependency drift')
        if stage == 'audit':
            report = audit(base,pre)
            need(report == read(base/'review/report.json'),'report drift')
            print(json.dumps(report))
            return
        count = read(base/pre/'plan.json')['planned'] if stage == 'run' else 0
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
                if p.parent in (HERE,EX/'b18'):
                    (folder/(p.name+'.txt')).write_bytes(p.read_bytes())
            raise


if __name__ == '__main__':
    main()
