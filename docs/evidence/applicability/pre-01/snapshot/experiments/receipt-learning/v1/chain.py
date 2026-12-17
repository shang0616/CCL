"""One request, one capability, one committed read. No learner-side environment access."""
from time import perf_counter
from run import append, digest, packed, get, put, rows, require
from world import World, tape

POLICIES = ('conditional','global','empty','wrong')
SCHEMA = 'receipts/1'

def sha(x):
    return digest(packed(x))

def choose(s, key, req, history, mode=0, role='choice'):
    shown = [] if mode==2 else history
    frame = [req['c'],req['mask'],mode,len(shown)]
    for event in shown:
        r = event['receipt']
        frame.extend([event['kind'],event['id'],event['c'],event['arm'],
                      event['t']-r['v'] if r else 0])
    num, result = s.call(role,key,frame)
    require(len(result)>=11 and result[-11]==100,'bad table')
    return dict(call=num,refs=result[:-11],cells=result[-10:-2],margin=result[-2],arm=result[-1])

def request(world,branch,p):
    return dict(world=world,branch=branch,item=p['item'],t=p['t'],version=p['t'],
                order=p['order'],c=p['c'],mask=p['mask'],action='read')

def commit(grant,proposal,spent):
    arm = proposal.get('arm')
    if type(arm)!=int or arm not in (0,1) or proposal!=dict(grant,arm=arm):
        return None
    if grant['action']!='read' or grant['t']!=grant['version'] or not grant['mask'] & (1<<arm):
        return None
    nonce = (grant['world'],grant['branch'],grant['t'])
    if nonce in spent:
        return None
    spent.add(nonce)
    return dict(proposal,fee=1,seal=sha(proposal))

def bind(ticket,req,receipt):
    arm = ticket['arm']
    require(ticket==dict(req,arm=arm,fee=1,seal=sha(dict(req,arm=arm))) and
            arm in (0,1) and req['mask'] & (1<<arm) and req['t']==req['version'],'ticket binding')
    if receipt is not None:
        require(receipt['item']==req['item'] and 0<=req['t']-receipt['v']<=1 and
                receipt['root']==str(req['item'])+'@'+str(receipt['v']),'root binding')

def evidence(s,key,req,ticket,r,withdraw=False):
    bind(ticket,req,r)
    facts = []
    if r and r['valid'] is True and type(r['value'])==int and r['value'] in (0,1):
        clock = 5+r['v']-req['t']
        facts.append(dict(kind=1,slot=1,version=1,source=1+ticket['arm'],world=1,
                          begin=clock,end=clock,prop=5,sign=2*r['value']-1,a=0,b=0))
        if withdraw:
            facts.append(dict(kind=10,slot=1,version=1,source=0,world=0,
                              begin=0,end=0,prop=0,sign=0,a=0,b=0))
    num,card = s.call('e1',key,facts)
    license = card['answer'][-1]
    answer = {0:None,1:1,2:0}[license]
    root = r['root'] if card['nodes'] and license else None
    src = 'AB'[ticket['arm']]
    if root:
        phrase = ('有货' if answer else '无货')+f'，依据 {src} 的当期盘点 {root}。'
    else:
        reason = ('未取得回执' if r is None else '依据已撤回' if withdraw else
                  '回执无效' if not facts else '只收到旧盘点 '+r['root'])
        phrase = f'未知，{src} {reason}。'
    text = f"第 {req['t']} 期，物品 {req['item']} "+phrase
    return dict(call=num,answer=answer,root=root,text=text,frame=card['frame'],
                binding=sha([req,ticket,r,withdraw,card['frame']]))

def observe(s,key,req,arm,spent,reader):
    ticket = commit(req,dict(req,arm=arm),spent)
    require(ticket is not None,'read refused')
    append(s.dir/'commits.jsonl',dict(key=key,ticket=ticket))
    raw = reader(arm,req['item'])
    e = evidence(s,key,req,ticket,raw)
    kind = 2 if raw is None else 1 if raw['valid'] and raw['value'] in (0,1) else 3
    event = dict(kind=kind,id=req['t'],c=req['c'],arm=arm,t=req['t'],receipt=raw,ticket=ticket)
    return event,e

def persist(path,head,event):
    st = perf_counter()
    data = dict(schema=SCHEMA,parent=head,event=event)
    append(path,data)
    return sha(data),path.stat().st_size,perf_counter()-st

def restore(path,expected,w):
    start = perf_counter()
    head = sha([SCHEMA,w])
    history = []
    for i,d in enumerate(rows(path),1):
        require(d['parent']==head and d['schema']==SCHEMA,'broken chain')
        event = d['event']
        token = event['ticket']
        require(token['world']==w and token['branch']=='teach' and event['id']==i and
                event['arm']==token['arm'] and event['t']==token['t']==i,'event binding')
        history.append(event)
        head = sha(d)
    require(head==expected and len(history)==16,'wrong checkpoint')
    return history,perf_counter()-start

def run(s):
    dev = s.dir.name.startswith('dev-')
    teaching = s.phase=='teach'
    if not teaching:
        done = rows(s.dir/'phases.jsonl')[-1]
        require(done['phase']=='teach' and done['exit']==0,'session still live')
        cp = get(s.dir/'checkpoint.json')
    else:
        cp = {}
    spent = set()
    for pair in range(1 if dev else 6):
        for side in range(2):
            w = f'w{pair}{side}'
            ledger = s.dir/(w+'.jsonl')
            env_file = s.dir/(w+'.json')
            if teaching:
                data = tape(pair,side,dev)
                put(env_file,data)
                history = []
                head = sha([SCHEMA,w])
            else:
                data = get(env_file)
                require(sha(data)==cp[w]['env'],'clock identity')
                head = cp[w]['head']
                history,io = restore(ledger,head,w)
            world = World(data)
            if not teaching:
                start = perf_counter()
                for _ in range(16):
                    world.step()
                append(s.dir/'loads.jsonl',dict(world=w,head=head,read_s=io,
                       clock_s=perf_counter()-start,bytes=ledger.stat().st_size))
            for _ in range(16 if teaching else (2 if dev else 8)):
                p = world.step()
                for branch in (['teach'] if teaching else POLICIES):
                    key = f"{w}/{p['t']}/{branch}"
                    req = request(w,branch,p)
                    record = dict(key=key,request=req,parent=head)
                    if teaching:
                        arm = p['lesson']
                    else:
                        choice = choose(s,key,req,history,POLICIES.index(branch))
                        record['choice'] = choice
                        arm = choice['arm']
                    event,proof = observe(s,key,req,arm,spent,world.read)
                    record.update(event=event,proof=proof)
                    if teaching:
                        history.append(event)
                        head,length,io = persist(ledger,head,event)
                        record.update(head=head,bytes=length,write_s=io,
                                      update=choose(s,key,req,history,role='update'))
                    append(s.dir/(s.phase+'.jsonl'),record)
            if teaching:
                cp[w] = dict(head=head,env=sha(data))
            else:
                require(history==restore(ledger,head,w)[0],'evaluation changed experience')
    if teaching:
        put(s.dir/'checkpoint.json',cp)
