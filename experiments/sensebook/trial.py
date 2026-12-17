from secrets import SystemRandom
from common import probe
from ledger import infer,effect
from run import put,require
from edits import change

def task(l,r,step):
    return ('山','河','海','雪','风')[step]+'X甲'*l+'柳'+'乙X'*r

def play(s,dev):
    scopes=[[i,j,1] for i in [1,2] for j in [1,2,3]]
    hidden=SystemRandom().sample(list(range(6)),6) if not dev else [0,1,2,3,4,5]
    # Sealed teacher map is never part of a learner request.
    put(s.dir/'teacher.json',hidden)
    events=[]
    raws=[]
    spent=set()
    for step,(l,r) in enumerate([(2,2),(4,3),(3,5),(1,1),(5,4)]):
        for j,(person,term,version) in enumerate(scopes):
            scope=scopes[j]
            text=task(l,r,step)
            name='q'+str(len(raws))
            first=infer(s,name,scope,text,events)
            result=dict(scope=scope,text=text,before=first)
            if first['choice']==-1:
                def point():
                    order=list(range(l-1,-1,-1)) if hidden[j]<3 else list(range(l,l+r))
                    k=(0,1,-1)[hidden[j]%3]
                    require(k<len(order),'cannot point')
                    return [1,order[k]]
                reply=probe(s,'history',len(raws)+1,[scope,text,first['question']],point,spent)
                events.append([0,*scope,l,r,reply['raw'][1]])
                result['reply']=reply
                result['after']=infer(s,name+'/after',scope,text,events)
            idx=result.get('after',first)['choice']
            if idx>=0:
                plan=effect(s,name+'/address',text,idx,2)
                result.update(plan=plan,action=change(2,text,*plan['out'],True,1))
            raws.append(result)
    put(s.dir/'course.json',raws)
    put(s.dir/'events.json',events)
    tests=[]
    text=task(4,4,0)
    for j,scope in enumerate(scopes):
        start=len(tests)
        first=infer(s,'root'+str(j),scope,text,events)
        k,=first['pairs'][::2]
        last=first['roots'][-1]
        # Separate experimental branches; no modification to the learning log.
        new=[1,*scope,0,0,(k+3)%6]
        note=[1,*scope,0,0,k]
        rm=[2,*scope,0,0,last]
        branches=[([new],scope),([new,[2,*scope,0,0,len(events)+1]],scope),
                  ([rm],scope),([rm,[3,*scope,0,0,last]],scope),([note,rm],scope),
                  ([],scope[:2]+[2])]
        branches.extend(([new],a) for a in scopes if a!=scope)
        batch=[]
        for b,(extra,which) in enumerate(branches):
            rec=infer(s,f'b{j}/{b}',which,text,events+extra)
            batch.append(dict(target=which,extra=extra,result=rec))
        tests.append(dict(scope=scope,base=first,batch=batch))
    put(s.dir/'revision.json',tests)
