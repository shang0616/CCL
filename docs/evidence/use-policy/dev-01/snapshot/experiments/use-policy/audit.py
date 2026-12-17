"""Read original outputs, recompute all rows and permits, score paired contrasts."""
from fractions import Fraction as F
from run import rows,put,get,require
from launch import earlier
from preflight import target_check,judge,decision,estimates,indices,LOSSES
from collections import Counter
old=earlier('audit')
ARMS=('none','random','need','split','forced','optional')
RULES=('use','erm','direct','ties','plain','pooled','negative','vote')
METRICS=('right','wrong','pass','gross','paid','net')

def score(c,answers,k,paid,L=None):
    stats=Counter()
    for target,price,ans in zip(c['goals'],c['loss'],answers):
        pred=ans[k]
        if pred<0:
            stats['pass']+=1
        elif pred==target[-1]:
            stats['right']+=1
            stats['gross']+=4
        else:
            stats['wrong']+=1
            stats['gross']-=L or price
    stats['paid']=paid
    stats['net']=stats['gross']-paid
    return [stats[x] for x in METRICS]

def total(data,f):
    return list(map(sum,zip(*(f(r) for r in data))))

def evaluate(c,extra,item,raw):
    # Build expected input independently with task-local aliases. Newest evidence
    # repeats only the inspected offer's source root, not its hidden truth table.
    extra_rows=[] if extra<0 else [c['offers'][extra]]
    frame=[7+len(extra_rows)]
    known=c['fit']+c['exam']+[c['normal']]
    for j,x in enumerate(known):
        frame.extend([j+1,*x[1:]])
    if extra_rows:
        frame.extend([16+extra,*extra_rows[0][1:]])
    for j,x in enumerate(c['offers']+c['goals']):
        frame.extend([16+j,*x[1:7],-1])
    frame+=c['loss']
    role,key,inp,lines,_=raw
    require(role=='plan' and key==c['name']+'/'+item['arm'] and inp==frame,'leakage or record binding')
    out=item['rules']+item['rank']+[n for row in item['answers'] for n in row]
    require(list(map(int,lines))==out and len(out)==197,'record vs CCL')
    erm=judge(c,extra_rows,False,False)[0][0]
    global_rule=judge(c,extra_rows,True,False)[0]
    pooled,pg,pb,_=global_rule
    require(item['rules'][:4]==[erm,pooled,pg,pb],'global rule')
    state=judge(c,extra_rows)
    plain=judge(c,extra_rows,False)
    values=estimates(c,state)
    for g,(i,a,b,costs) in enumerate(state):
        r=item['rules'][4+15*g:19+15*g]
        require(r[:6]==[i,a,b,*plain[g][:3]] and r[10:]==costs,'selection and evidence')
        require((F(r[6],r[7]),F(r[8],r[9]))==values[g],'gain and demand')
    require(indices(c,state)[1:]==item['rank'],'probe comparison')
    for q,(target,L) in enumerate(zip(c['goals'],c['loss'])):
        g=target[1]
        f=target[2:7]
        i,a,b,costs=state[g]
        j,x,y,_=plain[g]
        v=f[i]
        equal={pred for pred,cost in zip(f,costs) if cost==min(costs)}
        def act(pred,h,w,loss=L):
            return pred if F(h,h+w)>F(loss,4+loss) else -1
        t=f.count(v)
        expected=[act(v,a,b),f[erm],v,v if len(equal)==1 else -1,
                  act(f[j],x,y),act(f[pooled],pg,pb),0,act(v,t,5-t),
                  *[act(v,a,b,z) for z in LOSSES]]
        require(expected==item['answers'][q],'response')
    return {name:score(c,item['answers'],k,2*len(extra_rows)) for k,name in enumerate(RULES)}

def review(d,out,dev):
    calls=old.wires(d)
    ids={v[1]:i for i,v in calls.items() if v[0]=='e1'}
    ledger,permits=old.facts(d,calls)
    logged=rows(d/'decisions.jsonl')
    plans={(x['name'],x['arm']):x for x in logged}
    require(len(logged)==len(plans),'duplicate')
    cert={} if dev else {x['name']:x for x in get(d.parent/'pre-01/opportunity.json')['cases']}
    data=[]
    for commit in rows(d/'commit.jsonl'):
        name=commit['name']
        c=get(d/(name+'.json'))
        target_check(c)
        choices=indices(c,judge(c))
        require(commit['choices']==choices,'upstream commitment')
        if not dev:
            require(c==cert[name]['case'] and choices==cert[name]['choices'],'changed cases')
        link=name+'/teach/15'
        require(ledger.pop(link)==[15,15,c['normal'][-1]],'normal receipt')
        start=plans[name,'none']
        require(ids[link]<start['call'],'first feedback')
        rec=dict(name=name,kind=c['kind'],k=c['k'],course=c['course'],arm={},choices=choices)
        for branch,idx in zip(ARMS,[-1,*choices]):
            if branch=='optional' and idx<0:
                rec['arm'][branch]=rec['arm']['none']
                continue
            item=plans.pop((name,branch))
            if idx>=0:
                key=name+'/'+branch+'/16'
                require(start['call']<ids[key]<item['call'] and
                        ledger.pop(key)==[16,16+idx,c['offers'][idx][-1]],'probe timeline')
                require([r[2] for r in item['answers']]==[r[2] for r in start['answers']],'forecast mutated')
            rec['arm'][branch]=evaluate(c,idx,item,calls.pop(item['call']))
        rec['sensitivity']={str(L):score(c,start['answers'],i+8,0,L) for i,L in enumerate(LOSSES)}
        data.append(rec)
    if dev:
        g=get(d/'guard.json')
        require(calls.pop(g['conflict'])[3]==['900'] and calls.pop(g['repeat'])[0]=='duplicate'
                and permits['guard/denied/17']['ticket'] is None,'special')
    require(not plans and not ledger and not calls and len({r['name'] for r in data})==(5 if dev else 40),'coverage')
    groups={}
    def summary(group):
        return dict(A={a:{m:total(group,lambda r:r['arm'][a][m]) for m in RULES} for a in ('none','random')},
                    B={a:total(group,lambda r:r['arm'][a]['use']) for a in ARMS},
                    risk={str(L):total(group,lambda r:r['sensitivity'][str(L)]) for L in LOSSES})
    primary=[r for r in data if r['course']!='shift']
    for k in ('graph','text','focus','spread','shift','main'):
        group=[r for r in data if r['course']=='shift'] if k=='shift' else [
               r for r in primary if k in ('main',r['course'],r['kind'])]
        groups[k]=summary(group)
    def gate(branch,m,ref,n):
        diff=[]
        for domain in ('graph','text'):
            for i in range(1 if dev else 8):
                diff.append(sum(r['arm'][branch][m][-1]-r['arm'][ref][n][-1] for r in primary
                                if r['kind']==domain and r['k']==i))
        cut=len(diff)//2
        return dict(pair=[branch,m,ref,n],diff=diff,
                    passed=sum(v>0 for v in diff)>=9 and min(sum(diff[:cut]),sum(diff[cut:]))>0)
    comparator=max(RULES[1:],key=lambda m:groups['main']['A']['none'][m][-1])
    gates=[gate('none','use','none',comparator),gate('forced','use','random','use'),
           gate('optional','use','none','use')]
    put(out/'paths.json',data)
    put(out/'score.json',dict(metrics=METRICS,groups=groups,gates=gates))
    print('gates',gates,'methods',groups['main']['B'],flush=True)
