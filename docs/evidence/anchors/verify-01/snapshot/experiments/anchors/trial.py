from itertools import product
from launch import lab
from run import get,put,require
from ports import actual
from common import ask,probe
from edits import change
from preflight import PREFIX

def learn(s,key,port,h):
    text=PREFIX+'X'*13
    mark=ask(s,key+'/mark',[3,h,len(PREFIX),*map(ord,text)])
    i,unique,*letters=mark['out']
    shadow=''.join(map(chr,letters))
    require(shadow==PREFIX+'Y'+'X'*12,'shadow')
    msg=[shadow,i,1,'Y']
    spent=set()
    test=probe(s,key,1,msg,lambda:actual(port,*msg),spent)
    verdict=ask(s,key+'/trust',[4,h,test['bit'],unique,1,-1,unique,1,1,0,1,1,unique,0])
    chosen=verdict['out'][0]
    timeline=[]
    if chosen<0:
        cards=list(product('m山😀','z田🌻'))
        obs=[]
        for j in range(7):
            rec=ask(s,key+'/'+str(j),[0,j,*obs,*map(ord,''.join(a+b for a,b in cards))])
            timeline.append(rec)
            k,i,n=rec['out'][-3:]
            if k<0:
                require(rec['out'][0]==1,'ambiguous')
                chosen=rec['out'][1]
                break
            require(k<9 and j<6,'limit')
            a,b=cards[k]
            packet=[a+b+'!',i,n,b]
            rx=probe(s,key,j+2,packet,lambda:actual(port,*packet),spent)
            rec['read']=rx
            obs.extend([ord(a),ord(b),i,n,rx['bit']])
    require(0<=chosen<=5,'no model')
    put(s.dir/(key+'.json'),dict(mark=mark,rx=test,verdict=verdict,relearn=timeline,chosen=chosen))

def play(s,dev):
    tie=ask(s,'tie',[3,0,2,*map(ord,'aaXX')])
    hold=ask(s,'hold',[4,0,1,tie['out'][1],1])
    require(hold['out']==[-1],'ambiguous identity')
    put(s.dir/'tie.json',[tie,hold])
    priors=get(lab.STORE/'pre-01/parents.json')
    worlds=[(0,1),(3,3),(4,2)] if dev else list(product(range(5),repeat=2))
    for o,p in worlds:
        learn(s,f'g{o}{p}',p,priors[o]['model'])
    tests=[[a+'X'*k,'X'*k+'end'] for a in (['dev林'] if dev else ['art','中A','🔷β','庭園🎈']) for k in [0,12]]
    put(s.dir/'tests.json',tests)
    for o,p in worlds:
        key=f'g{o}{p}'
        h=get(s.dir/(key+'.json'))['chosen']
        frame=[v for a,b in tests for v in [len(a),1,*map(ord,a+'X')]]
        old=ask(s,key+'/old',[2,priors[o]['model'],*frame])
        new=ask(s,key+'/new',[2,h,*frame])
        put(s.dir/(key+'-plans.json'),[old,new])
    for o,p in worlds:
        key=f'g{o}{p}'
        results=[]
        for rec in get(s.dir/(key+'-plans.json')):
            outcomes=[]
            for (a,b),i,n in zip(tests,rec['out'][::2],rec['out'][1::2],strict=True):
                text=a+'X'+b
                outcomes.append([change(p,text,i,n,True,1),change(p,text,i,n,False,1),
                                 change(p,text,i,n,True,2)])
            results.append(outcomes)
        put(s.dir/(key+'-returns.json'),results)
