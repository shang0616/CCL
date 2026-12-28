"""Offline B7 review from process bytes, without the producer, fixtures or verdicts.

This establishes consistency of the recorded chain. Authenticating the executable,
the chosen verifier source and the intended case coverage needs separate evidence.
"""
from base64 import b64decode
from collections import Counter, deque
import gzip
import json
from pathlib import Path
import re
import sys
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.b2d import oracle
from experiments.b4.review import source_result

BUILD = (65536, 512, 300)
APP = (1024, 16, 8)
CHECK = [4, 5, 1, 0, 0, 4, 1, 0, 0]


def require(ok, *detail):
    if not ok:
        raise ValueError(detail)


class Call(NamedTuple):
    name: str
    program: str
    frame: list[int]
    result: list[int]
    steps: int


def records(path):
    seen = set()
    executable = None
    with gzip.open(path, 'rb') as stream:
        for seq, line in enumerate(stream, 1):
            row = json.loads(line)
            name, args = row['name'], row['args']
            require(name not in seen and row['seq'] == seq and row['role'] == 's0-b7'
                    and type(row['code']) is int and row['code'] == 0, seq, name, 'process')
            seen.add(name)
            if executable is None:
                executable = args[0]
            require(executable and args == [executable, 'run', args[2], '--no-project',
                    '--input', 'frame.txt', '--json', '--steps', '24000000'], name, 'argv')
            raw = {k: b64decode(v, validate=True) for k, v in row['raw'].items()}
            require(set(raw) == {'frame.txt', 'stdin', 'stdout', 'stderr'}
                    and not raw['stdin'] and not raw['stderr'], name, 'streams')
            wire = raw['frame.txt']
            require(re.fullmatch(rb'(?:-?[0-9]+\r?\n)*-?[0-9]+(?:\r?\n)?', wire), name, 'frame')
            frame = [int(x) for x in wire.splitlines()]
            require(all(x in oracle.I32 for x in frame), name, 'scalar')
            report = json.loads(raw['stdout'])
            stats = report['stats']
            steps = stats['steps']
            require(report['fault'] is None and stats['live_bytes'] == stats['live_buffers'] == 0
                    and type(steps) is int and 0 < steps <= 24000000, name, 'S0')
            result = [int(x) for x in report['output']]
            require(report['output'] == list(map(str, result)), name, 'output words')
            yield Call(name, args[2], frame, result, steps)


def expect(row, name, program='machine.cclng'):
    require(row.name == name and row.program == program, name, row.name, row.program)


def machine(image, data, fuel, cap, slots):
    return [8, fuel, cap, len(image), slots] + image + data


def checked(source, image, data, fuel, cap, slots):
    return [1, 8, len(source), len(image), len(data), fuel, cap, slots] + source + image + data


def verify_execution(row, source, image, data, limits):
    require(len(data) <= 600 and oracle.legal(image, 8)
            and oracle.assemble(source) == image, row.name, 'translation')
    symbolic = source_result(source, data, *limits)
    numeric, _ = oracle.replay(image, data, 8, *limits)
    require(row.result == symbolic == numeric, row.name, 'execution', row.result, symbolic, numeric)


def product(row, source):
    image = row.result[4:]
    require(row.result[0] == 0 and oracle.legal(image, 8) and oracle.assemble(source) == image,
            row.name, 'generated image')
    return image


def build(row, table, t_image):
    source = row.frame[5 + len(t_image):]
    require(row.frame == machine(t_image, source, *BUILD), row.name, 'assembler handoff')
    verify_execution(row, table, t_image, source, BUILD)
    return source, product(row, source)


