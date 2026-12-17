"""Independent Python state and truth tables, compared with every decision and legal read."""
from collections import Counter
from itertools import product
import re
from launch import earlier,BOOK
from run import rows,get,put,digest,require
from oracle import decode,expected,Fact
wire=earlier('audit')
ACTIONS='hold wait ask inspect left right return'.split()
METHODS=['learn','cell','fixed','last','reset','sentence']
SETS=[[0,1,2,4],[3,5,6,7],[3,1,6,0],[3,7,4,5]]
RULES=['01100110','01011010','00111100']
TRUTH_TABLES={sum(b*(2**p) for p,b in enumerate(bits)):
              [int((bits[3]+sum(bits[k]*a[k] for k in range(3)))%2)
               for a in [r[::-1] for r in product((0,1),repeat=3)]]
              for bits in product((0,1),repeat=4)}
def unpack(s,c):
    m=re.fullmatch(r'站([01]) 版1 人([0-9]+) (岚交|汀递) 人([0-9]+) 1张',s)
    loc,a,word,b=m.groups()
    return [int(word=='汀递'),int(loc),c,int(a),int(b)]

def side(z):
    return int(z[4]==sorted(z[3:5])[1-z[5]])

def decision(archive,z,m):
    w,s,c,l,r,reply,cap,intent,speaker=z
    matched=[(j,q) for j,q in enumerate(archive,1) if q[:2]==[w,s]]
    target=-1
    basis=ref=pool=0
    if reply!=-1:
        target,basis=side(z),4
    elif m=='last' and matched:
        target=side(matched[-1][1])
    elif m in ('learn','cell'):
        exact=[(j,side(q)) for j,q in matched if q[2]==c]
        old={side(q) for _,q in matched if q[2]==-1}
        examples={(q[2],side(q)) for _,q in matched if q[2]!=-1}
        if exact:
            ref,target=exact[-1]
            basis=2
        elif len(old)==1:
            target,basis=old.pop(),1
        elif m=='learn' and examples:
            eligible={k:v for k,v in TRUTH_TABLES.items() if all(v[i]==y for i,y in examples)}
            pool=sum(2**k for k in eligible)
            results={v[c] for v in eligible.values()}
            if len(results)==1:
                basis,target=3,results.pop()
    elif m=='sentence':
        for rec in archive:
            if rec[:5]==z[:5]:
                target=side(rec)
    if intent==2:
        options=[6]
    elif intent==1:
        options=([4+target] if target>=0 else [])+[1,2,3]
    else:
        options=[]
    a=next((a for a in options if cap & (1<<a)),0)
    return [target,basis,ref,pool,a]

def init_orders(g,owners):
    data=[]
    for i,c in enumerate(SETS[g]):
        src=int((g==2 and i==3) or (g==3 and i==3))
        word='岚交' if (g==2 and i==3 or g==3 and i>=2) else '汀递'
        a=1000+g*20+i*2
        l,r=(a+1,a) if i%2 else (a,a+1)
        data.append(dict(text=f'站{src} 版1 人{l} {word} 人{r} 1张',cue=c,from_id=owners[i],
                         box=owners[i],status='open',reply=-1,root=0))
    return data

def verify_e1(d,calls):
    ledger,perm=wire.facts(d,calls)
    revoked=set()
    recs={r['key']:r['raw'] for r in rows(d/'receipts.jsonl')}
    for withdrawal in rows(d/'withdrawals.jsonl'):
        k=withdrawal['key']
        r=recs[k]
        token=perm[k]
        mode,name,data,lines,h=calls.pop(withdrawal['call'])
        facts=[1,1,1,1,1,5,5,5,r['value']*2-1,0,0,10,1,1]+[0]*8
        require(k not in revoked and mode=='e1' and name==k+'/withdraw' and
                data==[2,1,5,5,16,0,0,0]+facts and decode(lines)==expected({'query':data[1:8]},
                [vars(Fact(*facts[a:a+11])) for a in (0,11)]) and
                withdrawal['binding']==wire.sha([token['request'],token['ticket'],r,True,h]),'withdraw')
        revoked.add(k)
    return ledger,revoked

