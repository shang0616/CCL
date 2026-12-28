"""B7. Keep the validator interface smaller than the generic machine input."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EX = ROOT/'examples'
T = EX/'b2d/table.ma'
V = EX/'b7/verify.ma'
EVENT = EX/'b5/events.txt'
M = EX/'b2d/machine.cclng'
B4 = EX/'b4/verify_run.cclng'
B5 = EX/'b5/chain.cclng'
ENV = ROOT/'docs/evidence/b5/public-01/environment.json'
APP = [1024,16,8]
BUILD = [65536,512,300]
FULL = 65536
RET = [5,1,0,0]


def require(ok, *msg):
    if not ok:
        raise ValueError(*msg)


def words(path):
    return list(map(int,path.read_bytes().split()))


def sources():
    event = words(EVENT)
    require(words(T)==event[12:484] and event[4:6]==[140,7], 'event origin')
    return {
        'events':(event[484:624],event[624:]),
        'branch':([1,2,1,0, 4,0,2,70, 1,3,7,0, 6,3,0,0, 0,70,0,0]+RET,[]),
        'memory':([1,2,7,0, 8,2,1,0, 7,3,1,0, 1,4,-1,0, 3,3,4,0, 6,3,0,0]+RET,[]),
        'edge':([0,-2147483648,0,0]+[1,2,5,0]*73+RET,[])}


def alter(seq,i,x):
    v = seq.copy()
    require(v[i]!=x,'identical mutation',i,x)
    v[i] = x
    return v


def rename(src, old, new):
    result = src.copy()
    for pos in range(0,len(src),4):
        op = src[pos]
        field = pos+(1 if op==0 else 3)
        if op in (0,4) and src[field]==old:
            result[field] = new
    require(result!=src,'missing label')
    return result


def variants(key,s,i,data):
    # No case name or expected decision in a guest packet.
    yield 'base',s,i,data,FULL
    if key == 'events':
        yield 'rename',rename(s,801,-2**31),i,data,FULL
        yield 'duplicate',rename(s,802,801),i,data,FULL
        yield 'missing',alter(s,27,803),i,data,FULL
        yield 'retarget',s,alter(i,-5,0),data,FULL
        yield 'fault',s,i,[3],FULL
        yield 'limit',s,i,data,1
    if key == 'branch':
        wrong = alter(i,7,3)
        yield 'taken',s,wrong,[],FULL
        yield 'hidden',s,wrong,[8],FULL
        yield 'visible',s,i,[8],FULL
        yield 'alias',s[:16]+[0,42,0,0]+s[16:],i,data,FULL
        yield 'aliased-ref',alter(s[:16]+[0,42,0,0]+s[16:],7,42),i,data,FULL
        yield 'label-used-twice',s[:16]+[0,70,0,0]+s[16:],i,data,FULL
        yield 'reserved',alter(s,3,-1),i,data,FULL
        yield 'dead',s,alter(i,10,8),data,FULL
        yield 'truncated-source',s[:-4],i,data,FULL
        yield 'extra-return',s,i+i[-4:],data,FULL
        yield 'limit',s,i,data,1
    if key == 'memory':
        yield 'short-image',s,i[:-8]+i[-4:],data,FULL
        yield 'address',s,alter(i,6,0),data,FULL
        yield 'operand',s,alter(i,19,3),data,FULL
        yield 'register',s,alter(i,18,4),data,FULL
        yield 'opcode',s,alter(i,8,7),data,FULL
        yield 'add-reserved',alter(s,19,1),i,data,FULL
        yield 'overflow',alter(s,2,-2**31),alter(i,2,-2**31),data,FULL
    if key == 'edge':
        yield 'near-end',s,alter(i,-6,6),data,FULL
        yield 'label-reserved',alter(s,2,9),i,data,FULL


def machine(image,data,budget):
    fuel,cap,slots = budget
    return [8,fuel,cap,len(image),slots]+image+data


def direct(s,i,data,budget):
    return [1,8,len(s),len(i),len(data),*budget]+s+i+data


def verifier(s,i):
    require(len(s)>0 and len(i)>0 and len(s)%4==len(i)%4==0 and len(s)+len(i)+1<=600,
            'verifier interface')
    return [len(s)]+s+i


def seed():
    t=words(T)
    return [5,8,0,0,len(t),len(t),0,*BUILD]+t+t


def link(request,active,original,reply,*,archived=False):
    """Pure synchronous handoff. No persistent tokens, effects or alternate image."""
    require(all(type(x) is int for x in reply), 'non-integer')
    if active is not True or request!=original:
        return 'unbound'
    if len(reply)==5 and reply==[0,reply[1],1,0,1] and 1<=reply[1]<=original[-1]:
        return 'grant'
    if len(reply)==4 and reply==[7,reply[1],0,1] and 1<=reply[1]<=original[-1]:
        return 'reject'
    # A staged success word is private until RETURN. The original receiver
    # only admitted the zero-staged case. Keep that failure reproducible.
    if reply==[5,original[-1],0,0] or (not archived and reply==[5,original[-1],1,0]):
        return 'unresolved'
    raise ValueError('unusable verification response',reply)


def bind(s,i,data,fuel):
    return (tuple(s),tuple(i),tuple(data),fuel)
