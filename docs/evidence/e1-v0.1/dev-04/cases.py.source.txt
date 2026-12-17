"""Named, immutable case specifications. Labels list signed proof row:root rows."""
def event(k,i,p=0,s=1,a=0,b=0,*,v=1,u=None,w=1,l=1,h=9):
    return dict(kind=k,slot=i,version=v,source=u if u is not None else i+10,
                world=w,begin=l,end=h,prop=p,sign=s,a=a,b=b)

def drop(i,v=1):
    return event(10,i,s=0,v=v,u=0,w=0,l=0,h=0)

def case(label,*rows,q=0,w=1,t=5,cap=16,xyz=(2,3,5),fault=False):
    return dict(query=[w,t,q,cap,*xyz],rows=rows,hand=label,inject=fault)

def public():
    a=event(1,12,6,u=83)
    r=event(8,13,6,a=1)
    neg=event(1,14,6,-1)
    return [
        case('done/0/0',q=6),
        case('done/1/1 +1:1,+2:1',a,r,q=6),
        case('done/0/0',a,r,drop(12),q=6),
        case('done/3/0 +1:1,-2:2',a,neg,q=6),
        case('cut/1/0 +1:1',a,neg,q=6,cap=1),
        case('done/2/2 -1:1',event(2,11,4,0),q=4,xyz=(19,4,2)),
        case('done/1/1 +3:1.2',event(1,9,1),event(1,10,2),event(3,11,a=1,b=2)),
        case('reject',a,drop(12,2),q=6),
        case('reject',a,event(8,13,6,a=2),q=6),
        case('fault',a,q=6,fault=True),
        case('done/0/0',event(4,16,7),q=7),
        case('done/1/1 +3:3',a,drop(12),event(1,12,6,v=2),q=6),
    ]
