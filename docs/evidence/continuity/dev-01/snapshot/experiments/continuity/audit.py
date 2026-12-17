"""Independent replay from wire, evidence roots and printed transactions. No simulator import."""
from collections import defaultdict,Counter
import re
from launch import earlier
from run import rows,require,put,get,digest,append
from chain import sha
from oracle import expected,decode,Fact
wire=earlier('audit')
MODES='live word version source shift latest majority wrong frozen clear empty noProbe'.split()
PHASES='cold single gap stable version blind alarm request probe repair transfer'.split()
WHEN=[0,1,2,3,4,5,5,6,6,7,8]
COUNTS=[0,6,12,17,19,19,20,20,21,21,21]
SIZES=[2,2,5,9,4,2,3,3,2,4,10]
TRUTH=['001101011','010101101','011000111']  # ninth is the explicit opposite of the first
X=[1,5,2]
Y=[6,2,5]

def unpack(label):
    m=re.fullmatch(r'站([01]) 版([12]) (日|夜)班 人([0-9]+) (岚交|汀递) 人([0-9]+) ([1-9])张',label)
    s,v,c,a,w,b,q=m.groups()
    return [int(w=='汀递'),int(v),int(s),int(c=='夜'),int(a),int(b),int(q)]

def cell(z):
    return 8*(z[1]-1)+4*z[0]+2*z[2]+z[3]

