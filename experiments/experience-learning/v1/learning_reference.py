"""Independent written-rule oracle. Fractions/record objects, no production import."""
from fractions import Fraction

class Rejected(Exception):
    def __init__(self,code,pos,row,identity=(-1,-1,-1,-1)):
        self.body=[1,code,pos,row,*identity]

def parse(values):
    identity=(-1,-1,-1,-1)
    def reject(code,pos,row):raise Rejected(code,pos,row,identity)
    length=len(values)
    if length<2:reject(21,length+1,1)
    if values[0]!=300:reject(21,1,1)
    if values[1]!=9:reject(21,2,1)
    if length<11:reject(21,length+1,1)
    records=[dict(tag=300,p=values[2:11],at=0,row=1)]
    at=11
    sizes={310:13,320:8,330:19,399:0}
    while at<length:
        row=len(records)+1
        if length-at<2:reject(21,length+1,row)
        tag,size=values[at:at+2]
        if size<0:reject(21,at+2,row)
        if size>length-at-2:reject(21,length+1,row)
        if tag not in sizes:reject(21,at+1,row)
        if size!=sizes[tag]:reject(21,at+2,row)
        records.append(dict(tag=tag,p=values[at+2:at+2+size],at=at,row=row))
        at+=2+size
        if tag==399:break
    h=records[0]['p']
    limits=[(1,1),(1,3),(1,3),(1,2147483647),(1,1),(1,3),(0,1),(0,48),(0,48)]
    for i,(low,high) in enumerate(limits):
        if not low<=h[i]<=high:reject(22,i+3,1)
    if h[2]==1:
        if h[1]==3:reject(22,5,1)
        if h[8]==48:reject(22,11,1)
        if h[7]!=h[8]+1:reject(22,10,1)
    else:
        if (h[2],h[1]) not in ((2,1),(3,3)):reject(22,5,1)
        if h[7]!=0:reject(22,10,1)
    identity=(h[3],h[5],h[6],h[7])
    expected=[300,310,320,330,399] if h[1]==2 else [300,310,399]
    for i,tag in enumerate(expected):
        if i>=len(records):reject(23,length+1,i+1)
        if records[i]['tag']!=tag:reject(23,records[i]['at']+1,i+1)
    if len(records)!=len(expected):reject(23,records[len(expected)]['at']+1,len(expected)+1)
    if at!=length:reject(23,at+1,len(expected)+1)
    state=records[1]['p']
    ranges=[(1,1),(1,2147483647),(1,1),(1,3),(0,1)]+[(0,48)]*8
    for i,(low,high) in enumerate(ranges):
        if not low<=state[i]<=high:reject(24,i+14,2)
    for i in range(4):
        if state[i+1]!=h[i+3]:reject(24,i+15,2)
    if state[5]!=h[8]:reject(24,19,2)
    if state[6]!=state[5]:reject(24,20,2)
    samples=state[7::2];success=state[8::2]
    for i,(n,s) in enumerate(zip(samples,success)):
        if s>n:reject(24,22+2*i,2)
    if h[6]:
        if sum(samples)!=state[5]:reject(24,20,2)
    else:
        for i in range(7,13):
            if state[i]:reject(24,14+i,2)
    # Fraction is deliberately different from the CCL cross-product code.
    greedy=max(range(3),key=lambda i:Fraction(success[i],samples[i] or 1))+1
    reason=3;arm=greedy
    if h[2]==1:
        if h[7]<=3:reason=1;arm=h[7]
        elif h[7]%4==0:reason=2;arm=1+(h[7]//4-1)%3
    reward=-1
    if h[1]==2:
        selected=records[2]['p']
        wanted=[*h[3:7],h[7],h[8],arm,reason]
        for i,(actual,want) in enumerate(zip(selected,wanted)):
            if actual!=want:reject(25,29+i,3)
        f=records[3]['p']
        limits=[(1,2147483647),(1,2147483647),(1,3),(0,1),(1,48),(0,47),(1,3),
            (0,2147483647),(0,1),(1,16),(0,16),(0,16),(0,16),(1,7),(0,5),(0,1),(0,1),(0,1),(0,1)]
        for i,(low,high) in enumerate(limits):
            if not low<=f[i]<=high:reject(27,39+i,4)
        expected_identity=[*h[3:7],h[7],h[8],arm,10000*h[5]+1000*h[6]+h[7]]
        for i,(actual,want) in enumerate(zip(f,expected_identity)):
            if actual!=want:reject(26,39+i,4)
        for i in [8,16,17,18]:
            if f[i]!=1:reject(27,39+i,4)
        if f[10]>f[9]:reject(27,49,4)
        if f[11]>f[10]:reject(27,50,4)
        if f[12]>f[11]:reject(27,51,4)
        terminal=f[13]
        if terminal>5:reject(27,52,4)
        if (terminal==5 and f[11]!=f[12]+1) or (terminal!=5 and f[12]!=f[11]):reject(27,51,4)
        if terminal in (1,3) and f[12]==0:reject(27,51,4)
        if terminal==2 and f[11]!=f[10]:reject(27,50,4)
        if (terminal<=3 and f[14]!=0) or (terminal>3 and f[14]==0):reject(27,53,4)
        reward=int(terminal==1)
        if f[15]!=reward:reject(27,54,4)
        state=list(state);state[5]+=1;state[6]+=1
        if h[6]:state[7+2*(arm-1)]+=1;state[8+2*(arm-1)]+=reward
        reason=0
    elif h[1]==3:
        arm=reason=0
    return dict(header=h,state=state,arm=arm,reason=reason,reward=reward)

def expected(values):
    try:
        r=parse(values);return [400,12,*r['header'],r['arm'],r['reason'],r['reward'],310,13,*r['state'],499,0]
    except Rejected as e:return [950,8,*e.body,499,0]

def grade(values,result):
    payload=result.get('payload') or {}
    if result.get('exit_code')!=0 or result.get('timed_out') or payload.get('fault'):
        return dict(passed=False,error='execution failure; not an application result')
    try:actual=list(map(int,payload['output']))
    except (ValueError,KeyError,TypeError):return dict(passed=False,error='unreadable output')
    want=expected(values)
    return dict(passed=actual==want,expected=want,actual=actual)
