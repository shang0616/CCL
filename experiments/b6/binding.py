"""Public B6 local-binding probe. No S0 calls and no host expansion routine."""
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / 'experiments/b6'
EX = ROOT / 'examples/b6'
VM = ROOT / 'examples/b5/chain.cclng'
CASES = json.loads((HERE / 'cases.json').read_bytes())
LIMITS = json.loads((HERE / 'contract.json').read_bytes())['limits']


def require(cond, *why):
    if not cond:
        raise ValueError(*why)


def program(route):
    file = {'H': 'loop', 'M': 'manual'}.get(route, 'expand')
    words = list(map(int, (EX / (file + '.ma')).read_bytes().split()))
    if route in ('first', 'last'):
        # Change the output register at the branch target operand only.
        refs = [i for i in range(0, len(words), 4) if words[i:i+4] == [6, 4, 0, 0]]
        require(len(refs) == 2, 'fault injection')
        words[refs[1] + 1] = 1 if route == 'first' else 5
    return words


def frame(src, data, fuel=65536, cap=512):
    return [5, 8, 0, 0, len(src), len(data), 0, fuel, cap, 0] + src + data


def check_product(src, n, text, budget=150, *, shared_error=None, alpha=False):
    """Read back proposed source, allowing independent renaming. No output builder.
    Default preserves the archived checker for audit. Future checks enable alpha.
    shared_error is for offline negative controls only.
    """
    def lines(seq):
        return list(zip(*[iter(seq)] * 4))
    if (not 1 <= n <= 4 or src not in CASES['prototypes'].values() or not text
            or len(text) > 600 or len(text) % 4
            or any(type(x) is not int or not -2**31 <= x < 2**31 for x in text)):
        return 'invalid'
    if budget < len(text) // 4:
        return 'unknown'
    original, target = lines(src), lines(text)
    if target[0] != original[0] or target[-1] != original[-1]:
        return 'wrong'
    block, middle = original[1:-1], target[1:-1]
    # A counted loop must use the free register and branch only to its own head.
    if middle and middle[0][0] == 0:
        _, head, b, c = middle[0]
        if alpha and len(middle) == len(block) + 3:
            # Bind the *expected* template to the offered definition. Compare the
            # reference separately. Neither the product nor its jump is patched.
            label = middle[-4][1]
            block = [(op, label if op == 0 else a, reg, label if op == 4 else arg)
                     for op, a, reg, arg in block]
        ok = (b == c == 0 and head != block[-2][1] and middle[1:-2] == block
              and middle[-2:] == [(1, 8, n, 0), (4, 2, 8, head)])
        return 'loop' if ok else 'wrong'
    if len(middle) != n * len(block):
        return 'wrong'
    # Determine the owner of each label from its definition, never from its name.
    definitions = {}
    uses = []
    for pos, row in enumerate(middle):
        owner, offset = divmod(pos, len(block))
        prototype = block[offset]
        if prototype[0] == 0:
            if row[0] != 0 or any(row[2:]) or row[1] in definitions:
                return 'wrong'
            definitions[row[1]] = owner
        elif prototype[0] == 4:
            if row[:3] != prototype[:3]:
                return 'wrong'
            uses.append((row[3], owner))
        elif row != prototype:
            return 'wrong'
    if shared_error is not None:
        # A deliberately wrong checker accepts one global binding for all copies.
        return 'flat' if all(definitions.get(ref) == shared_error for ref, _ in uses) else 'wrong'
    return 'flat' if all(definitions.get(ref) == owner for ref, owner in uses) else 'wrong'


def trial_check(src, n, text, budget=150):
    return check_product(src, n, text, budget, alpha=True)


def check_gate(src, n, text, expected):
    require(trial_check(src, n, text) == expected, 'translation', expected)


def precheck():
    sys.path.insert(0, str(ROOT))
    from experiments.b5.semantics import expected

    def simulate(src, data, fuel=65536, cap=512):
        result, stages = expected(frame(src, data, fuel, cap))
        require(stages and stages[0] == result, 'invalid application')
        return result

    results = {}
    for key, kind, n, data, cap, fuel in CASES['samples']:
        src = CASES['prototypes'][kind]
        observations = {}
        for route in ('G', 'W', 'H', 'R', 'M'):
            if route == 'M' and (n != 2 or kind != 'A'):
                continue
            if route == 'W':
                app = src
            elif route == 'M':
                app = program('M')
                check_gate(src, n, app, 'flat')
            else:
                built = simulate(program(route), [n] + src)
                require(built[0] == 0, 'build', route)
                app = built[4:]
                check_gate(src, n, app, 'loop' if route == 'H' else 'flat')
            observations[route] = simulate(app, data, fuel, cap)
        results[key] = observations
        g = observations['G']
        require(g == observations['R'] == observations.get('M', g), key)
        if key != 'fuel':
            require(g[:1]+g[2:] == observations['H'][:1]+observations['H'][2:], key)
        else:
            require(g == [0,10,2,0,1,2] and observations['H'] == [5,10,1,0], key)
    require(results['both']['G'] == [0,10,2,0,1,2], 'A hand')
    require(results['one']['G'] == results['both']['W'] == [0,6,1,0,1], 'withdraw')
    require(results['mixed']['G'][4:] == [1,9,2] and results['triple']['G'][4:] == [1,9,2,17,3], 'count')
    require(results['sum']['G'][4:] == [-3,1,2,-11,3,-11,4], 'B hand')
    for key, code in [('short',3), ('overflow',4), ('limit',6)]:
        require(results[key]['G'][0] == code and results[key]['W'][0] == 0, key)
    faults = {}
    proto = CASES['prototypes']['A']
    for route, bad, owner in [('first',[3,10,2,0],0), ('last',[0,6,1,0,1],1)]:
        app = simulate(program(route), [2] + proto)[4:]
        check_gate(proto, 2, app, 'wrong')
        biased = check_product(proto, 2, app, shared_error=owner)
        masked = simulate(app, [0,0])
        exposed = simulate(app, [-1,-1])
        require(biased == 'flat' and exposed == bad, route)
        require(masked == results['hidden']['G'] == [0,12,4,0,0,1,0,2], 'mask')
        faults[route] = dict(masked=masked, exposed=exposed, biased=biased, actual='wrong')
    hand = program('M')
    require(trial_check(proto, 2, hand, len(hand)//4 - 1) == 'unknown', 'short validation')
    check_gate(proto, 2, hand[:-1], 'invalid')
    return dict(predictions=results, fault_simulation=faults)
