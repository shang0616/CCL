"""Public falsification cases. Expectations are never included in the constructor input."""
from itertools import accumulate

HI, LO = 2**31 - 1, -(2**31)
RET = [4, 0, 0, 0]


def structural(p):
    # A relation on four columns, independent of instruction dispatch.
    if not 4 <= len(p) <= 512 or len(p) % 4:
        return False
    reg = range(16)
    fields = [(reg, range(LO, HI+1), (0,)), (reg, reg, (0,)), (reg,reg,reg),
              (reg,reg,range(len(p)//4)), (reg,(0,),(0,))]
    return p[-4] == 4 and all(
        op in range(len(fields)) and all(v in allowed for v,allowed in zip(args,fields[op]))
        for op,*args in zip(*(p[idx::4] for idx in range(4))))


def checker_cases():
    # Both signs, both register boundaries, dormant rows, valid changes and deliberate loops.
    good = {
        'return-length':RET, 'last-register':[4,15,0,0], 'literal-min':[0,15,LO,0]+RET,
        'literal-max':[0,0,HI,0]+RET, 'read-late-fault':[1,15,15,0]+RET,
        'reuse':[2,15,15,15]+RET, 'backward':[3,1,0,0]+RET, 'last-target':[3,1,0,1]+RET,
        'unreachable-ok':RET+[0,3,99,0]+RET, 'max-rows':[0,9,1,0]*127+RET,
    }
    bad = {
        'empty':[], 'short':RET[:-1], 'tail-extra':RET+[0], 'no-return':[0,1,2,0],
        'opcode-low':[-1,0,0,0]+RET, 'opcode-high':[5,0,0,0]+RET,
        'low-dest':[0,-1,2,0]+RET, 'high-dest':[2,16,1,1]+RET,
        'literal-padding':[0,2,15,1]+RET, 'read-padding':[1,1,0,-1]+RET,
        'read-negative':[1,2,-1,0]+RET, 'read-high':[1,0,16,0]+RET,
        'add-high':[2,0,15,16]+RET, 'add-negative':[2,0,0,-1]+RET,
        'jump-reg':[3,1,16,1]+RET, 'jump-before':[3,0,0,-1]+RET,
        'jump-past':[3,0,0,2]+RET, 'return-padding-b':[4,1,1,0],
        'return-padding-c':[4,2,0,1], 'never-entered':RET+[2,1,16,2]+RET,
        'too-many-rows':[0,1,2,0]*128+RET,
    }
    for label, group in [(1,good),(0,bad)]:
        for name, program in group.items():
            yield name, program, label


def sum_cases():
    # The same operands in different orders challenge final-sum-only semantics.
    for name, data in [('empty',[]), ('signed',[5,-2,8]), ('overflow',[HI,1,-1]),
                       ('reordered',[HI,-1,1]), ('underflow',[LO,-1,1]), ('boundary',[LO,HI]),
                       ('long',list(range(-21,21)))]:
        for mode in (2,5):
            positions = list(range(len(data)))
            request = [2,len(data),*positions,*data] if mode == 2 else [5,*data]
            yield name, request, positions, data
    for name,idx in [('repeat',[2,0,2]), ('skip',[1]), ('negative',[-1]), ('outside',[3])]:
        yield name, [2,len(idx),*idx,9,-4,7], idx, [9,-4,7]


def expected_sum(order, data):
    if any(i not in range(len(data)) for i in order):
        return 3,0
    totals = list(accumulate((data[i] for i in order),initial=0))
    if not LO <= min(totals) <= max(totals) <= HI:
        return 4,0
    return 0,totals[-1]


def direct():
    # Framing and execution. Each expected tuple is (status, result, stop pc, fetched pcs).
    const = [0,1,7,0]
    r1 = [4,1,0,0]
    loop = [3,1,0,0]+RET
    branch = [3,1,0,2, 1,2,0,0] + RET
    cases = [
        ('short-header',[3,4],(1,0,-1,[])),
        ('truncated',[3,8,4,4,0,0],(1,0,-1,[])),
        ('negative-size',[3,8,-4],(1,0,-1,[])),
        ('fuel-large',[3,8193,4]+RET,(1,0,-1,[])),
        ('word-range',[3,4,4]+RET+[HI+1],(1,0,-1,[])),
        ('data-size',[3,4,4]+RET+[2]*601,(1,0,-1,[])),
        ('unreachable-invalid',[3,8,12]+RET+[2,1,2,16]+RET,(2,0,-1,[])),
        ('skip-bad-read',[3,4,12]+branch+[12],(0,1,2,[0,2])),
        ('take-bad-read',[3,4,12]+branch,(3,0,1,[0,1])),
        ('fuel-zero',[3,0,4]+RET,(5,0,0,[])),
        ('fuel-exact',[3,2,8]+const+r1,(0,7,1,[0,1])),
        ('short-fuel',[3,1,8]+const+r1,(5,0,1,[0])),
        ('loop',[3,9,8]+loop+[7],(5,0,0,[0]*9)),
        ('read-alias',[3,2,8,1,1,1,0]+r1+[LO],(0,LO,1,[0,1])),
        ('add-alias',[3,3,12]+const+[2,1,1,1]+r1,(0,14,2,[0,1,2])),
        ('load-then-overflow',[3,4,12,1,1,1,0,2,1,1,1]+r1+[HI],(4,0,1,[0,1])),
    ]
    for name,program,valid in checker_cases():
        if not valid:
            cases.append(('invalid-'+name,[3,8,len(program),*program],(2,0,-1,[])))
    return cases


def invalid_builds():
    return [[1,77],[2],[2,-1],[2,43]+[0]*43,[2,2,0],[2,1,HI+1],[4]+[2]*601,[5,LO-1],[7]]
