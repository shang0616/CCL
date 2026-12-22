"""Independent by implementation only. No guest assembler or CCL decoder imports."""
from collections import Counter

I32 = range(-(2**31),2**31)
REG = range(16)
MAX = 65536


def translate(source):
    if len(source)%4 or not source or source[-4]!=5:
        return None
    rows=list(zip(*[iter(source)]*4))
    labels={}
    ops=[]
    for tag,a,b,c in rows:
        if tag==0:
            if b or c or a in labels:
                return None
            labels[a]=len(ops)
        else:
            ops.append((tag,a,b,c))
    words=[]
    for tag,a,b,c in ops:
        if a not in REG or tag not in range(1,7) or (tag!=4 and c!=0):
            return None
        if (tag in (2,3,4) and b not in REG) or (tag in (5,6) and b):
            return None
        if tag==4 and c not in labels:
            return None
        words.extend({1:(0,a,b,0),2:(1,a,b,0),3:(2,a,a,b),4:(3,a,b,labels.get(c)),
                      5:(4,a,0,0),6:(5,a,0,0)}[tag])
    return words if len(words)<=512 and all(w in I32 for w in source) else None


def generate(ix):
    return [v for k in ix for v in (0,1,k,0,1,2,1,0,2,3,3,2)]+[4,3,0,0]


def evaluate(ix,data):
    steps=0
    total=0
    for k in ix:
        if k not in range(len(data)):
            return [3,0,steps+1,steps+2]
        total+=data[k]
        if total not in I32:
            return [4,0,steps+2,steps+3]
        steps+=3
    return [0,total,steps,steps+1]


def simulate(mode,fuel,cap,code,src):
    out=[]
    freq=Counter()
    steps=runs=0
    def finish(error):
        return [error,steps,len(out),runs]+([] if error else out), dict(freq)
    if len(src)>600 or any(x not in I32 for x in src+code):
        return finish(1)
    ins=list(zip(*[iter(code)]*4))
    if not 4<=len(code)<=512 or len(code)%4 or ins[-1][0]!=4:
        return finish(2)
    for t,a,b,c in ins:
        if t not in range(mode) or a not in REG:
            return finish(2)
        if not (c in (REG if t==2 else range(len(ins)) if t==3 else (0,))
                and b in (I32 if t==0 else REG if t<=3 else (0,))):
            return finish(2)
    length=None
    while length is None or runs<=length:
        inp=([runs] if mode==5 else []) + src
        r=[len(inp)]+[0]*15
        pc=0
        runs+=1
        while True:
            if steps>=fuel:
                return finish(5)
            op,a,b,c=ins[pc]
            freq[op]+=1
            steps+=1
            pc+=1
            if op==4:
                if mode==6:
                    return finish(7 if r[a] else 0)
                if length is None:
                    length=r[a]
                    if length<=0:
                        return finish(7)
                    if length>cap:
                        return finish(6)
                else:
                    out.append(r[a])
                break
            if op==5:
                if len(out)>=cap:
                    return finish(6)
                out.append(r[a])
            elif op==3:
                pc=c if r[a]<r[b] else pc
            elif op==2:
                value=r[b]+r[c]
                if value not in I32:
                    return finish(4)
                r[a]=value
            elif op==1:
                if r[b] not in range(len(inp)):
                    return finish(3)
                r[a]=inp[r[b]]
            else:
                r[a]=b
    return finish(0)


def pairs():
    hi=2**31-1
    yield 'empty',[],[]
    yield 'once',[1],[31,-4]
    yield 'repeat',[2,0,2],[9,-4,7]
    yield 'overflow',[0,1,2],[hi,1,-1]
    yield 'reorder',[0,2,1],[hi,1,-1]
    yield 'underflow',[0,1,2],[-2**31,-1,1]
    yield 'negative',[-1],[9]
    yield 'outside',[0,1],[3]
    yield 'precedence',[0,1,9],[hi,1]
    yield 'loopback',[3,2,1,0]*4,[2,-2,7,1]
    yield 'max',list(range(42)),list(range(-21,21))


def renamed(source):
    alt=source.copy()
    for i in range(0,len(alt),4):
        if alt[i] in (0,4):
            k=i+(1 if alt[i]==0 else 3)
            alt[k]=-2147483648+alt[k]
    return [0,2147483647,0,0]+alt


def bad_sources():
    end=[5,0,0,0]
    for name,row in {
        'duplicate':[0,5,0,0]*2,
        'missing':[4,1,0,7],
        'bad-label':[0,0,0,1],
        'padding':[3,2,1,-1],
        'unknown':[7,1,1,0],
        'neg-register':[6,-1,0,0],
        'reg16':[2,3,16,0],
        'dirty-return':[5,0,1,0],
        'invalid-dead':end+[2,16,2,0]
    }.items():
        yield name,[1,1,123,0]+row+end
    yield 'short',end[:-1]
    yield 'not-ret',[6,0,0,0]
    yield 'empty',[]
    yield 'too-large',[6,0,0,0]*128+end
