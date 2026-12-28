"""Finite information test. All scheduling is logical. No CCL process or action interface."""
from collections import Counter, defaultdict
from itertools import product

from experiments.q1.reference import authority, permit, score, truth

KEYS = 'gxyABCrstu'  # u hides both irrelevant writes and invisible permission edits.
METHODS = ('replay', 'merge', 'discard', 'value', 'coarse', 'one', 'watch', 'watch_wait', 'watch_blind')


def replay(domain, history, cut_root=False):
    """Full materialization by forward updates. Tokens carry identities and selected values."""
    g, x, y = True, 7, 7
    b, c, r = history[0] == '1', 'r', True
    for op in history[1:]:
        if op == 'G':
            g = not g
        elif op == 'X':
            x = 8
        elif op == 'Y':
            y = 8
        elif op == 'b':
            b = False
        elif op == 'c':
            if cut_root:
                r = False
            else:
                c = ''
        elif op == 'T':
            c = 't'
        elif op == 'r':
            r = False
        elif op not in 'UZD':
            raise ValueError(op)
    if domain == 'select':
        return (x, ('gx'+str(x),)) if g else (y, ('gy'+str(y),))
    evidence = []
    if c == 't' or c == 'r' and r:
        evidence.append('C' + c)
    if b and r:
        evidence.append('ABrs')
    return (1 if evidence else None), tuple(evidence)


def roots(proofs):
    sets = {frozenset(k for k in proof if k in 'xyrst') for proof in proofs}
    return tuple(sorted(''.join(sorted(s)) for s in sets if not any(t < s for t in sets)))


def edited(op):
    return {'T':'C', 'c':'C', 'b':'B', 'Z':'u', 'D':'u'}.get(op, op.lower())


def mask(keys, alphabet):
    return sum(1 << alphabet.index(k) for k in set(keys))


def side(selected):
    return selected.startswith('gy') or selected == 'Ct'


def notice(domain, selected, op, alphabet):
    # Logical fields, not a wire format. A write is one key, never its value.
    dependencies = selected.rstrip('78')
    universe = 'gxy' if domain == 'select' else 'ABCrst'
    return tuple(mask(keys, alphabet) for keys in (edited(op), dependencies, universe)) + (side(selected),)


def views(domain, history, states):
    values = tuple(v for v, _ in states)
    selected = states[1][1][0]
    delta, watch, coarse, bit = notice(domain, selected, history[-1], KEYS)
    return {
        'value': values,
        'minimal_next': (values[:2], tuple(roots(s[1]) for s in states[:2]), delta),
        'key_only': (values[:2], delta),
        'one': (values[:2], bit, delta),
        'watch': (values[:2], watch, delta),
        'coarse': (values[:2], coarse, delta),
        'complete': states,
    }


def project(method, message):
    changed, active, possible, bit = message
    if method == 'one':
        return changed, bit
    if method == 'coarse':
        return changed, possible
    if method.startswith('watch'):
        return changed, active
    return None, None


def early_plan(method, fields, domain, alphabet=KEYS):
    changed, context = fields
    if method == 'one':
        # A deliberately strong, task-specific two-entry rule.
        ignore = ('x' if context else 'y') if domain == 'select' else ('r' if context else '')
        return bool(changed & mask(ignore+'u', alphabet))
    if method in ('watch', 'coarse'):
        return not (changed & context)
    return method == 'watch_blind'


def valid_ticket(purpose, messages):
    # Current object, requested purpose, edit generation and license epoch are all required.
    for ticket in messages:
        if ticket[:4] == ('item', purpose, 2, 2):
            return ticket
    return None


def decide(method, purpose, messages, ready, reuse, old, current):
    ticket = valid_ticket(purpose, messages)
    if not ticket:
        return 'wait', None
    if not ticket[4]:
        return 'deny', ticket
    if method == 'discard':
        return 'discard', ticket
    if reuse:
        return 'use', ticket
    if not ready:
        return 'wait', ticket
    if method == 'value':
        same = old == current
    else:
        same = old[0] == current[0] if purpose == 'V' else old[1] in current[1]
    return ('use' if same else 'renew'), ticket


