"""Evaluation only. Replay source by symbolic jumps and separately replay the lowered image."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from experiments.b4.review import source_result
from experiments.b2d.oracle import legal, replay, assemble


def check(ok,*reason):
    if not ok:
        raise ValueError(*reason)


def unpack(packet):
    if len(packet)<10:
        return None
    mode,isa,s,i,a,n,b,f,c,m = packet[:10]
    h = 12 if mode in (3,4) else 10
    if mode not in (2,3,4,5) or isa!=8 or len(packet)<h:
        return None
    r,k = packet[10:12] if h==12 else (0,0)
    if (s not in ((0,) if mode==5 else range(4,601,4)) or
            i not in (range(4,513,4) if mode in (2,3) else (0,)) or
            k not in range(0,601,4) or a not in range(4,601,4) or n not in range(601)
            or b not in range(65537) or (mode==5 and b) or f not in range(65537)
            or r not in range(65537) or c not in range(513) or m not in range(301)
            or h+s+i+k+a+n!=len(packet) or any(not -2**31<=x<2**31 for x in packet[h:])):
        return None
    fields = []
    for width in (s,i,k,a,n):
        fields.append(list(packet[h:h+width]))
        h += width
    return (mode,r,b,f,c,m,*fields)


def expected(packet):
    spec = unpack(packet)
    if spec is None:
        return [1,0,0,0],[]
    mode,r,b,f,c,m,src,code,replacement,app,data = spec
    stages = []
    trace = []

    def stage(text,body,values,fuel,cap,slots):
        if len(body) not in range(4,513,4):
            result = [1,0,0,0]
        elif not legal(body,8):
            result = [2,0,0,0]
        elif assemble(text)!=body:
            result = [9,0,0,0]
        else:
            result = source_result(text,values,fuel,cap,slots)
            check(result==replay(body,values,8,fuel,cap,slots)[0],'disagreeing interpreters')
        stages.append(result)
        trace.extend(result[:4])
        return result

    if mode in (4,5):
        code = assemble(src if mode==4 else app)
        if code is None:
            return [9,0,0,0],[]
    if mode in (3,4):
        next_source = replacement or src
        out = stage(src,code,next_source,r,512,300)
        if out[0]:
            return trace,stages
        if not replacement and out[4:]!=code:
            return trace+[9,0,0,0],stages
        src,code = next_source,out[4:]
    if mode!=5:
        out = stage(src,code,app,b,512,300)
        if out[0]:
            return trace,stages
        code = out[4:]
    last = stage(app,code,data,f,c,m)
    return trace+last[4:],stages


def event_counts(log):
    active = set()
    counts = []
    for event in log:
        if abs(event) not in (1,2):
            return 7,[]
        if event>0:
            active.add(event)
        else:
            active.discard(-event)
        counts.append(len(active))
    return 0,counts
