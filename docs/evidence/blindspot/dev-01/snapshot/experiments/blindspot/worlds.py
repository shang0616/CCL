"""Evaluation-only synthetic tasks. Do not provide rules or sampling strata to the CCL program."""
from itertools import combinations, product
from random import Random
from hashlib import sha256

def stream(domain,k,role):
    return Random(sha256(f'{domain}/{k}/{role}'.encode()).digest())

def bit(x,i):
    return (x>>i)&1

def truth(rule,x):
    a,b,s,g=rule
    return bit(x,a)^bit(x,b)^s^int(bool(g) and all(bit(x,i)==v for i,v in g))

def cover(x):
    return {(i,j,bit(x,i),bit(x,j)) for i,j in combinations(range(6),2)}

def deck(dev=False):
    domain='r2-dev' if dev else 'r2-blind-20261216'
    for k in range(1 if dev else 8):
        r=stream(domain,k,'mechanism')
        a,b=r.randrange(3),r.randrange(3,6)
        sign=r.randrange(2)
        cond=[[i,r.randrange(2)] for i in r.sample(range(6),3)]
        rules=[[a,b,sign,cond[:n]] for n in (0,2,3)]
        for group in ('uniform','cluster','coverage','gap'):
            r=stream(domain,k,group)
            order=r.sample(range(64),64)
            if group=='cluster':
                center=r.randrange(64)
                teach=sorted(order,key=lambda x:(x^center).bit_count()+r.random()*2)[:16]
            elif group=='coverage':
                seen=set()
                teach=[]
                for _ in range(16):
                    q=max((x for x in order if x not in teach),key=lambda x:len(cover(x)-seen))
                    seen.update(cover(q))
                    teach.append(q)
            elif group=='gap':
                teach=[x for x in order if truth(rules[0],x)==truth(rules[1],x)][:16]
            else:
                teach=order[:16]
            r.shuffle(teach)
            points=r.sample(sorted(set(range(64))-set(teach)),25)
            for z,rule in enumerate(rules if group=='gap' else rules[:2]):
                yield dict(name=f'{k}-{group}-{z}',block=k,group=group,z=z,rule=rule,
                           train=[[x,truth(rule,x)] for x in teach],points=points,
                           weights=[1,3] if k%2 else [3,1],random=rnd(domain,k,group))
def rnd(domain,k,g):
    return stream(domain,k,'random/'+g).randrange(6)
