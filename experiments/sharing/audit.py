"""Independent table, policy, raw frame and evidence audit. Does not import trial."""
from collections import Counter
from fractions import Fraction
from run import put,get,rows,require
from launch import earlier
from inputs import old,fresh,KINDS,donor,sample
from preflight import cv,vote
wire=earlier('audit')
METHODS='direct local all domain hand exact selected live wrong spill'.split()

def extract(data,k,i):
    # Alternate closure and physical-line implementation for both domains.
    if k=='graph':
        g=get(data.GRAPH)['worlds'][i]
        n=g['nodes']
        edges=set(map(tuple,g['edges']))
        deg=Counter(a for a,b in edges)
        hub=max(range(n),key=lambda a:deg[a])
        def closure(rel):
            for z in range(n):
                rel=rel|{(a,b) for a,m in rel if m==z for s,b in rel if s==z}
            return rel
        live=closure(edges)
        shift=closure({e for e in edges if e[0]!=hub})
        for a in range(n):
            for b in range(n):
                if a==b:
                    continue
                pair=(a,b)
                adj=pair in edges
                short=adj or any((a,j) in edges and (j,b) in edges for j in range(n))
                possible=deg[a]>0 and b in {v for u,v in edges}
                c=0 if not possible else 1 if short else 2
                yield a*n+b,[c,adj+2*short+4*possible+8*(deg[a]>=2),int(pair in live),int(pair in shift)]
    else:
        raw=data.sources()[1+i].read_text(encoding='utf-8-sig').splitlines()
        active=[(j,len(s[:len(s)-len(s.lstrip())].expandtabs()),s.strip())
                for j,s in enumerate(raw,1) if s.strip()]
        for (j,a,v),(_,b,_) in zip(active,active[1:]):
            stop=any(v.find(t)==0 for t in ('return','raise','break','continue'))
            open_line=v[-1] in ':([{'
            ctx=0 if not a or open_line else 1 if stop or v[-1] in ')]}' else 2
            yield j,[ctx,(a>=8)+2*stop+4*(a>0 and not open_line)+8*(a>=4),int(a>b),int(a>b)]

def archived(k):
    groups=[]
    roots=[]
    for i in range(8):
        saved=get(donor(k,i))
        keys=[r[0] for r in saved['fit']+saved['exam']+[saved['normal']]]
        table=dict(extract(old,k,i))
        groups.append([table[key][:3] for key in keys])
        roots.extend([f'{k}/{i}/{key}' for key in keys[8:]])
    return groups,roots

def matched(h,m,h2,bank,extra,events,q):
    # Rebuild the exact support sets, use rational weights and expected utilities.
    seen={}
    for root,*item in events:
        if root in seen and seen[root]!=item:
            return [[900]]
        seen[root]=item
    def label(rows,rule):
        return [(c,v,int(vote(v,rule)==y)) for c,v,y in rows]
    remote=label(bank,h)
    other=label(extra,h2)
    local=label(seen.values(),h)
    ans=[]
    for g,x,L in q:
        pred=vote(x,h)
        def same(r):
            return ((r[1]^x)&m)==0
        R=list(filter(same,remote))
        T=list(filter(same,local))
        def counts(items):
            a=sum(r[2] for r in items)
            return a,len(items)-a
        a,b=counts(R)
        p,n=counts(T)
        def scale(t):
            u,v=counts(t)
            return 2-min(2,max(0,((a>b)-(a<b))*(v-u)))
        def action(A,B=(),w=2):
            hits,miss=counts(A)
            more,bad=counts(B)
            pos=1+more+Fraction(w*hits,2)
            neg=1+bad+Fraction(w*miss,2)
            prob=pos/(pos+neg)
            return pred if (4+L)*prob>L else -1
        whole=remote+local
        ans.append([pred,a,b,p,n,scale(T),pred,action(T),action(whole+other),action(whole),
                    action([r for r in whole if r[0]==g]),action([r for r in whole if r[1]==x]),
                    action(R+T),action(R,T,scale(T)),action([r for r in remote if (r[1]^x)&m==m]+T),
                    action(R,local,scale(local))])
    return ans

def payoff(ans,y,cost):
    return 0 if ans<0 else 4 if ans==y else -cost

def measure(answers,truth,costs,fee):
    totals={}
    for j,k in enumerate(METHODS,6):
        v=[payoff(r[j],y,c) for r,y,c in zip(answers,truth,costs)]
        totals[k]=[v.count(4),sum(a<0 for a in v),v.count(0),sum(v)-fee]
    return totals

