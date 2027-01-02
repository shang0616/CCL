"""Post hoc challenge only, never pooled with contract outcomes.

Keep all old poses, decoys, order, sensor weights, noise and calibration
data. Last 32 choices: supply the same third independent background to both
options (fresh Random(seed+90000)). E from A, F from C. Fixed sample of five
pairs of 32; no reselection. An invariant decision must agree with BOTH
previous placements per case. F <= 85 challenges even the original C level.
Compare paired decisions and simple baselines. No cutoff establishes causality.
"""
from math import tanh
from random import Random
from pathlib import Path
from world import SEEDS, world, wire


def controls(s):
    arms = {name[0]: (h, q) for name, h, q in world(s) if name in ('A'+str(s), 'C'+str(s))}
    r, neutral = Random(s), Random(s+90000)
    def u():
        return r.uniform(-1, 1)
    banks = [([u() for _ in range(3)], r.choice((-1, 1))*1.25) for _ in range(24)]
    for _ in range(24*(3+1+12+12)):
        u()
    batch = []
    for i, (x, a, b, k) in enumerate(arms['A'][1]):
        latent = [[u() for _ in range(3)] for _ in range(2)]
        bg = [u(), u()]
        for _ in range(12):
            u()
        noise = [[0.065*u() for _ in range(12)] for _ in range(2)]
        def option(j, context):
            return [15*tanh(sum(c*d for c,d in zip(row, latent[j]))+w*context+e)
                    for (row,w),e in zip(banks[12:], noise[j])]
        assert (option(k, bg[k]), option(1-k, bg[1-k])) == (a, b)
        if i >= 16:
            common = neutral.uniform(-1, 1)
            a, b = option(k, common), option(1-k, common)
        batch.append((x, a, b, k))
    for old, tag in (('A','E'), ('C','F')):
        yield tag+str(s), wire(arms[old][0], batch)


if __name__ == '__main__':
    for seed in SEEDS:
        for tag, data in controls(seed):
            Path('target/prism-streams', tag+'.txt').write_bytes(data.encode('ascii'))
