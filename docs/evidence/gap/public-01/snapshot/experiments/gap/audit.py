"""Offline certificate reconstruction. No producer, transfer adapter or solver imports."""
from collections import Counter,defaultdict
from itertools import product,combinations,chain
from launch import earlier
from run import put,get,rows,require
wire=earlier('audit')

def bind(k):
    return (k[0]<<10)|(k[1]<<5)|k[2]

class Proof:
    def __init__(self,t):
        self.t=t
        self.hidden={tuple(k):v for *k,v in t['reality']}
        self.base=defaultdict(set)
        for *k,v in t['facts']:
            self.base[tuple(k)].add(v)
        require(all(v in [0,1] and all(0<i<32 for i in k) for k,v in self.hidden.items()),'bounds')
        require(all(len(bits)==2 or self.hidden[k] in bits for k,bits in self.base.items()),'oracle')
        self.owner={}
        for k in self.hidden:
            matches=sorted(who for p,x,who,access in t['registry'] if access==1 and
                           (p,x) in {(k[0],0),k[:2]})
            self.owner[k]=matches[0] if matches else 0
        self.rows={}
        require(len(t['domains'])==3 and all(1<=len(ds)<=3 and len(ds)==len(set(ds))
                                            for ds in t['domains']),'domains')
        for vals in product(*t['domains']):
            index=sum(3**i*t['domains'][i].index(v) for i,v in enumerate(vals))
            env={1:vals[0],2:vals[1],3:vals[2]}
            tests=[(p,env.get(u,-u),env.get(v,-v)) for p,u,v in t['rules']]
            if any(p==0 and x==y for p,x,y in tests):
                continue
            need=list(dict.fromkeys(k for k in tests if k[0]))
            require(set(need)<=self.hidden.keys(),'total world')
            self.rows[index]=need
        self.signed={k:bind(k)*(-1 if len(self.base.get(k,()))==2 else 1) for k in self.hidden}

    def frame(self,used):
        t=self.t
        ds=[d+[0]*(3-len(d)) for d in t['domains']]
        facts=[(1 if v else -1)*bind(k) for *k,v in t['facts']]
        update=[bind(k) if self.hidden[k] else -bind(k) for k in used]
        return list(chain([len(t['rules']),len(facts),len(used),len(t['registry']),2-len(used)],
                     *ds,*t['rules'],facts,update,*t['registry']))

    def plans(self,used):
        records=dict(self.base)
        records.update({k:{self.hidden[k]} for k in used})
        options={}
        for i,needs in self.rows.items():
            if all(records.get(k)!={0} for k in needs):
                options[i]=[k for k in needs if records.get(k)!={1}]
        return options

    def decide(self,used,mode):
        plans=self.plans(used)
        if not plans:
            return [2,-1,0,0],None
        done=[i for i,g in plans.items() if not g]
        if done:
            return [1,min(done),0,0],None
        viable={i:g for i,g in plans.items() if all(self.owner[k] for k in g)}
        if not viable:
            return [4,-1,0,0],None
        if len(used)>=2:
            return [5,-1,0,0],None
        n=min(map(len,viable.values()))
        choices=[(i,k) for i,g in viable.items() if len(g)==n for k in g]
        freq=Counter(k for i,k in choices)
        if mode=='c':
            i,k=min(choices,key=lambda item:(-freq[item[1]],item[1],item[0]))
        else:
            i,k=min(choices)
        return [3,i,self.signed[k],self.owner[k]],k

    def replay(self,used):
        plans=self.plans(used)
        out=[]
        for i in range(27):
            if i in plans:
                out.extend([len(plans[i])]+[self.signed[k] for k in plans[i]])
            else:
                out.append(-1)
        return out

    def comparisons(self):
        first=self.decide([],'z')[0][0]
        static=result(first,0)
        useful=sorted({k for g in self.plans([]).values() for k in g if self.owner[k]})
        # Clairvoyant upper bound also allows disproving paths with inaccessible remaining gaps.
        best=static
        for m in (1,2):
            for keys in combinations(useful,m):
                plans=self.plans(keys)
                if not plans or [] in plans.values():
                    if best['net']<8-m:
                        best=result(1 if plans else 2,m)
        order=[]
        while True:
            s=self.decide(order,'z')[0][0]
            if s!=3:
                break
            order.append(min(k for g in self.plans(order).values() for k in g if self.owner[k]))
        return dict(static=static,sequential=result(s,len(order)),upper=best)

