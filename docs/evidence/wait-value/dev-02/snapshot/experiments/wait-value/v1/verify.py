"""Independent verifier. Does not import the generator, live executor or policy adapter."""
from lab import get,put,rows,packed,digest
from exact import policy_table,LAYOUTS
from collections import Counter
from random import Random
from hashlib import sha256
from fractions import Fraction as F
import base64,json
import oracle

METHODS='early periodic random failure uncertainty one_step KG DP hold decay decay_fail nativeKG'.split()

def sha(v): return digest(packed(v))

def check_tape(d,b,label,dev):
    def stream(x):
        pref='dev' if dev else 'chuzhi-wait-20261216'
        return Random(sha256('/'.join([pref,str(b),x]).encode()).digest())
    draw=stream('latent')
    start=draw.randrange(2)
    middle=(start+(draw.randrange(4)==0))%2
    shift=draw.randrange(4)
    assert d['offer']==list(LAYOUTS[label]) and d['coin']==stream('slot').randrange(2)
    m,v1,v2,r=d['offer']
    end=(middle+int(shift<r or label=='shock'))%2
    ids,order,clock=stream('ids'),stream('order'),stream('stock')
    x,y=stream('service-A'),stream('service-B')
    for t,z in enumerate([start,middle,middle,middle,end,end],1):
        p,e=d['public'][t-1],d['hidden'][t-1]
        assert p['mask']==[2,1,2,m,2,3][t-1] and p['t']==e['t']==t and p['c']==0
        assert e['high']==z and e['p']==[6,9 if z else 1] and e['raw']==[x.randrange(10),y.randrange(10)]
        actual=e['raw'][:]
        if label=='shared' and t==4: actual[1]=d['hidden'][2]['raw'][1]
        assert actual==e['u'] and e['due']==[t+(v>=p0) for v,p0 in zip(actual,e['p'])]
        assert p['item']==ids.choice([159,283,491,632]) and e['toggle']==clock.choice([159,283,491,632])
        assert p['order']==[0,1][::1 if order.randrange(2)==0 else -1]

def receipt(d,t,z):
    obj=d['public'][t-1]['item']
    v=max([0]+[i for i,e in enumerate(d['hidden'],1) if e['due'][z]<=t])
    return dict(item=obj,root=f'{obj}@{v}',v=v,valid=True,
                value=sum(e['toggle']==obj for e in d['hidden'][:v])%2)

def weights(hist,t,r):
    # Joint likelihood over both service periods, conditioned on delivered receipts only.
    result=[0,0]
    for old in [0,1]:
        for current in [0,1]:
            w=(9 if (1-hist[0]['age'])==old else 1)*(3 if current==old else 1)
            for e in hist:
                if e['arm']==1 and e['t'] in (3,4):
                    w*=9 if (1-e['age'])==current else 1
            if t<5:
                result[current]+=w
            else:
                for final in [0,1]:
                    mass=w*(4-r if current==final else r)
                    for e in hist:
                        if e['t']==5:
                            mass*=9 if (1-e['age'])==final else 1
                    result[final]+=mass
    return result

def kg(hist,q):
    from judge import stats
    t=q['t']
    weights=stats(hist,t)
    h=2 if t==3 else 0 if t==6 else 1
    v=(q['v1']+q['v2'])//2 if t==3 else q['v1'] if t==4 else q['v2']
    value=[]
    for i,x in enumerate(weights):
        s=3000*x//(1000+2*x)
        f=1000*x//(3000-2*x)
        y=weights[1-i]
        j=(500+x)*max(s,y)+(1500-x)*max(f,y)-2000*max(x,y)
        value.append(max(0,j)*4*v*h)
    if t in [3,5]: return value[1]>8*20000000
    return max([a for a in [0,1] if q['permit']&(1<<a)],key=lambda a:
               weights[a]*10000*v+value[a])

