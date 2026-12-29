"""Read-only verification from subprocess bytes. No runner or CCL parser imports."""
from base64 import b64decode
from collections import Counter, defaultdict
from itertools import permutations, combinations
from pathlib import Path
import json


def need(ok,*what):
    if not ok:
        raise ValueError(what)


def transform(x,a):
    return x[::-1] if a==6 else x[a:]+x[:a]


def truth(domain,x):
    return sorted(x)[-1] if domain==1 else int(1 in x)+2*int(-1 in x)


def observe(row,a=0):
    domain,model,*x = row
    y = transform(x,a)
    part = [y,y[:3],y[::2],y[1:],[min(7,max(0,t)) for t in y]][model]
    return truth(domain,part)


def reference(tasks,m):
    log = []
    last = None
    for j,row in enumerate(tasks,1):
        x = row[2:]
        moved = {a:{k for k,(u,v) in enumerate(zip(x,transform(x,a))) if u!=v} for a in range(1,7)}
        if m in (2,3):
            first = last if m==3 and last else max(moved,key=lambda a:len(moved[a]))
            second = max((a for a in moved if a!=first),key=lambda a:len(moved[a]-moved[first]))
            plan = [first,second]
        else:
            plan = {0:[1,2],1:[6,3],4:list(range(1,7)),5:[7]}[m]
        old = observe(row)
        conflict = False
        for a in plan:
            new = truth(row[0],x) if a==7 else observe(row,a)
            if old!=new:
                last = a
                conflict = True
            done = (conflict and m!=4) or a==plan[-1]
            decision = (1 if conflict else 3 if m==5 else 2) if done else 0
            log.append([j,a,old,new,decision])
            if done:
                break
    return log


def inspect(frame,log,limit):
    count = min(len(log),limit or len(log))
    done = int(count==len(log))
    body = [312,1,frame[2],0 if done else frame[3],*frame[4:],count,*sum(log[:count],[]),done]
    h = 0
    for v in body:
        h = (257*h+2+v)%1000000007
    return body+[h]


def decode(directory):
    seen = {}
    prev = b''
    for i,row in enumerate(map(json.loads,(directory/'calls.jsonl').read_bytes().splitlines())):
        key = row['key']
        inp,out,err = (b64decode(row[k],validate=True) for k in ('input','out','err'))
        arg = row['args']
        linked = arg[5].endswith('.out')
        need(arg[1:5]==['run','main.cclng','--no-project','--input'] and
             arg[5]==(f'{i-1}.out' if linked else f'{i}.in') and
             arg[6:]==['--steps','1500000']+(['--json'] if key.endswith('/stats') else []), key,'argv')
        need(row['seq']==i and key not in seen and row['code']==0,key)
        if linked:
            need(i and inp==prev,key,'nontransparent handoff')
        stats = {}
        if key.endswith('/stats'):
            doc = json.loads(out)
            stats = doc['stats']
            need(not err and doc['fault'] is None and stats['live_bytes']==stats['live_buffers']==0,key)
            words = list(map(int,doc['output']))
        else:
            need(b'live_buffers=0, live_bytes=0' in err,key)
            words = list(map(int,out.splitlines()))
        seen[key] = (list(map(int,inp.splitlines())),words,linked,len(out),row['ns'],stats)
        prev = out
    return seen


