"""Z3 partial-information reference: enumerate possible models, require proof before concluding."""
from launch import DEPS
from run import require,digest
import z3

def identity():
    require(z3.get_version_string()=='4.13.4' and DEPS in __import__('pathlib').Path(z3.__file__).parents,
            'solver identity')
    return dict(version=z3.get_version_string(),sha={p.relative_to(DEPS).as_posix():digest(p.read_bytes())
         for p in (DEPS/'z3').rglob('*') if p.suffix in ('.dll','.py')})

def views(task,updates):
    known={}
    for p,x,y,bit in task['facts']:
        known.setdefault((p,x,y),set()).add(bit)
    for k,bit in updates:
        known[k]={bit}
    return known

def actor(task,k):
    return min((o for p,x,o,ok in task['registry'] if ok and p==k[0] and x in (0,k[1])),default=0)

def expand(task,row):
    out=set()
    for p,l,r in task['rules']:
        a,b=[row[t-1] if t>0 else -t for t in (l,r)]
        if p:
            out.add((p,a,b))
        elif a==b:
            return None
    return out

def options(task,updates):
    known=views(task,updates)
    x=z3.Ints('a b c')
    ds=task['domains']
    s=z3.Solver()
    s.set(timeout=1500)
    for v,domain in zip(x,ds):
        s.add(z3.Or(*[v==k for k in domain]))
    for p,l,r in task['rules']:
        a,b=[x[t-1] if t>0 else z3.IntVal(-t) for t in (l,r)]
        if p==0:
            s.add(a!=b)
        else:
            for (rel,u,v),bits in known.items():
                if p==rel and bits=={0}:
                    s.add(z3.Or(a!=u,b!=v))
    rows=[]
    while True:
        flag=s.check()
        if flag==z3.unsat:
            break
        require(flag==z3.sat,'solver incomplete')
        model=s.model()
        row=[model.eval(t).as_long() for t in x]
        s.add(z3.Or(*[t!=a for t,a in zip(x,row)]))
        code=sum(ds[j].index(v)*3**j for j,v in enumerate(row))
        missing=sorted(k for k in expand(task,row) if known.get(k)!={1})
        rows.append((code,missing))
    return sorted(rows)

def decide(task,updates):
    model=options(task,updates)
    if not model:
        return [2,-1,0,0]
    for idx,need in model:
        if not need:
            return [1,idx,0,0]
    viable=[(len(need),i,need) for i,need in model if all(actor(task,k) for k in need)]
    if not viable:
        return [4,-1,0,0]
    if len(updates)==2:
        return [5,-1,0,0]
    _,i,need=min(viable)
    p,a,b=need[0]
    key=p*1024+a*32+b
    if len(views(task,updates).get(need[0],()))>1:
        key=-key
    return [3,i,key,actor(task,need[0])]
