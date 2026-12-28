"""Offline B6b receipt review. No B6b producer code, summaries or execution."""
from base64 import b64decode
from collections import Counter
from hashlib import sha256
from pathlib import Path, PureWindowsPath
import gzip
import json
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.b2d import oracle


GROUPS = ('A2', 'B2', 'A4', 'B4')
MAIN = {'one': 1, 's16': 16, 's128': 128, 's512': 512, 'reload': 16}
WINDOWS = (*MAIN, 'edges', 'tight')
S0 = '458f4fd2f024aaa2cb0bec11457162c626a2fd3ed95a9bc17ecdeae21087ebb8'
# B6 expand.ma and loop.ma after joining decimal words with single ASCII spaces.
GENERATOR = {
    'G': 'e194f4b58b648f64eba9eb3c052aff71d8294fefbbc17467d08b5c36f0f7c36d',
    'H': 'ab1844200c68939c626f5c08fb71179f84d15e7d21a7e3000e19d3a57c784873',
}


def require(ok, *where):
    if not ok:
        raise ValueError(where)


def sessions(kind, n, window):
    """Return (fuel, cap, xs) independently of the saved frame."""
    if window == 'edges':
        return [(256, 16, []), (256, 16, [-1, 9]), (256, 16, [9, -1]),
                (256, 16, [-2**31, -1, 7, 7]), (256, 1, [0]*n),
                (0, 16, [2]*n), (256, 1, [-1]), (256, 2, [-2**31, -1]),
                (256, 16, [1]*n)]
    if window == 'tight':
        return [(fuel, 16, [-1 if kind == 'A' else 1]*n)
                for fuel in (4*n+2, 5*n+3, 6*n+2)]
    count = MAIN['one' if window == 'rename' else window]
    return [(256, 16, [(5*i+3*j) % 11-5 for j in range(n+1)]) for i in range(count)]


def effects(kind, n, route, xs):
    """Hand cost to next effect, fault there, optional word. No registers or PCs."""
    yield (2 if route == 'F' else 1), 0, None
    total = 0
    for i in range(n):
        if i >= len(xs):
            yield 2, 3, None  # position increment and read
            return
        x = xs[i]
        yield 3, 0, None  # increment, read, test
        if kind == 'A' and x >= 0:
            yield 1, 0, x
        if kind == 'B' and x <= 0:
            total += x
            yield 1, (4 if total < -2**31 else 0), None
            yield 1, 0, total
        yield 1, 0, i+1
        yield {'F': 1, 'G': 0, 'H': 2}[route], 0, None
    yield 1, 0, None  # even after the last word, return consumes a fetch


def receipt(kind, n, route, fuel, cap, xs):
    ticks = 0
    staged = []
    for cost, status, word in effects(kind, n, route, xs):
        ticks += cost
        if ticks > fuel:
            return [5, fuel, len(staged), 0]
        if status:
            return [status, ticks, len(staged), 0]
        if word is not None:
            if len(staged) == cap:
                return [6, ticks, cap, 0]
            staged.append(word)
    return [0, ticks, len(staged), 0, *staged]


def block(kind, label):
    test = ([4, 3, 15, label, 6, 3, 0, 0] if kind == 'A' else
            [4, 15, 3, label, 3, 4, 3, 0, 6, 4, 0, 0])
    return [3, 2, 1, 0, 2, 3, 2, 0, *test, 0, label, 0, 0, 6, 2, 0, 0]


INIT = [1, 1, 1, 0]
RETURN = [5, 15, 0, 0]
ENTRY = [0, -1, 0, 0]
REPEAT = [4, 2, 8, -1]


def loop(kind, n, local):
    return INIT + ENTRY + block(kind, local) + [1, 8, n, 0] + REPEAT + RETURN


def image(src, name):
    code = oracle.assemble(src)
    require(code and oracle.legal(code, 8), name, 'MA8 source')
    return code


