from itertools import product
from run import require,put
from solver import identity,options,expand,views,decide
from calendar_cases import calendar

def check(d):
    put(d/'solver.json',identity())
    tasks=calendar('only-pre',0)
    result=[]
    for t in tasks:
        db=views(t,[])
        brute=[]
        for row in product(*t['domains']):
            keys=expand(t,row)
            if keys is not None and not any(db.get(k)=={0} for k in keys):
                brute.append(row)
        models=options(t,[])
        require(len(brute)==len(models),'enumeration')
        result.append(dict(case=t['label'],possible=brute,z3=models,step=decide(t,[])))
    # No-backtracking takes the first available free slot, leaving team two stuck.
    g=tasks[0]
    taken=[]
    for p,l,r in g['rules'][:3]:
        good=[x for x in g['domains'][r-1] if x not in taken and [p,-l,x,1] in g['facts']]
        if not good:
            break
        taken.append(good[0])
    require(len(taken)==1 and result[0]['step'][0]==1 and result[1]['step'][0]==2,'search issue')
    yes,no,change,both,locked=tasks[2:7]
    observable=lambda t:{k:v for k,v in t.items() if k not in ('label','reality')}
    require(observable(yes)==observable(no) and change['facts']==yes['facts'],'pairing')
    pivot=tuple(result[2]['z3'][0][1][0])
    for bit in (0,1):
        require(decide(yes,[(pivot,bit)])[0]==2-bit,'critical reply')
    require(decide(change,[(pivot,1)])[0]==3 and [r['step'][0] for r in result[5:7]]==[3,4]
            and result[5]['step'][2]<0,'conflict or authority')
    require(any(len(r[1])>1 for r in result[7]['z3']),'multi-gap')
    put(d/'opportunity.json',dict(rows=result,greedy=taken))