def seed(pending):
    table = list(map(int, (ROOT / 'examples/b2d/table.ma').read_bytes().split()))
    start = pending.popleft()
    expect(start, 'seed/T', 'chain.cclng')
    require(start.frame == [5, 8, 0, 0, len(table), len(table), 0, *BUILD] + table + table,
            start.name, 'mode 5')
    t_image = product(start, table)
    verify_execution(start, table, t_image, table, BUILD)
    make = pending.popleft()
    expect(make, 'seed/V')
    verifier, v_image = build(make, table, t_image)
    check = pending.popleft()
    expect(check, 'seed/check', 'verify_run.cclng')
    limits = (65536, 1, 0)
    require(check.frame == checked(verifier, v_image, CHECK, *limits), check.name, 'handoff')
    verify_execution(check, verifier, v_image, CHECK, limits)
    require(check.result[0] == 0 and check.result[4:] == [1], check.name, 'positive control')
    return table, t_image, verifier, v_image


def inspect_case(pending, gate, verifier, v_image, original, variant):
    # Read the reference frame independently, including for refused and timed-out gates.
    prefix = gate.name[:-1]
    app = pending.popleft() if pending and pending[0].name == prefix + 'app' else None
    baseline = pending.popleft()
    expect(baseline, prefix + 'B4', 'verify_run.cclng')
    frame = baseline.frame
    a = 8 + frame[2]
    b = a + frame[3]
    source, image, data = frame[8:a], frame[a:b], frame[b:]
    require(frame == checked(source, image, data, *APP) and len(data) <= 600
            and oracle.legal(image, 8), baseline.name, 'B4 frame')
    if variant == 'base':
        require((source, image) == original, gate.name, 'wrong build')

    pair = [len(source)] + source + image
    fuel = gate.frame[1]
    require(fuel in range(65537) and gate.frame == machine(v_image, pair, fuel, 1, 0),
            gate.name, 'verifier handoff')
    verify_execution(gate, verifier, v_image, pair, (fuel, 1, 0))
    match = oracle.assemble(source) == image
    if match:
        verify_execution(baseline, source, image, data, APP)
    else:
        status = 9 if len(source) in range(4, 601, 4) else 1
        require(baseline.result == [status, 0, 0, 0], baseline.name, 'B4 refusal')

    status, ticks = gate.result[:2]
    if status == 5:
        # Both independent executions above must confirm the exact staged count.
        require(gate.result in ([5, fuel, 0, 0], [5, fuel, 1, 0]) and app is None,
                gate.name, 'incomplete')
        return 'unresolved'
    if not match:
        require(gate.result == [7, ticks, 0, 1] and app is None, gate.name, 'refusal')
        return 'rejected'
    require(gate.result == [0, ticks, 1, 0, 1] and app is not None, gate.name, 'acceptance')
    expect(app, prefix + 'app')
    require(app.frame == machine(image, data, *APP) and app.result == baseline.result,
            app.name, 'application handoff or result')
    return 'accepted'


def review(base: Path) -> dict:
    pending = deque(records(base / 'run/raw.jsonl.gz'))
    calls = len(pending)
    steps = sum(row.steps for row in pending)
    applications = sum(row.name.endswith('/app') and row.name.startswith('case/') for row in pending)
    table, t_image, verifier, v_image = seed(pending)
    built = {}
    counts = Counter()
    while pending:
        row = pending.popleft()
        if row.name.startswith('build/'):
            _, key = row.name.split('/')
            require(key and key not in built, row.name, 'build key')
            expect(row, 'build/' + key)
            built[key] = build(row, table, t_image)
        else:
            _, key, variant, _ = row.name.split('/')
            require(key in built and variant, row.name, 'case key')
            expect(row, f'case/{key}/{variant}/V')
            outcome = inspect_case(pending, row, verifier, v_image, built[key], variant)
            counts[outcome] += 1
    cases = sum(counts.values())
    require(cases and applications == counts['accepted']
            and calls == 3 + len(built) + 2 * cases + applications, 'accounting')
    return dict(calls=calls, s0_steps=steps, cases=cases, accepted=counts['accepted'],
                rejected=counts['rejected'], unresolved=counts['unresolved'],
                applications=applications, builds=len(built))


if __name__ == '__main__':
    if len(sys.argv) > 2:
        raise SystemExit('usage: review.py [evidence-directory]')
    folder = Path(sys.argv[1]) if len(sys.argv) == 2 else ROOT / 'docs/evidence/b7'
    print(json.dumps(review(folder), sort_keys=True))
