"""Sealed-log reader. Does not import generator, online methods or controller."""
from lab import get, put, rows, digest, packed, require
import base64, json, math
from fractions import Fraction as F
from collections import Counter
from random import Random
from hashlib import sha256
import oracle

METHODS='full recent short decay period fail2 random cusum ucb greedy KG'.split()
FAMILIES=['stable','burst','flip','ramp','blind','down']

def h(v):
    return digest(packed(v))

def stats(his,t):
    # Sparse event lookup vs chronological loop in CCL.
    vals=[]
    for a in [0,1]:
        obs={r['t']:r['age'] for r in his if r['arm']==a and not r['revoked']}
        p=F(1,2)
        for i in range(1,t+1):
            p=F(int(1000*(F(1,10)+F(4,5)*p)),1000)
            if i in obs:
                win=F(1 if obs[i] else 3,4)
                p=F(int(1000*win*p/(win*p+(1-win)*(1-p))),1000)
        vals.append(int(1000*p))
    return vals

def reference(his,q,first=-1):
    x=stats(his,q['t'])
    outcomes,info,score=[],[],[]
    for a,v in enumerate(x):
        # Direct enumeration in probability units.
        p=F(500+v,2000)
        y=int(1000*(F(3,4)*v/1000)/p)
        n=int(1000*(F(1,4)*v/1000)/(1-p))
        outcomes+=[y,n]
        nxt=sum(w*F(500+max(r,x[1-a]),2000) for w,r in [(p,y),(1-p,n)])
        kg=max(0,nxt-F(500+max(x),2000))*F(4,5)*q['V']*q['H']
        info.append(int(kg*20000000))
        score.append(int((kg+p*q['V'])*20000000))
    legal=[a for a in (0,1) if q['mask']&(1<<a)]
    if first==-1:
        action=max(legal,key=score.__getitem__,default=-1)
    else:
        other=1-first
        action=other if other in legal and first in legal and q['left'] and info[other]>q['fee']*20000000 else -1
    refs=sum((1-r['revoked'])<<i for i,r in enumerate(reversed(his)))
    return [refs,*x,*outcomes,*info,*score,action]

def base(name,hist,q,first):
    t=q['t']
    actions=[[e for e in hist if e['arm']==a] for a in (0,1)]
    rates=[]
    for ar in actions:
        sub=ar[-{'recent':1,'short':3}.get(name,len(ar)):]
        weights=[2**(r['t']+1-t) if name=='decay' else 1 for r in sub]
        rates.append((1+sum(v for v,r in zip(weights,sub) if not r['age']))/(2+sum(weights)))
    if name=='greedy':
        rates=[(500+x)/2000 for x in stats(hist,t)]
    arm=int(rates[0]<rates[1])
    alarm=0
    if name=='ucb':
        def idx(z):
            return 1-sum(r['age'] for r in z)/len(z)+math.sqrt(2*math.log(len(hist))/len(z))
        arm=int(idx(actions[1])>idx(actions[0]))
    if name in ('cusum','fail2'):
        arm=hist[0]['age']
        streak=[]
        for r in hist[6:]:
            if r['extra'] or arm!=r['arm']: continue
            alarm=0
            streak.append(2*r['age']-1)
            hit=(streak[-2:]==[1,1] if name=='fail2' else
                 max(sum(streak[j:]) for j in range(len(streak)))>=3)
            if hit:
                arm^=1
                alarm=int(t==r['t'])
                streak=[]
        if hist[-1]['extra'] and hist[-1]['arm']==arm and hist[-1]['age']:
            arm=int(rates[0]<rates[1])
    buy=q['left']>0 and t<16 and q['mask']==3
    forced=(name=='period' and t in [9,12,15]) or (name=='random' and not q['coin'])
    if first!=-1:
        result=1-first if buy and (alarm or forced) else -1
    elif q['mask']!=3:
        result=q['mask']-1
    else:
        result=arm^int(forced and not buy)
    return result,rates,alarm

def clock(data,dev):
    b=data['block']
    f=data['family']
    def stream(tag):
        name='{}/{}/{}'.format('pilot' if dev else 'chuzhi-recheck-20261216',b,tag)
        return Random(sha256(name.encode()).digest())
    r={k:stream(k) for k in ['coin','stock','display','item','A','B']}
    cost=[3]*5+[18]*5
    stream('quote').shuffle(cost)
    lock=stream('access').randint(7,16)
    onset=stream('onset').randint(9,11)
    assert data['old']==b%2 and data['onset']==onset
    assert len(data['public'])==len(data['hidden'])==16
    for t,(p,e) in enumerate(zip(data['public'],data['hidden']),1):
        assert p['t']==e['t']==t and p['c']==0
        if t<=6:
            pair=[100,0]
            assert e['u']==[0,0] and e['toggle']==p['item']==91
        else:
            i=t-onset
            pair=[80,20]
            if f=='blind': pair=[60,90 if i>=0 else 10]
            if i>=0:
                if f=='ramp': pair=[[65,35],[50,50],[35,65],[20,80]][min(3,i)]
                if f=='down': pair=[10,10]
                if f=='flip' or (f=='burst' and i<2): pair=[10,80 if f=='burst' else 90]
            assert e['u']==[r[k].randrange(100) for k in ['A','B']]
            assert p['fee']==cost[t-7] and p['H']==min(16-t,3) and p['V']==[100,100,160,160][b]
            assert p['mask']==(1+b%2 if t==lock else 3)
            first=r['display'].randrange(2)
            assert p['order']==[first,1-first] and p['coin']==r['coin'].randrange(5)
            assert e['toggle']==r['stock'].choice([91,218,743]) and p['item']==r['item'].choice([218,743])
        assert e['p']==(pair[::-1] if b%2 else pair)
        assert e['due']==[t+(u>=v) for u,v in zip(e['u'],e['p'])]

