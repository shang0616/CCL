"""Read saved B6 records only. A's earlier hand example was visible before coding.
The two MA8 checks share older public definitions, not a separate toolchain.
"""
import gzip
import json
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.b2d.oracle import assemble, replay, rows
from experiments.b4.review import numbers, read, require, source_result, unpack

# Hand counts for straight-line expansion, including the failing instruction.
HAND = {
    'one': [0, 6, 1, 0, 1], 'both': [0, 10, 2, 0, 1, 2],
    'hidden': [0, 12, 4, 0, 0, 1, 0, 2], 'mixed': [0, 11, 3, 0, 1, 9, 2],
    'triple': [0, 16, 5, 0, 1, 9, 2, 17, 3], 'short': [3, 11, 3, 0],
    'overflow': [4, 11, 2, 0], 'limit': [6, 11, 3, 0],
    'sum': [0, 24, 7, 0, -3, 1, 2, -11, 3, -11, 4],
    'skip': [0, 16, 4, 0, 1, 2, -9, 3], 'fuel': [0, 10, 2, 0, 1, 2],
}


def behavior(kind, n, data, cap):
    """Task-level result without a PC, instruction budget or intermediate code."""
    total, out = 0, []
    for i in range(n):
        if i >= len(data):
            return [3, len(out), 0]
        x = data[i]
        pending = [i + 1]
        if kind == 'A' and x >= 0:
            pending.insert(0, x)
        if kind == 'B' and x <= 0:
            total += x
            if total < -2**31:
                return [4, len(out), 0]
            pending.insert(0, total)
        if len(out) + len(pending) > cap:
            return [6, cap, 0]
        out.extend(pending)
    return [0, len(out), 0, *out]


def bindings(source, proto, count, loop=False):
    """Map each conditional reference to a block ordinal, allowing alpha-renaming."""
    p, template = rows(source), rows(proto)
    require(p.pop() == template[-1], 'return')
    if loop:
        entry = p[-1][3]
        require(p.pop() == (4, 2, 8, entry), 'loop edge')
        p.remove((1, 8, count, 0))
        require(p.index(template[0]) < p.index(template[1]), 'init r1')
        p.remove(template[0])
        require(p.pop(0) == (0, entry, 0, 0), 'loop entry')
        count = 1
    else:
        require(p.pop(0) == template[0], 'init')
    refs, defs = [], []
    for actual, model in zip(p, template[1:-1] * count, strict=True):
        if model[0] == 4:
            refs.append(actual[3])
            require(actual[:3] == model[:3], 'condition')
        elif model[0] == 0:
            defs.append(actual[1])
            require(actual[0] == actual[2] == actual[3] == 0, 'definition')
        else:
            require(actual == model, 'block', actual)
    require(len(set(defs)) == count and (not loop or entry not in defs), 'local names')
    return [defs.index(k) for k in refs]


def offline(src, data, fuel, cap):
    image = assemble(src)
    require(image is not None, 'invalid source')
    result = replay(image, data, 8, fuel, cap, 0)[0]
    require(result == source_result(src, data, fuel, cap, 0), 'source vs image')
    return result


