"""A bounded functional specification. It imports no toolchain implementation."""
from collections import Counter

R = range(16)
I32 = range(-2**31,2**31)
END = [5,1,0,0]


def rows(values):
    return list(zip(*[iter(values)]*4))


def assemble(source):
    if (not source or len(source)%4 or len(source)>600 or source[-4]!=5
            or any(x not in I32 for x in source)):
        return None
    program=rows(source)
    names={}
    instructions=[]
    for op,a,b,c in program:
        if op==0:
            if a in names or b or c:
                return None
            names[a]=len(instructions)
        else:
            if (op not in range(1,9) or a not in R or (op!=4 and c) or
                    (op in (2,3,4,7,8) and b not in R) or (op in (5,6) and b)):
                return None
            instructions.append((op,a,b,c))
    if len(instructions)>128:
        return None
    result=[]
    for op,a,b,c in instructions:
        if op==4 and c not in names:
            return None
        result.extend({1:(0,a,b,0), 2:(1,a,b,0), 3:(2,a,a,b),
                       4:(3,a,b,names.get(c)),5:(4,a,0,0),6:(5,a,0,0),
                       7:(6,a,b,0),8:(7,a,b,0)}[op])
    return result


def legal(body,mode):
    program=rows(body)
    if len(body)%4 or not 1<=len(program)<=128 or body[-4]!=4:
        return False
    return all(t in range(mode) and a in R and
               b in (I32 if t==0 else (0,) if t in (4,5) else R) and
               c in (R if t==2 else range(len(program)) if t==3 else (0,))
               for t,a,b,c in program)


def replay(body,data,mode,fuel,cap,slots):
    # Sparse cells with implicit zeros. Count actual reads and writes independently.
    pc=ticks=0
    hist=Counter()
    output=[]
    cells={}
    high=0

    def finish(status,value=0):
        return [status,ticks,len(output),value]+([] if status else output),dict(
            opcodes=[hist[i] for i in range(8)],high=high,distinct_writes=len(cells))

    if not legal(body,mode):
        return finish(2)
    registers=[len(data)]+[0]*15
    program=rows(body)
    for ticks in range(1,fuel+1):
        t,a,b,c=program[pc]
        hist[t]+=1
        pc+=1
        if t==0:
            registers[a]=b
        elif t==1:
            addr=registers[b]
            if addr not in range(len(data)):
                return finish(3)
            registers[a]=data[addr]
        elif t==2:
            value=registers[b]+registers[c]
            if value not in I32:
                return finish(4)
            registers[a]=value
        elif t==3:
            if registers[b]>registers[a]:
                pc=c
        elif t==4:
            return finish(7 if registers[a] else 0,registers[a])
        elif t==5:
            if len(output)==cap:
                return finish(6)
            output.append(registers[a])
        else:
            k=registers[b]
            if k not in range(slots):
                return finish(8)
            high=max(high,k+1)
            if t==6:
                registers[a]=cells.get(k,0)
            else:
                cells[k]=registers[a]
    return finish(5)


def comparisons(short,base,prefix,table,vm):
    def many(ids):
        return [v for k in ids for v in (0,k,0,0)]
    yield 'short',short
    yield 'padded',short[:-4]+many(range(1000,1100))+short[-4:]
    yield 'descending',short[:-4]+many(range(1099,999,-1))+short[-4:]
    yield 'max-labels',many(range(149))+END
    yield 'no-labels',[1,1,-42,0]*127+END
    yield 'jump-first',[0,77,0,0]+[4,1,2,77]*126+END
    yield 'jump-last',[4,1,2,-7]*126+[0,-7,0,0]+END
    yield 'extreme',[0,-2147483648,0,0,0,2147483647,0,0,4,1,2,2147483647,4,2,1,-2147483648]+END
    yield 'base',base
    yield 'prefix',prefix
    yield 'table',table
    yield 'interpreter',vm


def invalid():
    for k,row in {'duplicate':[0,42,0,0]*2,'missing':[4,1,1,42],
                  'dormant':[5,1,0,0,7,0,16,0],'dirty':[8,1,2,1],
                  'bad-tag':[9,1,2,0],'negative':[-1,1,2,0],
                  'late-repeat':[0,9,0,0,4,1,2,9,0,9,0,0],
                  'bad-label':[0,9,1,0],'invalid-read':[7,-1,0,0],
                  'bad-ret':[5,1,-1,0],'write-reg':[8,1,16,0]}.items():
        yield k,[1,1,9,0]+row+END
    yield 'end-label',END+[0,0,0,0]
    yield 'truncated',END[:-1]
    yield 'none',[]
    yield 'size',[1,1,1,0]*128+END


def child_cases(stream,reverse):
    # status, expected payload. Child memory count is independent of the enclosing bank.
    ret=[4,1,0,0]
    emit=[5,0,0,0]
    yield 'copy-cell',[0,2,-77,0,7,2,1,0,6,3,1,0,5,3,0,0]+ret,[],1,5,1,0,[-77]
    yield 'same-register',[0,3,1,0,7,3,3,0,6,3,3,0,5,3,0,0]+ret,[],2,5,1,0,[1]
    yield 'flow',[0,2,7,0,0,3,5,0,2,4,2,3,5,4,0,0]+ret,[],0,12,1,0,[12]
    yield 'read-write',[1,3,1,0,7,3,1,0,6,2,1,0,5,2,0,0]+ret,[2147483647],1,5,1,0,[2147483647]
    yield 'zero',[6,2,1,0,5,2,0,0]+ret,[],1,4,1,0,[0]
    yield 'reverse',reverse,[9,0,-13,9,-2147483648],0,128,5,0,[-2147483648,9,-13,0,9]
    ix=[1,0,1]
    result=[x for k in ix for x in (0,1,k,0,1,2,1,0,2,3,3,2)]+[4,3,0,0]
    yield 'emit-code',stream,ix,0,128,40,0,result
    yield 'no-fuel',ret,[],0,0,1,5,[]
    yield 'negative-address',emit+[0,2,-1,0,7,1,2,0]+ret,[],1,6,1,8,[]
    yield 'one-past',emit+[0,2,1,0,6,1,2,0]+ret,[],1,6,1,8,[]
    yield 'read-oob',emit+[1,2,1,0]+ret,[],1,6,1,3,[]
    yield 'output-cap',emit*2+ret,[],0,6,1,6,[]
    yield 'overflow',emit+[0,2,2147483647,0,2,2,2,2]+ret,[],0,6,1,4,[]
    yield 'loop',[0,2,1,0]+emit+[3,1,2,2]+ret,[],0,9,1,5,[]
    yield 'rejected',emit+[0,2,8,0,4,2,0,0],[],0,3,1,7,[]