def record(data,t,arm):
    item=data['public'][t-1]['item']
    version=max([0]+[e['t'] for e in data['hidden'] if e['due'][arm]<=t])
    val=Counter(e['toggle'] for e in data['hidden'][:version])[item]%2
    return dict(v=version,value=val,item=item,root=f'{item}@{version}',valid=True)

class Check:
    def __init__(self,d):
        self.d=d
        self.log={}
        self.used=set()
        self.templates=set()
        self.timing={}
        self.repeated={}
        calls=rows(d/'calls.jsonl')
        attempts=rows(d/'attempts.jsonl')
        assert len(attempts)==len(calls)
        files=get(d/'start.json')['files']
        for i,(a,r) in enumerate(zip(attempts,calls),1):
            assert a['id']==i and a=={k:r[k] for k in ['id','role','phase','key']}
            raw,=r['raw']
            assert raw['exit']==0 and raw['stderr64']=='' and not raw['timeout']
            data=json.loads(base64.b64decode(raw['stdout64'],validate=True))
            assert not data['fault'] and not data['stats']['live_bytes'] and not data['stats']['live_buffers']
            path='examples/'+('e1/lineage.cclng' if a['role']=='e1' else 'recheck/schedule.cclng')
            assert raw['program'].replace('\\','/')==path and raw['source_sha']==files[path]
            assert raw['binary']==files['target/release/ccl.exe']
            assert raw['sha']==digest(''.join(str(x)+'\n' for x in raw['input']).encode())
            assert self.repeated.setdefault((path,raw['sha']),raw['stdout64'])==raw['stdout64']
            self.log[i]=(a['key'],a['role'],raw,data['output'])
            group='kernel' if a['key'].startswith('kernel') else 'warm' if a['key'].startswith('warm') else a['role']
            self.timing.setdefault(group,Counter()).update(n=1,cpu=raw['job_cpu'],wall=r['duration'],steps=data['stats']['steps'])
            if group=='kernel': self.templates.add(i)
        assert len(self.templates)==8
        for i in self.templates:
            tag,arm,t,sg=self.log[i][0].split('/')
            self.e1(i,[1,1,1,int(arm),1,int(t),int(t),5,int(sg),0,0])
        self.commits=rows(d/'commit.jsonl')
        self.pos=0

    def e1(self,num,fields):
        key,role,raw,out=self.log[num]
        query=[1,5,5,16,0,0,0]
        assert role=='e1' and raw['input']==[1,*query,*fields]
        expected=oracle.expected({'query':query},[vars(oracle.Fact(*fields))])
        assert oracle.decode(out)==expected
        assert raw['card']==dict(expected,roots={'1':[1]} if expected['nodes'] else {},frame=raw['sha'])
        self.used.add(num)
        return key,raw['sha']

    def policy(self,key,name,v,hist,q,first=-1):
        if name!='KG':
            assert base(name,hist,q,first)==(v['arm'],v['rate'],v['alarm'])
            return
        i=v['call']
        key2,role,raw,out=self.log[i]
        assert i not in self.used and role=='policy' and key2==key
        self.used.add(i)
        assert raw['input']==[q['t'],int(first!=-1),q['mask'],q['fee'],q['V'],q['H'],q['left'],first,len(hist)]+[
                e[k] for e in hist for k in ['t','arm','age','revoked']]
        predicted=reference(hist,q,first)
        assert predicted==list(map(int,out))==[v['refs'],*v['strong'],*v['outcomes'],*v['info'],*v['score'],v['arm']]

    def receipt(self,r,key,world,branch,data,t,a,primary=-1,live=True):
        p=data['public'][t-1]
        other=primary>=0
        price=p['fee'] if other else 5
        mask=p['mask'] if not other else p['mask'] & ~(1<<primary)
        assert a in [0,1] and mask & (1<<a) and a!=primary
        body=dict(world=world,branch=branch+('/verify' if other else '/goal'),action='read',
                  item=p['item'],version=t,t=t,mask=mask,order=p['order'],c=0,arm=a)
        token=dict(body,fee=1,seal=h(body))
        assert self.commits[self.pos]==dict(key=key,ticket=token,price=price)
        self.pos+=1
        rec=record(data,t,a)
        age=t-rec['v']
        assert age in (0,1)
        proof=r['proof']
        assert r==dict(t=t,arm=a,age=age,ticket=token,extra=int(other),receipt=rec,
                       revoked=0,price=price,proof=proof)
        n=proof['call']
        if live: assert n not in self.used
        k,frame=self.e1(n,[1,1,1,a+1,1,5-age,5-age,5,2*rec['value']-1,0,0])
        assert (k==key if live else n in self.templates)
        del body['arm']
        assert frame==proof['frame'] and proof['binding']==h([body,token,rec,False,frame])
        assert proof['answer']==(None if age else rec['value']) and proof['root']==(None if age else rec['root'])
        assert proof['text'].startswith(f"第 {t} 期，物品 {p['item']} ") and rec['root'] in proof['text']
        assert ('未知' if age else '有货' if rec['value'] else '无货') in proof['text']
        return 1-age

