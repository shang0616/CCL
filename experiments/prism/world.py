"""Public simulator only. Never passed to the native executable."""
import math
import random
from pathlib import Path

SEEDS = (271, 443, 601, 829, 997)


def world(seed):
    # Independent streams prevent answer position affecting later features.
    r = random.Random(seed)
    keys = random.Random(seed + 30000)
    alt = random.Random(seed + 70000)
    def u():
        return r.uniform(-1, 1)
    def pose():
        return tuple(u() for _ in range(3))
    def sensor():
        return [(pose(), r.choice((-1, 1)) * 1.25) for _ in range(12)]
    def read(bank, z, background, noise):
        return [15 * math.tanh(sum(w * v for w, v in zip(row, z)) + b * background + e)
                for (row, b), e in zip(bank, noise)]
    def jitter():
        return [0.065 * u() for _ in range(12)]
    left, right = sensor(), sensor()
    train, changed, tests = [], [], []
    for _ in range(24):
        z, b, e = pose(), u(), jitter()
        x = read(left, z, b, jitter())
        train.append((x, read(right, z, b, e)))
        changed.append((x, read(right, z, alt.uniform(-1, 1), e)))
    for _ in range(48):
        z, decoy, b, c = pose(), pose(), u(), u()
        x = read(left, z, b, jitter())
        a, d, key = jitter(), jitter(), keys.randrange(2)
        def trial(flip):
            y = [read(right, z, c if flip else b, a), read(right, decoy, b if flip else c, d)]
            return x, y[key], y[1-key], key
        tests.append((trial(False), trial(True)))
    shuffled = [(x, train[(i+1) % 24][1]) for i, (x, _) in enumerate(train)]
    for arm, history in zip('ABCDST', (train, train, changed, changed, shuffled, shuffled)):
        queries = [pair[int(i >= 16 and arm in 'BDT')] for i, pair in enumerate(tests)]
        yield arm + str(seed), history, queries
    if seed == SEEDS[0]:
        yield 'invert', train, [(x, a, b, 1-k) for (x, a, b, k), _ in tests]
        yield 'swap', train, [(x, b, a, 1-k) for (x, a, b, k), _ in tests]


def wire(history, queries):
    def row(values):
        return ' '.join(str(round(v) + 15) for v in values) + '\n'
    return (''.join(row(x + y) for x, y in history) +
            ''.join(row(x + a + b) + str(k) + '\n' for x, a, b, k in queries))


if __name__ == '__main__':
    root = Path('target/prism-streams')
    root.mkdir(exist_ok=True, parents=True)
    for seed in SEEDS:
        for tag, hist, tests in world(seed):
            (root / (tag + '.txt')).write_bytes(wire(hist, tests).encode('ascii'))
