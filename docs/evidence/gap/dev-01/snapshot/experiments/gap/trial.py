"""Scheduler, scope check and message binding. The two selectors see only public records."""
from secrets import token_hex
from time import perf_counter_ns
from launch import earlier,lab
from run import append,get,put,require
from calendar_cases import calendar
import solver

read=earlier('trial').read

def number(k):
    p,a,b=k
    return 1024*p+32*a+b

def wire(t,history):
    rules,facts,registry=t['rules'],t['facts'],t['registry']
    flatten=lambda rows:[x for row in rows for x in row]
    return ([len(rules),len(facts),len(history),len(registry),2-len(history)]
        +flatten([d+[0]*(3-len(d)) for d in t['domains']])+flatten(rules)
        +[number(k)*(2*v-1) for *k,v in facts]
        +[number(k)*(2*v-1) for k,v in history]+flatten(registry))

def permitted(t,k,o,version,history):
    return (version==len(history)+1<=2 and all(k!=old for old,_ in history)
            and any(p==k[0] and a in (0,k[1]) and o==who and ok
                    for p,a,who,ok in t['registry']))

def episode(s,name,t,lookup):
    history,spent=[],set()
    for i in range(3):
        s.guard()
        started=perf_counter_ns()
        call=None
        if name[0]=='c':
            call,out=s.call('seek',f'{name}/plan/{i}',wire(t,history))
            choice=out[-4:]
        else:
            choice=solver.decide(t,history)
        entry=dict(world=name,turn=i,choice=choice,call=call,decision_ns=perf_counter_ns()-started)
        state,idx,x,o=choice
        if state!=3:
            append(s.dir/'trace.jsonl',entry)
            return
        k=(abs(x)//1024,abs(x)//32%32,abs(x)%32)
        v=i+1
        require(permitted(t,k,o,v,history) and not permitted(t,k,o,v+1,history)
                and not permitted(t,k,0,v,history),'directory or time')
        p,a,b=map(str,k)
        text=t['lex'][p].format(t['entities'][a],t['entities'][b])
        question=t['people'][str(o)]+'，'+('记录相互矛盾，请复核。' if x<0 else '请确认。')+text
        ref=abs(x)*32+o
        reply=read(s,name,'teach',v,ref,lambda:lookup(k),spent)
        entry.update(question=question,atom=k,receipt=reply['key'],answer=reply['value'])
        history.append((k,reply['value']))
        append(s.dir/'trace.jsonl',entry)
    raise ValueError('no stop')

def play(s,dev):
    require(solver.identity()==get(lab.STORE/'pre-01'/'solver.json'),'Z3 drift')
    sources=[('calendar',calendar,8)]
    if not dev:
        before=get(s.dir/'start.json')['files'].copy()
        before.pop('experiments/gap/transfer.py')
        require(any(get(d/'end.json')['status']=='ok' and get(d/'start.json')['files']==before
                    for d in lab.STORE.glob('dev-*')),'core before transfer')
        from transfer import other
        sources.append(('new',other,4))
    cases=[]
    for family,build,count in sources:
        for group in range(1 if dev else 6):
            seed='dev' if dev else token_hex(24)
            batch=build(seed,group)
            require(len(batch)==count,'batch size')
            cases.extend(dict(family=family,group=group,seed=seed,raw=t) for t in batch)
    put(s.dir/'draw.json',cases)
    for j,case in enumerate(cases):
        t=case['raw'].copy()
        t.pop('label')
        lookup={tuple(k):v for *k,v in t.pop('reality')}.__getitem__
        for method in ('c','z'):
            episode(s,method+str(j),t,lookup)