def review(d,out,dev):
    a=Check(d)
    worlds=get(d/'worlds.json')
    allrows=rows(d/'rounds.jsonl')
    assert len(allrows)==(220 if dev else 5280)
    paths=iter(allrows)
    for old in [0,1]:
        fixture=dict(public=[dict(item=91,mask=3,order=[0,1])]*6,
            hidden=[dict(t=j,due=[j+int(z!=old) for z in (0,1)],toggle=91) for j in range(1,7)])
        for j,r in enumerate(rows_warm:=get(d/f'warm{old}.json'),1):
            a.receipt(r,f'warm/{old}/{j}',str(old),'course',fixture,j,(j-1)%2)
        assert len(rows_warm)==6
    if dev:
        for x in rows(d/'checks.jsonl'):
            a.policy('check/'+x['label'],'KG',x['v'],x['h'],x['q'],x['first'])
        blind=get(d/'blind.json')
        assert blind['visible'][0]==blind['visible'][1]
        assert any(x['due'][1]!=y['due'][1] for x,y in zip(*[z['hidden'] for z in blind['hidden']]))
    states=[]
    buys=0
    for b in range(1 if dev else 4):
        prefix=None
        for f in (['flip'] if dev else FAMILIES):
            w=f'{b}-{f}'
            data=get(d/(w+'.json'))
            assert worlds[w]==h(data) and data['block']==b and data['family']==f
            clock(data,dev)
            visibility=[data['public'],[[r['toggle'],r['u']] for r in data['hidden']]]
            if not prefix: prefix=visibility
            assert prefix==visibility
            for paid in [0,1]:
                for name in METHODS:
                    hist=get(d/f'warm{b%2}.json')
                    head=h(hist)
                    left=paid*4
                    branch=f'{name}/{paid}'
                    for t in range(7,17):
                        p=data['public'][t-1]
                        key=f'{w}/{branch}/{t}'
                        r=next(paths)
                        q=dict(t=t,H=min(3,16-t),V=p['V'],fee=p['fee'],mask=p['mask'],coin=p['coin'],left=left)
                        assert key==r['key'] and r['q']==q and r['parent']==head
                        c=r['choice']
                        a.policy(key,name,c,hist,q)
                        arm=c['arm']
                        main=r['primary']
                        ok=a.receipt(main,key,w,branch,data,t,arm,live=name=='KG')
                        if name=='KG': assert c['call']+1==main['proof']['call']
                        assert h(main['proof'])==r['locked']
                        hist.append(main)
                        other=r['extra']
                        if paid:
                            choice=r['probe']
                            a.policy(key+'/probe',name,choice,hist,q,arm)
                            if name=='KG': assert choice['call']==main['proof']['call']+1
                            if choice['arm']!=-1:
                                assert left>0 and t<16 and choice['arm']==1-arm
                                a.receipt(other,key+'/probe',w,branch,data,t,1-arm,arm,name=='KG')
                                if name=='KG':
                                    buys+=1
                                    assert choice['call']+1==other['proof']['call']
                                hist.append(other)
                                left-=1
                            else:
                                assert other is None
                        else:
                            assert other is None and r['probe'] is None
                        head=h([head,main,other])
                        assert head==r['head']
                        avail=[record(data,t,z) for z in [0,1]]
                        legal=[z for z in (0,1) if p['mask']&(1<<z)]
                        prob=data['hidden'][t-1]['p']
                        top=max(legal,key=prob.__getitem__)
                        states.append(dict(key=key,ok=ok,arm=arm,price=0 if not other else other['price'],
                            net=ok*p['V']-5-(other['price'] if other else 0),p=prob,available=avail,
                            law=top,union=int(any(avail[z]['v']==t for z in legal)),onset=data['onset']))
    assert len(a.log)==len(a.used) and a.pos==len(a.commits)
    if dev: assert buys>0 and buys<10
    else: assert len(a.log)==1220+buys
    result=dict(states=len(states),calls=len(a.log),kg_probes=buys,commits=a.pos,
                unique_io=len(a.repeated),timing=a.timing,states_hash=h(states),all_matched=True)
    if d==out:
        put(out/'state.json',states)
        put(out/'review.json',result)
    else:
        assert get(d/'state.json')==states and get(d/'review.json')==result
        put(out/'match.json',result)
