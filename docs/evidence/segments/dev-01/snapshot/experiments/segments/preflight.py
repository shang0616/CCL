from launch import parent
from run import put,require
from ports import actual
from itertools import product,combinations
from common import native

def plan(h,a,b):
    def units(s):
        return [len(s),len(s.encode()),len(s.encode('utf-16-le'))//2][h//2]
    return units(a)+h%2,units(b)

def check(d):
    require(parent()['simple'],'R17')
    cards=list(product('m山😀','z田🌻'))
    possible=[]
    checks=[]
    for a,b in cards:
        plans=[plan(h,a,b) for h in range(6)]
        for i,n in set(plans):
            possible.append(tuple(int(pair==(i,n)) for pair in plans))
            for port in range(5):
                x=[port,a+b+'!',i,n,b]
                v=actual(*x)
                checks.append((x,v))
                require(v[0]==possible[-1][port],'unique binding')
    native(d,checks)
    distinct=sorted(set(possible))
    shortest=next((n for n in range(1,6) if any(len(set(zip(*tests)))==6
                   for tests in combinations(distinct,n))),None)
    put(d/'gate.json',dict(fixed=shortest,patterns=distinct,actual=len(checks)))
    require(shortest and shortest>1,'unidentifiable')