def truth(j,i,t):
    return int(TRUTH[j//4][i]) ^ (j//2%2) ^ int(t>=5 and j%2==0 and i==X[j//4])

def history(frame,active,mode):
    table=defaultdict(list)
    for idx,(v,small) in enumerate(frame,1):
        if idx not in active or mode=='empty' or mode=='noProbe' and idx==21:
            continue
        if mode=='frozen' and idx>19:
            continue
        a,b=v[4:6]
        winner=sorted([a,b])[1-small]
        table[cell(v)].append((idx,[a,b].index(winner)))
    return table

def resolve(tab,i,mode):
    if mode=='clear' and any(len(t)>1 and t[-2][1]!=t[-1][1] for t in tab.values()):
        return None
    if mode in ('word','version','source','shift'):
        mask=dict(word=4,version=12,source=14,shift=13)[mode]
        tabkeys=[k for k in tab if (k&mask)==(i&mask)]
        return max((r for k in tabkeys for r in tab[k]),default=(0,None))[1]
    z=tab.get(i if mode!='wrong' else i^2,[])
    if mode in ('live','clear','noProbe'):
        if len(z)<2 or len(set(y for _,y in z[-2:]))>1:
            return None
    if mode=='majority':
        vote=sum(2*y-1 for _,y in z)
        return int(vote>0) if vote else None
    return z[-1][1] if z else None

def solve(pair,roles,who):
    if None in roles:
        return None
    flow=[z[-1] if z[4+y]==who else -z[-1] for z,y in zip(pair,roles)]
    return [sum(flow),int(flow[0]>0>flow[1])]

def result(real,pred):
    return 'hold' if pred is None else 'ok' if real==pred else 'bad'

def score(c,fee):
    right,err,hold=(c[v] for v in ('ok','bad','hold'))
    return [right,err,hold,right-3*err-fee]

def closures(d,calls,b):
    withdrawals=rows(d/'withdrawals.jsonl')
    recs={r['key']:r for r in rows(d/'receipts.jsonl')}
    ledger,tokens=wire.facts(d,calls)
    revoked=set()
    for evt in withdrawals:
        key=evt['key']
        req=tokens[key]
        kind,name,v,lines,h=calls.pop(evt['call'])
        raw=recs[key]['raw']
        facts=[1,1,1,1,1,5,5,5,2*raw['value']-1,0,0,10,1,1]+[0]*8
        require(kind=='e1' and name==key+'/withdraw' and v==[2,1,5,5,16,0,0,0]+facts,'revoked wire')
        require(key not in revoked and decode(lines)==expected({'query':v[1:8]},
            [vars(Fact(*facts[k:k+11])) for k in (0,11)]) and
            evt['binding']==sha([req['request'],req['ticket'],raw,True,h]),'revoked root')
        revoked.add(key)
    require(revoked=={f'b{j}/teach/{k}' for j in range(b) for k in ([1,20] if j%2 else [1])},'scope')
    require(len(ledger)==b*21 and len(tokens)==b*22,'read coverage')
    return ledger,tokens

def review(d,out,dev):
    b=1 if dev else 12
    calls=wire.wires(d)
    ledger,tokens=closures(d,calls,b)
    sessions=rows(d/'sessions.jsonl')
    require(len(sessions)==9,'sessions')
    prev='empty'
    states=[]
    for n,row in enumerate(sessions):
        p=d/f'state-{n}.json'
        state=get(p)
        require(n==row['index']==state['n'] and prev==state['parent']==row['parent']
                and row['exit']==0 and row['sha']==digest(p.read_bytes()) and
                state['schema']=='book/1' and len(state['books'])==b,'restore')
        states.append(state['books'])
        prev=row['sha']
    plans=rows(d/'plans.jsonl')
    book={a['key']:a for a in plans}
    require(len(plans)==len(book)==len(PHASES)*b,'plan coverage')
    sequence=[]
    for n in range(9):
        for j in range(b):
            w=f'b{j}/'
            if n==7:
                sequence.append(w+'teach/1/withdraw')
                if j%2:
                    sequence.append(w+'teach/20/withdraw')
            for phase in [a for a,t in zip(PHASES,WHEN) if n==t]:
                if phase=='transfer':
                    sequence.append(w+phase+'/empty')
                sequence.append(w+phase)
                if phase=='request':
                    sequence.append(w+'probe/21')
                for k in dict(cold=range(1,7),single=range(7,13),gap=range(13,18),
                              stable=[18,19],blind=[20]).get(phase,[]):
                    sequence.append(w+'teach/'+str(k))
    require(sequence==[r['key'] for r in rows(d/'attempts.jsonl')],'chronology')
    total=defaultdict(Counter)
    seen=defaultdict(set)
    for j in range(b):
        w='b'+str(j)
        f=j//4
        x,y=X[f],Y[f]
        full=states[-1][j]['events']
        encoded=[]
        sequence=[0,5,2,4,1,6,6,1,4,2,5,0,3,7,0,7,3,8,8,x,x]
        for t,((text,small),slot) in enumerate(zip(full,sequence),1):
            v=unpack(text)
            role=truth(j,slot,5 if t>=20 else 0)^int(t==20 and j%2)
            branch='teach' if t<=20 else 'probe'
            require(v[-1]==1 and v[4]!=v[5] and all(t*10<=a<t*10+10 for a in v[4:6])
                    and slot==cell(v) and small==int(v[4+role]==min(v[4:6])) and
                    ledger[f'{w}/{branch}/{t}']==[t,100*t+slot,small],'observation')
            encoded.append((v,small))
        denied=tokens[w+'/denied/21']
        require(len(full)==21 and not denied['ticket'] and denied['request']['item']==2100+x,'denied')
        withdrawn=[1,20] if j%2 else [1]
        for n,(limit,offset) in enumerate(zip([6,12,17,19,19,20,21,21,21],[2,4,9,18,22,27,32,36,46])):
            require(states[n][j]==dict(events=full[:limit],cursor=offset,off=withdrawn if n>=7 else []),
                    'state path')
        cursor=0
        for stage,n,limit,count in zip(PHASES,WHEN,COUNTS,SIZES):
            key=w+'/'+stage
            plan=book[key]
            off=withdrawn if n>=7 else []
            require(plan['visible']==limit and plan['inactive']==off and plan['phase']==n and
                    len(plan['targets'])==count,'information time')
            visible=encoded[:limit]
            active=set(range(1,limit+1))-set(off)
            tables={m:history(visible,active,m) for m in MODES}
            h=[z for i,(v,small) in enumerate(visible,1) for z in v+[small,int(i in active)]]
            frames=[]
            output=[]
            propose=0
            actual=[]
            for pos,(a,c,who) in enumerate(plan['targets']):
                pair=[unpack(a),unpack(c)]
                u,v=pair
                links=tuple(map(cell,pair))
                actual.append(links)
                require(set(u[4:6])&set(v[4:6])=={who} and u[-1]!=v[-1] and
                        all(10000+10*cursor<=id<10010+10*cursor for r in pair for id in r[4:6])
                        and len(set(u[4:6]+v[4:6]))==3,'target binding')
                cursor+=1
                frames+=u+v+[who]
                truth_roles=[truth(j,i,n) for i in links]
                correct=solve(pair,truth_roles,who)
                for step,i in enumerate(links):
                    z=tables['live'][i]
                    role=resolve(tables['live'],i,'live')
                    status=role if role!=None else -min(len(z)+1,3)
                    roots=([0,0]+[k for k,_ in z])[-2:]
                    output+=roots+[status]
                    if status==-3 and not propose:
                        propose=pos*2+step+1
                pred={}
                for m in MODES:
                    directions=[resolve(tables[m],i,m) for i in links]
                    pred[m]=solve(pair,directions,who)
                    r=result(correct,pred[m])
                    for group in ('all',stage,'family'+str(f),w,'error' if j%2 else 'drift'):
                        total[group,m][r]+=1
                    if stage=='transfer':
                        group='repeat' if links in seen[j] else 'novel'
                        total[group,m][r]+=1
                    if stage in ('alarm','request','probe','repair','transfer'):
                        total['local' if x in links else 'other',m][r]+=1
                if stage!='transfer':
                    seen[j].add(links)
                output+=pred['live'] or [-99,-1]
                append(out/'outcomes.jsonl',dict(key=key,index=pos,slots=links,
                    truth=correct,roles=truth_roles,predictions=pred))
            schedule=[[(0,4),(1,5)],[(2,4),(6,1)],[(0,5),(4,2),(3,0),(1,7),(3,7)],
                      [(i,(i+3)%8) for i in range(8)]+[(8,4)],[(8,4),(0,4),(0,8),(x,y)],
                      [(x,0),(y,4)],[(0,x),(x,y),(4,0)],[(x,8),(4,x),(y,0)],[(x,0),(0,4)],
                      [(x,7),(0,4),(8,3),(y,0)],[(i,(i+5)%8) for i in range(8)]+[(8,x),(x,3)]]
            require(actual==schedule[PHASES.index(stage)],'schedule')
            if stage in ('alarm','request'):
                require(propose and sum((list(z) for z in actual),[])[propose-1]==x,'proposal')
            if stage=='transfer':
                kind,name,v,lines,_=calls.pop(plan['call']-1)
                require((kind,name,v,list(map(int,lines)))==('learn',key+'/empty',[0,count]+frames,
                        [0,0,-1,0,0,-1,-99,-1]*count+[0]),'real erased history')
            kind,name,v,lines,_=calls.pop(plan['call'])
            require(kind=='learn' and name==key and v==[limit,count]+h+frames and
                    list(map(int,lines))==plan['output']==output+[propose],'learning, references or output')
            if j%2 and PHASES.index(stage)<=7:
                twin=book['b'+str(j-1)+'/'+stage]
                require(twin['targets']==plan['targets'] and twin['output']==plan['output']
                        and full[:limit]==states[-1][j-1]['events'][:limit],'matched prefix')
            if j%4>=2:
                twin=book['b'+str(j-2)+'/'+stage]
                require(twin['targets']==plan['targets'] and all(
                    a==b0 and r!=s for (a,r),(b0,s) in zip(full,states[-1][j-2]['events'])),'mirror')
    require(not calls,'unattributed')
    scores={}
    for (g,m),counts in total.items():
        lines=sum(counts.values())
        fee=(20 if m=='noProbe' else 22)*(lines//46) if g in ('all','drift','error') or g.startswith('family') or (g.startswith('b') and g[1:].isdigit()) else 0
        scores.setdefault(g,{})[m]=score(counts,fee)
    best=max((m for m in MODES if m not in ('live','noProbe')),key=lambda m:scores['all'][m][-1])
    def gap(m,g):
        return scores[g]['live'][-1]-scores[g][m][-1]
    families=['family'+str(i) for i in range(1 if dev else 3)]
    def gain(m):
        return min(gap(m,g) for g in families)>0 and gap(m,'all')>=.1*b*46
    put(out/'score.json',dict(order=['complete','wrong','hold','full_line_net_or_slice_gross'],
        scores=scores,simple=best,use=all(gain(m) for m in ('empty','version','wrong')),
        replace=gain(best),probe=all(gap('noProbe',g)>0 for g in families),
        reads=len(ledger),declined=b,withdrawals=b+b//2,restarted=8))
