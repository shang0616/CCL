"""CCL learns from archived sources. The host opens local observations only after cold plans."""
from itertools import chain
from run import require,append,put
from launch import earlier
from inputs import KINDS,history,sample
read=earlier('trial').read

def flat(rows):
    return list(chain.from_iterable(rows))

def learn(s,kind,groups):
    data=flat(chain.from_iterable(groups))
    losses=[]
    for i in range(8):
        num,vec=s.call('fold',kind+'/'+str(i),[0,i]+data)
        require(len(vec)==17,'fold')
        losses.extend(vec[1:])
    num,vec=s.call('fit',kind,[1,0]+data+losses)
    require(len(vec)==18,'fit')
    return vec[0],vec[-1]

def submit(s,key,h,m,h2,external,extra,local,targets):
    frame=[2,h,m,h2,len(extra),len(local)]+flat(external+extra+local+targets)
    num,v=s.call('plan',key,frame)
    require(len(v)==192 or (key=='fixture/conflict' and v==[900]),'plan')
    rows=[v[j:j+16] for j in range(0,len(v),16)]
    append(s.dir/'plans.jsonl',dict(key=key,call=num,rows=rows))
    return rows

def probe(s):
    # Isolated counterfactuals only. No imported authority or E1 claims.
    bank=[[0,i%2,0] for i in range(56)]
    q=[[0,i%2,12] for i in range(12)]
    a,b,c=([r,0,0,1] for r in (1,2,3))
    for tag,branch in [('clean',[]),('one',[a]),('dup',[a,a]),('two',[a,b]),
                       ('backup',[a,b,c]),('withdraw',[b,c]),('restore',[a,b,c]),
                       ('conflict',[a,[1,0,0,0]])]:
        submit(s,'fixture/'+tag,0,1,0,bank,[],branch,q)

def play(s,dev):
    spent=set()
    groups={k:history(k) for k in KINDS}
    model={k:learn(s,k,groups[k]) for k in KINDS}
    put(s.dir/'model.json',model)
    banks={k:[r for src in groups[k] for r in src[8:]] for k in KINDS}
    cases={f'{k}-{i}':sample(k,i,dev) for k in KINDS for i in range(1 if dev else 8)}
    def decide(name,c,tag,local):
        k=c['kind']
        other=KINDS[1-KINDS.index(k)]
        q=[[g,x,L] for (_,g,x,_,_),L in zip(c['rows'][4:],c['loss'])]
        submit(s,name+'/'+tag,*model[k],model[other][0],banks[k],
               [] if tag=='omit' else banks[other],local,q)
    for name,c in cases.items():
        decide(name,c,'cold',[])
        decide(name,c,'omit',[])
    for name,c in cases.items():
        put(s.dir/(name+'.json'),c)
        for changed in range(1+(c['kind']=='graph')):
            w=name+('-shift' if changed else '')
            local=[]
            for i,r in enumerate(c['rows'][:4],1):
                receipt=read(s,w,'teach',i,i,lambda:r[3+changed],spent)
                local.append([i,r[1],r[2],receipt['value']])
                if i==1:
                    decide(w,c,'first',local)
            decide(w,c,'four',local)
            decide(w,c,'remove',local[1:])
            decide(w,c,'recover',local)
    require(read(s,'guard','denied',1,1,None,spent,False) is None,'denied')
    probe(s)
