"""Serial worker. The only cognitive inputs are the bound integer frames below."""
import sys,os,time
from pathlib import Path
from launch import lab,earlier
from run import digest,append,put,get,require,rows
from chain import evidence
from environment import STREAMS,WORDS,direction,natural,changed,goals,STAGES,observation,field

read=earlier('trial').read

def parse(text):
    src,v,c,l,w,r,n=text.split()
    return [WORDS.index(w),int(v[1:]),int(src[1:]),['日班','夜班'].index(c),int(l[1:]),int(r[1:]),int(n[:-1])]

def decide(s,key,events,off,targets):
    data=[len(events),len(targets)]
    for k,(text,y) in enumerate(events,1):
        data.extend([*parse(text),y,int(k not in off)])
    for a,b,who in targets:
        data.extend([*parse(a),*parse(b),who])
    k,v=s.call('learn',key,data)
    require(len(v)==8*len(targets)+1 and 0<=v[-1]<=2*len(targets),'decision')
    return k,v

def observe(s,name,world,n,events,slot,branch,spent):
    t=len(events)+1
    text,a,b=observation(world[0],slot,t)
    def lower():
        right=direction(world,slot,n) ^ int(n==5 and world[2])
        return int((b if right else a)==min(a,b))
    rec=read(s,name,branch,t,t*100+slot,lower,spent,branch!='denied')
    if rec:
        events.append([text,rec['value']])

def revoke(s,name,history,off,root):
    key=f'{name}/teach/{root}'
    grant,record=history[key]
    req,ticket=grant['request'],grant['ticket']
    out=evidence(s,key+'/withdraw',req,ticket,record['raw'],True)
    require(out['answer'] is None and root not in off,'withdrawal')
    off.append(root)
    append(s.dir/'withdrawals.jsonl',dict(key=key,call=out['call'],binding=out['binding']))

def resume(d,n,dev,prev):
    s=lab.Session(d,'session'+str(n))
    start=time.perf_counter()
    worlds=STREAMS[:1] if dev else STREAMS
    if n:
        path=d/f'state-{n-1}.json'
        require(digest(path.read_bytes())==prev,'checkpoint')
        old=get(path)
        require(old['n']==n-1 and old['schema']=='book/1','restore')
        books=old['books']
    else:
        require(prev=='empty','origin')
        books=[dict(events=[],off=[],cursor=0) for w in worlds]
    elapsed=time.perf_counter()-start
    if n==7:
        grants={r['key']:r for r in rows(d/'permissions.jsonl')}
        history={r['key']:(grants[r['key']],r) for r in rows(d/'receipts.jsonl')}
    for j,world in enumerate(worlds):
        name='b'+str(j)
        f,_,slip=world
        state=books[j]
        events,off=state['events'],state['off']
        spent=set()
        if n==7:
            revoke(s,name,history,off,1)
            if slip:
                revoke(s,name,history,off,20)
        for stage in STAGES[n]:
            targets=goals(f,stage,state['cursor'])
            state['cursor']+=len(targets)
            key=name+'/'+stage
            if stage=='transfer':
                decide(s,key+'/empty',[],[],targets)
            call,result=decide(s,key,events,off,targets)
            ask=result[-1]
            append(d/'plans.jsonl',dict(key=key,phase=n,targets=targets,call=call,
                output=result,visible=len(events),inactive=off.copy()))
            if stage in ('alarm','request') and ask:
                a,b=divmod(ask-1,2)
                slot=[field(z) for z in range(9)].index(tuple(parse(targets[a][b])[:4]))
                observe(s,name,world,n,events,slot,'denied' if n==5 else 'probe',spent)
            if stage==STAGES[n][0]:
                for slot in natural(f,n):
                    observe(s,name,world,n,events,slot,'teach',spent)
    put(d/f'state-{n}.json',dict(schema='book/1',n=n,pid=os.getpid(),parent=prev,
                                  load_seconds=elapsed,books=books))

if __name__=='__main__':
    resume(Path(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4])
