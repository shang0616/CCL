"""Public instance builder and separate mathematical reference. No import of candidate code."""
from itertools import combinations
from random import Random

MAX = 2**63 - 1


def make(seed, shape, size, kind, rename=0):
    rng = Random(seed)
    rows = []

    def emit(*row):
        rows.append(row)
        return len(rows) - 1

    def pair(op, a, b):
        return emit(op, a, b) if rng.randrange(2) else emit(op, b, a)

    proof = kind.startswith("proof")
    if proof:
        x, y = emit(1, 1, 1), emit(1, 2, 1)
        c = emit(1, 1 if kind == "proof-alias" else 4, 1)
        alt = emit(1, 8, 1)
        fillers = [emit(1, bit, 1) for bit in (16, 32)]
        joint = pair(4, x, y)
        focus = pair(5, joint, c)
    else:
        x, y = emit(0, -rng.randint(1, 30)), emit(0, rng.randint(32, 55))
        c, alt = emit(0, rng.randint(1, 15)), emit(0, 0)
        fillers = [emit(0, rng.randint(1, 7)) for _ in range(4)]
        joint = pair(3, x, y)
        focus = pair(3, joint, c)
    flag = emit(2, 0)
    overflow = emit(3, emit(0, MAX), emit(0, 1))
    guard = emit(6, flag, overflow, emit(0, 42))
    op = 4 if proof else 3
    width = size - 4
    if shape == "chain":
        main = focus
        for _ in range(width):
            main = pair(op, main, rng.choice(fillers))
    else:
        if shape == "balanced":
            pool = [focus] + rng.choices(fillers, k=width)
        else:
            pool = [focus] + [pair(op, joint, rng.choice(fillers)) for _ in range(width // 2)]
            if width % 2:
                pool.append(rng.choice(fillers))
        rng.shuffle(pool)
        while len(pool) > 1:
            pool = [pair(op, a, b) for a, b in zip(pool[::2], pool[1::2])] + (
                pool[-1:] if len(pool) % 2 else [])
        main = pool[0]
    assert sum(r[0] >= 3 for r in rows) == size
    alias = Random(seed * 101 + rename)
    ids = alias.sample(range(10000, 99000), len(rows))
    data = [[ids[i], r[0], *(r[1:] if r[0] < 3 else [ids[a] for a in r[1:]])]
            for i, r in enumerate(rows)]
    alias.shuffle(data)
    public = dict(rows=data, roots=[ids[k] for k in (main, focus, joint, guard)])
    # Only the evaluator knows the generative roles.
    private = dict(x=ids[x], c=ids[c], flag=ids[flag], alt=ids[alt],
                   alias=kind == "proof-alias", proof=proof)
    return public, private


def reference(public, roles):
    """Topological truth under every source subset; mathematical ints, left fault paths."""
    rows = {k: tuple(v) for k, *v in public["rows"]}
    roots = public["roots"]
    before = rows.copy()
    bits = sorted({r[1] for r in rows.values() if r[0] == 1})
    subsets = sorted(sum(group) for n in range(len(bits)+1) for group in combinations(bits, n))
    states, snapshots = [], []

    def observe(status, edit):
        remaining = dict(rows)
        values = {}
        while remaining:
            ready = [k for k, r in remaining.items() if r[0] < 3 or all(j in values for j in r[1:])]
            if not ready:
                raise ValueError("cyclic reference world")
            for k in ready:
                op, *args = remaining.pop(k)
                if op == 0:
                    v = args[0]
                elif op == 1:
                    v = {s for s in subsets if args[1] and args[0] & s}
                elif op == 2:
                    v = bool(args[0])
                elif op == 3:
                    l, r = (values[j] for j in args)
                    if isinstance(l, str):
                        v = '0' + l
                    elif isinstance(r, str):
                        v = '1' + r
                    else:
                        v = l + r
                        if v < -2**63 or v > MAX:
                            v = ''
                elif op in (4, 5):
                    l, r = (values[j] for j in args)
                    v = l.intersection(r) if op == 4 else l.union(r)
                elif op == 6:
                    port = 1 if values[args[0]] else 2
                    v = values[args[port]]
                    if isinstance(v, str):
                        v = str(port) + v
                values[k] = v
        result = []
        for root in roots:
            v = values[root]
            if isinstance(v, set):
                v = sorted(s for s in v if not any(t != s and t & s == t for t in v))
            elif isinstance(v, str):
                v = ["E_OVERFLOW", v]
            result.append(v)
        states.append([status, edit, result])
        snapshots.append(rows.copy())

    observe("built", [])
    f = roots[1]
    rows[f] = tuple(roles["alt"] if a == roots[2] else a for a in rows[f])
    observe("fork", [f])
    rows = before.copy()
    observe("discard", [f])
    x = roles["x"]
    if roles["proof"]:
        changed = [x, roles["c"]] if roles["alias"] else [x]
        for k in changed:
            rows[k] = (1, 1, 0)
    else:
        changed = [x]
        rows[x] = (0, rows[x][1] + 7)
    observe("revise", sorted(changed))
    rows = before.copy()
    observe("undo", sorted(changed))
    k = roles["flag"]
    rows[k] = (2, 1)
    observe("trip", [k])
    rows = before.copy()
    observe("restore", [k])
    for reason in ("permission", "stale", "range", "type", "cycle"):
        observe(reason, [])
    return states, snapshots