def build(name, route, kind, n, local, frame, output):
    data = [n] + INIT + block(kind, local) + RETURN
    gen = frame[10:10+frame[4]]
    digest = sha256(' '.join(map(str, gen)).encode('ascii')).hexdigest()
    require(digest == GENERATOR[route], name, 'generator')
    require(frame == [5, 8, 0, 0, len(gen), len(data), 0, 65536, 512, 0] + gen + data,
            name, 'build frame')
    result = oracle.replay(image(gen, name), data, 8, 65536, 512, 0)[0]
    require(result[0] == 0 and output == list(map(str, result)), name, 'build receipt')
    product = list(map(int, output[4:]))
    if route == 'G':
        expected = INIT + [w for j in range(1, n+1) for w in block(kind, j)] + RETURN
    else:
        expected = loop(kind, n, local)
    require(product == expected, name, 'binding')
    return product, result[1]


def application(name, route, kind, n, window, frame, output, products, fixed):
    cases = sessions(kind, n, window)
    src = frame[4:4+frame[0]]
    code = image(src, name)
    if route == 'F':
        # r2 is zero at the first read. Permit a consistent local alpha rename.
        prefix = INIT + [2, 8, 2, 0] + ENTRY
        require(src[:len(prefix)] == prefix and len(src) >= len(prefix)+12,
                name, 'F entry')
        local = src[len(prefix)+11]  # target of the block's first conditional
        require(src == prefix + block(kind, local) + REPEAT + RETURN
                and fixed.setdefault(kind, src) == src, name, 'constant F loop')
    elif window == 'rename':
        require(src == loop(kind, n, 78) and code == image(products['H'], name),
                name, 'renaming')
    else:
        require(src == products[route], name, 'build to application link')
    words = [len(src), n, len(cases), int(window == 'reload'), *src]
    for fuel, cap, xs in cases:
        words.extend([1+len(xs), fuel, cap, n, *xs])
    require(words == frame, name, 'application frame')

    cursor = fetches = 0
    statuses = Counter()
    for i, (fuel, cap, xs) in enumerate(cases):
        expect = receipt(kind, n, route, fuel, cap, xs)
        replay = oracle.replay(code, [n, *xs], 8, fuel, cap, 0)[0]
        require(expect == replay, name, i, 'MA8 vs task', replay, expect)
        end = cursor + len(expect)
        require(output[cursor:end] == list(map(str, expect)), name, i, 'delivery',
                output[cursor:end], expect)
        cursor = end
        fetches += expect[1]
        statuses[str(expect[0])] += 1
    require(cursor == len(output), name, 'trailing output')
    return statuses, fetches


def process(row, seq, exe, program):
    name = row['name']
    require(row['seq'] == seq and row['role'] == 's0-b6b' and row['code'] == 0,
            seq, name, 'process')
    require(row['args'] == [exe, 'run', program, '--no-project', '--input',
                            'frame.txt', '--json', '--steps', '24000000'], name, 'args')
    raw = {k: b64decode(v, validate=True) for k, v in row['raw'].items()}
    require(set(raw) == {'stdin', 'stdout', 'stderr', 'frame.txt'}
            and not raw['stdin'] and not raw['stderr'], name, 'streams')
    fields = raw['frame.txt'].split()
    frame = list(map(int, fields))
    require(fields == [str(x).encode('ascii') for x in frame], name, 'decimal words')
    report = json.loads(raw['stdout'])
    stats = report['stats']
    require(report['fault'] is None and stats['live_bytes'] == stats['live_buffers'] == 0,
            name, 'S0 fault or leak')
    steps = stats['steps']
    require(type(steps) is int and 0 < steps <= 24_000_000, name, 'S0 steps')
    require(type(stats['peak_bytes']) is int and stats['peak_bytes'] > 0 and
            row['wall_ns'] > 0 and row['write_ns'] >= 0, name, 'metrics')
    return frame, report['output'], steps


