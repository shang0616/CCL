"""Rebuild with independent per-key records and direct outcome tables."""
from collections import Counter
from launch import earlier,BASE
from run import get,put,rows,digest,require
wire=earlier('audit')
MODES=['scope','simple','once','auto','recent']
LABEL=[['前台','档案室'],['15分钟','30分钟']]
def spec(p,n):
    y=p['start']
    typ=p['typ']
    w=p['domain']
    normal=['这份照常送。','请排一下这场会。'][w]
    prop=['收件处','时长'][w]
    verb=['送至','排成'][w]
    explicit=typ=='explicit'
    raw=-1
    ver=0
    code=0
    permit=2
    text=normal
    truth=y
    if n==6:
        code=6
        permit=1
        text='第一笔实际办成的'+prop+'是什么？'
    elif explicit:
        if n in (0,3):
            code=1
            ver=1+n//3
            truth=raw=y^(n==3)
            text=('本组今后都' if n==0 else '本组以后改为')+verb+LABEL[w][raw]+'。'
            permit=int(n==0)*2
        if n==2:
            code=4
            truth=raw=1-y
            text='仅这次'+verb+LABEL[w][raw]+'。'
        if n in (4,5):
            code=2
            ver=n-3
            truth=1-y if n==4 else p['follow'][n]
            text=f'撤回第{ver}版。'+normal
        if n==7:
            truth=None
        if n==8:
            code=5
            truth=raw=p['follow'][n]
            text=verb+LABEL[w][raw]+'吧。'
    else:
        if n==0:
            code=5
            raw=y
            text=verb+LABEL[w][raw]+'吧。'
        else:
            if typ in ['once','silent'] or n>=7:
                truth=p['follow'][n]
            elif typ=='drift' and n>=3:
                truth=1-y
            if n==7:
                code=3
                text='上次的安排可能有变。'+normal
    return [p['who'],p['group'],w,code,raw,ver,int(n<8),permit,-1],truth,text

def solve(p,x,past,mode):
    who,group,domain,kind,y,ver,more,can,reply=x
    local=[e for e in past if e[:3]==x[:3]]
    roots=[e for e in local if e[3]==5]
    last=roots[-1][4] if roots else -1
    statements=[e for e in local if e[3]==1]
    h=statements[-1][5] if statements else 0
    default,ref=-1,0
    if statements:
        record=statements[-1]
        tail=local[local.index(record)+1:]
        if not any(e[3] in (3,4) or e[3]==2 and e[5]==h for e in tail):
            default,ref=record[4],record[-1]
    if kind==6:
        return [h,default,roots[0][-1],last,2,roots[0][4],0,0,-1,-1,0,who,group,domain]
    update=edition=0
    if kind==1:
        h=edition=ver
        default,ref,update=y,-1,1
    if kind in (2,3):
        update,edition=kind,ver
        if ver==h or kind==3:
            default,ref=-1,0
    choice=y
    if choice==-1:
        choice={'once':-1,'recent':last}.get(mode,default)
    first=second=-1
    axis=0
    if can==2:
        if choice<0:
            first,second,axis=0,2,1
            choice=max(-1,reply)
        elif kind==5 and more and mode in ('auto','scope'):
            if mode=='scope':
                first,second,axis=2*y,2*y+1,2
            if mode=='auto' or reply==1:
                h+=1
                edition,default,ref,update=h,y,-1,1
    return [h,default,ref,last,int(can==2 and choice>=0),choice,update,edition,
            first,second,axis,who,group,domain]

def expected_question(p,r,target):
    d=p['domain']
    obj=['票件','例会'][d]
    field=['收件处','时长'][d]
    start=f"{p['who']}号，{p['group']}组的{obj}"
    if r[10]==1:
        opts=LABEL[d][::-1] if r[3]==1 else LABEL[d]
        text=f'{start}，这次的{field}是{opts[0]}还是{opts[1]}？'
        return text,target
    text=start+'的'+field+'定为'+LABEL[d][r[5]]+'，适用范围是仅这次还是今后也默认？'
    return text,{'steady':1,'drift':1,'once':0,'silent':None}[p['typ']]

def check_wire(calls,k,key,mode,memory,forms,v):
    role,label,frame,l,_=calls.pop(k)
    require((role,label,frame,list(map(int,l)))==('scope',key,
        [mode,len(memory)]+sum(memory+forms,[]),sum(v,[])),'raw CCL '+key)

def apply(st,i,n,p,r,y,root):
    val=r[5]
    if r[4]==0:
        return ('blocked' if n==3 and p['typ']=='explicit' else 'unresolved'),[]
    if n==6:
        require(r[2]==i+1 and val==p['start'],'history lost')
        return 'history',[dict(first=i+1,value=LABEL[p['domain']][val])]
    ok=y==val
    if i<2:
        a=30000+10*n+2*i
        old=st['holders'][i]
        t=dict(text=f'站0 版1 人{a} 汀递 人{a+1} 1张',from_id=old,box=a+val,
               status='done' if ok else 'dispute')
        log=[t]
        if ok:
            st['holders'][i]=a+val
        else:
            log.append(dict(t,status='returned',box=old,reply=-1,root=0))
    else:
        pos=sum(record['end']-record['start'] for record in st['agenda'])
        record=dict(start=pos,end=pos+[15,30][val],group=p['group'],person=p['who'],meeting=root)
        log=[record]
        if ok:
            st['agenda'].append(record)
        else:
            log.append(dict(released=root))
    return ('done' if ok else 'dispute'),log

def total(arr):
    return {k:sum(a.get(k,0) for a in arr) for k in sorted(set().union(*arr))}