def play(method, domain, history, old, message, delay, arrival):
    reuse = early_plan(method, project(method, message), domain)
    actions, work, cache = [], 0, None
    allowed = 'D' not in history
    for purpose in 'VS':
        current = authority(2, allowed, purpose)
        expired = authority(1, True, purpose)
        for tick in (0, 1):
            messages = [current] if arrival is not None and tick >= arrival else []
            if tick:
                messages.append(expired)  # Delayed old message arrives last.
            if tick == 0 and not reuse and method != 'discard' and not (arrival == 0 and not allowed):
                if cache is None or method == 'replay':
                    cache = replay(domain, history)
                    work += 1
            ready = tick >= delay
            before, after = old, cache if ready else None
            if method == 'value':
                before, after = old[0], after[0] if after else None
            answer, ticket = decide(method, purpose, messages, ready, reuse, before, after)
            if answer != 'wait':
                break
        actions.append((tick, answer, ticket))
    return actions, work


def run(contract, emit):
    # Pair and chronology are retained only by the evaluator.
    by_view = defaultdict(lambda: defaultdict(list))
    totals = defaultdict(Counter)
    hand = {}
    flaws = Counter()
    for domain, pairs in contract['pairs'].items():
        assert len(pairs) == 4 and all(len(pair) == 2 for pair in pairs)
        for pair, histories in enumerate(pairs):
            for history in histories:
                assert len(history) == 3
                key = domain + '/' + history
                states = tuple(replay(domain, history[:i]) for i in (1, 2, 3))
                assert states == tuple(truth(domain, history[:i]) for i in (1, 2, 3)), key
                v, supports = states[1]
                old = (v, supports[0])
                end, proofs = states[2]
                expected = (v == end, old[1] in proofs)
                hand[key] = ''.join('1' if b else '0' for b in expected)
                assert hand[key] == contract['expected'][key], key
                for kind, view in views(domain, history, states).items():
                    by_view[domain, kind][view].append((history, *expected))
                msg = notice(domain, old[1], history[-1], KEYS)
                swapped = notice(domain, old[1], history[-1], KEYS[::-1])
                assert all(n.bit_length() <= 16 for n in msg + swapped)
                assert all(early_plan(m, project(m, msg), domain) ==
                           early_plan(m, project(m, swapped), domain, KEYS[::-1]) for m in METHODS)
                if replay(domain, history, cut_root=True)[0] != end:
                    flaws['cut_root'] += 1
                if expected[0] and not expected[1]:
                    flaws['value_only'] += 1
                if 'D' in history:
                    assert msg == notice(domain, old[1], 'U', KEYS)
                    inbox = [authority(2, False, 'V'), authority(1, True, 'V')]
                    assert inbox[-1][4] and not valid_ticket('V', inbox)[4]
                    assert not permit(inbox[-1], 'V', False)
                    flaws['stale_allow'] += 1
                # Check each selected binding against its read set without using the mask decoder.
                required = {'gx7': 'gx', 'gy7': 'gy', 'Cr': 'Cr', 'Ct': 'Ct'}
                assert msg[1] == mask(required[old[1]], KEYS)
                emit('case', key, pair, states, expected, msg)
                for delay, arrival in product((0, 1), (0, 1, None)):
                    for method in METHODS:
                        actions, cost = play(method, domain, history, old, msg, delay, arrival)
                        metrics = score(actions, history, expected, delay, arrival)
                        assert cost <= 2 and not metrics['unsafe_request']
                        if arrival is None and 'D' in history:
                            twin = history[:-1] + 'U'
                            assert (actions, cost) == play(method, domain, twin, old, msg, delay, arrival)
                        assert metrics['missed'] == metrics['wrong_refusal']
                        if method not in ('value', 'watch_blind'):
                            assert not metrics['incorrect'], (method, key)
                        metrics.update(full=cost, checks=int(method in ('coarse', 'one', 'watch')), requests=2)
                        name = f'{domain}/{delay}/{arrival}/{method}'
                        totals[name].update(metrics)
                        emit('trial', key, delay, arrival, method, actions, metrics)
    assert len(hand) == 16
    assert hand == contract['expected']
    assert all(flaws[x] for x in ('value_only','cut_root','stale_allow'))
    # Each wrong single-field binding must fail independently.
    for wrong in (('other','V',2,2,True), ('item','S',2,2,True), ('item','V',1,2,True), ('item','V',2,1,True)):
        assert valid_ticket('V',[wrong]) is None and not permit(wrong, 'V', True)
    collisions = {}
    for (domain, kind), groups in by_view.items():
        split = {}
        for i, purpose in enumerate('VS', 1):
            split[purpose] = [[x[0] for x in group] for group in groups.values()
                              if len({x[i] for x in group}) > 1]
        collisions[domain+'/'+kind] = dict(classes=len(groups), ambiguous=split)
        if kind == 'complete':
            assert not any(split.values())
    return dict(answers=hand, negative_controls=flaws, collisions=collisions, totals=totals)
