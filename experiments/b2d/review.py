"""Offline evidence audit. No probe, interpreter, or candidate oracle imports."""
import base64
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/'docs/evidence/b2d'
BATCHES=('public-01','public-02','public-03')


def demand(condition,*why):
    if not condition:
        raise ValueError(why)


def read(path):
    return json.loads(path.read_bytes())


def ints(raw):
    return list(map(int,raw.split()))


def independent_lower(source):
    """Valid MA8 sources only. Derive addresses from source index minus deleted labels."""
    demand(len(source)%4==0 and source[-4]==5,'valid source expected')
    labels={}
    ops=[]
    for i in range(0,len(source),4):
        if not source[i]:
            name=source[i+1]
            demand(name not in labels,'duplicate')
            labels[name]=i//4-len(labels)
        else:
            ops.append(source[i:i+4])
    body=[]
    for tag,a,b,c in ops:
        if tag==3:
            b,c=a,b
        if tag==4:
            c=labels[c]
        body.extend((tag-1,a,b,c))
    return body


def load(folder):
    source=read(folder/'sources.json')
    with zipfile.ZipFile(folder/'snapshot.zip') as z:
        demand(set(z.namelist())==set(source),'snapshot coverage')
        for key,expected in source.items():
            demand(sha256(z.read(key)).hexdigest()==expected,'snapshot',key)
    rows=read(folder/'rows.json')
    groups=defaultdict(dict)
    with gzip.open(folder/'raw.jsonl.gz') as log:
        for seq,raw in enumerate(log,1):
            item=json.loads(raw)
            name,role=item['name'],item['role']
            demand(seq==item['seq'] and item['code']==0,name,role)
            if role in ('version','compile'):
                continue
            demand(role not in groups[name],name,'repeated')
            groups[name][role]=(item['args'],{k:base64.b64decode(v,validate=True) for k,v in item['raw'].items()})
    final=read(folder/'final.json')
    demand(final['verdict']=='complete' and set(groups)==set(rows) and len(rows)==final['calls'],'coverage')
    results={}
    for name,group in groups.items():
        row=rows[name]
        s0,=[r for r in group if r.startswith('s0-')]
        ccl=group[s0][1]
        req=ints(ccl['request.txt'])
        reply=json.loads(ccl['stdout'])
        stats=reply['stats']
        demand(reply['fault'] is None and not stats['live_buffers'] and not stats['live_bytes']
               and stats['steps']==row['s0_steps'],name,'S0')
        trace=list(map(int,reply['output']))
        if name=='product-sum':
            demand(trace==[*range(10),0,1,9,10] and req[-2:]==[7,-3],name,'arithmetic')
            results[name]=dict(code=req[3:-2],result=trace[-4:])
            continue
        args,native=group['native']
        program=ints(native['image'])
        data=ints(native['source'])
        options=list(map(int,args[1:4]))
        slots=[int(args[-1])]
        if s0=='s0-bridge':
            demand(trace[0]==0 and trace[3]==1 and slots==[0] and options[0]==6,'B2 convention')
            trace[3]=0
            slots=[]
        meta=ints(native['stderr'])
        out=ints(native['stdout'])
        demand(req==options+[len(program)]+slots+program+data,name,'transfer')
        demand(trace==meta[:4]+out and meta[:4]==row['state'] and meta[4:]==row['qpc']
               and stats['peak_bytes']==row['peak_bytes'],name,'receipt')
        demand(row['committed']==len(out) and (not native['stdout'] if trace[0] else len(out)==trace[2]),
               name,'leaked prefix')
        demand(row['high']<=int(args[-1])==row['slots'] and sum(row['opcodes'])==trace[1]
               and trace[1]<=options[1] and trace[2]<=options[2],name,'bounds')
        results[name]=dict(code=program,data=data,output=out,status=trace[0],detail=trace[3],steps=trace[1],
                           options=options,slots=row['slots'],staged=trace[2],raw=native['stdout'])
    return results


