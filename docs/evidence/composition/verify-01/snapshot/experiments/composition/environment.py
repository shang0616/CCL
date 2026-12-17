"""Public schedules and hidden local rules of a synthetic evidence system."""
from itertools import product
from random import Random
from hashlib import sha256
PAIR=(3,5,6,9,10,12)
C=((4,),(5,6))
D=((8,),(9,10))
B=((2,),(2,12))
J=((3,),)
# Name, hidden options for three separate courses, planned withdrawal, expiry, normal receipt.
DESIGN=(
 ('left',C,((8,),),J,3,0,0),
 ('right',((4,),),D,J,3,0,0),
 ('fallback',B,((4,),),J,2,0,0),
 ('independent',B,((4,),),((3,4),),2,0,0),
 ('two',C,D,J,3,0,0),
 ('natural-X',C,D,J,3,0,1),
 ('natural-Y',C,D,J,3,0,2),
 ('wait',C,((8,),),J,3,0,1),
 ('remove-E',C,((8,),),((3,12),),16,0,0),
 ('expire-X',C,((8,),),J,0,64,0),
 ('shared-C',C,((4,),),J,4,0,0),
 ('expire-Y',C,D,((5,10),),0,128,0),
 ('same-leaves',((2,8),(2,9)),((1,),),J,2,0,0),
 ('known',((1,2),),((2,4),),((3,12),),2,0,0))
def cases(dev):
    worlds=[]
    for name,L,R,T,drop,expire,normal in DESIGN:
        if dev and name not in ('natural-X','same-leaves','known'):
            continue
        for left,right,top in product(L,R,T):
            worlds.append(dict(name=name,truth=[left,right,top],count=[5 if len(L)>1 else 6,
                            5 if len(R)>1 else 6,6],drop=drop,expire=expire,normal=normal,ood=0))
    for a in ((1,) if dev else (1,2,4,8)):
        worlds.append(dict(name='outside',truth=[(a,15-a),(1 if a!=1 else 2,),(3,)],
                      count=[6]*3,drop=a,expire=0,normal=0,ood=15-a))
    Random(sha256(b'join-v1-fixed-order').digest()).shuffle(worlds)
    return worlds

def fact(h,x):
    return int(any(p&x==p for p in h))
