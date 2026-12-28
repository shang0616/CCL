"""Separate the original request from the raw leaf and from the static evaluation."""
from base64 import b64decode
from itertools import product
from pathlib import Path
import gzip
import json

from experiments.b8 import review as old

HERE = Path(__file__).resolve().parent
PARENT = HERE.parents[1]/'docs/evidence/b13'
CASES = json.loads((HERE/'cases.json').read_bytes())
INDEPENDENT = json.loads((HERE/'independent.json').read_bytes())
BOUND = 1 << 31


def need(value, *why):
    if not value:
        raise ValueError(*why)


def frame(p, body):
    return [len(p), *p, len(body), *body]


def inspect(p, body):
    """Legacy B8 conformance plus an independent PC map. Never sent as input."""
    if not p or not body:
        return [0]
    try:
        old.check(p, body)
        status = 1
    except ValueError:
        status = 2
    try:
        ins = old._decode(body)
        kinds = [v.kind for v in ins]
        need(kinds[0] == 'seed', 'seed')
        end = kinds.index('cdqe')
        need(kinds[end:end+2] == ['cdqe','ret'] and end in (1,3,5,7,9), 'return')
        ops = ins[1:end:2]
        branches = ins[2:end:2]
        need(kinds[2:end:2] == ['jo']*len(ops) and
             kinds[end+2:] == ['tag','ret']*len(ops), 'shape')
        exits = {v.pc:v.operand-BOUND for v in ins[end+2::2]}
        need(set(exits) == {j.operand for j in branches}, 'branch destinations')
        words = [status,ins[0].operand-1,len(ops)]
        for op, j in zip(ops, branches, strict=True):
            need(op.kind in ('add','sub','delta'), 'operation')
            reg = {'add':1,'sub':-1,'delta':0}[op.kind] * op.operand
            words.extend([op.pc,reg,0 if reg else op.operand,j.operand,exits[j.operand]])
        return words
    except ValueError:
        need(status != 1, 'inconsistent historical decoder')
        return [3]


def source_result(p, x, y):
    value = (x,y)[p[0]]
    for i in range(1,len(p),3):
        sign, operand, k = p[i:i+3]
        value += sign * (x,y,k)[operand]
        if not -BOUND <= value < BOUND:
            return BOUND + (i+2)//3
    return value


def trace_result(trace, x, y):
    # Arithmetic on a mathematical description only. No target invocation.
    value = (x,y)[trace[1]]
    for i in range(3,len(trace),5):
        _, reg, delta, _, ordinal = trace[i:i+5]
        value += {-2:-y,-1:-x,0:delta,1:x,2:y}[reg]
        if value < -BOUND or value >= BOUND:
            return BOUND + ordinal
    return value


def compare(p, trace):
    if trace[0] not in (1,2):
        return None
    ordinary = success = mismatch = tag_only = 0
    witness = None
    for x,y in product(CASES['axis'],repeat=2):
        expected, actual = source_result(p,x,y), trace_result(trace,x,y)
        if expected < BOUND and actual < BOUND:
            ordinary += 1
            success += int(expected == actual)
        if expected != actual:
            mismatch += 1
            tag_only += int(min(expected,actual) >= BOUND)
            if witness is None:
                witness = [x,y,expected,actual]
    need(trace[0] != 1 or not mismatch, 'counterexample to accepted relation', witness)
    return dict(normal_pairs=ordinary, normal_equal=success, differences=mismatch,
                both_failed_different_tags=tag_only, first=witness)


def check(call, key, p, body, status):
    actual = call(key,'check',frame(p,body))
    expected = inspect(p,body)
    need(actual == expected and actual[0] == status, 'classification or position',key,actual,expected,status)
    return dict(trace=actual,sample=compare(p,actual))


def hand(call):
    p = [0,1,2,17]
    a = bytes.fromhex('8bc1 83e8ef 7003 4898c3 b801000080c3')
    good = check(call,'pre/equal',p,a,1)
    need(good['trace'] == [1,0,1,2,0,17,10,1], 'hand offsets')
    bad = check(call,'pre/ordinal',p,a[:11]+b'\x02'+a[12:],2)
    need(bad['sample']['both_failed_different_tags'] > 0, 'missed tag')
    check(call,'pre/inside',p,a[:6]+b'\x04'+a[7:],3)
    check(call,'pre/short',p,a[:3],3)
    check(call,'pre/missing',p,b'',0)
    for i, trial in enumerate((frame(p,a)[:-1],frame(p,[256]),frame([0,1,1,2],a),[0,66]+[0]*66)):
        need(call(f'pre/invalid{i}','check',trial) == [-1], 'bad envelope')
    # Before any main request, compare the public labels with the legacy decoder.
    for row in CASES['new']:
        need(inspect(row['p'],bytes.fromhex(row['alt']))[0] == 1 and
             inspect(row['p'],bytes.fromhex(row['counter']))[0] == row['expect'], row['name'])
    for row in INDEPENDENT:
        need(inspect(row['p'],bytes.fromhex(row['hex']))[0] == row['expect'], row['name'])
    return dict(good=good,bad=bad,planned=6*len(CASES['new'])+len(INDEPENDENT)+len(CASES['historical'])+1)


def historical():
    requested = CASES['historical']
    leaves = {}
    with gzip.open(PARENT/'run/raw.jsonl.gz') as f:
        for r in map(json.loads,f):
            if r['name'] not in requested:
                continue
            need(r['code'] == 0 and r['args'][2] == 'leaf.cclng' and r['name'] not in leaves,'history')
            mode,*p = map(int,b64decode(r['raw']['frame.txt']).split())
            data = json.loads(b64decode(r['raw']['stdout']))
            need(mode in (0,1) and data['fault'] is None, 'old result')
            leaves[r['name']] = (p,bytes(map(int,data['output'])))
    return [leaves[k] for k in requested]


def main_batch(call):
    results = {}
    for row in CASES['new']:
        label,p = row['name'],row['p']
        emitted = [bytes(call(f'generate/{label}/{m}','emit',[m,*p])) for m in (0,1)]
        alt = bytes.fromhex(row['alt'])
        need(alt not in emitted, 'uninformative control', label)
        for tag, body, status in (('fixed',emitted[0],1), ('short',emitted[1],1),
                                  ('other',alt,1), ('counter',bytes.fromhex(row['counter']),row['expect'])):
            key = f'paired/{label}/{tag}'
            results[key] = dict(**check(call,key,p,body,status),
                                fixed_match=body==emitted[0],either_match=body in emitted)
    for row in INDEPENDENT:
        key = 'independent/'+row['name']
        results[key] = check(call,key,row['p'],bytes.fromhex(row['hex']),row['expect'])
    leaves = historical()
    for i,(p,body) in enumerate(leaves):
        key = f'history/{i}'
        results[key] = check(call,key,p,body,1)
    need(leaves[3] == leaves[4], 'different modes must give identical inputs here')
    results['history/substitution'] = check(call,'history/substitution',leaves[2][0],leaves[3][1],2)
    return results
