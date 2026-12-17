"""Experience first. The learner sees public vocabulary slots, counts and changed occurrence."""
from itertools import chain,product
from launch import lab
from run import get,put,require
from common import ask,probe
from edits import change
from teaching import TAUGHT,NEW,lesson,parse,card,teach
flat=chain.from_iterable

def observed(text,after):
    marked=bytes.fromhex(after).decode()
    pos=marked.index('!')
    require(text[pos]=='X' and text[:pos]+'!'+text[pos+1:]==marked,'not one replacement')
    return text.count('X',0,pos)

def address(text,index):
    i=[i for i,x in enumerate(text) if x=='X'][index]
    return [i,1,*map(ord,text[:i]+'X')]

def acquire(s,g,t,port):
    name=f'g{g}{t}'
    demos=[]
    facts=[]
    for pair in TAUGHT:
        label=lesson(*pair)
        text=card(2,2,0)
        raw=teach(g,t,*pair,text,port)
        demos.append([label,text,raw])
        facts.append([*parse(label),2,2,observed(text,raw),1])
    trail=[]
    spent=set()
    for j in range(4):
        rec=ask(s,name+'/choose/'+str(j),[0,len(facts),*flat(facts)])
        trail.append(rec)
        code=rec['out'][-1]
        if code==-1:
            break
        require(j<3 and 0<=code<72,'question limit')
        k,sub=divmod(code,12)
        size=2+sub//6
        target=sub%6
        pair=TAUGHT[k]
        text=card(size,size,0)
        label=lesson(*pair)
        require(target<2*size and label==demos[k][0],'practice boundary')
        rec.update(text=text,label=label)
        rec['plan']=ask(s,name+'/addr/'+str(j),[2,port,*address(text,target)])
        i,n=rec['plan']['out']
        def practice():
            # Explicit sandbox grant for one disposable edit. The F ticket only reads its feedback.
            action=change(port,text,i,n,True,1)
            answer=teach(g,t,*pair,text,port)
            require(action[0]=='applied','miss')
            return [int(action[1]==answer),action,answer]
        # Do not use the read ticket as write authority.
        trial=practice()
        rec['rx']=probe(s,name,j+1,[text,label,i,n],lambda:trial,spent)
        facts.append([*parse(label),size,size,target,rec['rx']['bit']])
    put(s.dir/(name+'.json'),dict(port=port,demos=demos,facts=facts,trail=trail))

def play(s,dev):
    ports=get(lab.STORE/'pre-02/ports.json')
    users=[(0,0),(3,1)] if dev else list(product(range(4),range(2)))
    for g,t in users:
        acquire(s,g,t,ports[g][1])
    tests=[]
    for pair in NEW:
        for l,r,style in ([(3,3,4)] if dev else [(3,4,1),(4,3,2),(2,5,3)]):
            tests.append([lesson(*pair),card(l,r,style)])
    tests.extend([[lesson(*p),card(2,2,0)] for p in TAUGHT])
    put(s.dir/'requests.json',tests)
    goals=[]
    for label,text in tests:
        left,right=text.split('柳')
        goals.extend([*parse(label),left.count('X'),right.count('X')])
    for g,t in users:
        name=f'g{g}{t}'
        saved=get(s.dir/(name+'.json'))
        facts=saved['facts']
        decisions={}
        for mark,rows in [('withdraw',facts[:6]),('restore',facts)]:
            decisions[mark]=ask(s,name+'/'+mark,[1,len(rows),*flat(rows),*goals])
        plan=decisions['restore']['out']
        choices=plan[plan[0]+3::2]
        require(len(choices)==len(tests),'output')
        decisions['choices']=choices
        frame=[2,saved['port']]
        for (_,text),idx in zip(tests,choices):
            if idx>=0:
                frame.extend(address(text,idx))
        decisions['wire']=ask(s,name+'/wire',frame)
        put(s.dir/(name+'-plans.json'),decisions)
    for g,t in users:
        name=f'g{g}{t}'
        port=ports[g][1]
        data=get(s.dir/(name+'-plans.json'))
        it=iter(data['wire']['out'])
        outcomes=[]
        for (label,text),idx in zip(tests,data['choices']):
            pair=parse(label)
            answer=teach(g,t,*pair,text,port)
            alt=teach(g,t,*pair,text,port,pair==NEW[0])
            if idx>=0:
                i,n=next(it),next(it)
                effect=change(port,text,i,n,True,1)
                blocked=change(port,text,i,n,False,1)
            else:
                effect=blocked=None
            outcomes.append([answer,alt,effect,blocked])
        put(s.dir/(name+'-outcomes.json'),outcomes)
