"""Evaluator's six independent construction patterns. No parent labels in experiences."""
from itertools import permutations
from random import Random

PAIRS=(3,5,6,9,10,12)
TEST=(14,13,11,7,1,2,4,8)

def systems(dev=False):
    worlds=set()
    for a,b,c,d in permutations([1,2,4,8]):
        cases=[('single',[a]),('joint',[a+b]),('either',[a,b]),('mixed',[a,b+c]),
               ('shared',[a+b,a+c]),('disjoint',[a+b,c+d])]
        for name,terms in cases:
            worlds.add((name,tuple(sorted(terms))))
    items=sorted(worlds)
    if dev:
        return [('mixed',(1,6)),('shared',(3,5)),('disjoint',(3,12))]
    Random(517306).shuffle(items)
    return items

def outcome(paths,available):
    return int(any(p&available==p for p in paths))
