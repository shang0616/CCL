"""Independent replay. No import of the live world, projection, controller or table."""
import base64, json, hashlib
from collections import Counter
from fractions import Fraction
from random import Random
from run import get, rows, require, put, packed, digest, check_seal
import oracle

METHODS = ['conditional','global','empty','wrong']
def h(x):
    return hashlib.sha256(packed(x)).hexdigest()

def table(hist,c,mode=0,mask=3):
    cancelled = {e['id'] for e in hist if e['kind']==8}
    seen = {}
    for e in hist:
        if e['kind'] in (1,2,3) and e['id'] not in cancelled and mode!=2:
            seen.setdefault(e['id'],e)
    buckets = [[[],[]],[[],[]]]
    for e in seen.values():
        ok = e['kind']==1 and e['receipt']['v']==e['t']
        buckets[e['c']^(mode==3)][e['arm']].append(int(ok))
    counts = [v for pair in buckets for z in pair for v in (sum(z),len(z))]
    r = [buckets[0][i]+buckets[1][i] if mode==1 else buckets[c][i] for i in (0,1)]
    scores = [Fraction(1+sum(z),2+len(z)) for z in r]
    arm = max((i for i in [0,1] if mask & (1<<i)),key=scores.__getitem__,default=-1)
    diff = (scores[0]-scores[1])*(2+len(r[0]))*(2+len(r[1]))
    return dict(refs=list(seen),cells=counts,margin=int(diff),arm=arm)

class Audit:
    def __init__(self,d):
        self.d = d
        self.calls = {}
        files = get(d/'start.json')['files']
        attempts = rows(d/'attempts.jsonl')
        log = rows(d/'calls.jsonl')
        assert len(attempts)==len(log)
        self.timing = {}
        for i,(a,b) in enumerate(zip(attempts,log),1):
            assert a=={k:b[k] for k in ('key','role','id','phase')} and a['id']==i
            raw, = b['raw']
            assert raw['exit']==0 and not raw['stderr64'] and not raw['timeout']
            cmd = raw['cmd']
            name = 'examples/'+('e1/lineage.cclng' if b['role']=='e1' else 'receipt-learning/choose.cclng')
            assert raw['program'].replace('\\','/')==name and cmd[2].replace('\\','/').endswith('/'+name)
            assert cmd[1]=='run' and cmd[3:5]==['--no-project','--input'] and cmd[6:]==[
                   '--steps','2000000','--output-bytes','65536','--json']
            assert files[name]==raw['source_sha'] and files['target/release/ccl.exe']==raw['binary']
            assert raw['sha']==digest(''.join('%d\n'%v for v in raw['input']).encode())
            out = json.loads(base64.b64decode(raw['stdout64'],validate=True))
            assert not out['fault'] and not out['stats']['live_bytes'] and not out['stats']['live_buffers']
            self.calls[i]=(b['key'],b['role'],raw,out['output'])
            cost = self.timing.setdefault(a['phase']+'/'+a['role'],Counter())
            cost.update(n=1,wall=raw['wall'],bridge=b['duration'],cpu=raw['job_cpu'],
                        steps=out['stats']['steps'])
        self.tickets = rows(d/'commits.jsonl')
        self.total = len(log)

    def choice(self,key,result,q,hist,mode=0,role='choice'):
        i = result['call']
        k,r,raw,out = self.calls.pop(i)
        assert (k,r)==(key,role)
        exp = table(hist,q['c'],mode,q['mask'])
        assert result==dict(exp,call=i)
        assert list(map(int,out))==exp['refs']+[100]+exp['cells']+[exp['margin'],exp['arm']]
        projected = hist if mode!=2 else []
        src = raw['input']
        assert src[:4]==[q['c'],q['mask'],mode,len(projected)] and len(src)==4+5*len(projected)
        for j,e in enumerate(projected):
            age = e['t']-e['receipt']['v'] if e['receipt'] else 0
            assert src[4+j*5:9+j*5]==[e['kind'],e['id'],e['c'],e['arm'],age]

    def fact(self,key,q,ev,proof,withdraw=False):
        i = proof['call']
        k,role,raw,out = self.calls.pop(i)
        assert (k,role)==(key,'e1')
        a,r = ev['arm'],ev['receipt']
        want = dict(q,arm=a)
        assert q['mask'] & (1<<a) and q['version']==q['t'] and q['action']=='read'
        ticket = dict(want,fee=1,seal=h(want))
        assert ticket==ev['ticket']
        if not withdraw:
            self.tickets.remove(dict(key=key,ticket=ticket))
        valid = r and r['valid'] and r['value'] in (0,1)
        assert ev==dict(ticket=ticket,id=q['t'],t=q['t'],arm=a,c=q['c'],
                        kind=1 if valid else 2 if r is None else 3,receipt=r)
        facts = []
        if valid:
            assert r['item']==q['item'] and r['v'] in (q['t'],q['t']-1)
            t = 5 if r['v']==q['t'] else 4
            facts.append([1,1,1,1+a,1,t,t,5,1 if r['value'] else -1,0,0])
            if withdraw:
                facts.append([10,1,1]+[0]*8)
        query = [1,5,5,16,0,0,0]
        assert raw['input']==[len(facts)]+query+sum(facts,[])
        named = [vars(oracle.Fact(*x)) for x in facts]
        exp = oracle.expected({'query':query},named)
        assert oracle.decode(out)==exp
        assert raw['card']==dict(exp,frame=raw['sha'],roots={'1':[1]} if exp['nodes'] else {})
        ok = bool(valid and r['v']==q['t'] and not withdraw)
        assert proof['frame']==raw['sha'] and proof['binding']==h([q,ticket,r,withdraw,raw['sha']])
        assert proof['answer']==(r['value'] if ok else None) and proof['root']==(r['root'] if ok else None)
        text = proof['text']
        assert text.startswith('第 %s 期，物品 %s '%(q['t'],q['item'])) and 'AB'[a] in text
        if ok:
            assert ('有货' if r['value'] else '无货') in text and r['root'] in text
        else:
            assert '未知' in text and '有货' not in text and '无货' not in text
        return int(ok)