def review(base: Path):
    folder = base / 'run'
    env = read(folder / 'environment.json')
    require(env['s0'] == read(ROOT / 'docs/evidence/b5/public-01/environment.json')['s0'], 'S0')
    cases = read(HERE / 'cases.json')
    require([s[0] for s in cases['samples']] == list(HAND), 'samples')
    with gzip.open(folder / 'raw.jsonl.gz') as stream:
        logs = [json.loads(line) for line in stream]
    # 11 * 7 base calls, five n=2 A manual controls and two faulty generators.
    require(len(logs) in (83, 84), 'call coverage')
    missing = []
    if len(logs) == 83:
        trace = read(folder / 'error.json')['traceback'].splitlines()
        require('require(name not in self.records and self.calls < 83, name)' in map(str.strip, trace)
                and trace[-1] == 'ValueError: fault/last/gen', 'stop cause')
        missing.append('fault/last/gen')
    else:
        require(not (folder / 'error.json').exists(), 'unexpected run failure')
    usage = [json.loads(s) for s in (base / 'usage.jsonl').read_bytes().splitlines()]
    runs = [u for u in usage if u['action'] == 'run']
    require(len(runs) == 1 and runs[0]['calls'] == len(logs)
            and runs[0]['passed'] is (not missing), 'usage vs run')
    for field, limit in [('calls', 108), ('cpu', 120), ('wall', 300)]:
        require(all(u[field] >= 0 for u in usage) and sum(u[field] for u in usage) <= limit, field)
    require(all(0 < u['peak_commit'] <= 512 * 2**20 for u in usage), 'commit')
    pending = iter(logs)
    args = [logs[0]['args'][0], 'run', 'chain.cclng', '--no-project', '--input',
            'frame.txt', '--json', '--steps', '24000000']
    identities, steps = {}, []

    def call(name, data, fuel=65536, cap=512, expected=None):
        row = next(pending)
        require(row['seq'] == len(steps) + 1 and row['name'] == name and row['code'] == 0
                and row['role'] == 's0-b6' and row['args'] == args, name, 'process')
        raw = unpack(row)
        require(set(raw) == {'frame.txt', 'stdin', 'stdout', 'stderr'}
                and not raw['stdin'] and not raw['stderr'], name, 'channels')
        frame = numbers(raw['frame.txt'])
        src = frame[10:10 + frame[4]]
        require(frame == [5, 8, 0, 0, len(src), len(data), 0, fuel, cap, 0] + src + data
                and (expected is None or src == expected), name, 'request or handoff')
        report = json.loads(raw['stdout'])
        stats = report['stats']
        steps.append(stats['steps'])
        require(report['fault'] is None and stats['live_bytes'] == stats['live_buffers'] == 0
                and 0 < steps[-1] <= 24000000 and 0 < stats['peak_bytes'] <= 512 * 2**20, name, 'S0')
        result = list(map(int, report['output']))
        require(result == offline(src, data, fuel, cap), name, 'full receipt')
        return src, result

    def generate(name, identity, data):
        src, result = call(name, data)
        require(src == identities.setdefault(identity, src) and result[0] == 0, name, 'generator')
        return result[4:]

    withdrawn, restored = [], []
    for key, kind, n, data, cap, fuel in cases['samples']:
        proto = cases['prototypes'][kind]
        for route in ('GWHRM' if kind == 'A' and n == 2 else 'GWHR'):
            name = key + '/' + route
            expected = proto if route == 'W' else identities.get('M')
            if route in 'GHR':
                expected = generate(name + '/gen', 'H' if route == 'H' else 'G', [n] + proto)
            src, result = call(name + '/app', data, fuel, cap, expected)
            count = 1 if route == 'W' else n
            require(bindings(src, proto, count, route == 'H') == list(range(1 if route == 'H' else count)),
                    name, 'cross-binding')
            if key == 'fuel' and route == 'H':
                require(result == [5, 10, 1, 0], name, 'loop fuel')
                continue
            observed = result[:1] + result[2:]
            require(observed == behavior(kind, count, data, cap), name, 'task')
            if route == 'G':
                original = src, result
                require(result == HAND[key], name, 'hand')
            elif route == 'W' and observed != behavior(kind, n, data, cap):
                withdrawn.append(key)
            elif route == 'R':
                require((src, result) == original, name, 'restore')
                restored.append(key)
            elif route == 'M':
                identities.setdefault('M', src)
    require(withdrawn == list(HAND)[1:], 'withdrawal')
    a = cases['prototypes']['A']
    faults = {}
    for target, identity in enumerate(('first', 'last')):
        if identity == 'last' and missing:
            break
        bad = generate('fault/' + identity + '/gen', identity, [2] + a)
        require(bindings(bad, a, 2) == [target, target], identity, 'misbinding')
        faults[identity] = offline(bad, [-1, -1], 256, 16)
        require(faults[identity] == ([3, 10, 2, 0] if not target else [0, 6, 1, 0, 1])
                and offline(bad, [0, 0], 256, 16) == HAND['hidden'], identity, 'masked')
    require(next(pending, None) is None, 'unexpected application')
    hashes = {k: sha256(json.dumps(v).encode()).hexdigest() for k, v in identities.items()}
    require(len(set(hashes.values())) == 5 - len(missing), 'distinct sources')
    return dict(status='incomplete' if missing else 'complete', missing=missing,
                calls=len(logs), expected_calls=84, s0_steps=sum(steps), source_json_sha256=hashes,
                withdrawn=withdrawn, restored=restored, offline_faults=faults)


if __name__ == '__main__':
    path = Path(sys.argv[1]) if len(sys.argv) == 2 else ROOT / 'docs/evidence/b6'
    print(json.dumps(review(path), indent=2))
