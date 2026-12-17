"""Live anonymous probes. Input actions precede all evaluator-side reads of the key."""
from itertools import product,chain
from secrets import randbelow
from run import require,put,append
from launch import earlier
from operations import perform,relay
from extra import offset
read=earlier('trial').read

def action(name,x):
    if name in ('offset','relay'):
        return perform(offset if name=='offset' else relay,x)
    try:
        return [1,list(map(ord,bytes(x).decode(name,'strict')))]
    except UnicodeDecodeError as exc:
        return [0,exc.start,exc.end,str(exc)]

def play(s,dev):
    names=['offset','relay'] if dev else ['iso8859_'+str(n) for n in range(1,17) if n!=12]
    for i,name in enumerate(names):
        prefix=[]
        for x in product(range(1,4),repeat=3):
            if set(x)==set(range(1,max(x)+1)):
                prefix.append([list(x),action(name,x)])
        put(s.dir/f'base{i}.json',dict(task=name,prefix=prefix))
        for mode in range(4):
            w=f'w{i}m{mode}'
            history=[]
            spent=set()
            trail=[]
            for t in range(7):
                seed=((123+i*7+t) if dev else 1+randbelow(2147483646)) if mode==2 else 1
                visible=[x+[r[0]] for x,r in prefix]+history
                frame=[mode,seed,t,*chain.from_iterable(visible)]
                cid,out=s.call('challenge',w+'/plan/'+str(t),frame)
                anchor,state,*x=out
                event=dict(world=w,t=t,call=cid,seed=seed,output=out)
                trail.append(event)
                if state in (0,3,4):
                    break
                require(t<6 and len(x)==3 and all(1<=v<=255 for v in x) and
                        ((state==1 and t<5) or (state==2 and history and history[-1][:3]==x)),'permission')
                ref=x[0]*65536+x[1]*256+x[2]
                def fetch():
                    event['raw']=action(name,x)
                    return event['raw'][0]
                reply=read(s,w,'teach',t+1,ref,fetch,spent)
                event.update(receipt=reply['key'],value=reply['value'])
                history.append(x+[reply['value']])
            require(state in (0,3,4),'no terminal')
            # Guard is local to this branch. Preserve the old witness even for a refuted equivalence class.
            hold=[prefix[anchor][0]] if state==3 else []
            append(s.dir/'paths.jsonl',dict(world=w,trail=trail,hold=hold))