def audit(base=BASE):
    primary,chain,layer=[load(base/name) for name in BATCHES]
    status=Counter(r['status'] for group in (primary,chain,layer) for r in group.values() if 'status' in r)
    p=primary['G2-to-P']['output']
    t=primary['P-to-T']['output']
    vm=primary['T2-vm']['output']
    demand(primary['G2-to-P']['code']==ints((ROOT/'docs/evidence/b2/public-01/g2.txt').read_bytes())
           and primary['P-to-T']['code']==p,'bridge')
    for name in ('G2-to-P','P-to-T','T1','T2','T2-vm','T2-stream','T2-reverse'):
        r=primary[name]
        demand(r['output']==independent_lower(r['data']),name,'projection')
        if name not in ('G2-to-P','P-to-T'):
            demand(r['code']==t,name,'translator')
    demand(primary['T1']['raw']==primary['T2']['raw']==primary['P-to-T']['raw']
           ==(base/BATCHES[0]/'table.words').read_bytes(),'self')
    demand(primary['T2-vm']['raw']==(base/BATCHES[0]/'vm.words').read_bytes(),'interpreter')
    costs={}
    for name,r in primary.items():
        if not name.startswith('T/') or '/reject-' in name:
            continue
        suffix=name[2:]
        value=independent_lower(r['data'])
        costs[suffix]={}
        for method,image in [('G2',primary['G2-to-P']['code']),('P',p),('T',t)]:
            key=method+'/'+suffix
            if key not in primary:
                demand(method=='G2' and max(r['data'][::4])>6,'missing paired record',key)
                continue
            item=primary[key]
            demand(item['data']==r['data'] and item['code']==image,key,'pair')
            demand((item['status']==0 and item['output']==value) or item['status']==5,key,'target')
            costs[suffix][method]=[item['status'],item['steps']]
    rejected=[r for key,r in primary.items() if '/reject-' in key]
    demand(len(rejected)==30 and all(r['status'] in (3,6,7) for r in rejected),'invalid source')
    extra=[k for k,v in costs.items() if v['P'][0]==5 and not v['T'][0]]
    demand(extra==read(base/BATCHES[0]/'gate.json')['extra']==['max-labels','jump-last'],'incremental value')
    demand(primary['fail-written']['status']==8 and primary['clean-read']['output']==[0]
           and primary['disabled']['status']==2 and primary['odd']['status']==8,'boundary')
    interpreted={}
    nested=[]
    for key,direct in primary.items():
        if not key.startswith('direct/'):
            continue
        task=key.split('/')[1]
        mid=primary['inner/'+task]
        frame=[len(direct['code']),*direct['options'][1:],direct['slots'],*direct['code'],*direct['data']]
        demand(mid['code']==vm and mid['data']==frame and mid['slots']==16+direct['slots'],task,'guest')
        reason=mid['detail'] if mid['status']==7 else mid['status']
        demand(direct['status']==reason and direct['output']==mid['output']
               and direct['staged']==mid['staged'],task,'outcome')
        interpreted[task]=[direct['steps'],mid['steps']]
        if 'twice/'+task in primary:
            two=primary['twice/'+task]
            demand(two['code']==vm and two['data']==[len(vm),65536,512,mid['slots'],*vm,*frame]
                   and two['output']==mid['output'] and two['status']==0,task,'nested')
            nested.append(task)
            interpreted[task].append(two['steps'])
    demand(len(interpreted)==15 and len(nested)==4 and primary['outer-stop']['status']==5
           and primary['restore']['output']==[7,4],'interpretation')
    demand(primary['inner/emit-code']['output']==primary['product-sum']['code'],'downstream link')
    goal=chain['P-direct']['data']
    body=independent_lower(goal)
    for method,image in [('P',p),('T',t)]:
        direct=chain[method+'-direct']
        hosted=chain[method+'-hosted']
        demand(direct['code']==image and direct['output']==body and direct['data']==goal
               and hosted['code']==vm and hosted['data']==[len(image),65536,512,direct['slots'],*image,*goal],
               method,'hosting')
    demand(chain['P-hosted']['status']==5 and chain['T-hosted']['output']==body,'chain result')
    for n,x,y in [(0,[],[-37,92]),(1,[-3],[92])]:
        r=chain['T-apply-'+str(n)]
        demand(r['code']==vm and r['data']==[len(body),65536,512,0,*body,*x] and r['output']==y,'application')
    for cause,reason in [('data',3),('cell',8),('return',7)]:
        demand(chain[cause+'-direct']['status']==reason and chain[cause+'-once']['detail']==reason
               and chain[cause+'-twice']['detail']==7,cause,'lost detail')
    typed=layer['build-layer']
    demand(typed['code']==t and typed['output']==independent_lower(typed['data'])
           and typed['raw']==(base/BATCHES[2]/'outer.words').read_bytes(),'layer provenance')
    diagnostics={}
    for k,detail in [('input',19),('bound',24),('claim',23),('minimum',23),('quota',21),
                     ('output',22),('middle',5),('overflow',0),('success',0)]:
        new,old=layer['typed/'+k],layer['ordinary/'+k]
        demand(new['code']==typed['output'] and old['code']==vm and old['data']==new['data']
               and new['data'][4:4+len(vm)]==vm and new['output']==old['output'],k,'ABI')
        demand(new['detail']==detail and new['status']==old['status']==(0 if k=='success' else
               4 if k=='overflow' else 7),k,'origin')
        diagnostics[k]=[old['detail'],new['detail']]
    demand(layer['untrusted-control']['detail']==24 and
           set(read(base/BATCHES[2]/'admission.json').values())=={False},'untrusted claim')
    return dict(calls=[len(primary),len(chain),len(layer)],status=status,
                compared=costs,extra=extra,invalid=len(rejected),interpreted=interpreted,nested=nested,
                hosted={k:[r['status'],r['steps'],r['staged']] for k,r in chain.items() if k.startswith(('P-','T-'))},
                diagnostics=diagnostics,untrusted=24,assembled_words=len(t),interpreter_words=len(vm))


if __name__=='__main__':
    print(json.dumps(audit(),indent=2))
