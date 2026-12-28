"""New callers' inputs and hand-derived outputs. No target bytes are executed."""
import re
from experiments.b18.link import need
from experiments.b25.review import parse


def samples(key):
    if key=='nested':
        # One immediate, one failure block. The byte vector is only read as data.
        value = -0x1234567
        raw = [137,200,5,*value.to_bytes(4,'little',signed=True),112,3,72,152,195,184,1,0,0,128,195]
        trace = [0,1,2,0,value,12,1]
        for k,decl,block,result in [
                ('match',value,raw,[1,*trace]),('mismatch',value+1,raw,[2,*trace]),
                ('short',value,raw[:5],[3]),('badret',value,raw[:-1]+[0],[3])]:
            yield k,[4,0,1,2,decl,len(block),*block],list(map(str,result))
        return
    need(key=='col','application')
    pos = [1,1,1,37,2,3,7,5,1,0,0]
    copy = [8,2,1,42,2,3,7,5,1,1,0]
    neg = [1,3,1,83,2,1,9,5,-1,0,0]
    drop = [10,1,1]+[0]*8
    a = [110,1,1,1,37,1,5,1,0,0]
    b = [110,2,2,1,42,8,5,1,1,0]
    c = [110,3,3,1,83,1,5,-1,0,0]
    for tag,events,cap,proof,state,message in [
            ('origin',[pos,copy],2,a+b,1,'本范围内有正支持。'),
            ('conflict',[pos,copy,neg],3,a+b+c,3,'本范围内正负支持冲突。'),
            ('withdraw',[pos,copy,neg,drop],4,c,2,'本范围内有负支持。'),
            ('lost',[pos,copy,drop],3,[],0,'本范围内未知。'),
            ('partial',[pos,copy,neg,drop],2,[],0,'检索未完成，仅列已见依据。'),
            ('invalid',[pos,drop,drop],3,[],None,'')]:
        frame = [len(events),2,6,5,cap,0,0,0,*sum(events,[])]
        partial = int(cap<len(events))
        answer = state if not partial and state in (1,2) else 0
        out = ['900'] if state is None else [
            *map(str,[*proof,200,2,6,5,state,partial,answer]),message]
        yield tag,frame,out


def watched(src,name):
    # A fresh read-only spy in the original function. Only the two real
    # application bodies are observed here. Neither contains a nested read.
    names,_,(lo,hi) = parse(src,name)
    var = names[0].encode()
    expr,count = re.subn(rb'\b'+var+rb'\[([^][]+)\]',rb'spy('+var+rb',\1)',src[lo:hi])
    need(count>0 and b'[' not in expr,'unobserved read')
    return src[:lo]+expr+src[hi:]+b"""
fn spy(a: Array<I64>, j: I64) -> I64:
    print(-9092)
    print(j)
    return a[j]
"""


def strip(out):
    events,reads,clean = [],[],[]
    it = iter(out)
    for token in it:
        if token=='-9091':
            events.append(int(next(it)))
        elif token=='-9092':
            reads.append(int(next(it)))
        else:
            clean.append(token)
    return clean,events,reads
