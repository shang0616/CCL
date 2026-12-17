from launch import parent
from run import get,require
from common import Check,finish,native

def oracle(scope,l,r,log):
    current={}
    for i,(kind,a,b,v,m,n,z) in enumerate(log,1):
        if [a,b,v]!=scope: continue
        if kind<2:
            current[i]=True
        elif z in current:
            current[z]=kind==3
    roots=sorted(i for i,v in current.items() if v)
    def coords(l,r):
        return [l-1 if l else -3,l-2 if l>=2 else -3,0 if l else -3,
                l if r else -3,l+1 if r>=2 else -3,l+r-1 if r else -3]
    active=set(range(6))
    for i in roots:
        kind,a,b,v,m,n,z=log[i-1]
        active&=({z} if kind else {j for j,k in enumerate(coords(m,n)) if k==z and z>=0})
    pairs=[(j,coords(l,r)[j]) for j in sorted(active)]
    choices={k for _,k in pairs}
    choice=choices.pop() if len(choices)==1 else (-1 if pairs else -2)
    return [len(roots),*roots,choice,*[v for p in pairs for v in p]]

def verify(c,key,record,scope,l,r,log):
    expected=oracle(scope,l,r,log)
    c.call(record,key,[5,*scope,l,r,len(log),*[v for e in log for v in e]],expected)
    j=expected[0]+1
    require(expected[1:j]==record['roots'] and expected[j]==record['choice'] and expected[j+1:]==record['pairs'],'binding')
    return expected[j]

def review(d,out,dev):
    parent()
    c=Check(d)
    native_checks=[]
    hidden=get(d/'teacher.json')
    require(sorted(hidden)==list(range(6)),'coverage')
    scopes=[[a,b,1] for a in (1,2) for b in (1,2,3)]
    course=get(d/'course.json')
    require(len(course)==30,'incomplete')
    events=[]
    initial={}
    correct=absent=stale=weak=exact=need=0
    for i,rec in enumerate(course):
        text=rec['text']
        a,b=text.split('柳')
        l,r=a.count('X'),b.count('X')
        require((l,r)==[(2,2),(4,3),(3,5),(1,1),(5,4)][i//6],'scene')
        scope=scopes[i%6]
        targets=[l-1,l-2,0,l,l+1,l+r-1]
        if l==1: targets[1]=-3
        if r==1: targets[4]=-3
        truth=targets[hidden[i%6]]
        tag=f'q{i}'
        idx=verify(c,tag,rec['before'],scope,l,r,events)
        require(rec['scope']==scope,'owner')
        if idx==-1:
            reply=rec['reply']
            c.query(reply,'history',i+1,[scope,text,rec['before']['question']],1)
            require(reply['raw']==[1,truth] and truth>=0,'feedback')
            events.append([0,*scope,l,r,truth])
            idx=verify(c,tag+'/after',rec['after'],scope,l,r,events)
            initial.setdefault(i%6,events[-1])
        if truth<0:
            absent+=1
            require(idx==-3 and 'action' not in rec,'no target')
            continue
        need+=1
        require(idx==truth,'wrong intent')
        pos=[j for j,x in enumerate(text) if x=='X'][idx]
        offset=len(text[:pos].encode())
        c.call(rec['plan'],tag+'/address',[2,2,pos,1,*map(ord,text[:pos+1])],[offset,1])
        correct+=rec['action'][1]==(text[:pos]+'!'+text[pos+1:]).encode().hex()
        native_checks.append(([2,text,offset,1,'X'],rec['action'][2]))
        old=initial[i%6]
        exact+=old[-1]==truth
        weak+=oracle(scope,l,r,[old])[2]==truth
        stale+=targets[[2,0,3,5][old[-1]]]==truth
    require(events==get(d/'events.json'),'recovered log')
    loss=clean=0
    for j,t in enumerate(get(d/'revision.json')):
        scope=scopes[j]
        before=verify(c,'root'+str(j),t['base'],scope,4,4,events)
        require(len(t['batch'])==11,'checks')
        for b,z in enumerate(t['batch']):
            idx=verify(c,f'b{j}/{b}',z['result'],z['target'],4,4,events+z['extra'])
            if b==0: require(idx==-2,'uncaught conflict')
            if b in (1,3,4): require(idx==before,'support loss')
            if b==2: loss+=idx==-1
            if b==5: require(idx==-1,'new version')
            if b>=6:
                require(z['target']!=scope and idx==oracle(z['target'],4,4,events)[oracle(z['target'],4,4,events)[0]+1],'nonlocal')
                clean+=1
    require(clean==30 and loss==6,'control counts')
    c.done()
    native(out,native_checks)
    finish(d,out,dict(correct=correct,available=need,absent=absent,queries=len(events),
        once_outer=stale,once_consensus=weak,once_index=exact,unaffected=clean,lost=loss,
        silent_side_change_errors=sum(i['base']['choice']>=0 for i in get(d/'revision.json')),
        passed=correct==need and len(events)<need))
