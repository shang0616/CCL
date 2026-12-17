"""R8 continuation. A ticket cannot be lent out while in a disputed box."""
import importlib.util
from launch import BOOK,R8
from run import get,digest,require

spec=importlib.util.spec_from_file_location('oldbook',R8/'environment.py')
r8=importlib.util.module_from_spec(spec)
spec.loader.exec_module(r8)
SEAL='e7b2768a2830daa23dbc2cef804e4f17ca16e9c6d9f0bb395f09859e05584f18'
# (R8 lexical cell at day, public document attributes)
ROUTES=[[(4,c) for c in (0,1,2,4)],[(4,c) for c in (3,5,6,7)],
        [(4,3),(4,1),(4,6),(2,0)],[(4,3),(4,7),(0,4),(2,5)]]
def strip(line):
    return ' '.join(x for x in line.split() if x not in ('日班','夜班'))

def start(w):
    require(digest((BOOK/'seal.json').read_bytes())==SEAL and
            digest((BOOK/'state-3.json').read_bytes())==get(BOOK/'seal.json')['state-3.json'],'R8 seal')
    b=get(BOOK/'state-3.json')['books'][2*(w%2)]
    require(not b['off'],'inactive')
    return [[strip(t),-1,y] for t,y in b['events'][:17]]

def role(w,g,i):
    z,c=ROUTES[g][i]
    shift=(c & (3,5,6)[w//2]).bit_count()%2
    # A local convention silently departs from the affine class.
    return r8.direction((0,w%2,1),z+shift,0)^int(g>=2 and z==4 and c==3)

def issue(g,owners):
    orders=[]
    for i,(z,c) in enumerate(ROUTES[g]):
        a=1000+20*g+2*i
        text=strip(r8.line(z,a+(i%2),a+(1-i%2),1))
        orders.append(dict(from_id=owners[i],text=text,cue=c,box=owners[i],
                           status='open',reply=-1,root=0))
    return orders

def permit(g,i,order):
    if order['status']=='done':
        return 0
    if order['status']=='dispute':
        return 64
    if order['status']=='returned':
        return 8
    if order['reply']>=0:
        return 48
    if g==0:
        return (60,62,56,60)[i]
    return 60

def change(order,action,correct,response,root):
    if action in (1,2,3):
        order.update(status='open',reply=response,root=root)
    elif action in (4,5):
        fields=order['text'].split()
        order['box']=int(fields[2*(action-3)][1:])
        order['status']='done' if action-4==correct else 'dispute'
    elif action==6:
        order.update(box=order['from_id'],status='returned',reply=-1,root=0)

def charge(a,after):
    return 8*int(after=='done')-4*int(after=='dispute')-1-{2:1,3:2}.get(a,0)
