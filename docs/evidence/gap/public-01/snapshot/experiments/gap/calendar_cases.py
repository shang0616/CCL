"""Only calendar cases. Term -k stands for constant k. Terms 1..3 are decision variables."""
from random import Random
from launch import BASE
from run import digest,get,require
SEAL='b26f546ee1e8e2e8d0c6d333372377f7537752bfc2b0255ddca56807181e956e'
def calendar(seed,j):
    require(digest((BASE/'seal.json').read_bytes())==SEAL and
            digest((BASE/'state-8.json').read_bytes())==get(BASE/'seal.json')['state-8.json'],'agenda')
    agenda=get(BASE/'state-8.json')['states'][2*j+1]['agenda']
    epoch=agenda[-1]['end']
    r=Random(seed)
    people=r.sample(range(1,10),3)
    times=r.sample(range(10,20),3)
    x,y,z=times
    a,b,c=people
    p,q=r.sample([1,2,3,4],2)
    ids=r.sample(range(1,30),5)
    names={str(k):f'{num}组' for k,num in zip(people,sorted({s['group'] for s in agenda})+
                                             [900+j,920+j])}
    names.update({str(t):f'第{epoch+15*i}分钟' for i,t in enumerate(times)})
    lex={str(p):'{}能在{}开会吗？',str(q):'{}的首场与{}的第二场能按要求衔接吗？'}
    actors={str(k):t+'核验员' for k,t in zip(ids,[names[str(g)] for g in people]+['会务','旧值班'])}
    owners=[[p,g,o,1] for g,o in zip(people,ids)]+[[q,0,ids[3],1],[q,0,ids[4],0]]
    r.shuffle(owners)
    keys=[(p,k,t) for k in people for t in times]+[(q,t,u) for t in times for u in times if t!=u]
    r.shuffle(keys)
    base=[[p,-g,i] for i,g in enumerate(people,1)]+[[0,1,2],[0,2,3],[0,1,3]]
    fixed={(p,a,x),(p,b,y),(p,c,z)}
    two={(p,a,x),(p,a,y),(p,b,y),(p,b,x),(p,c,z)}
    def case(label,allow,missing=(),conflict=(),negative=(),extra=(),block=False):
        actual={k:int(k[0]==q or k in allow) for k in keys}
        for k in negative:
            actual[k]=0
        facts=[]
        for k in keys:
            if k not in missing:
                if k in conflict:
                    facts.extend([list(k)+[0],list(k)+[1]])
                else:
                    facts.append(list(k)+[actual[k]])
        return dict(label=label,domains=[times]*3,rules=base+list(extra),facts=facts,
               registry=[row[:3]+[0 if block and row[0]==q else row[3]] for row in owners],
               entities=names,people=actors,lex=lex,reality=[list(k)+[actual[k]] for k in keys])
    allkeys=set(keys)
    pivot=(p,b,y)
    relay=(q,x,y)
    # Same inputs for the two replies, plus a goal switch with exactly the same ledger.
    return [
      case('first-fit', {(p,a,x),(p,a,y),(p,b,x),(p,c,z)}),
      case('hard', {(p,a,x),(p,b,x),(p,c,z)}),
      case('yes', fixed,[pivot,relay]),
      case('no', fixed,[pivot,relay],negative=[pivot]),
      case('changed-goal',fixed,[pivot,relay],extra=[[q,1,2]]),
      case('both',fixed,conflict=[relay],extra=[[q,1,2]],negative=[relay] if j%2 else []),
      case('closed',fixed,[relay],extra=[[q,1,2]],block=True),
      case('compete',allkeys,missing=[(p,a,x),(p,b,y),(p,c,z),(p,a,z),(p,c,x),
                 (q,y,z),(q,z,x),(q,x,y)],negative=r.sample(keys,4),extra=[[q,1,2]])]
