"""Current target is an occurrence in this document. Always count in reading order."""
from run import require
from common import ask
from itertools import chain

def describe(text):
    require(text.count('柳')==1,'one anchor')
    left,right=text.split('柳')
    return [left.count('X'),right.count('X')]

def consult(s,key,text,observations):
    return ask(s,key,[0,*describe(text),len(observations),*chain.from_iterable(observations)])

def positions(text):
    return [j for j,c in enumerate(text) if c=='X']

def prefix(text,idx):
    loc=positions(text)
    require(0<=idx<len(loc),'no such occurrence')
    stop=loc[idx]
    return [stop,1,*map(ord,text[:stop+1])]

def question(values,preview=None):
    choices=sorted(set(values[2::2]))
    if values[0]!=-1:
        return None
    options=['无对应位置' if v<0 else f'第{v+1}个' for v in choices]
    head='' if preview is None else f'当前推测是第{preview+1}个。'
    return head+'从左向右数，您指哪个 X？'+'、'.join(options)+'。也可说明其他位置。'
