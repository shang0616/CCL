"""Public wire encoding only. No graph, reachability answer, or strategy chooser."""
import re

MODULUS = 2147483648


def advance(value):
    return (1103515245 * value + 12345) % MODULUS


def frame(tag, payload):
    return [tag, len(payload), *payload]


def encode(values):
    return ''.join(str(x) + '\n' for x in values).encode('utf-8')


def public_input(round_id, nodes, start, target, budget, strategy, seed, history):
    count = len(history)
    current = history[-1][7] if history else seed
    result = frame(100, [1, round_id, count, count, nodes, start, target, budget, count,
        budget-count, strategy, seed, current, count])
    for feedback in history:
        result += frame(110, feedback)
    return result + frame(199, [count])


def decode_action(output):
    if any(not isinstance(x,str) or not re.fullmatch(r'-?(0|[1-9][0-9]*)',x) for x in output):
        raise ValueError('noncanonical integer output')
    values = [int(x) for x in output]
    if len(values)<4:
        raise ValueError('incomplete action output')
    tag, size = values[:2]
    if size<0 or size>39 or len(values)!=size+4 or values[-2:]!=[299,0]:
        raise ValueError('invalid output framing or end record')
    body=values[2:-2]
    if tag==900 and size==6:
        return dict(kind='error',body=body)
    if tag!=200 or size<7 or body[0]!=1:
        raise ValueError('expected one action')
    action=body[4]
    if action in (1,3) and size==7:
        return dict(kind='action',body=body,action=action,value=body[5],rng=body[6])
    if action==2 and 1<=body[5]<=16 and size==7+2*body[5]:
        return dict(kind='action',body=body,action=2,
            refs=list(zip(body[6:-1:2],body[7:-1:2])),rng=body[-1])
    raise ValueError('invalid action or proof shape')
