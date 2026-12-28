"""B15. Three isolated S0 working directories, static inputs only."""
from argparse import ArgumentParser
from base64 import b64decode
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest.mock import patch
import gzip
import json
import os
import platform
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT), str(ROOT/'experiments/b2')]
from experiments.b2.run import Public, encode
from experiments.b5 import budget
from experiments.b5.budget import digest, read, write
from experiments.b15.protocol import hand, main_batch, need

BASE = ROOT/'docs/evidence/b15'
LIMIT = read(HERE/'contract.json')['limits']
ENV = ROOT/'docs/evidence/b5/public-01/environment.json'
EX = ROOT/'examples'
PROGRAMS = dict(pair=EX/'b12/pair.cclng', direct=EX/'b8/direct.cclng', objects=EX/'b15/objects.cclng')
LIB = EX/'b14/check.cclng'
PARENTS = [ROOT/f'docs/evidence/b{i}/index.json' for i in (8,9,11,12,14)]
FILES = [*PROGRAMS.values(), LIB, ENV, *PARENTS,
         *(HERE/name for name in ('contract.json','cases.json','review.py','protocol.py','probe.py')),
         *(ROOT/'experiments'/p for p in ('b2/run.py','b2/reference.py','b5/budget.py',
                                           'e1/v1/meter.py','b8/review.py','b9/review.py','b11/review.py',
                                           'b12/protocol.py','b12/review.py','b12/cases.json',
                                           'b14/protocol.py','b14/cases.json','b14/independent.json'))]


def program(src):
    raw = PROGRAMS[src].read_bytes()
    if src != 'objects':
        return raw
    prefix, _ = LIB.read_bytes().split(b'fn main():')
    return prefix + raw


def sources():
    return {p.relative_to(ROOT).as_posix():digest(p) for p in FILES}


def argv(src):
    return ['run', src+'.cclng', '--no-project', '--input', 'frame.txt',
            '--json', '--steps', str(LIMIT['s0_steps_per_call'])]


def parse(out):
    doc = json.loads(out)
    stats = doc['stats']
    need(doc['fault'] is None and stats['live_bytes'] == stats['live_buffers'] == 0,
         'S0 fault or leak', doc['fault'])
    words = list(map(int, doc['output']))
    need(list(map(str, words)) == doc['output'], 'integer output')
    return words, stats


def execute(folder, exe, account, meter, count, pre):
    need(digest(exe) == read(ENV)['s0'], 'wrong S0')
    env = dict(s0=str(exe), sha256=digest(exe), path='', python=sys.version,
               platform=platform.platform(),driver_sha256=sha256(program('objects')).hexdigest())
    write(folder/'environment.json', env)
    if not pre:
        need(env == read(folder.parent/pre_name(folder.parent)/'environment.json'), 'environment')
    with TemporaryDirectory(dir=ROOT/'target', prefix='b15-') as tmp:
        for src,path in PROGRAMS.items():
            wd = Path(tmp)/src
            wd.mkdir()
            (wd/(src+'.cclng')).write_bytes(program(src))
        with gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf8') as log:
            state = SimpleNamespace(seq=0,calls=0,meter=meter,prior=Counter(),log=log)

            def call(key, src, frame):
                need(state.calls < count, 'call bound')
                try:
                    with patch.dict(os.environ, {'SystemRoot':os.environ['SystemRoot'], 'PATH':''}, clear=True):
                        out, err = Public.call(state,key,'s0-b15',Path(tmp)/src,[exe,*argv(src)],{'frame.txt':encode(frame)})
                    need(not err, 'diagnostic', key)
                    return parse(out)[0]
                finally:
                    account['calls'] = state.calls

            if pre:
                write(folder/'plan.json', hand(call))
            else:
                write(folder/'results.json', main_batch(call))
        for src,path in PROGRAMS.items():
            folder_src = Path(tmp)/src
            expected = {src+'.cclng','frame.txt'}
            need({p.name for p in folder_src.iterdir()} == expected and
                 (folder_src/(src+'.cclng')).read_bytes() == program(src), 'program drift or extra input')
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
             and row['code'] == 0 and row['role'] == 's0-b15' and row['cwd'] == src
             and row['args'] == [self.env['s0'],*argv(src)] and data['frame.txt'] == encode(frame)
             and not data['stderr'] and not data['stdin'], 'trace', key)
        self.seen.add(key)
        words, stats = parse(data['stdout'])
        lane = key.split('/')[0]
        cost = self.costs.setdefault(lane, Counter())
        cost.update(calls=1,steps=stats['steps'],input_bytes=len(data['frame.txt']),
                    stdout_bytes=len(data['stdout']),write_ns=row['write_ns'],process_ns=row['wall_ns'])
        cost['buffer'] = max(cost['buffer'],stats['peak_bytes'])
        return words

    def finish(self):
        need(len(self.seen) == len(self.rows), 'extra calls')


def audit(base, pre):
    dry = Replay(base/pre)
    need(hand(dry) == read(base/pre/'plan.json'), 'hand check')
    dry.finish()
    replay = Replay(base/'run')
    need(dry.env == replay.env and dry.env['sha256'] == read(ENV)['s0']
         and dry.env['driver_sha256'] == sha256(program('objects')).hexdigest(), 'identity')
    results = main_batch(replay)
    replay.finish()
    need(results == read(base/'run/results.json'), 'answer drift')
    fields = ('local','whole','byte_match','original_pair')
    totals = {k:sum(r[k] for r in results.values()) for k in fields}
    forms = Counter(str(r['reply'][0]) for r in results.values())
    equal_return = [k for k,r in results.items() if len(r['reply']) == 13
                    and not r['local'] and r['direct'] == r['reply'][-1]]
    return dict(trials=len(results),forms=forms,totals=totals,
                same_return_despite_mismatch=equal_return,costs=replay.costs)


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
        base = ROOT/'target'/('b15-'+args.trial)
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
        count = 11
    else:
        pre = pre_name(base)
        order = ['run','review','audit']
        need(passed == [pre]+order[:order.index(stage)], 'phase order')
        need(all(current == read(base/k/'sources.json') for k in passed), 'dependency drift')
        if stage == 'audit':
            report = audit(base,pre)
            need(report == read(base/'review/report.json'), 'report drift')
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
                if p.parent in (HERE,EX/'b15'):
                    (folder/(p.name+'.txt')).write_bytes(p.read_bytes())
            raise


if __name__ == '__main__':
    main()