def simulate(w,m,verify,records,states,log,out):
    g=0
    line='w'+str(w)+'m'+str(METHODS.index(m))
    src=get(BOOK/'state-3.json')['books'][2*(w%2)]
    memory=[[re.sub(r'[日夜]班 ','',t),-1,y] for t,y in src['events'] if '版1 ' in t]
    orders=init_orders(0,[100,101,102,103])
    totals=Counter()
    for n in range(14):
        sequence=[]
        if g<4:
            key=line+'/'+str(n)
            archive=[unpack(t,c)+[y] for t,c,y in memory]
            jobs=[]
            for i,o in enumerate(orders):
                st=o['status']
                if st!='done':
                    mask=64 if st=='dispute' else 8 if st=='returned' else 48 if o['reply']>=0 else (
                         [60,62,56,60][i] if g==0 else 60)
                    jobs.append([i,'请退回' if st=='dispute' else '请交付',mask])
            count=len(jobs)
            if n==0:
                jobs.extend([[0,'只问去向',60],[0,'请交付',0]])
            output=[]
            frame=[METHODS.index(m),len(memory),len(jobs)]+sum(archive,[])
            for j,(i,intent,mask) in enumerate(jobs):
                o=orders[i]
                z=unpack(o['text'],o['cue'])+[o['reply'],mask,['只问去向','请交付','请退回'].index(intent),o['from_id']]
                frame.extend(z)
                ans=decision(archive,z,m)
                output.extend(ans)
                if j>=count:
                    require(ans[-1]==0,'intent')
                elif m=='cell':
                    different=decision(archive,z,'learn')[-1]!=ans[-1]
                    totals['cross_diff']+=different
                    if different and 'first_fork' not in totals:
                        totals['first_fork']=n
                    if 'first_fork' not in totals:
                        totals['supported_steps']=n+1
            if verify:
                calls,plans,acts,ledger,revoked=records
                plan=plans.pop(key)
                kind,title,x,y,_=calls.pop(plan['call'])
                require((kind,title,x,list(map(int,y)))==('act',key,frame,output)
                        and jobs==plan['jobs'] and output==plan['outputs'],'CCL plan '+key)
                sequence.append(key)
            totals['sessions']+=1
            totals['start'+str(g)]=min(n,totals.get('start'+str(g),n))
            for j,(i,intent,mask) in enumerate(jobs[:count]):
                o=orders[i]
                before=o.copy()
                z=unpack(o['text'],o['cue'])
                role=(int(RULES[w//2][o['cue']])^int(g>=2 and o['cue']==3) if z[0] else z[1])^(w%2)
                dst=z[3+role]
                value=int(dst==min(z[3:5]))
                a=output[5*j+4]
                t=n*4+i+1
                item=g*4+i+1
                grant=dict(nonce=key+'/'+str(i),item=item,version=t,holder=o['box'],
                     issuer=o['from_id'],mask=mask,status=o['status'],intent=intent)
                require(a==0 or mask&(1<<a),'unlicensed')
                success=a in (4,5) and z[a-1]==dst
                totals['steps']+=1
                totals[ACTIONS[a]]+=1
                totals['cost']+={2:1,3:2}.get(a,0)
                totals['completed']+=success
                wrong=a in (4,5) and not success
                totals['miss']+=wrong
                if totals['start'+str(g)]==n:
                    totals['first'+str(g)]+=success
                    totals['wrong'+str(g)]+=wrong
                    if g>1 and not z[0]:
                        totals['stable']+=success
                    if g==3 and i==0:
                        totals['revised']+=success
                root=None
                if a in (1,2,3) or success:
                    root=t
                    bit=value^int(a==2 and item==1)
                    branch='probe' if a==3 else 'teach'
                    receipt=f'{line}/{branch}/{t}'
                    sequence.append(receipt)
                    if verify:
                        require(ledger.pop(receipt)==[t,item,bit],'feedback')
                    if success:
                        memory.append([o['text'],o['cue'],bit])
                    else:
                        o.update(status='open',reply=bit,root=t)
                if a in (4,5):
                    o.update(box=z[a-1],status='done' if success else 'dispute')
                if a==6:
                    if o['root']:
                        original=f"{line}/teach/{o['root']}"
                        if verify:
                            revoked.remove(original)
                        sequence.append(original+'/withdraw')
                    o.update(status='returned',box=o['from_id'],reply=-1,root=0)
                delta=8*success-4*wrong-1-(a==2)-2*(a==3)
                totals['net']+=delta
                if verify:
                    require(acts.pop(grant['nonce'])==dict(key=key,batch=g,before=before,grant=grant,
                          action=a,after=o,credit=delta,root=root),'holding or fee')
            if set(o['status'] for o in orders)=={'done'}:
                g+=1
                if g!=4:
                    orders=init_orders(g,[o['box'] for o in orders])
        if verify:
            state=states[n][2*w+METHODS.index(m)]
            require(state==dict(batch=g,events=memory,orders=orders),'checkpoint reconstruction')
            log[n,w,METHODS.index(m)]=sequence
    return totals

def review(d,out,dev):
    streams=range(1 if dev else 6)
    sessions=rows(d/'sessions.jsonl')
    states=[]
    parent='empty'
    require(len(sessions)==14,'session count')
    for n,r in enumerate(sessions):
        p=d/f'state-{n}.json'
        state=get(p)
        require(state['index']==r['index']==n and state['parent']==r['parent']==parent and
                r['sha']==digest(p.read_bytes()) and r['exit']==0 and
                len(state['states'])==2*len(streams),'checkpoint hash')
        parent=r['sha']
        states.append(state['states'])
    calls=wire.wires(d)
    acts=rows(d/'actions.jsonl')
    plans=rows(d/'plans.jsonl')
    records=[calls,{x['key']:x for x in plans},{x['grant']['nonce']:x for x in acts},*verify_e1(d,calls)]
    require(len(plans)==len(records[1]) and len(acts)==len(records[2]),'duplicates')
    log={}
    report={}
    for m in METHODS:
        per=[simulate(w,m,m in ('learn','cell'),records,states,log,out) for w in streams]
        # Counter addition discards negative values and zeros. Keep every signed total.
        def sumrows(rs):
            return {k:sum(r[k] for r in rs) for k in sorted(set().union(*rs))}
        report[m]=dict(lines=per,all=sumrows(per),
                       families=[sumrows(per[j:j+2]) for j in range(0,len(per),2)])
    # Consume every recorded static replay frame against its own source position.
    raw=rows(d/'calls.jsonl')
    diagnostic=Counter()
    extra=[]
    expected_calls=[]
    for rec in raw:
        if rec['role']!='act':
            continue
        data=rec['raw'][0]['input']
        key=rec['key']
        if data[0]:
            expected_calls.append(('replay',key,[0]+data[1:]))
        elif key.endswith('m0/5'):
            masked=data.copy()
            for j in range(4):
                masked[3+6*21+9*j+8]=0
            expected_calls.extend([('anonymous',key,masked),('erase',key,[0,17,4]+data[3:105]+data[129:])])
    require(len(expected_calls)==len(calls),'control coverage')
    planned={p['key']:p['outputs'] for p in plans}
    for k,(tag,key,x) in zip(sorted(calls),expected_calls):
        kind,title,frame,y,_=calls.pop(k)
        require((kind,title,frame)==(tag,key,x) and k==len(raw)-len(expected_calls)+len(extra)+1,'control frame')
        extra.append(key)
        history=[x[t:t+6] for t in range(3,3+6*x[1],6)]
        predicted=sum([decision(history,x[i:i+9],'learn') for i in range(3+6*x[1],len(x),9)],[])
        require(predicted==list(map(int,y)),'alternative policy')
        diagnostic[tag+'_calls']+=1
        diagnostic[tag+'_tasks']+=x[2]
        diagnostic[tag+'_diff']+=sum(a!=b for a,b in zip(predicted[4::5],planned[key][4::5]))
        diagnostic[tag+'_dispatch']+=sum(a in (4,5) for a in predicted[4::5])
        if tag!='replay':
            require((tag=='anonymous' and predicted==planned[key]) or
                    (tag=='erase' and predicted[4::5]==[2]*4),'issuer or history dependence')
    require(not any(records),'unverified calls or state')
    require([a['key'] for a in rows(d/'attempts.jsonl')]==[k for j in sorted(log) for k in log[j]]+extra,'timeline')
    a=report['learn']
    b=report['cell']
    real=all('first_fork' in i and i['first_fork']<i['sessions'] and i['start2']!=j['start2']
             for j,i in zip(a['lines'],b['lines']))
    transfer=(a['all']['first1']>=len(streams)*4*10/12 and not a['all']['wrong1'] and
              all(x['first1']>y['first1'] for x,y in zip(a['families'],b['families'])))
    replace=(a['all']['miss']<=b['all']['miss'] and
             all(x['net']>y['net'] for x,y in zip(a['families'],b['families'])))
    put(out/'score.json',dict(report=report,live_fork=real,transfer=transfer,replace=replace,
        actions=len(acts),plans=len(plans),controls=diagnostic))
