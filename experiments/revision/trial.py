"""Public orchestration. A candidate gets one anonymous sequence, never a callable or test label."""
from itertools import product,chain
from random import Random
from secrets import token_hex
from launch import lab,earlier
from run import require,put,get,append
from operations import at,relay,perform,transfer

read=earlier('trial').read
flatten=chain.from_iterable

def call(s,key,frame):
    number,answer=s.call('revision',key,frame)
    require(answer and answer[0]!=9000,'invalid frame')
    return answer

def predict(s,tag,old,history,how,requests=()):
    raw=call(s,tag,[0,old,len(history),how,len(requests),*flatten(history),*flatten(requests)])
    n=raw[0]
    return dict(survivors=raw[1:1+n],probe=raw[n+1],split=raw[n+2],plan=raw[n+3],bits=raw[n+4:])

def trials(s,world,fn,old,order,prefix,policy,test):
    spent=set()
    book=[]
    def run(x):
        return perform(fn,[x[i] for i in order])
    for step in range(5):
        known=prefix+[row['fact'] for row in book]
        proposal=predict(s,f'{world}/choose/{step}',old,known,policy if step<4 else 0)
        code=proposal['probe']
        if code<0:
            break
        x=[1+code//9,1+code//3%3,1+code%3]
        require(0<=code<27 and all(row[:3]!=x for row in known),'probe scope')
        outcome=[]
        def action():
            outcome.extend(run(x))
            return outcome[0]
        proof=read(s,world,'teach',step+1,100+code,action,spent)
        book.append(dict(proposal=proposal,fact=x+[proof['value']],root=proof['key'],effect=outcome))
        append(s.dir/'updates.jsonl',dict(world=world,version=step+1,entry=book[-1]))
    # Make the test requests visible only after committing selector state.
    put(s.dir/(world+'.json'),dict(prefix=prefix,updates=book,commit=proposal))
    full=predict(s,world+'/apply',old,known,0,test)
    saved=get(s.dir/(world+'.json'))
    base=saved['prefix']
    last=predict(s,world+'/remove',old,known[:-1] if book else known,0,test)
    prior=predict(s,world+'/revoke',old,base,0,test)
    recovered=predict(s,world+'/restore',old,base+[r['fact'] for r in saved['updates']],0,test)
    require(full==recovered,'restore')
    return dict(full=full,last=last,prior=prior)

def group(s,j,fn,dev):
    seed='dev'+str(j) if dev else token_hex(24)
    r=Random(seed)
    order=r.sample(range(3),3)
    i,k,_=order
    old={(0,1):2,(0,2):8,(1,2):14,(1,0):5,(2,0):11,(2,1):17}[i,k]
    stream=[list(x) for x in product(range(1,4),repeat=3) if set(x)==set(range(1,max(x)+1))]
    r.shuffle(stream)
    name='g'+str(j)
    put(s.dir/(name+'-draw.json'),dict(seed=seed,order=order,stream=stream,old=old,op=fn.__name__))
    starter=predict(s,name+'/old',old,[],0,stream)
    def run(x):
        return perform(fn,[x[n] for n in order])
    course=[]
    for x,expected in zip(stream,starter['bits']):
        effect=run(x)
        course.append(dict(x=x,expected=expected,effect=effect))
        if effect[0]!=expected:
            break
    repeat=run(x)
    state=call(s,name+'/review',[1,old,*x,expected,effect[0],effect[0],repeat[0],-1])
    require(state==[6],'unexplained trigger')
    prefix=[row['x']+[row['effect'][0]] for row in course]
    test=list(map(list,product([4,6,9],repeat=3)))
    plans={}
    for mode,how in [('b',1),('f',2)]:
        plans[mode]=trials(s,name+mode,fn,old,order,prefix,how,test)
    # No test outcome exists at policy time.
    prior=predict(s,name+'/before',old,[],0,test)
    put(s.dir/(name+'-out.json'),dict(course=course,retry=repeat,diagnosis=state,test=test,
        original=prior,plans=plans,effects=[run(z) for z in test]))

def controls(s):
    # Mutate one interface at a time. A simulated one-off failure is marked in the ledger.
    err=perform(at,[2,2,1])
    ok=perform(relay,[1,2,3])
    past=perform(lambda a,b,c:transfer(a,b),[2,2,1])
    inputs=[[1,2,3,1,1,ok[0],ok[0],-1],[1,2,3,0,1,ok[0],ok[0],-1],
            [1,2,3,1,0,-1,-1,-1],[1,2,3,1,0,ok[0],ok[0],-1],
            [1,2,3,1,0,0,ok[0],-1],[2,2,1,1,0,err[0],err[0],past[0]],
            [2,2,1,1,0,err[0],err[0],-1]]
    codes=[call(s,'control/'+str(i),[1,2,*x]) for i,x in enumerate(inputs)]
    put(s.dir/'diagnostics.json',dict(raw=[ok,err,past],mutations=inputs,codes=codes))
    for row in get(lab.STORE/'pre-01/gate.json')['paths']:
        key='p'+str(row['i'])
        direct=row['directory']
        needs=row['needs']
        frame=[2,len(needs),len(direct),*needs,*flatten(direct)]
        state,num,owner=call(s,key+'/ask',frame+[-1])
        require(state==3 and num in needs and any(p==num//1024 and a in (0,num//32%32) and
                o==owner and ok for p,a,o,ok in direct),'partial authority')
        def answer():
            bit,=[b for p,x,y,b in row['reality'] if (p*32+x)*32+y==num]
            return bit
        event=read(s,key,'teach',1,num*32+owner,answer,set())
        end=call(s,key+'/after',frame+[event['value']])
        append(s.dir/'branches.jsonl',dict(key=key,atom=num,owner=owner,receipt=event,end=end))

def play(s,dev):
    controls(s)
    ops=[relay,at]
    if not dev:
        before=get(s.dir/'start.json')['files'].copy()
        before.pop('experiments/revision/extra.py')
        require(any(get(p/'end.json')['status']=='ok' and get(p/'start.json')['files']==before
                    for p in lab.STORE.glob('dev-*')),'core gate')
        from extra import additional,offset
        ops.extend(additional)
        require(len(ops)==8,'groups')
        data=[]
        for x in ([1,2,1],[2,3,2]):
            data.append([*x,perform(offset,x)])
        frame=[[*z[:3],z[3][0]] for z in data]
        result=predict(s,'outside',2,frame,1)
        put(s.dir/'outside.json',dict(input=data,output=result))
    for i,fn in enumerate(ops):
        group(s,i,fn,dev)