def plan():
    # Positions inside a three-way comparison may rotate, omissions may not.
    for group in GROUPS:
        yield group, 'build', 'G'
        yield group, 'build', 'H'
        for window in WINDOWS:
            for _ in range(3):
                yield group, window, 'FGH'
        yield group, 'rename', 'H'


def identities(run):
    require(json.loads((run/'environment.json').read_bytes())['s0'] == S0, 'S0 identity')
    sources = json.loads((run/'sources.json').read_bytes())
    known = {
        'examples/b5/chain.cclng': 'dcafb6dec4ff7207aa65fc38a28d91c614447f02e5c88e542411b6150bf37425',
        'examples/b6/expand.ma': '0389eb7317c19ee76d0a0b91970353492f0a5d2f0450dffe12128e77c7bd066c',
        'examples/b6/loop.ma': '65431f265eb770c3d83fe4d7ea79a03676974b7481e0f327e4ae5b893f8aeaa3',
        'experiments/b6b/contract.json': 'efdcb6a5d1f2f208501b141c505969ec56072b313cfdfc2870a71e613bdede0e',
    }
    for key, digest in known.items():
        require(sources[key] == digest, key, 'source identity')
    batch = [v for k, v in sources.items() if PureWindowsPath(k).name == 'batch.cclng']
    require(len(batch) == 1 and re.fullmatch('[0-9a-f]{64}', batch[0]), 'batch identity')
    return batch[0]


def review(base: Path):
    run = base/'run'
    batch = identities(run)
    steps, fixed, products = {}, {}, {}
    statuses = Counter()
    apps = builds = ma8 = 0
    meter = dict(cpu=0, wall=0, peak_commit=0)
    with gzip.open(run/'raw.jsonl.gz') as stream:
        for seq, (line, (group, window, allowed)) in enumerate(zip(stream, plan(), strict=True), 1):
            row = json.loads(line)
            name = row['name']
            route = name.split('/')[1]
            require(route in tuple(allowed) and name == f'{group}/{route}/{window}'
                    and name not in steps, seq, name, 'schedule')
            if seq == 1:
                exe = row['args'][0]
                require(PureWindowsPath(exe).name == 'ccl.exe', 'S0 path')
            program = 'chain.cclng' if window == 'build' else 'batch.cclng'
            frame, output, steps[name] = process(row, seq, exe, program)
            require(all(meter[k] <= row['meter'][k] <= limit for k, limit in
                        [('cpu', 120), ('wall', 300), ('peak_commit', 512*1024**2)]),
                    name, 'run meter')
            meter = row['meter']
            kind, n = group[0], int(group[1])
            if window == 'build':
                local = 77 if kind == 'A' else -650
                products[route], cost = build(name, route, kind, n, local, frame, output)
                builds += 1
            else:
                counts, cost = application(name, route, kind, n, window, frame, output, products, fixed)
                statuses.update(counts)
                apps += 1
            ma8 += cost

    # Each hypothetical cold window pays one build. The observed total below
    # counts each actual process once, including probes and the renamed loop.
    cold = {g: {w: {r: steps[f'{g}/{r}/{w}'] + (0 if r == 'F' else steps[f'{g}/{r}/build'])
                    for r in 'FGH'} for w in MAIN} for g in GROUPS}
    require((builds, apps, statuses.total()) == (8, 88, 8224), 'coverage')
    return dict(calls=len(steps), applications=apps, sessions=statuses.total(),
                s0_steps=sum(steps.values()), ma8_fetches=ma8, status=dict(statuses),
                cold_s0_steps=cold, batch_sha256=batch)


if __name__ == '__main__':
    if len(sys.argv) > 2:
        raise SystemExit('usage: review.py [evidence-directory]')
    root = Path(sys.argv[1]) if len(sys.argv) == 2 else ROOT/'docs/evidence/b6b'
    print(json.dumps(review(root), sort_keys=True))
