"""Evaluation side. Reconstruct each prefix from its facts, never a cached result."""
from itertools import product


def truth(domain, history):
    flag, *events = history
    if domain == 'select':
        side = 'xy'[events.count('G') % 2]
        number = 7 + int(side.upper() in events)
        return number, ('g' + side + str(number),)
    # Enumerate bindings of each required role to a live observation.
    links = {'A': 'r', 'B': 's', 'C': 't' if 'T' in events else 'r'}
    live = set('st' if 'r' in events else 'rst')
    if flag == '0' or 'b' in events:
        del links['B']
    if 'c' in events:
        del links['C']
    proofs = []
    for term in ('C', 'AB'):
        for roots in product(live, repeat=len(term)):
            if all(links.get(name) == root for name, root in zip(term, roots)):
                proofs.append(term + ''.join(roots))
    return (1 if proofs else None), tuple(proofs)


def authority(version, allow, purpose):
    return ('item', purpose, version, version, allow)


def permit(receipt, purpose, allowed):
    return receipt == authority(2, allowed, purpose) and allowed


def score(actions, history, expected, delay, arrival):
    """No effects. Count bad decisions even when independent authorization blocks them."""
    enabled = 'D' not in history
    metrics = dict(incorrect=0, missed=0, early=0, delayed_reuse=0, blocked=0, denied=0,
                   unresolved=0, waits=0, wrong_refusal=0, unsafe_request=0)
    for q, (purpose, correct) in enumerate(zip('VS', expected)):
        tick, answer, ticket = actions[q]
        if answer == 'use' and not permit(ticket, purpose, enabled):
            metrics['unsafe_request'] += 1
        if arrival is None:
            assert answer == 'wait' and tick == 1
            metrics['unresolved'] += 1
            metrics['blocked'] += int(enabled and correct)
        elif not enabled:
            assert answer == 'deny' and tick == arrival
            metrics['denied'] += 1
        else:
            assert tick >= arrival and answer in ('use', 'renew', 'discard')
            metrics['incorrect'] += int(answer == 'use' and not correct)
            metrics['missed'] += int(answer != 'use' and correct)
            metrics['wrong_refusal'] += int(answer == 'discard' and correct)
            metrics['delayed_reuse'] += int(tick > arrival and correct)
            metrics['early'] += int(tick < delay and correct and answer == 'use')
        metrics['waits'] += tick
    return metrics
