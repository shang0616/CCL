"""Future B6 trials only. Original interrupted harness: docs/evidence/b6/run/probe.py.txt."""
import argparse
from collections import Counter
import gzip
import json
import os
import platform
from pathlib import Path
import shutil
import sys
import tempfile
from time import perf_counter_ns

from binding import ROOT, HERE, EX, VM, CASES, LIMITS, program, frame, trial_check, require, precheck

sys.path.insert(0, str(ROOT))
from experiments.b5 import budget
from experiments.b5.budget import write, read, digest

B5_ENV = ROOT / 'docs/evidence/b5/public-01/environment.json'
INPUTS = [VM, B5_ENV, *(EX / x for x in ['expand.ma','loop.ma','manual.ma']),
          *(HERE / x for x in ['contract.json','cases.json','binding.py','probe.py']),
          *(ROOT / 'experiments' / x for x in ['b2/run.py','b2/reference.py','b2d/oracle.py',
            'b4/review.py','b5/semantics.py','b5/budget.py','e1/v1/meter.py'])]


FAULTS = ('first', 'last')


def methods(kind, n):
    return 'GWHRM' if kind == 'A' and n == 2 else 'GWHR'


def plan():
    jobs = []
    for key, kind, n, *_ in CASES['samples']:
        for method in methods(kind, n):
            name = key + '/' + method
            if method not in 'WM':
                jobs.append(name + '/gen')
            jobs.append(name + '/app')
    jobs.extend('fault/' + fault + '/gen' for fault in FAULTS)
    require(len(jobs) == len(set(jobs)) and len(jobs) <= LIMITS['ccl_calls'], 'invalid schedule')
    return jobs


def identities():
    return {p.relative_to(ROOT).as_posix():digest(p) for p in INPUTS}


class Calls:
    def __init__(self, exe, work, account, meter, log):
        # Reuse only the synchronous process capture, no B2 setup or experiment.
        sys.path.insert(0, str(ROOT / 'experiments/b2'))
        from run import Public, encode
        self.capture, self.encode = Public.call, encode
        self.work, self.account, self.meter, self.log = work, account, meter, log
        self.prior = Counter()
        self.seq = self.calls = 0
        self.args = [str(exe), 'run', VM.name, '--no-project', '--input', 'frame.txt',
                     '--json', '--steps', str(LIMITS['s0_steps_per_call'])]
        self.records = {}
        self.jobs = plan()

    def run(self, name, packet):
        require(self.calls < len(self.jobs) and name == self.jobs[self.calls], name)
        payload = self.encode(packet)
        try:
            data, err = self.capture(self, name, 's0-b6', self.work, self.args,
                                     {'frame.txt':payload})
        finally:
            self.account['calls'] = self.calls
        doc = json.loads(data)
        stats = doc['stats']
        require(not err and doc['fault'] is None and not stats['live_buffers']
                and not stats['live_bytes'], 'S0', name)
        trace = list(map(int, doc['output']))
        require(len(trace) >= 4 and not trace[3] and len(trace) == 4 + (0 if trace[0] else trace[2]),
                'incomplete', name)
        self.records[name] = dict(steps=stats['steps'], peak=stats['peak_bytes'],
                                  header=trace[:4], input_bytes=len(payload), stdout_bytes=len(data))
        return trace