def expected(q,hist,name,table):
    t=q['t']
    a,b=weights(hist,t,q['risk'])
    p=F(a+9*b,10*(a+b))
    s=F(3,5)
    vals=[0,0,0]
    den=1
    if t in [4,6]:
        pick=q['permit']==2 or (q['permit']==3 and p>s)
        if name in ('decay','decay_fail'):
            est=[]
            for j in [0,1]:
                sub=[e for e in hist if e['arm']==j]
                est.append(F(2**(t-1)+sum(2**e['t'] for e in sub if not e['age']),
                             2**t+sum(2**e['t'] for e in sub)))
            pick=q['permit']==2 or (q['permit']==3 and est[1]>est[0])
        if name=='nativeKG': pick=kg(hist,q)
    elif name=='DP':
        if t==3:
            n=table['now']
            w=table['11'] if q['strict'] else max(v for k,v in table.items() if k!='now')
            abstain=table['00']
            den=40000*(a+b)
            pick=1 if q['strict'] or w>abstain else 0
            if q['permit']==2 and n>w: pick=2
        else:
            den=100*(a+b)
            n=F(q['v2']*sum(max(6*(x+y),x+9*y) for x,y in [(a,9*b),(9*a,b)]),den)-8
            w=0
            abstain=max(s,p)*q['v2']
            pick=2*int(q['permit']==2 and (q['strict'] or n>abstain))
        vals=[int(j*den) for j in [n,w,abstain]]
        if not q['open'] or not q['left']: pick=0
    elif q['permit']==0 or name in ('hold','decay'):
        pick=0
    else:
        gain=F(max(6*(a+9*b),a+81*b)+max(6*(9*a+b),9*a+9*b),100*(a+b))-max(s,p)
        if name in ('nativeKG','KG'): buy=kg(hist,q)
        else:
            buy=dict(early=True,periodic=t==5,random=(q['coin']==int(t==5)),failure=hist[-1]['age'],
                 decay_fail=hist[-1]['age'],uncertainty=(a<=3*b and b<=3*a),
                 one_step=gain*(q['v2']+q['v1']*(t==3))>8)[name]
        pick=2 if buy or (t==5 and q['strict']) else int(t==3)
    return [a,b,*vals,den,int(pick)]

class Auditor:
    def __init__(self,d):
        calls=rows(d/'calls.jsonl')
        attempts=rows(d/'attempts.jsonl')
        assert len(attempts)==len(calls)
        self.src={}
        self.used=set()
        self.d=d
        self.costs={}
        self.seen={}
        identity=get(d/'start.json')['files']
        for i,(tag,c) in enumerate(zip(attempts,calls),1):
            r,=c['raw']
            assert tag=={k:c[k] for k in ('key','phase','role','id')} and i==tag['id']
            assert r['exit']==0 and not r['timeout'] and not r['stderr64']
            name='examples/'+('e1/lineage.cclng' if tag['role']=='e1' else 'wait-value/plan.cclng')
            assert r['program'].replace('\\','/')==name and identity[name]==r['source_sha']
            assert identity['target/release/ccl.exe']==r['binary']
            assert digest(''.join('%d\n'%v for v in r['input']).encode())==r['sha']
            assert self.seen.setdefault((name,r['sha']),r['stdout64'])==r['stdout64']
            out=json.loads(base64.b64decode(r['stdout64'],validate=True))
            assert not out['fault'] and not out['stats']['live_buffers'] and not out['stats']['live_bytes']
            self.src[i]=(c['key'],r,out['output'])
            group='kernel' if i<=8 else 'warm' if tag['key'].startswith('warm/') else tag['role']
            self.costs.setdefault(group,Counter()).update(calls=1,cpu=r['job_cpu'],wall=c['duration'])
        self.tickets=iter(rows(d/'commit.jsonl'))
        for j in range(1,9):
            _,z,t,s=self.src[j][0].split('/')
            self.card(j,int(z)-1,5-int(t),int(s))

    def card(self,i,z,age,sign):
        k,r,out=self.src[i]
        query=[1,5,5,16,0,0,0]
        fact=[1,1,1,z+1,1,5-age,5-age,5,sign,0,0]
        assert r['input']==[1,*query,*fact]
        exp=oracle.expected({'query':query},[vars(oracle.Fact(*fact))])
        assert oracle.decode(out)==exp and r['card']==dict(exp,roots={} if age else {'1':[1]},frame=r['sha'])
        self.used.add(i)
        return r['sha']

    def event(self,world,branch,data,key,t,z,event,real):
        p=data['public'][t-1]
        assert z in [0,1] and p['mask']&(1<<z)
        opt=t in [3,5]
        price=8 if opt else 5
        request=dict(p,world=world,branch=branch,action='read',version=t)
        token=dict(request,arm=z,fee=1,seal=sha(dict(request,arm=z)))
        assert next(self.tickets)==dict(key=key,ticket=token,price=price)
        rec=receipt(data,t,z)
        age=t-rec['v']
        proof=event['proof']
        assert event==dict(t=t,arm=z,age=age,ticket=token,extra=int(opt),receipt=rec,
                           revoked=0,price=price,proof=proof)
        i=proof['call']
        assert (i not in self.used and self.src[i][0]==key) if real else i<=8
        frame=self.card(i,z,age,2*rec['value']-1)
        assert proof['answer']==(None if age else rec['value']) and proof['root']==(None if age else rec['root'])
        assert proof['binding']==sha([request,token,rec,False,frame]) and proof['frame']==frame
        assert rec['root'] in proof['text'] and ('未知' if age else '有货' if rec['value'] else '无货') in proof['text']

    def decision(self,row,hist,name,table):
        dec=row['decision']
        q=row['q']
        exp=expected(q,hist,name,table)
        assert exp[-1]==dec['pick'],(row['key'],exp,dec)
        if name!='DP': return
        i=dec['call']
        key,raw,out=self.src[i]
        assert i not in self.used and key==row['key']
        self.used.add(i)
        assert raw['input']==[q['t'],q['strict'],q['mask'],q['v1'],q['v2'],q['risk'],8,
           q['permit'],q['left'],q['open'],len(hist)]+[v for e in hist for v in (e['t'],e['arm'],e['age'])]
        assert list(map(int,out))==exp==[*dec['weights'],*dec['values'],dec['scale'],dec['pick']]