def result(state,n):
    return dict(state=state,answered=int(state in (1,2)),reads=n,net=8*int(state in (1,2))-n)

def check_path(proof,name,records,ledger,tokens,calls):
    used=[]
    for i in range(3):
        event=records.pop((name,i))
        step,key=proof.decide(used,name[0])
        require(event['choice']==step and event['decision_ns']>0,'decision')
        if name.startswith('c'):
            kind,tag,values,lines,h=calls.pop(event['call'])
            require((kind,tag,values)==('seek',f'{name}/plan/{i}',proof.frame(used)) and
                    list(map(int,lines))==proof.replay(used)+step,'CCL proof tables')
        else:
            require(event['call'] is None,'backend')
        if not key:
            require('receipt' not in event and 'question' not in event,'stop')
            possible=proof.plans(list(proof.hidden))
            require((step[0]!=1 or step[1] in possible) and (step[0]!=2 or not possible),'false')
            return result(step[0],i),used
        p,a,b=map(str,key)
        t=proof.t
        o=proof.owner[key]
        text=t['people'][str(o)]+'，'+('请确认。' if step[2]>0 else '记录相互矛盾，请复核。')
        text+=t['lex'][p].format(t['entities'][a],t['entities'][b])
        rid=f'{name}/teach/{i+1}'
        require(o>0 and key not in used and event['atom']==list(key) and event['question']==text
                and event['receipt']==rid and event['answer']==proof.hidden[key]
                and tokens.pop(rid)['ticket'] and ledger.pop(rid)==[i+1,bind(key)*32+o,proof.hidden[key]],
                'scope, wording, version, E1 root')
        used.append(key)
    raise ValueError('no stop')

def review(d,out,dev):
    cases=get(d/'draw.json')
    calls=wire.wires(d)
    ledger,tokens=wire.facts(d,calls)
    raw=rows(d/'trace.jsonl')
    records={(r['world'],r['turn']):r for r in raw}
    require(len(raw)==len(records) and len(cases)==(8 if dev else 72),'coverage')
    history=[]
    groups=defaultdict(lambda:defaultdict(Counter))
    for i,case in enumerate(cases):
        t=case['raw']
        proof=Proof(t)
        scores=proof.comparisons()
        keys={}
        for method in 'cz':
            scores[method],keys[method]=check_path(proof,method+str(i),records,ledger,tokens,calls)
        for name,v in scores.items():
            require(v['net']<=scores['upper']['net'],'bound')
            group=groups[case['family']+str(case['group'])][name]
            group.update({k:v[k] for k in ['answered','reads','net']})
            group['s'+str(v['state'])]+=1
        history.append(dict(i=i,domain=case['family'],g=case['group'],role=t['label'],
                            scores=scores,keys=keys,initial=proof.decide([],'c')[0],
                            open=len(proof.plans([]))))
    require(not any([tokens,ledger,records,calls]),'unconsumed')
    for j in range(1 if dev else 6):
        pair=history[8*j:8*j+8]
        a,b,c=map(lambda e:Proof(e['raw']),cases[8*j+2:8*j+5])
        require(a.frame([])==b.frame([]) and c.t['facts']==a.t['facts'],'goal pair')
        for m in 'cz':
            require([r['scores'][m]['state'] for r in pair[:7]]==[1,2,1,2,1,2 if j%2 else 1,4]
                    and pair[2]['keys'][m]==pair[3]['keys'][m]
                    and set(pair[2]['keys'][m])<set(pair[4]['keys'][m])
                    and pair[5]['initial'][2]<0 and pair[6]['keys'][m]==[],'pairs')
    put(out/'score.json',dict(cases=history,groups=groups))
    if d!=out:
        require((out/'score.json').read_bytes()==(d/'score.json').read_bytes(),'score drift')