def aggregate(entries):
    def total(records):
        return {name:list(map(sum,zip(*(t[name] for t in records)))) for name in METHODS}
    def compare(a,b):
        v=[entry[a][-1]-entry[b][-1] for entry in entries.values()]
        return [sum(v),sum(x>0 for x in v),v.count(0),sum(x<0 for x in v),
                *[sum(x for x,k in zip(v,entries) if k.startswith(t)) for t in KINDS]]
    by={k:total([v for w,v in entries.items() if w.startswith(k)])
        for k in KINDS if any(w.startswith(k) for w in entries)}
    return dict(total=total(entries.values()),by=by,per_source=entries,
                pairs={a:{b:compare(a,b) for b in METHODS} for a in ('selected','live')})

def review(d,out,dev):
    calls=wire.wires(d)
    n=len(calls)
    ledger,tokens=wire.facts(d,calls)
    require(tokens.pop('guard/denied/1')['ticket'] is None,'denial')
    cutoff=min(r['call'] for r in rows(d/'receipts.jsonl'))
    def expect(num,key,role,data,want):
        tag,w,frame,lines,_=calls.pop(num)
        require((tag,w)==(role,key) and frame==data,'input or leakage '+key)
        require(list(map(int,lines))==want,'policy discrepancy '+key)
    bank={}
    roots={}
    models={}
    learn={}
    for k in KINDS:
        groups,roots[k]=archived(k)
        bank[k]=[r for g in groups for r in g[8:]]
        payload=[z for g in groups for r in g for z in r]
        t=learn[k]=cv(groups)
        for i,f in enumerate(t['folds']):
            expect(min(calls),k+'/'+str(i),'fold',[0,i]+payload,[f['rule']]+f['scores'])
        expect(min(calls),k,'fit',[1,0]+payload+[a for f in t['folds'] for a in f['scores']],
               [t['rule'],*t['scores'],t['mask']])
        models[k]=[t['rule'],t['mask']]
    require(models==get(d/'model.json'),'committed model')
    log=rows(d/'plans.jsonl')
    plans={p['key']:p for p in log}
    require(len(plans)==len(log),'unique decisions')
    def validate(key,h,m,h2,B,O,T,Q):
        item=plans.pop(key)
        expected=matched(h,m,h2,B,O,T,Q)
        flat=lambda v:[x for r in v for x in r]
        expect(item['call'],key,'plan',[2,h,m,h2,len(O),len(T)]+flat(B+O+T+Q),flat(expected))
        require(item['rows']==expected,'output copy')
        return item['rows']
    scores={k:{} for k in ['cold','warm','shift','shift_cold']}
    info={k:Counter() for k in ['warm','shift']}
    support={}
    cases=[]
    for k in KINDS:
        h,m=models[k]
        other=KINDS[1-KINDS.index(k)]
        for i in range(1 if dev else 8):
            name=f'{k}-{i}'
            c=get(d/(name+'.json'))
            raw=dict(extract(old if dev else fresh,k,i))
            require(c==sample(k,i,dev) and all(raw[r]==v for r,*v in c['rows']),'case identity')
            refs=[r[0] for r in c['rows']]
            require(len(set(refs))==16 and sorted(c['loss'])==[1,1,1,3,3,3,4,4,4,12,12,12],'disjoint')
            if k=='text':
                idx=sorted(list(raw).index(r) for r in refs)
                require(min(b-a for a,b in zip(idx,idx[1:]))>=2,'line reuse')
            goals=c['rows'][4:]
            Q=[[r[1],r[2],cost] for r,cost in zip(goals,c['loss'])]
            def plan(w,tag,local):
                key=w+'/'+tag
                if not local:
                    require(plans[key]['call']<cutoff,'cold after feedback')
                return validate(key,h,m,models[other][0],bank[k],[] if tag=='omit' else bank[other],local,Q)
            cold=plan(name,'cold',[])
            omit=plan(name,'omit',[])
            require(all(a[:8]+a[9:]==b[:8]+b[9:] and b[8]==b[9] for a,b in zip(cold,omit)),'irrelevant')
            scores['cold'][name]=measure(cold,[r[3] for r in goals],c['loss'],0)
            support[name]=[[rid for rid,r in zip(roots[k],bank[k]) if not (r[1]^x)&m] for _,x,_ in Q]
            for changed in range(1+(k=='graph')):
                w=name+('-shift' if changed else '')
                branch='shift' if changed else 'warm'
                count=info[branch]
                values=[r[3+changed] for r in goals]
                if changed:
                    scores['shift_cold'][w]=measure(cold,values,c['loss'],0)
                local=[]
                for j,r in enumerate(c['rows'][:4],1):
                    token=f'{w}/teach/{j}'
                    require(ledger.pop(token)==[j,j,r[3+changed]] and tokens.pop(token)['ticket'],'receipt')
                    local.append([j,r[1],r[2],r[3+changed]])
                one=plan(w,'first',local[:1])
                four=plan(w,'four',local)
                removed=plan(w,'remove',local[1:])
                require(four==plan(w,'recover',local),'restore')
                scores[branch][w]=measure(four,values,c['loss'],4)
                for j,(_,x,L) in enumerate(Q):
                    before,now,updated,cut=cold[j],one[j],four[j],removed[j]
                    related=(local[0][2]^x)&m==0
                    contrary=vote(local[0][2],h)!=local[0][3]
                    def delta(a,b):
                        return payoff(b,values[j],L)-payoff(a,values[j],L)
                    count['targets']+=1
                    count['foreign_key']+=not related
                    count['unrelated_changes']+=int(not related and before[13]!=now[13])
                    count['spill_changes']+=int(not related and before[15]!=now[15])
                    count['spill_harm']+=int(not related and delta(before[15],now[15])<0)
                    count['spill_gain']+=int(not related and delta(before[15],now[15])>0)
                    count['same_changes']+=int(related and before[13]!=now[13])
                    count['same_harm']+=int(related and delta(before[13],now[13])<0)
                    count['same_gain']+=int(related and delta(before[13],now[13])>0)
                    if contrary:
                        count['counter_' + ('same' if related else 'foreign')]+=1
                        count['counter_spill']+=int(not related and before[15]!=now[15])
                        count['counter_harm']+=int(related and delta(before[13],now[13])<0)
                        count['counter_gain']+=int(related and delta(before[13],now[13])>0)
                    if not related:
                        require(before[:6]==now[:6] and updated[:6]==cut[:6] and
                                before[13]==now[13] and updated[13]==cut[13],'propagation')
                    else:
                        require(sum(updated[3:5])-sum(cut[3:5])==1,'dependency')
                    count['remove_changes']+=int(updated[13]!=cut[13])
                    count['half']+=int(updated[5]==1)
                    count['off']+=int(updated[5]==0)
                    count['live_only']+=int(updated[12]!=updated[13])
                    count['live_gain']+=int(delta(updated[12],updated[13])>0)
                    count['live_harm']+=int(delta(updated[12],updated[13])<0)
                    count['changed_truth']+=int(values[j]!=goals[j][3])
                    cases.append(dict(w=w,j=j,key=x&m,root=goals[j][0],loss=L,truth=values[j],
                                      related=related,counter=contrary,first_key=local[0][2]&m,
                                      state=[r[:6]+r[12:] for r in (before,now,updated,cut)]))
    fixture={}
    for key,ids in dict(clean=[],one=[1],dup=[1,1],two=[1,2],backup=[1,2,3],
                        withdraw=[2,3],restore=[1,2,3],conflict=[1,-1]).items():
        fixture[key]=validate('fixture/'+key,0,1,0,[[0,n%2,0] for n in range(56)],[],
                              [[abs(r),0,0,int(r>0)] for r in ids],[[0,n%2,12] for n in range(12)])
    require(fixture['dup']==fixture['one'] and fixture['backup']==fixture['restore']
            and fixture['two']==fixture['withdraw'] and fixture['two'][0][13]==-1
            and fixture['two'][1][13]==0 and fixture['conflict']==[[900]],'fixture')
    require(not plans and not ledger and not tokens and not calls,'coverage')
    summary={k:aggregate(v) for k,v in scores.items()}
    def win(row):
        return row[0]>0 and row[1]>=9 and min(row[4:])>0
    decision={k:win(summary['cold']['pairs']['selected'][k]) for k in METHODS[:6]}
    decision['replace_live']=win(summary['warm']['pairs']['live']['selected']) and summary['shift']['pairs']['live']['selected'][0]>=0
    put(out/'score.json',dict(calls=n,reads=len(rows(d/'receipts.jsonl')),decisions=len(log),transfer=decision,
                              models=learn,results=summary,effects=info))
    put(out/'dependencies.json',dict(donors=support,targets=cases))
