"""Public timetable and surface generator. Hidden direction is used only by the read service."""
from random import Random
from itertools import product

WORDS = ('岚交','汀递')
STREAMS = list(product(range(3),range(2),range(2)))
TEACH = (0,5,2,4,1,6)
def field(i):
    return (i//4%2, 1+i//8, i//2%2, i%2)  # word, version, source, scene

def changed(f):
    return (1,5,2)[f]

def direction(world,i,session):
    # 1 iff right party receives. Only a single scope changes without notice.
    f,invert,slip=world
    word,ver,src,scene=field(i)
    d=(src,scene,src^scene)[(f+word)%3]^invert^(ver-1)
    return d ^ int(i==changed(f) and not slip and session>=5)

def natural(f,session):
    return {0:TEACH,1:TEACH[::-1],2:(3,7,0,7,3),3:(8,8),
            5:(changed(f),)}.get(session,())

def pairs(f,stage):
    x=changed(f)
    y=(6,2,5)[f]
    return {
        'cold':[(0,4),(1,5)],
        'single':[(2,4),(6,1)],
        'gap':[(0,5),(4,2),(3,0),(1,7),(3,7)],
        'stable':[(j,(j+3)%8) for j in range(8)]+[(8,4)],
        'version':[(8,4),(0,4),(0,8),(x,y)],
        'blind':[(x,0),(y,4)],
        'alarm':[(0,x),(x,y),(4,0)],
        'request':[(x,8),(4,x),(y,0)],
        'probe':[(x,0),(0,4)],
        'repair':[(x,7),(0,4),(8,3),(y,0)],
        'transfer':[(j,(j+5)%8) for j in range(8)]+[(8,x),(x,3)]
    }[stage]

STAGES=(('cold',),('single',),('gap',),('stable',),('version',),
        ('blind','alarm'),('request','probe'),('repair',),('transfer',))

def line(i,left,right,n):
    w,v,s,c=field(i)
    return f'站{s} 版{v} {"夜班" if c else "日班"} 人{left} {WORDS[w]} 人{right} {n}张'

def goals(f,stage,offset):
    # Cursor crosses session boundaries. Fresh names cannot collide with training parties.
    result=[]
    for j,(a,b) in enumerate(pairs(f,stage),offset):
        r=Random(3571*j+173*f+9)
        u,v,z=r.sample(range(10000+10*j,10010+10*j),3)
        n,m=r.sample(range(1,10),2)
        left,right=(u,v) if r.randrange(2) else (v,u)
        p,q=(z,v) if r.randrange(2) else (v,z)
        result.append([line(a,left,right,n),line(b,p,q,m),v])
    return result

def observation(f,i,t):
    a,b=Random(131*t+f).sample(range(t*10,t*10+10),2)
    return line(i,a,b,1),a,b