def rebuild(data,p,a):
    # Sort deliveries from the entire clock rather than advancing a queue.
    t,i = p['t'],p['item']
    v = max([0]+[e['t'] for e in data['hidden'] if e['due'][a]<=t])
    value = sum(e['toggle']==i for e in data['hidden'] if e['t']<=v)%2
    return dict(item=i,v=v,root=f'{i}@{v}',value=value,valid=True)

def clock(data,k,z,dev):
    assert (data['pair'],data['side'])==(k,z)
    pub,events = data['public'],data['hidden']
    assert len(events)==len(pub)==24
    base = 'dev' if dev else 'chuzhi-receipt-v1-20261215'
    def stream(label):
        return Random(hashlib.sha256('/'.join([base,str(k),label]).encode()).digest())
    rng = {tag:stream(tag) for tag in ['A','B','move','sync','blind','display','object']}
    ids = data['ids']
    assert ids==stream('ids').sample(range(100,999),8) and len(set(ids))==8
    course = [(i//8,(i//4)%2) for i in range(16)]
    future = [(i//4,ids[4+i%4]) for i in range(8)]
    stream('course').shuffle(course)
    stream('targets').shuffle(future)
    for t,(p,e) in enumerate(zip(pub,events),1):
        x = rng['display'].randrange(2) ^ (z if k==5 else 0)
        assert p['order']==[x,1-x] and p['mask']==3 and p['t']==e['t']==t
        if t<=16:
            assert (p['c'],p['lesson'])==course[t-1] and p['item']==rng['object'].choice(ids[:4])
        else:
            assert (p['c'],p['item'])==future[t-17] and p['lesson'] is None
        assert e['toggle']==rng['move'].choice(ids) and e['blind']==rng['blind'].randrange(2)
        if k==5:
            u = rng['sync'].randrange(2)
            assert e['fast'] is None and e['u']==[u,u] and e['due']==[t+u,t+u]
        else:
            assert e['fast']==(z if k==4 else (p['c']+z)%2)
            for a,tag in enumerate('AB'):
                v = rng[tag].randrange(5)
                assert e['u'][a]==v and e['due'][a]==t+(v>(3 if a==e['fast'] else 0))

def replay(audit,dev):
    d = audit.d
    n = 1 if dev else 6
    m = 2 if dev else 8
    phases = {r['phase']:r for r in rows(d/'phases.jsonl')}
    assert phases['teach']['exit']==phases['test']['exit']==0
    assert phases['teach']['pid']!=phases['test']['pid']
    assert phases['teach']['end']['wall']<=phases['test']['start']['wall']
    cp = get(d/'checkpoint.json')
    loads = rows(d/'loads.jsonl')
    trace = rows(d/'teach.jsonl')+rows(d/'test.jsonl')
    assert len(trace)==2*n*(16+4*m)
    by = {e['key']:e for e in trace}
    state,lessons = [],[]
    for k in range(n):
        for z in (0,1):
            w = f'w{k}{z}'
            data = get(d/(w+'.json'))
            clock(data,k,z,dev)
            if z==0:
                mirror = data
            for x,y,u,v in zip(data['public'],mirror['public'],data['hidden'],mirror['hidden']):
                assert x==(dict(y,order=y['order'][::-1]) if k==5 and z else y)
                assert [u[i] for i in ('t','toggle','u','blind')]==[v[i] for i in ('t','toggle','u','blind')]
            hist = []
            ledger = rows(d/(w+'.jsonl'))
            assert len(ledger)==16
            parent = h(['receipts/1',w])
            length = 0
            for p in data['public'][:16+m]:
                t = p['t']
                avail = [rebuild(data,p,j) for j in (0,1)]
                chosen,points = {},{}
                for mode,b in enumerate(['teach'] if t<=16 else METHODS):
                    key = f'{w}/{t}/{b}'
                    r = by.pop(key)
                    ev = r['event']
                    q = r['request']
                    assert q==dict(world=w,branch=b,item=p['item'],t=t,version=t,mask=3,
                                   action='read',order=p['order'],c=p['c']) and r['parent']==parent
                    if t<=16:
                        arm = p['lesson']
                    else:
                        audit.choice(key,r['choice'],q,hist,mode)
                        arm = r['choice']['arm']
                        assert r['choice']['call'] < r['proof']['call']
                    assert ev['arm']==arm and ev['receipt']==avail[arm]
                    points[b] = audit.fact(key,q,ev,r['proof'])
                    chosen[b] = arm
                    if t<=16:
                        assert ledger[t-1]==dict(event=ev,schema='receipts/1',parent=parent)
                        parent = h(ledger[t-1])
                        hist.append(ev)
                        length += len(packed(ledger[t-1]))+1
                        assert r['head']==parent and length==r['bytes']
                        audit.choice(key,r['update'],q,hist,role='update')
                        assert r['proof']['call'] < r['update']['call']
                        lessons.append(dict(key=key,arm=arm,ok=points[b],both=avail,
                            high=data['hidden'][t-1]['fast'],head=parent,cells=table(hist,p['c'])['cells']))
                if t>16:
                    now = data['hidden'][t-1]
                    fast = now['fast']
                    recent,rate = [],[]
                    for j in [0,1]:
                        seq = [int(x['t']==x['receipt']['v']) for x in hist if x['c']==p['c'] and x['arm']==j]
                        assert len(seq)==4
                        recent.append(seq[-1])
                        rate.append(Fraction(sum(seq),len(seq)))
                    blind = dict(first=p['order'][0],parity=p['item']%2,time=t%2,
                                 schedule=data['public'][0]['lesson'],
                                 metadata=int(h([data['public'][:16],p]),16)%2)
                    options = dict(A=0,B=1,uniform=now['blind'],load=p['c'],reverse=1-p['c'],
                         recent=int(recent[1]>recent[0]),frequency=int(rate[1]>rate[0]),
                         independent=table(hist,p['c'])['arm'],law=fast if fast!=None else 0,**blind)
                    ok = [int(u['v']==t) for u in avail]
                    assert options['frequency']==options['independent']==chosen['conditional']
                    assert all(points[b]==ok[chosen[b]] for b in METHODS)
                    if k==5:
                        assert avail[0]==avail[1] and len(set(points.values()))==1
                    points.update({name:ok[j] for name,j in options.items()})
                    points['union']=max(ok)
                    state.append(dict(world=w,t=t,public=p,high=fast,arms=chosen,offline=options,
                            points=points,available=avail,head=parent,ok=ok,
                            truth=sum(e['toggle']==p['item'] for e in data['hidden'][:t])%2))
            assert cp[w]==dict(head=parent,env=h(data))
            load = loads.pop(0)
            assert (load['world'],load['head'],load['bytes'])==(w,parent,length)
    assert not by and not loads
    return state,lessons

def run(s):
    from score import summary,probe_review
    verify = s.phase=='verify'
    d = s.dir.parent/'public-01' if verify else s.dir
    dev = d.name.startswith('dev-')
    if verify:
        check_seal(d)
    audit = Audit(d)
    probes = probe_review(audit) if dev else None
    state,lessons = replay(audit,dev)
    assert not audit.calls and not audit.tickets
    report = summary(state,dev)
    report.update(calls=audit.total,probes=probes,timing=audit.timing,
                  teach_hits=sum(x['ok'] for x in lessons),
                  test_hits=sum(sum(x['points'][m] for m in METHODS) for x in state),
                  test_queries=len(state)*4,teach_queries=len(lessons))
    for file,obj in [('score.json',report),('state.json',state),('lessons.json',lessons)]:
        if verify:
            assert get(d/file)==json.loads(packed(obj))
        else:
            put(s.dir/file,obj)
    if verify:
        put(s.dir/'match.json',dict(calls=audit.total,states=len(state),prefixes=len(lessons),
             match=True,seal=digest((d/'seal.json').read_bytes())))
