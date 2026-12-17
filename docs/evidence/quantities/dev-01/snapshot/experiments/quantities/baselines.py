"""Offline comparators on exactly the same visible observations."""
from math import gcd
from itertools import product
from fractions import Fraction
from preflight import system
import z3

def dot(w,x):
    return sum(a*b for a,b in zip(w,x))

def space(facts,limit=2):
    groups=[[r[:3] for r in facts if r[3]==y] for y in (0,1)]
    if not all(groups):
        return []
    result=[]
    for w in product(range(-limit,limit+1),repeat=3):
        if gcd(*w)==1:
            lo=1+max(dot(w,x) for x in groups[0])
            hi=min(dot(w,x) for x in groups[1])
            if lo<=hi:
                result.append([*w,lo,hi])
    return result

def preferred(bank):
    def choices():
        for i,(a,b,c,l,h) in enumerate(bank):
            for t in range(l,h+1):
                yield (abs(a)+abs(b)+abs(c),abs(t),a,b,c,i,t)
    return min(choices())[-2:] if bank else (-1,0)

def votes(bank,x):
    # Only endpoints of an interval can change the set of possible truth values.
    answers={int(dot(x,[a,b,c])>=t) for a,b,c,lo,hi in bank for t in (lo,hi)}
    return answers.pop() if len(answers)==1 else (-1 if answers else -2)

def integer_fit(facts):
    if len({r[-1] for r in facts})<2:
        return 'one_class',None
    s,w=system(facts)
    opt=z3.Optimize()
    opt.set(timeout=5000)
    opt.add(*s.assertions())
    obj=[z3.Sum([z3.Abs(v) for v in w[:3]]),z3.Abs(w[-1]),*w[:3]]
    goals=[opt.minimize(v) for v in obj]
    status=opt.check()
    if status!=z3.sat:
        return str(status),None
    vals=[opt.model().eval(v).as_long() for v in w]
    if any(str(g.lower())!=str(g.upper()) for g in goals):
        return 'unresolved',None
    return 'optimal',vals

def majority(facts):
    return int(2*sum(r[3] for r in facts)>len(facts))

def order(x):
    return tuple(sum(u<v for u in x) for v in x)

def tree(rows):
    if len({r[3] for r in rows})==1:
        return lambda x: rows[0][3]
    def impurity(part):
        n=sum(r[3] for r in part)
        return Fraction(n*(len(part)-n),len(part))
    choices=[]
    for j in range(3):
        for threshold in sorted({r[j] for r in rows})[:-1]:
            left=[r for r in rows if r[j]<=threshold]
            right=[r for r in rows if r[j]>threshold]
            choices.append((impurity(left)+impurity(right),j,threshold,left,right))
    if not choices:
        return lambda x: majority(rows)
    _,j,t,l,r=min(choices)
    low,high=tree(l),tree(r)
    return lambda x: low(x) if x[j]<=t else high(x)

def offline(facts,xs):
    status,w=integer_fit(facts)
    unit=space(facts,1)
    j,t=preferred(unit)
    def nearest(x):
        return min(facts,key=lambda r:sum(abs(u-v) for u,v in zip(x,r)))[3]
    def ranked(x):
        return majority([r for r in facts if order(r[:3])==order(x)] or facts)
    predict=tree(facts)
    return dict(order=[ranked(x) for x in xs],nearest=[nearest(x) for x in xs],
                tree=[predict(x) for x in xs],
                unit=[int(dot(x,unit[j])>=t) if unit else -2 for x in xs],
                integer=[int(dot(x,w)>=w[-1]) if w else -2 for x in xs]),dict(status=status,visible=w)
