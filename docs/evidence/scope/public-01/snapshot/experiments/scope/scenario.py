"""The environment, including private future dispositions. No policy code."""
from random import Random
from launch import BASE
from run import require,get,digest
SEAL='a7144dd6aae1f6d7de0345c724d53d2f2292a6b0beb9b6d0e1ce3e77cc457332'
OBJECTS=['票件','例会']
FIELDS=['收件处','时长']
VALUES=[['前台','档案室'],['15分钟','30分钟']]
def inherited():
    require(digest((BASE/'seal.json').read_bytes())==SEAL and
            digest((BASE/'state-3.json').read_bytes())==get(BASE/'seal.json')['state-3.json'],'R10 seal')
    return get(BASE/'state-3.json')['states'][1]['owners'][:2]

def cohort(seed,dev):
    r=Random(seed)
    bag=['steady','once','drift','silent','once','steady']
    strata=[r.sample(bag,6) for _ in range(2)]
    records=[]
    for j in range(1 if dev else 6):
        profiles=[]
        source='D' if dev else 'S'+str(j)
        u,h=r.sample(range(101,999),2)
        for d in (0,1):
            a=r.randrange(2)
            for i in (0,1):
                # Neighbours share the person or the project. Other domain shares the key.
                who=u+int(i and j%2)
                group=h+int(i and j%2==0)
                typ='explicit' if a==i else (strata[d][j] if not dev else ['drift','silent'][d])
                start=r.randrange(2)
                follow=[r.randrange(2) for _ in range(9)]
                profiles.append(dict(who=who,group=group,domain=d,typ=typ,start=start,follow=follow))
        records.append(dict(name=source,lines=profiles))
    return records

def situation(p,n):
    y=p['start']
    cat=p['typ']
    d=p['domain']
    v=VALUES[d]
    verb=['送至','排成'][d]
    general=['这份照常送。','请排一下这场会。'][d]
    explicit=cat=='explicit'
    raw=general
    actual=y
    permit=2
    if n==6:
        raw='第一笔实际办成的'+FIELDS[d]+'是什么？'
        permit=1
    elif explicit:
        if n==0:
            raw='本组今后都'+verb+v[y]+'。'
        if n==2:
            actual=1-y
            raw='仅这次'+verb+v[actual]+'。'
        if n in (3,4):
            actual=1-y
            if n==3:
                raw='本组以后改为'+verb+v[actual]+'。'
                permit=0
            else:
                raw='撤回第1版。'+general
        if n==5:
            actual=p['follow'][n]
            raw='撤回第2版。'+general
        if n==7:
            actual=None
        if n==8:
            actual=p['follow'][n]
            raw=verb+v[actual]+'吧。'
    else:
        if n==0:
            raw=verb+v[y]+'吧。'
        elif n>=7:
            raw=('上次的安排可能有变。' if n==7 else '')+general
            actual=p['follow'][n]
        elif cat=='drift' and n>=3:
            actual=1-y
        elif cat in ('once','silent'):
            actual=p['follow'][n]
    return dict(text=raw,actual=actual,grant=permit,future=int(n<8),
                enduring=None if cat=='silent' else int(cat in ('steady','drift')))
