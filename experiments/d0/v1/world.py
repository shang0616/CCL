"""Synthetic, local sensors and source-labelled E1 streams. No access to transcript or scores."""
from engine import Failure

def row(k,slot,prop,sign=1,a=0,b=0,v=1):
    return dict(kind=k,slot=slot,version=v,source=slot+10,world=1,begin=1,end=9,
                prop=prop,sign=sign,a=a,b=b)

def book():
    return dict(events=[],items=[])

def append(log,label,k,prop,value=None,sign=1,a=0,b=0,slot=None,v=1,origin='sensor'):
    if len(log['events'])>=16:
        raise Failure('事件容量已满')
    slot=slot or len(log['items'])+1
    if any(r['id']==label for r in log['items']):
        raise Failure('重复的记录标识')
    event=row(k,slot,prop,sign,a,b,v)
    log['events'].append(event)
    log['items'].append(dict(id=label,n=len(log['events']),value=value,origin=origin))
    return label

def active(log):
    # Only for user-visible history and addressing, never decides proof eligibility.
    revoked={(r['slot'],r['version']) for r in log['events'] if r['kind']==10}
    return [item for item in log['items'] if identity(log,item) not in revoked]

def identity(log,item):
    r=log['events'][item['n']-1]
    return r['slot'],r['version']

def withdraw(log,item):
    if len(log['events'])>=16: raise Failure('事件容量已满')
    slot,v=identity(log,item)
    log['events'].append(dict(row(10,slot,0,0,v=v),source=0,world=0,begin=0,end=0))

def next_id(books,letter):
    return letter+str(1+sum(1 for b in books.values() for item in b['items'] if item['id'].startswith(letter)))

def proof_log(shape):
    log=book()
    if shape=='rule':
        append(log,'A',1,1)
        append(log,'B',1,2)
        append(log,'R1',3,0,a=1,b=2,origin='rule')
    elif shape in ('copy','independent'):
        append(log,'O',1,0)
        if shape=='copy':
            append(log,'D',8,0,a=1,origin='copy')
        else:
            append(log,'I',1,0,a=1)
    elif shape in ('opposed','reverse'):
        sign=1 if shape=='opposed' else -1
        append(log,'O1',1,0,sign=sign)
        append(log,'O2',1,0,sign=-sign)
    elif shape=='positive':
        append(log,'O1',1,0)
    elif shape:
        raise Failure('未知关系环境')
    return log

def initial(env):
    books={}
    for obj,num in env.get('known',{}).items():
        log=books.setdefault(obj,book())
        append(log,next_id(books,'O'),1,5,num)
    if env.get('relation'):
        books['P']=proof_log(env['relation'])
    return dict(books=books,cap=env.get('cap',16),cursor={},renewed=False)

def observe(env,db,obj,partial,recheck,replace,receipts):
    # Only these immutable fixtures supply quantities. Never copy a number from a user's claim.
    nums=env.get('sensors',{}).get(obj,[])
    cursor=db['cursor'].get(obj,0)
    if recheck:
        cursor+=1
    if cursor>=len(nums): return None
    num=nums[cursor]
    if partial and num<2: return None
    if not partial and obj in env.get('blocked',[]): return None
    log=db['books'].setdefault(obj,book())
    full=[item for item in active(log) if log['events'][item['n']-1]['kind']==1]
    if replace and len(full)!=1:
        raise Failure('更正需要唯一可替换的完整记录')
    if replace:
        slot,v=identity(log,full[0])
        withdraw(log,full[0])
        v+=1
    else:
        slot,v=None,1
    label=next_id(db['books'],'O')
    if partial:
        append(log,label,9,3,2,origin='partial')
    else:
        append(log,label,1,5,num,slot=slot,v=v)
        db['cursor'][obj]=cursor
    receipts.append(dict(action='peek' if partial else 'replace' if replace else 'inspect',
                         object=obj,id=label,reading=2 if partial else num,index=cursor))
    return label

def renew(env,db,receipts):
    if not env.get('next_b') or db['renewed']: return False
    log=db['books'].get('P')
    if not log or any(r['id']=='B' for r in active(log)): return False
    if not any(r['id']=='B' for r in log['items']): return False
    append(log,'B2',1,2,slot=2,v=2,sign=env['next_b'])
    append(log,'R2',3,0,a=1,b=len(log['events']),origin='rule')
    db['renewed']=True
    receipts.append(dict(action='renew',id='B2',version=2,sign=env['next_b']))
    return True

SCENES={
    '盒子':dict(sensors={'甲今':[3,4,3],'乙今':[5,7],'甲昨':[2]}),
    '清单':dict(known={'甲今':3,'乙今':5},sensors={'甲今':[3,4,3],'乙今':[5,7]}),
    '转载':dict(relation='copy'),
    '独立':dict(relation='independent'),
    '冲突':dict(relation='opposed'),
    '截断':dict(relation='opposed',cap=1),
    '推导':dict(relation='rule',next_b=1),
}
