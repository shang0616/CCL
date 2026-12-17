"""A teacher executes actual edits. No hypothesis or learner code."""
from edits import change
from run import require
from itertools import product

TAUGHT=[p for p in product(range(3),repeat=2) if p[0]!=p[1]]
NEW=[(i,i) for i in range(3)]
def lesson(i,j):
    return '请把“柳”旁的「'+('云','舟','泉')[i]+'·'+('禾','灯','墨')[j]+'」X 改成 !'

def parse(text):
    a,b=text.split('「')[1].split('」')[0].split('·')
    return '云舟泉'.index(a),'禾灯墨'.index(b)

def card(l,r,style):
    pre,mid,tail=[('试','A','末'),('🚂','乙','?'),('é🌻','z','合'),('风','3','🔹'),('abc','海','边')][style]
    return pre+('X'+mid)*l+'柳'+(tail+'X')*r+'。'

def teach(group,twin,i,j,text,port,exception=False):
    if group>=2:
        i,j=j,i
    direction=[[0,1,0],[1,0,0]][group%2][i]^int(exception)
    meanings=([0,1+twin,0] if group%2==0 else [1+twin,0,2-twin])
    k=meanings[j]
    a=text.index('柳')
    ordered=[t for t,c in enumerate(text) if c=='X' and (t>a)==bool(direction)]
    if not direction:
        ordered.reverse()
    index=ordered[[0,1,-1][k]]
    head=text[:index]
    start=port%2+[len(head),len(head.encode()),len(head.encode('utf-16-le'))//2][port//2]
    action=change(port,text,start,1,True,1)
    require(action[0]=='applied','teacher')
    return action[1]