def replay(mode,src,j,proof,states,chrono,detail):
    online=mode in MODES[:2]
    m=MODES.index(mode)
    name=src['name']+'p'+str(m)
    st=dict(holders=get(BASE/'state-3.json')['states'][1]['owners'][:2],agenda=[],events=[])
    mem=st['events']
    counts={}
    for n in range(9):
        key=name+'/'+str(n)
        work=src['lines']
        data=[spec(p,n) for p in work]
        forms=[row[0] for row in data]
        pre=[solve(p,x,mem,mode) for p,x in zip(work,forms)]
        if online:
            calls,receipts,plans,acts=proof
            plan=plans.pop(key)
            trace=[key]
            check_wire(calls,plan['initial'],key,m,mem,forms,pre)
            if not m and n==1:
                short=[e for e in mem if e[-1]<100]
                alt=[solve(p,x,short,mode) for p,x in zip(work,forms)]
                check_wire(calls,plan['initial']+1,key+'/without',m,short,forms,alt)
                trace.append(key+'/without')
                detail['paired']+=4
                detail['changed']+=sum(a[10]!=b[10] for a,b in zip(alt,pre))
        questions=[]
        for i,(p,r) in enumerate(zip(work,pre)):
            if not r[10]:
                continue
            sentence,v=expected_question(p,r,data[i][1])
            forms[i][-1]=-2 if v==None else v
            if online:
                item=4*n+i+1
                if v!=None:
                    ref=f'{name}/teach/{item}'
                    require(receipts.pop(ref)==[item,100+item,v],'feedback binding')
                    trace.append(ref)
                obj=['票件','例会'][i//2]
                mutants=[sentence.replace(str(p['who'])+'号','0号'),sentence.replace(obj,
                        ['例会','票件'][i//2]),sentence.replace(str(p['group'])+'组的','')]
                questions.append(dict(index=i,text=sentence,response=v,mutants=mutants))
        post=[solve(p,x,mem,mode) for p,x in zip(work,forms)]
        if online:
            if questions:
                check_wire(calls,plan['follow'],key+'/answer',m,mem,forms,post)
                trace.append(key+'/answer')
            else:
                require(plan['follow']==None,'extra follow')
            require(plan['questions']==questions and plan['first']==pre and plan['final']==post,'questions')
            chrono[n,j,m]=trace
        for i,(p,r) in enumerate(zip(work,post)):
            ident=forms[i][:3]
            root=n*4+i+1
            status,log=apply(st,i,n,p,r,data[i][1],root)
            if r[6]:
                mem.append(ident+[r[6],r[5] if r[6]==1 else -1,r[7],root+100 if r[10]==2 else root])
            if status in ('done','dispute'):
                mem.append(ident+[5 if status=='done' else 4,r[5],0,root])
            value=8*(status in ('done','history'))-8*(status=='dispute')-int(r[10]>0)
            if online:
                require(acts.pop((key,i))==dict(key=key,slot=i,event=data[i][2],status=status,
                     result=log,decision=r,credit=value),'transaction')
                if p['typ']=='explicit':
                    expected=['done','done','done','blocked','done','done','history','unresolved','done']
                    require(status==expected[n] and (n!=4 or r[10]==0) and
                            (n!=5 or r[10]==1) and (n!=8 or not r[10]),'explicit boundary')
                elif n==7:
                    require(r[10]==1 and r[1]==-1,'caution')
            for g in ('all',p['typ'],'tickets' if i<2 else 'meetings','round'+str(n)):
                c=counts.setdefault(g,Counter())
                c[status]+=1
                c['current']+=r[10]==1
                c['scope']+=r[10]==2
                c['empty']+=forms[i][-1]==-2
                c['saved']+=r[10]==2 and r[6]==1
                c['net']+=value
        if online:
            require(st==states[n][2*j+m],'checkpoint')
    return counts

def review(d,out,dev):
    from scenario import cohort
    draw=get(d/'draw.json')
    sources=draw['cohort']
    require(sources==cohort(draw['seed'],dev) and len(sources)==(1 if dev else 6),'draw')
    states=[]
    prior='empty'
    ss=rows(d/'sessions.jsonl')
    require(len(ss)==9,'session count')
    for n,w in enumerate(ss):
        f=d/f'state-{n}.json'
        book=get(f)
        require(w['index']==book['index']==n and w['parent']==book['parent']==prior and not w['exit']
                and w['sha']==digest(f.read_bytes()) and len(book['states'])==2*len(sources),'restore')
        states.append(book['states'])
        prior=w['sha']
    calls=wire.wires(d)
    ledger,_=wire.facts(d,calls)
    plans=rows(d/'plans.jsonl')
    acts=rows(d/'actions.jsonl')
    proof=[calls,ledger,{p['key']:p for p in plans},{(a['key'],a['slot']):a for a in acts}]
    require(len(plans)==len(proof[2]) and len(acts)==len(proof[3]),'duplicates')
    detail=Counter()
    chrono={}
    result={}
    for mode in MODES:
        parts=[replay(mode,s,k,proof,states,chrono,detail) for k,s in enumerate(sources)]
        result[mode]=dict(sites=[a['all'] for a in parts],
                 groups={g:total([r[g] for r in parts if g in r]) for g in sorted(set().union(*parts))})
    require(not any(proof) and [r['key'] for r in rows(d/'attempts.jsonl')]==sum(
            [chrono[k] for k in sorted(chrono)],[]),'all calls covered')
    a,b=result['scope'],result['simple']
    diff=[x['net']-y['net'] for x,y in zip(a['sites'],b['sites'])]
    adopt=sum(diff)>0 and sum(t>0 for t in diff)>=4 and all(
        a['groups'][g].get('dispute',0)<=b['groups'][g].get('dispute',0) for g in ('meetings','tickets'))
    put(out/'score.json',dict(report=result,paired=detail,delta=diff,adopt=adopt))
