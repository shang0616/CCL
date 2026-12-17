from launch import parent,BASE
from ports import actual
from run import get,put,require
from common import native

PREFIX='山🌻林🚂'+'X'*12
def addr(h,s):
    return h%2+[len(s),len(s.encode()),len(s.encode('utf-16-le'))//2][h//2]

def memory():
    score=parent()
    require(score['passed'],'missing transfer')
    records=[]
    for k in range(5):
        key='g'+str(k)+'0'
        trail=get(BASE/'public-01'/(key+'.json'))
        row=score['scores'][key]
        require(trail[-1]['out'][:2]==[1,row['h']] and
                row['evidence']==[t['rx']['key'] for t in trail[:-1]],'unbound prior')
        records.append(dict(model=row['h'],roots=row['evidence'],fee=row['reads']))
    return records

def check(d):
    put(d/'parents.json',memory())
    checks=[]
    matched=wrong=0
    for rec in memory():
        j=addr(rec['model'],PREFIX)
        for p in range(5):
            for c in 'XY':
                x=[p,PREFIX+c+'X'*12,j,1,c]
                raw=actual(*x)
                checks.append((x,raw))
                if c=='X':
                    matched+=raw[0]
                    wrong+=int(raw[0] and j!=addr(p,PREFIX))
                else:
                    require(raw[0]==(j==addr(p,PREFIX)),'invalid sentinel')
    native(d,checks)
    put(d/'gate.json',dict(matched=matched,mislocated=wrong))
    require(wrong>0 and len({addr(i,PREFIX) for i in range(6)})==6,'no distinction')
