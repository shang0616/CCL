"""Independent raw-role, binding and search audit. Expected proofs use source node IDs."""
import ast,base64,json
from collections import Counter,defaultdict
from itertools import product
from random import Random
from hashlib import sha256
from run import put,get,rows,require,packed,digest
from launch import lab,earlier,R5
from corpus import GRAPHS,ROOT,TEXT,MAP,SHIFT,deck,fixture
from preflight import original,endpoints
from oracle import expected,decode,Fact

MODES=('type','literal','forward','wrong','goal','reuse')
def schema(c,ports):
    L=c['perm']
    R=[next(z for z in range(16) if z//4==a//4 and ports[z%4]==a%4) for a in L]
    return [(L[a],R[b]) for a,b in c['links']],[R[g] for g in c['goals']]

def verify_source(c):
    def reorder(values,tag):
        seed=sha256(('r7-draft1/'+c['name']+'/'+tag).encode()).digest()
        Random(seed).shuffle(values)
        return values
    p,k,i=c['name'].split('-')
    p,i=int(p),int(i)
    e={tuple(z) for z in c['links']}
    require(len(e)==len(c['links'])<=12 and sorted(c['perm'])==list(range(c['n']))
            and len(set(c['goals']))==4,'partition')
    if k=='graph':
        g=get(GRAPHS[p])['worlds'][i]
        require(g['nodes']==c['n'] and c['links']==reorder(reorder(g['edges'],'edges')[:12],'rows'),'graph extraction')
    else:
        tree=ast.parse((ROOT/'tools'/(TEXT[p][i]+'.py')).read_bytes())
        module=not any(isinstance(z,(ast.FunctionDef,ast.AsyncFunctionDef)) for z in ast.walk(tree))
        for f in ast.walk(tree):
            if not (f is tree and module or isinstance(f,(ast.FunctionDef,ast.AsyncFunctionDef))):
                continue
            queue=[(None,f)]
            for pos,(_,item) in enumerate(queue):
                queue.extend((pos,t) for t in ast.iter_child_nodes(item) if hasattr(t,'lineno'))
                if len(queue)>=9:
                    break
            if len(queue)>=9:
                edges=[]
                for b,(a,_) in enumerate(queue[1:9],1):
                    edges.append([a,b])
                    if queue[b-1][0]==a:
                        edges.append([b-1,b])
                require(c['links']==reorder(edges[:12],'rows') and c['tag']==('<module>' if module else f.name),'text extraction')
                return
        raise ValueError('function missing')

def unfold(code):
    word=[]
    while code:
        word.insert(0,code%16)
        code//=16
    return tuple(word)

def ref_paths(edges,targets,ports,active):
    # Only for deliberately invalid joins. Correct methods use original() below.
    live=list(active)
    def matches(i,j):
        b=edges[i-1][1]
        a=edges[j-1][0]
        return b//4==a//4 and (ports is None or ports[b%4]==a%4)
    return {p for n in (1,2,3) for p in product(live,repeat=n)
            if edges[p[-1]-1][1] in targets and all(matches(i,j) for i,j in zip(p,p[1:]))}

def measure(c,got,truth):
    ok=endpoints(got,c)
    ans=endpoints(truth,c)
    def complete(a,b):
        return sum({x for x in a if c['links'][x[-1]-1][1]==g}==
                   {x for x in b if c['links'][x[-1]-1][1]==g} for g in c['goals'])
    return Counter(goals=4,exact=complete(got,truth),correct=sum({x for x,y in ok if y==t}==
        {x for x,y in ans if y==t} for t in c['goals']),paths=len(got),false=len(got-truth),
        missed=len(truth-got),hits=len(ok&ans),extra=len(ok-ans),lost=len(ans-ok))

def instrumentation(edges,targets,lines,active,keep):
    # Count repeated subgoals, including those that have no result.
    traces=[]
    hits=Counter()
    freq=Counter()
    nonempty=empty=two=0
    groups=defaultdict(list)
    for i,(a,b) in enumerate(edges,1):
        if i in active:
            groups[(b//4)*4+MAP[b%4]].append(a)
    paths=Counter()
    for target in targets:
        traces.append(-100-target)
        head=(target//4)*4+MAP[target%4]
        for key in [head,*groups[head]]:
            reused=keep and freq[key]>0
            traces.append((-300 if reused else -200)-key)
            freq[key]+=1
            if reused:
                hits[key]+=1
            paths[key]=sum(len(groups[a]) for a in groups[key])
    require([a for a in lines if a<0]==traces,'goal/reuse trace')
    for k,n in hits.items():
        if groups[k]:
            nonempty+=n
        else:
            empty+=n
        if paths[k]:
            two+=n
    return Counter(access=sum(freq.values()),keys=len(freq),hits=sum(hits.values()),
                   empty=empty,nonempty=nonempty,with_two=two,once=sum(v==1 for v in freq.values()),
                   built_two=sum(paths.values()),reused_two=sum(paths[k]*n for k,n in hits.items()))

def review(d,out,dev):
    calls=earlier('audit').wires(d)
    raw=rows(d/'calls.jsonl')
    n=len(raw)
    saved=get(d/'sources.json')
    original_deck=deck(0 if dev else 1)
    if dev:
        original_deck=[original_deck[0],original_deck[8]]
    require(saved==original_deck+[fixture()],'source identity')
    donors={c['name']:c for c in deck(0)}
    events=rows(d/'registration.jsonl')
    require(len(events)==26,'registration count')
    logs=defaultdict(list)
    for j,e in enumerate(events):
        req=e['request']
        port=j//6 if j<24 else 0 if j==24 else -1
        t=j%6+1 if j<24 else 7 if j==24 else 1
        pair=(3,5,6,9,10,12)[j%6] if j<24 else 3
        require(req==dict(action='read',world='registration',branch=str(port),mask=int(port>=0),item=pair,t=t,version=t),'read')
        ticket=dict(req,arm=0)
        require(e['ticket']==(dict(ticket,fee=1,seal=digest(packed(ticket))) if port>=0 else None),'grant')
        if port<0:
            require(e['value'] is None,'denied')
            continue
        c=donors[e['source']] if j<24 else saved[0]
        label=c['perm'][e['node']]%4
        require(label==(MAP if j<24 else SHIFT)[port] and int(label in [u for u in range(4) if pair>>u&1])==e['value']
                and e['after']==(0 if j<24 else n-1),'label or order')
        logs[port].append([t,pair,e['value']])
    def consume(num,tag,name,path):
        role,key,v,lines,sha=calls.pop(num)
        rec=raw[num-1]['raw'][0]
        require((role,key)==(tag,name) and rec['program']==str(path.relative_to(lab.ROOT))
                and rec['source_sha']==digest(path.read_bytes()),'identity')
        return v,lines,rec
    model=[]
    for p in range(4):
        log=logs[p][:6]
        poss={k for k in range(4) if all((m>>k)&1==y for t,m,y in log)}
        require(poss=={MAP[p]},'simple lookup')
        mask=1<<poss.pop()
        v,lines,_=consume(p+1,'r5','initial/'+str(p),R5)
        require(v==[6]+sum(log,[]) and list(map(int,lines[:4]))==[mask,0,100,1],'port learning')
        model.append(mask)
    require(model==get(d/'model.json'),'transferred rule')
    v,lines,_=consume(n,'r5','shift-conflict',R5)
    require(v==[7]+sum(logs[0],[]) and lines==['100','0']+['-1']*16,'shift failed to reject')
    receipts=iter(rows(d/'qualification.jsonl'))
    plans=iter(rows(d/'plans.jsonl'))
    stats=[]
    def certify(c,key,drop=0,expiry=0):
        report=next(receipts)
        num=report['call']
        v,lines,_=consume(num,'e1',key,lab.base.E1)
        facts=[vars(Fact(*v[i:i+11])) for i in range(8,len(v),11)]
        require(v[:8]==[len(facts),1,5,5,16,0,0,0] and decode(lines)==expected({'query':v[1:8]},facts),'proof')
        roots=sorted(set(c['roots']))
        require(len(facts)==len(roots)+bool(drop) and (not drop or (facts[-1]['kind'],facts[-1]['slot'])==(10,drop)),'withdraw')
        for root,f in zip(roots,facts):
            require(f==dict(kind=1,slot=root,version=1,source=root,world=1,begin=1,end=4 if root==expiry else 9,
                           prop=5,sign=1,a=0,b=0),'fact frame')
        active=set(roots)-{drop,expiry}
        require(set(report['active'])==active=={q[1] for q in decode(lines)['nodes']},'qualified')
        return num,active
    def inspect(c,key,k,batch,short=False,shift=False):
        item=next(plans)
        num=item['call']
        v,lines,rec=consume(num,'search',key,lab.APP)
        edges,targets=schema(c,SHIFT if shift else MAP)
        if short:
            targets=targets[:1]
        live={j for j,r in enumerate(c['roots'],1) if r in batch[1]}
        expected_input=[k,len(edges),len(targets),*model]+sum([[a,b,int(i in live)]
            for i,(a,b) in enumerate(edges,1)],[])+targets
        require(4<batch[0]<num<n and item['key']==key and v==expected_input and
                list(map(int,lines))==item['out']+[8000],'frame isolation')
        paths=[unfold(z) for z in item['out'] if z>0]
        got=set(paths)
        require(len(paths)==len(got),'duplicate')
        dead=set(c['roots'])-batch[1]
        if k in (0,1,3) or shift:
            ref=ref_paths(edges,targets,{0:None,1:range(4),3:[(x+1)%4 for x in MAP],5:MAP}[k],live)
        else:
            ref=original(c,c['goals'][:1] if short else c['goals'],dead)
        require(ref==got,'path discrepancy '+key)
        profile=json.loads(base64.b64decode(rec['stdout64']))['stats']
        met=Counter(steps=profile['steps'],cpu=rec['job_cpu'],wall=rec['wall'])
        if k>=4:
            met.update(instrumentation(edges,targets,item['out'],live,k==5))
            cur=None
            for z in item['out']:
                if -116<z<=-100:
                    cur=-100-z
                if z>0:
                    require(edges[unfold(z)[-1]-1][1]==cur,'wrong target')
        return got,met
    per={}
    for i,c in enumerate(saved[:-1]):
        verify_source(c)
        w=c['name']
        batch=certify(c,w)
        truth=original(c,c['goals'])
        comp={tag:measure(c,{p for p in truth if len(p)<=depth},truth) for tag,depth in [('direct',1),('two',2),('manual',3)]}
        for j in range(6):
            k=(j+i)%6
            ps,cost=inspect(c,w+'/m'+str(k),k,batch)
            values=measure(c,ps,truth)
            values.update(cost)
            comp[MODES[k]]=values
        for k in (2,4,5):
            ps,comp[MODES[k]+'_one']=inspect(c,w+'/one'+str(k),k,batch,True)
        ps,cost=inspect(c,w+'/shift',5,batch,shift=True)
        comp['shift']=measure(c,ps,truth)
        per[w]=comp
    f=saved[-1]
    pressure={}
    for tag,drop,expire in [('base',0,0),('cut',1,0),('expire',1,3),('restore',0,0)]:
        key='pressure/'+tag
        active=certify(f,key,drop,expire)
        ps,cost=inspect(f,key,5,active)
        subset=sorted(p for p in ps if f['links'][p[0]-1][0]==0 and f['links'][p[-1]-1][1]==5)
        pressure[tag]=dict(paths=subset,cost=cost)
    require([len(pressure[k]['paths']) for k in ('base','cut','expire','restore')]==[3,1,0,3] and
            pressure['restore']['paths']==pressure['base']['paths'],'fixture')
    require(not calls and next(receipts,None) is None and next(plans,None) is None,'coverage')
    def totals(part):
        acc=defaultdict(Counter)
        for w,score in per.items():
            if part in w:
                for kind,data in score.items():
                    acc[kind].update(data)
        return acc
    groups={g:totals(g) for g in ('graph','text','')}
    def pair(a,b,key):
        higher=key=='exact'
        diffs=[(v[a][key]-v[b][key])*(1 if higher else -1) for v in per.values()]
        return [sum(x>0 for x in diffs),diffs.count(0),sum(x<0 for x in diffs)]
    gain={m:pair('goal',m,'exact') for m in ('type','literal','two','forward','wrong')}
    speed={m:pair('reuse',m,'steps') for m in ('goal','forward')}
    gates=dict(transfer=all(gain[m][0]>=9 and all(groups[k]['goal']['exact']>groups[k][m]['exact']
          for k in ('graph','text')) for m in ('type','literal')),
          reuse=speed['goal'][0]>=9 and all(groups[k]['reuse']['steps']<groups[k]['goal']['steps'] for k in ('graph','text')))
    put(out/'score.json',dict(calls=n,roles=Counter(v['role'] for v in raw),gates=gates,paired=gain,
                         steps=speed,groups=groups,pressure=pressure))
    put(out/'sources-score.json',per)
