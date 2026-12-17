"""Select interventions in CCL, then evaluate committed rules without updating them."""
from importlib.util import spec_from_file_location,module_from_spec
from itertools import permutations,chain
from launch import earlier,BASE
from preflight import parents
from run import require,put,get,append
spec=spec_from_file_location('challenge_actions',BASE.parents[2]/'experiments/challenge/trial.py')
bridge=module_from_spec(spec)
spec.loader.exec_module(bridge)
read=earlier('trial').read

def frame(s,w,key,case,history):
    tape=[(r['m'],r['value']) for r in history]
    cid,raw=s.call('locate',w+'/'+key,case['a']+case['b']+[len(tape),*chain.from_iterable(tape)])
    require(len(raw)==45,'wire')
    return dict(call=cid,mask=raw[0],phase=raw[1],x=raw[2:5],facts=raw[5:13],minimum=raw[13:21],
                single=raw[21:29],up=raw[29:37],rescue=raw[37:])

def episode(s,i,r):
    w='p'+str(i)
    book=[]
    spent=set()
    for t in range(1,8):
        plan=frame(s,w,'step'+str(t),r,book)
        k=plan['mask']
        if not k:
            break
        x=plan['x']
        require(t<=6 and 1<=k<=6 and not any(old['m']==k for old in book) and
                all(x[j]==r['b' if k & (1<<j) else 'a'][j] for j in range(3)),'scope')
        result=[]
        def act():
            result.extend(bridge.action(r['task'],x))
            return result[0]
        reply=read(s,w,'teach',t,int.from_bytes(bytes(x),'big'),act,spent)
        record=dict(m=k,plan=plan,raw=result,value=reply['value'],root=reply['key'])
        append(s.dir/'changes.jsonl',dict(case=i,version=t,entry=record))
        book.append(record)
    require(len(book)==6 and plan['phase']==4,'unfinished')
    path=s.dir/(w+'.json')
    put(path,dict(task=r,book=book,final=plan))
    # Each withdrawal is a separate branch. Rebuild with the remaining roots only.
    snapshot=get(path)
    for item in book:
        keep=[e for e in snapshot['book'] if e['root']!=item['root']]
        state=frame(s,w,'revoke'+str(item['m']),r,keep)
        require(state['facts'][item['m']]==-1,'stale')
        append(s.dir/'revisions.jsonl',dict(case=i,withdraw=item['root'],state=state))
    restored=frame(s,w,'recover',r,snapshot['book'])
    require(dict(restored,call=plan['call'])==plan,'restore')
    append(s.dir/'revisions.jsonl',dict(case=i,restore=restored))

def follow(s,task,cases,stimuli,past):
    results={}
    def execute(x):
        if x not in results:
            raw=bridge.action(task,x)
            results[x]=(raw[0],raw[1])
        return results[x][0]
    backgrounds=sorted({p for orig in stimuli for p in permutations(orig) if execute(p)})
    for r in cases:
        if r['task']!=task:
            continue
        for base in backgrounds:
            if any(z in (a,b) for z,a,b in zip(base,r['a'],r['b'])):
                continue
            for k in range(1,7):
                x=tuple(v if k & (1<<j) else base[j] for j,v in enumerate(r['b']))
                if x not in past:
                    execute(x)
    put(s.dir/(task+'.json'),[[*k,*val] for k,val in sorted(results.items())])

def play(s,dev):
    pairs,stimuli,observed=parents()
    if dev:
        pairs=[dict(task='relay',a=[1,3,5],b=[8,6,2]),
               dict(task='relay',a=[2,4,6],b=[5,3,7])]
    put(s.dir/'cases.json',pairs)
    for i,r in enumerate(pairs):
        episode(s,i,r)
    if not dev:
        for task in sorted({r['task'] for r in pairs}):
            s.guard()
            follow(s,task,pairs,stimuli,observed[task])
