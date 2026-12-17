"""Whole-source partitions. Synthetic port conventions over real relation samples."""
import ast,json
from pathlib import Path
from random import Random
from hashlib import sha256
ROOT=Path(__file__).resolve().parents[2]
GRAPHS=[ROOT/'docs/evidence'/folder/'holdout-manifest.json' for folder in
        ('experience-learning/evaluation-01','active-observation/final-01')]
TEXT=[s.split() for s in [
    'audit_file_extensions document_check entry_build learnability_gui learnability_session native_core_benchmark native_functions_probe playground',
    'playground_model robustness_probe span_analysis traceability verify verify_active_observation verify_bound_input verify_file_policy']]
def files():
    return GRAPHS+[ROOT/'tools'/(t+'.py') for group in TEXT for t in group]
def rand(label):
    return Random(sha256(('r7-draft1/'+label).encode()).digest())
# output category -> input category. Private to simulation and audit.
MAP=(2,0,3,1)
SHIFT=(0,2,3,1)
def text_edges(path):
    tree=ast.parse(path.read_bytes())
    functions=[f for f in ast.walk(tree) if isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))]
    for f in functions or [tree]:
        nodes=[f]
        rel=[]
        for i,parent in enumerate(nodes):
            prev=None
            for child in ast.iter_child_nodes(parent):
                if not hasattr(child,'lineno'):
                    continue
                j=len(nodes)
                rel.append([i,j])
                if prev is not None:
                    rel.append([prev,j])
                prev=j
                nodes.append(child)
                if len(nodes)==9:
                    return 9,rel[:12],getattr(f,"name","<module>")
    raise ValueError(str(path))

def sample(part,kind,i):
    key=f'{part}-{kind}-{i}'
    if kind=='graph':
        world=json.loads(GRAPHS[part].read_bytes())['worlds'][i]
        n=world['nodes']
        links=[list(x) for x in world['edges']]
        rand(key+'/edges').shuffle(links)
        links=links[:12]
        tag=str(i)
    else:
        n,links,tag=text_edges(ROOT/'tools'/(TEXT[part][i]+'.py'))
    perm=list(range(n))
    rand(key+'/nodes').shuffle(perm)
    rand(key+'/rows').shuffle(links)
    goal=list(range(n))
    rand(key+'/goals').shuffle(goal)
    return dict(name=key,domain=kind,tag=tag,n=n,links=links,perm=perm,goals=goal[:4],
                roots=list(range(1,len(links)+1)))
def deck(part):
    return [sample(part,k,i) for k in ('graph','text') for i in range(8)]
def expose(c,mapping=MAP):
    left=c['perm']
    right=[v//4*4+mapping.index(v%4) for v in left]
    return [[left[a],right[b],r] for (a,b),r in zip(c['links'],c['roots'])],[right[g] for g in c['goals']]
def enroll():
    # One public-alignment observation is taken from each selected donor entity.
    group=deck(0)
    for port in range(4):
        for j,mask in enumerate((3,5,6,9,10,12)):
            c=group[(port*6+j)%len(group)]
            left=c['perm']
            node=next(i for i,x in enumerate(left) if MAP.index(x%4)==port)
            yield (port,mask,c['name'],node,int(bool(mask&(1<<(left[node]%4)))))
def fixture():
    return dict(name='pressure',domain='fixture',tag='independent',n=7,
                links=[[0,1],[1,5],[0,2],[2,5],[0,3],[3,5],[4,6],[6,5]],
                roots=[1,2,2,1,3,4,5,6],perm=[3,4,6,2,1,5,0],goals=[5,1,2,6])