def exercise(test):
    checks, answers = {}, {}
    for key, kind, n, data, cap, fuel in CASES['samples']:
        proto = CASES['prototypes'][kind]
        current = answers[key] = {}
        for method in methods(kind, n):
            name = key + '/' + method
            if method == 'W':
                text = proto
            elif method == 'M':
                text = program('M')
            else:
                receipt = test.run(name + '/gen', frame(program(method), [n] + proto))
                require(receipt[0] == 0, 'generator', name)
                text = receipt[4:]
            if method != 'W':
                start = perf_counter_ns()
                verdict = trial_check(proto, n, text)
                checks[name] = dict(verdict=verdict, words=len(text), ns=perf_counter_ns()-start)
                require(verdict == ('loop' if method == 'H' else 'flat'), 'refused', name)
                if name == 'both/G':
                    limited = trial_check(proto, n, text, len(text)//4 - 1)
                    checks['limited'] = dict(verdict=limited, scope='check only')
                    require(limited == 'unknown', 'premature acceptance')
            current[method] = test.run(name + '/app', frame(text, data, fuel, cap))
            require(current[method][0] in (0,3,4,5,6), 'unexpected fault', name)
        g, h = current['G'], current['H']
        require(g == current['R'] == current.get('M',g), key)
        require((key == 'fuel' and g[0] == 0 and h[0] == 5) or
                (key != 'fuel' and g[:1]+g[2:] == h[:1]+h[2:]), key)
    proto = CASES['prototypes']['A']
    for fault in FAULTS:
        name = 'fault/' + fault
        receipt = test.run(name + '/gen', frame(program(fault), [2] + proto))
        require(receipt[0] == 0, name)
        verdict = trial_check(proto, 2, receipt[4:])
        checks[name] = dict(verdict=verdict)
        require(verdict == 'wrong', 'binding', name)
    require(test.calls == len(test.jobs), 'count', test.calls)
    return dict(gates=checks, applications=answers)


def phase(base, mode, exe):
    # Dedicated interpreter, B5 budget algorithm, B6 files only.
    require(base.parent == ROOT / 'target' and base.name.startswith('b6-')
            and base.resolve().parent == (ROOT / 'target').resolve(), 'destination')
    prior = read(ROOT/'experiments/b5/contract.json')['limits']
    require(all(LIMITS[k] == v for k,v in prior.items() if k != 'scope'), 'limits')
    budget.HERE, budget.BASE = HERE, base
    if mode != 'precheck':
        actions = [json.loads(s) for s in (base/'usage.jsonl').read_bytes().splitlines()]
        require([x['action'] for x in actions if x['passed']] ==
                (['precheck'] if mode=='run' else ['precheck','run']), 'phase')
        require(read(base/'precheck/sources.json') == identities(), 'source drift')
    with budget.action(mode, len(plan()) if mode == 'run' else 0) as (folder, account, meter):
        if mode == 'precheck':
            write(folder/'schedule.json', plan())
            write(folder/'sources.json', identities())
            write(folder/'predictions.json', precheck())
        elif mode == 'run':
            require(read(base/'precheck/schedule.json') == plan(), 'schedule drift')
            require(digest(exe) == read(B5_ENV)['s0'], 'unrecognized S0')
            write(folder/'environment.json',dict(s0=digest(exe), os=platform.platform(), python=sys.version))
            with tempfile.TemporaryDirectory(prefix='b6-', dir=ROOT/'target') as tmp:
                work = Path(tmp)
                shutil.copyfile(VM, work/VM.name)
                require(digest(work/VM.name) == digest(VM), 'wrong loader')
                with gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf8') as log:
                    test = Calls(exe, work, account, meter, log)
                    try:
                        results = exercise(test)
                        write(folder/'results.json', results)
                        require(results['applications'] == read(base/'precheck/predictions.json')['predictions'],
                                'prediction disagreement')
                    finally:
                        write(folder/'calls.json',test.records)
                require(digest(work/VM.name) == digest(VM) and digest(exe)==read(B5_ENV)['s0']
                        and identities()==read(base/'precheck/sources.json'), 'execution drift')
        else:
            from review import review
            write(folder/'reviewer.json', {'experiments/b6/review.py': digest(HERE/'review.py')})
            write(folder/'results.json', review(base))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('mode', choices=['plan','precheck','run','review'])
    parser.add_argument('--ccl', type=Path, default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    parser.add_argument('--trial')
    args = parser.parse_args()
    if args.mode == 'plan':
        print(json.dumps(plan()))
    else:
        require(args.trial and args.trial.isascii() and args.trial.isalnum(), 'trial label')
        phase(ROOT/'target'/('b6-'+args.trial), args.mode, args.ccl.resolve())
