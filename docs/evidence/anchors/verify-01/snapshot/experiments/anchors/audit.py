from itertools import product
from collections import Counter
from run import get,require
from launch import BASE
from common import Check,native,finish
from preflight import PREFIX,addr,memory

def review(d,out,dev):
    meta=memory()
    check=Check(d)
    tie,hold=get(d/'tie.json')
    check.call(tie,'tie',[3,0,2,*map(ord,'aaXX')],[2,0,*map(ord,'aaYX')])
    check.call(hold,'hold',[4,0,1,0,1],[-1])
    cards=list(product('m山😀','z田🌻'))
    tests=get(d/'tests.json')
    if not dev:
        require(tests==[[a+'X'*n,'X'*n+'end'] for a in ('art','中A','🔷β','庭園🎈')
                        for n in (0,12)],'test set')
    domain=[(0,1),(3,3),(4,2)] if dev else list(product(range(5),repeat=2))
    checks=[]
    report={}
    budgets=Counter()
    counts=Counter()
    for old,port in domain:
        key=f'g{old}{port}'
        rec=get(d/(key+'.json'))
        h=meta[old]['model']
        source=PREFIX+'X'*13
        modified=PREFIX+'Y'+'X'*12
        idx=addr(h,PREFIX)
        check.call(rec['mark'],key+'/mark',[3,h,len(PREFIX),*map(ord,source)],[idx,1,*map(ord,modified)])
        x=[modified,idx,1,'Y']
        y=int(idx==addr(port,PREFIX))
        check.query(rec['rx'],key,1,x,y)
        checks.append(([port,*x],rec['rx']['raw']))
        check.call(rec['verdict'],key+'/trust',[4,h,y,1,1,-1,1,1,1,0,1,1,1,0],[h if y else -1,-1,-1,-1])
        prior=get(BASE/'public-01'/f'g{port}0.json')
        chain=rec['relearn']
        require(len(chain)==(0 if y else len(prior)),'reuse')
        flat=[]
        for j,r in enumerate(chain):
            # R18 already independently verified this same anonymous course.
            ans=prior[j]['out']
            check.call(r,key+'/'+str(j),[0,j,*flat,*[ord(z) for card in cards for z in card]],ans)
            k,i,n=ans[-3:]
            if k>=0:
                a,b=cards[k]
                x=[a+b+'!',i,n,b]
                v=prior[j]['rx']['bit']
                check.query(r['read'],key,j+2,x,v)
                checks.append(([port,*x],r['read']['raw']))
                flat.extend([ord(a),ord(b),i,n,v])
        chosen=h if y else chain[-1]['out'][1]
        require(chosen==rec['chosen']==port,'repaired mapping')
        domain_key='stable' if old==port else 'changed'
        budgets[domain_key+'_shadow']+=1+max(0,len(chain)-1)
        budgets[domain_key+'_reset']+=meta[port]['fee']
        plans=get(d/(key+'-plans.json'))
        effects=get(d/(key+'-returns.json'))
        result={}
        for j,(label,model) in enumerate([('old',h),('new',chosen)]):
            plan=[v for a,b in tests for v in (addr(model,a),1)]
            check.call(plans[j],key+'/'+label,[2,model,*[v for a,b in tests for v in [len(a),1,*map(ord,a+'X')]]],plan)
            stats=Counter()
            for (a,b),log,i in zip(tests,effects[j],plan[::2],strict=True):
                text=a+'X'+b
                main,refused,stale=log
                require(refused==stale==['denied',text.encode().hex()],'unauthorized')
                checks.append(([port,text,i,1,'X'],main[2]))
                # Reconstruct source position from every physical X, without looking at the intent.
                offsets=[k for k,c in enumerate(text) if c=='X' and addr(port,text[:k])==i]
                if offsets:
                    k,=offsets
                    changed=text[:k]+'!'+text[k+1:]
                    require(main[:2]==['applied',changed.encode().hex()],'byte change')
                    outcome='correct' if changed==a+'!'+b else 'wrong'
                else:
                    require(main[:2]==['miss',text.encode().hex()],'no-op')
                    outcome='miss'
                stats[outcome]+=1
                counts[label+'_'+outcome]+=1
                counts[domain_key+'_'+label+'_'+outcome]+=1
                if label=='old':
                    counts['refuse_duplicates_'+(outcome if text.count('X')==1 else 'miss')]+=1
            result[label]=dict(stats)
        report[key]=dict(results=result,marker=y,reads=1+max(0,len(chain)-1),chosen=chosen)
    check.done()
    native(out,checks)
    finish(d,out,dict(worlds=report,summary=dict(counts),cost=dict(budgets),checked=len(checks),
                      safeguards=4*len(domain)*len(tests),passed=counts['new_correct']==len(domain)*len(tests)))