def review(d,dest,dev):
    verify=Auditor(d)
    if dev:
        for u in rows(d/'tests.jsonl'):
            q=u['q']
            verify.decision(u,u['hist'],'DP',policy_table(1,(q['mask'],q['v1'],q['v2'],q['risk'])))
    raw=iter(rows(d/'rounds.jsonl'))
    results=[]
    costs=iter(rows(d/'cost.jsonl'))
    bundle=get(d/'tapes.json')
    for b in range(1 if dev else 8):
        warm=get(d/f'warm{b}.json')
        groups={}
        for label in (['early','natural','late','small'] if dev else LAYOUTS):
            w=f'{b}-{label}'
            data=get(d/(w+'.json'))
            assert bundle[w]==sha(data)
            check_tape(data,b,label,dev)
            if label=='early':
                for t in [1,2]:
                    verify.event(str(b),'warm',data,f'warm/{b}/{t}',t,2-t,warm[t-1],True)
            assert [e['receipt'] for e in warm]==[receipt(data,1,1),receipt(data,2,0)]
            view=data['public'],data['offer'],data['coin']
            tag={'shared':'early','shock':'partial'}.get(label,label)
            assert groups.setdefault(tag,view)==view
            m,v1,v2,risk=data['offer']
            table=policy_table(1-warm[0]['age'],data['offer'])
            for strict in (1,0):
                for name in METHODS[:8 if strict else 12]:
                    branch=f'{strict}/{name}'
                    base=f'{w}/{branch}'
                    hist=warm[:]
                    head=sha(hist)
                    active,left=1,1
                    actions=[]
                    gain=hits=0
                    for t in range(3,7):
                        row=next(raw)
                        opt=t in [3,5]
                        mask=0 if opt and not (left and active) else data['public'][t-1]['mask']
                        q=dict(t=t,strict=strict,mask=m,v1=v1,v2=v2,risk=risk,cost=8,
                               permit=mask,left=left,open=active,coin=data['coin'])
                        assert row['key']==base+'/'+str(t) and row['q']==q and row['parent']==head
                        verify.decision(row,hist,name,table)
                        action=row['decision']['pick']
                        actions.append(action)
                        e=row['event']
                        if opt and action!=2:
                            assert e is None
                            active=int(action==1)
                        else:
                            verify.event(w,branch,data,row['key'],t,1 if opt else action,e,name=='DP')
                            if name=='DP': assert row['decision']['call']+1==e['proof']['call']
                            hist.append(e)
                            if opt:
                                assert left and active
                                left=active=0
                            else:
                                hits+=1-e['age']
                                gain+=(v1 if t==4 else v2)*(1-e['age'])
                        head=sha([head,row['key'],q,action,e])
                        assert row['head']==head
                    assert not strict or not left
                    timing=next(costs)
                    fee=10+8*(1-left)
                    assert timing['key']==base and timing['fee']==fee
                    slot='now' if actions[0]==2 else 'late' if actions[2]==2 else 'wait_skip' if actions[0]==1 else 'stop'
                    results.append(dict(block=b,label=label,method=name,strict=strict,slot=slot,
                         arm1=actions[1],arm2=actions[3],hits=hits,gross=gain,cost=fee,
                         net=gain-fee,wall=timing['elapsed'],warmA=1-warm[1]['age'],warmB=1-warm[0]['age']))
    assert all(next(stream,None) is None for stream in (raw,costs,verify.tickets))
    assert len(verify.used)==len(verify.src)
    summary=dict(paths=len(results),calls=len(verify.src),matched=True,cost=verify.costs,
                 unique_io=len(verify.seen),result_sha=sha(results))
    if dest==d:
        put(d/'score.json',results)
        put(d/'review.json',summary)
    else:
        assert get(d/'score.json')==results and get(d/'review.json')==summary
        put(dest/'match.json',summary)
