from itertools import chain
from common import ask
from cues import describe,question
from run import require

def infer(s,key,scope,text,events):
    require(len(events)<=256 and all(len(e)==7 for e in events),'bounded history')
    rec=ask(s,key,[5,*scope,*describe(text),len(events),*chain.from_iterable(events)])
    raw=rec['out']
    cut=raw[0]+1
    return dict(rec,roots=raw[1:cut],choice=raw[cut],pairs=raw[cut+1:],
                question=question(raw[cut:]))

def effect(s,key,text,index,port):
    from cues import prefix
    return ask(s,key,[2,port,*prefix(text,index)])