def verify(base):
    ledger = [json.loads(s) for s in (base/'usage.jsonl').read_bytes().splitlines()]
    runs = {u['stage'].split('-')[0]:u for u in ledger if u['passed']}
    pre = decode(base/runs['pre']['stage'])
    demo = pre['resume0'][0]
    dt = [demo[j:j+8] for j in range(5,len(demo),8)]
    for key,row in pre.items():
        if key in ('short','seal','version','relabel','kind'):
            need(row[1]==[900],key)
            continue
        mode = 4 if key=='all' else 3
        cap = int(key[-1])*2+2 if key.startswith('resume') else 0
        source = [311,1,mode,2 if cap else 0,*demo[4:]]
        need(row[1]==inspect(source,reference(dt,mode),cap),key)
    need(pre['repeat'][1]==pre['resume3'][1]==pre['continuous'][1],'replay')
    records = decode(base/runs['public']['stage'])
    totals = defaultdict(Counter)
    cost = defaultdict(Counter)
    ambiguity = Counter()
    shapes = [(1,[4]*5+[9]),(2,[1]*5+[-1]),(1,[2,11,3,6,4,5]),(2,[0,1,-1,0,1,0])]
    for j,(domain,x) in enumerate(shapes):
        tasks = [[domain,k,*transform(x,s)] for s in range(6) for k in range(5)]
        for i,row in enumerate(tasks):
            y = row[2:]
            true = truth(domain,y)
            original = observe(row)
            all_answers = {observe([domain,row[1],*t]) for t in permutations(y)}
            six = [observe(row,a)!=original for a in range(1,7)]
            pairs = sum(int(a or b) for a,b in combinations(six,2))
            ambiguity.update(tasks=1,base_wrong=int(original!=true),unstable=int(len(all_answers)>1),
                             hidden_wrong=int(all_answers=={original} and original!=true),
                             six=int(any(six)),random_pair_hits=pairs,
                             random_wrong_hits=pairs*int(original!=true))
        for order in (0,1):
            block = tasks[::1-2*order]
            first_choices = {}
            for method in range(6):
                key = f'{j}/{order}/{method}'
                frame = [311,1,method,0,30,*sum(block,[])]
                log = reference(block,method)
                final = inspect(frame,log,0)
                inp,out,linked,size,ns,_ = records.pop(key)
                need(not linked and inp==frame and out==final,key,'whole')
                if order==0:
                    pkt,result,linked,_,_,stats = records.pop(key+'/stats')
                    need(not linked and pkt==inp and result==out,key,'instrument')
                    c = cost[str(method)]
                    c.update(steps=stats['steps'],ns=ns,bytes=size)
                    c['peak_buffer']=max(c['peak_buffer'],stats['peak_bytes'])
                if method==3:
                    for pos,start in enumerate(range(0,len(log),13)):
                        part = f'{key}/part{pos}'
                        chunk,recovered,linked,n,t,_ = records.pop(part)
                        initial = [311,1,3,13,*frame[4:]]
                        need(linked==(pos>0) and (linked or chunk==initial) and
                             recovered==inspect(initial,log,start+13),part,'resume')
                        if order==0:
                            cost['3-sliced'].update(calls=1,ns=t,bytes=n)
                    need(recovered==out,key,'end')
                counts = totals[f'{domain}/{order}/{method}']
                for i,task in enumerate(block,1):
                    lines = [r for r in log if r[0]==i]
                    tag = lines[-1][-1]
                    original_wrong = lines[0][2]!=truth(domain,task[2:])
                    counts.update(jobs=1,probes=len(lines),flagged=int(tag==1),
                                  initial_wrong=int(original_wrong),
                                  flagged_wrong=int(tag==1 and original_wrong),
                                  flagged_original_ok=int(tag==1 and not original_wrong),
                                  unresolved=int(tag==2),direct_ok=int(tag==3))
                    if method==2:
                        first_choices[i]=lines[0][1]
                    if method==3:
                        counts['changed_first'] += lines[0][1]!=first_choices[i]
    need(not records,'unused',list(records))
    return dict(totals=totals,forward_costs=cost,opportunity=ambiguity,
                uniform_two_denominator=15,real_world_actions=0)


if __name__=='__main__':
    base = Path(__file__).resolve().parents[2]/'docs/evidence/relay'
    result = verify(base)
    need(result==json.loads((base/'audit-01/result.json').read_bytes()),'report')
    print(result['opportunity'])
