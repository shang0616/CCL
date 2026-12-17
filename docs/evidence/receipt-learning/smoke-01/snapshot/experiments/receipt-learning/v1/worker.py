import os, sys, time
from pathlib import Path
from run import Session, put, require

def pre(s):
    from math import comb
    from fractions import Fraction as F
    from world import tape
    joint = [(x,y,F(comb(4,x)*comb(4,y)*4**(x+4-y),5**8))
             for x in range(5) for y in range(5)]
    p = sum(w*((x>y)+F(x==y,2)) for x,y,w in joint)
    alt = sum(F(comb(8,x)*4**x,5**8) for x in range(5,9))+F(comb(8,4)*4**4,2*5**8)
    rate = p*F(4,5)+(1-p)*F(1,5)
    tests = []
    for k in range(6):
        a,b = (tape(k,z,True) for z in [0,1])
        for x,y,u,v in zip(a['public'],b['public'],a['hidden'],b['hidden']):
            require(x==y or (k==5 and dict(x,order=x['order'][::-1])==y),'metadata leak')
            require(u['u']==v['u'] and u['toggle']==v['toggle'],'streams')
            if k!=5:
                require(u['fast']!=v['fast'],'orientation')
                for choice in [x['order'][0],x['item']%2,x['t']%2,x['c'],a['public'][0]['lesson']]:
                    require(sum(choice==w['fast'] for w in [u,v])==1,'shortcut')
            tests.append([k,x,u,v])
    put(s.dir/'theory.json',dict(joint=[[x,y,str(w)] for x,y,w in joint],p=str(p),alt=str(alt),
          rate=str(rate),preferred=float(p),expected=float(rate),fixed=.5,law=.8,union=.84,
          tie=float(sum(w for x,y,w in joint if x==y)),dev=tests))
    require(p==alt==F('0.966656') and rate==F('0.7799936'),'check calculation')

def dispatch(s):
    if s.phase=='pre':
        return pre(s)
    if s.phase=='smoke':
        from probe import event
        from chain import choose
        history = [event(i, int(i>4), int(i in (1,5,6,7))) for i in range(1,9)]
        result = choose(s,'manual',dict(c=0,mask=3),history)
        put(s.dir/'manual.json',result)
        require(result['cells']==[1,4,3,4,0,0,0,0] and result['arm']==1,'manual counterexample')
        return
    if s.phase=='probe':
        from probe import run
    elif s.phase in ('teach','test'):
        from chain import run
    else:
        from audit import run
    run(s)

if __name__=='__main__':
    s = Session(Path(sys.argv[1]),sys.argv[2])
    print(os.getpid(),s.job.sample(),flush=True)
    dispatch(s)
    print(s.job.sample())
