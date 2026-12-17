"""Separate ordinal truth sets and resource semantics. No candidate, task or runner imports."""
from itertools import product,chain
from operator import lt,le,eq,gt,ge,ne
from functools import lru_cache
from launch import earlier,lab
from run import require,get,put,rows
wire=earlier('audit')
flat=chain.from_iterable

def rank(x):
    return tuple(sorted(set(x)).index(j)+1 for j in x)
domain=sorted({rank(x) for x in product([1,2,3],repeat=3)})

def relation(k,x):
    i,j=[(0,1),(0,2),(1,2)][(k-1)//6]
    return [lt,le,eq,gt,ge,ne][(k-1)%6](x[i],x[j])

@lru_cache(None)
def library(old):
    tables={k:frozenset(x for x in domain if relation(k,x)) for k in range(1,19)}
    base=tables[old]
    models={base:0}
    for delta,op in [(0,lambda y:y),(18,base.intersection),(36,base.union)]:
        for k,t in tables.items():
            models.setdefault(op(t),delta+k)
    return models

def compatible(old,facts):
    return {s:h for s,h in library(old).items() if all((rank(x) in s)==bool(b) for *x,b in facts)}

def metrics(bits,baseline,truth,cost,unseen):
    fixed=sum(a==y!=b for a,b,y in zip(bits,baseline,truth))
    lost=sum(a!=y==b for a,b,y in zip(bits,baseline,truth))
    return dict(hit=sum(a==b for a,b in zip(bits,truth)),fixed=fixed,lost=lost,
                probes=cost,net=fixed-lost-cost,newhits=sum(bits[i]==truth[i] for i in unseen))

def outcome(name,x,record):
    # Independent storage semantics. Finite addresses, no byte buffers or runtime actions.
    recipe={'relay':'fit12_and_fit23','at':'index12'}.get(name,name)
    def holds(part):
        a,b=(x[int(i)-1] for i in part[-2:])
        slots=set(range(b))
        return {'fit':set(range(a))<=slots,'index':a in slots,
                'pair':set(range(a))==slots}[part[:-2]]
    bit=int(any(all(holds(piece) for piece in alt.split('_and_')) for alt in recipe.split('_or_')))
    require(record[0]==bit and (record[1] in ('IndexError','ValueError'))==(bit==0),'effect semantics')
    return bit

class Verifier:
    def __init__(self,d):
        self.d=d
        self.calls=wire.wires(d)
        self.ledger,self.tokens=wire.facts(d,self.calls)
        self.map={name:i for i,(_,name,*_) in self.calls.items()}
        self.updates=rows(d/'updates.jsonl') if (d/'updates.jsonl').exists() else []
    def raw(self,key,expected):
        kind,name,v,lines,_=self.calls.pop(self.map[key])
        require(kind=='revision' and key==name and expected==v,'exposure '+key)
        return list(map(int,lines))
    def receipt(self,key,item,bit):
        t=int(key.split('/')[-1])
        require(self.ledger.pop(key)==[t,item,bit] and self.tokens.pop(key)['ticket'],'root')
    def predict(self,key,old,facts,policy,request=()):
        got=self.raw(key,[0,old,len(facts),policy,len(request),*flat(facts),*flat(request)])
        models=compatible(old,facts)
        base=next(iter(library(old)))
        selected=next(iter(models),base)
        scores={}
        if policy:
            for x in domain:
                count=sum(x in t for t in models)
                if 0<count<len(models):
                    scores[x]=min(count,len(models)-count)
        probe=-1
        best=0
        if scores:
            x=max(scores,key=scores.get) if policy==1 else min(scores)
            best=scores[x]
            probe=sum((v-1)*b for v,b in zip(x,[9,3,1]))
        pick=models.get(selected,0)
        bits=[int(rank(x) in selected) for x in request]
        require(got==[len(models),*models.values(),probe,best,pick,*bits],'model '+key)
        return dict(survivors=list(models.values()),probe=probe,split=best,plan=pick,bits=bits)
    def controls(self,dev):
        cases=get(self.d/'diagnostics.json')
        require([z[0] for z in cases['raw']]==[1,0,1],'controls')
        require(cases['mutations']==[[1,2,3,1,1,1,1,-1],[1,2,3,0,1,1,1,-1],[1,2,3,1,0,-1,-1,-1],
                [1,2,3,1,0,1,1,-1],[1,2,3,1,0,0,1,-1],[2,2,1,1,0,0,0,1],[2,2,1,1,0,0,0,-1]],'fixtures')
        for i,x in enumerate(cases['mutations']):
            require(self.raw('control/'+str(i),[1,2,*x])==cases['codes'][i]==[i],'diagnostic')
        log=rows(self.d/'branches.jsonl')
        parent=get(lab.STORE/'pre-01/gate.json')
        require(len(log)==len(parent['paths'])==6,'branches')
        for row,r in zip(parent['paths'],log):
            k='p'+str(row['i'])
            frame=[2,2,len(row['directory']),*row['needs'],*flat(row['directory'])]
            allowed=[(p*1024+32*x+y,o,b) for p,x,y,b in row['reality'] for a,u,o,ok in row['directory']
                     if ok and (a,u)==(p,x) and p*1024+32*x+y in row['needs']]
            (q,o,b),=allowed
            require(self.raw(k+'/ask',frame+[-1])==[3,q,o] and r['key']==k and
                    r['atom']==q and r['owner']==o and r['receipt']['value']==b,'local evidence')
            self.receipt(k+'/teach/1',q*32+o,b)
            require(self.raw(k+'/after',frame+[b])==r['end']==[4 if b else 2,q,o],'partial')
        if not dev:
            extra=get(self.d/'outside.json')
            data=[[a,b,c,v[0]] for a,b,c,v in extra['input']]
            require(data==[[1,2,1,1],[2,3,2,0]] and all((set(range(c,c+a))<=set(range(b)))==bool(v)
                for a,b,c,v in data),'counterexample')
            got=self.predict('outside',2,data,1)
            require(got==extra['output'] and not got['survivors'],'outside class')
    def group(self,j):
        name='g'+str(j)
        meta=get(self.d/(name+'-draw.json'))
        out=get(self.d/(name+'-out.json'))
        op,old,order,stream=(meta[k] for k in ('op','old','order','stream'))
        to_args=lambda x:[x[i] for i in order]
        require(sorted(map(tuple,stream))==domain and sorted(order)==[0,1,2] and
                all(relation(old,x)==(x[order[0]]<=x[order[1]]) for x in domain),'mapping')
        start=self.predict(name+'/old',old,[],0,stream)['bits']
        prefix=[]
        for i,entry in enumerate(out['course']):
            x=stream[i]
            bit=outcome(op,to_args(x),entry['effect'])
            require(x==entry['x'] and entry['expected']==start[i] and
                    (bit!=start[i])==(i==len(out['course'])-1),'first surprise')
            prefix.append(x+[bit])
        require(out['retry']==entry['effect'] and
                self.raw(name+'/review',[1,old,*x,start[i],bit,bit,bit,-1])==out['diagnosis']==[6],'repeat')
        test=out['test']
        require(test==list(map(list,product((4,6,9),repeat=3))) and len(out['effects'])==27,'new values')
        labels=[outcome(op,to_args(x),v) for x,v in zip(test,out['effects'])]
        # Order-isomorphic inputs must never change outcomes in this family.
        allseen={}
        for x,y in zip(test,labels):
            require(allseen.setdefault(rank(x),y)==y,'scale relation')
        require(len(allseen)==13 and all(allseen[rank(x)]==y for *x,y in prefix),'scale transfer')
        original=self.predict(name+'/before',old,[],0,test)
        require(original==out['original'],'old')
        prior=original['bits']
        paths={}
        summary={}
        k0=len(compatible(old,prefix))
        allpatterns=set()
        for mode,policy in [('b',1),('f',2)]:
            w=name+mode
            book=get(self.d/(w+'.json'))
            require(book['prefix']==prefix and len(book['updates'])<=4,'caps')
            history=prefix.copy()
            for turn,r in enumerate(book['updates']):
                prop=self.predict(f'{w}/choose/{turn}',old,history,policy)
                *x,bit=r['fact']
                require(prop['probe']>=0 and prop==r['proposal'] and
                        x==[1+prop['probe']//9,1+prop['probe']//3%3,1+prop['probe']%3] and
                        r['root']==f'{w}/teach/{turn+1}' and
                        bit==allseen[rank(x)]==outcome(op,to_args(x),r['effect']),'act')
                self.receipt(r['root'],100+prop['probe'],bit)
                require(self.updates.pop(0)==dict(world=w,version=turn+1,entry=r),'version')
                history.append(r['fact'])
            n=len(book['updates'])
            commit=self.predict(f'{w}/choose/{n}',old,history,policy if n<4 else 0)
            require(commit==book['commit'] and commit['probe']==-1,'commit')
            results=out['plans'][mode]
            for action,tag,items in [('apply','full',history),('remove','last',history[:-1] if n else history),
                                    ('revoke','prior',prefix),('restore','full',history)]:
                require(self.predict(w+'/'+action,old,items,0,test)==results[tag],'retraction')
            final=results['full']
            require(final['plan']==commit['plan'],'test independence')
            paths[mode]=dict(count=n,start=k0,end=len(final['survivors']),plan=final['plan'],
                    after_drop=len(results['last']['survivors']),reverted=results['prior']['bits']!=final['bits'],
                    affected=results['last']['bits']!=final['bits'])
            summary[mode]=(final['bits'],n)
            summary['prefix']=(results['prior']['bits'],0)
            allpatterns.update(rank(x) for *x,y in history)
            if mode=='b':
                near=[min(history,key=lambda r:sum(abs(a-b) for a,b in zip(r,x)))[-1] for x in test]
                summary['nearest']=(near,n)
                wrong=[row[:3]+[history[i-1][-1]] for i,row in enumerate(history)]
                models=compatible(old,wrong)
                selected=next(iter(models),next(iter(library(old))))
                summary['shift']=([int(rank(x) in selected) for x in test],n)
        summary['old']=(prior,0)
        unseen=[i for i,x in enumerate(test) if rank(x) not in allpatterns]
        scores={m:metrics(bits,prior,labels,n,unseen) for m,(bits,n) in summary.items()}
        return dict(op=op,common=len(prefix)+1,paths=paths,unseen=len(unseen),scores=scores)

def review(d,out,dev):
    v=Verifier(d)
    v.controls(dev)
    groups=[v.group(j) for j in range(2 if dev else 8)]
    require(len({x['op'] for x in groups})==len(groups),'distinct tasks')
    require(not any((v.calls,v.tokens,v.ledger,v.updates)),'unaccounted')
    totals={}
    for m in groups[0]['scores']:
        scores=[g['scores'][m] for g in groups]
        totals[m]={k:sum(s[k] for s in scores) for k in scores[0]}
        totals[m]['positive']=sum(s['net']>0 for s in scores)
    passes={m:(t['positive']>=6 and t['net']>0 and t['lost']*20<=totals['old']['hit'])
            for m,t in totals.items() if m in 'bf'}
    wins=sum(g['scores']['b']['net']>g['scores']['f']['net'] for g in groups)
    put(out/'score.json',dict(tasks=groups,totals=totals,common=sum(g['common'] for g in groups),
        unseen=sum(g['unseen'] for g in groups),wins=wins,retain=passes if not dev else {},
        replace=passes['b'] and wins>=5 and totals['b']['net']>totals['f']['net']))
    if d!=out:
        require(get(out/'score.json')==get(d/'score.json'),'review drift')
