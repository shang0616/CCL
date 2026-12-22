"""Read saved B2 results without running an executable or importing a producer."""
import base64
from collections import Counter, defaultdict
import gzip
from hashlib import sha256
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
PUBLIC=ROOT/'docs/evidence/b2/public-01'
CLEAN=ROOT/'docs/evidence/b2/clean-01'


def require(test,*why):
    if not test:
        raise ValueError(why)


def read(p):
    return json.loads(p.read_bytes())


def sha(b):
    return sha256(b).hexdigest()


def nums(b):
    return list(map(int,b.split()))


def lower(src):
    """For valid MA inputs only. Resolve each symbol by counting preceding non-labels."""
    rows=[src[j:j+4] for j in range(0,len(src),4)]
    body=[]
    for tag,d,b,c in rows:
        if not tag:
            continue
        if tag==4:
            where,=[i for i,r in enumerate(rows) if r==[0,c,0,0]]
            c=sum(r[0]!=0 for r in rows[:where])
        if tag==3:
            b,c=d,b
        body.extend([tag-1,d,b,c])
    return body


def expected(ix,data):
    # Stop at the first bad address or prefix, even if later operations would cancel.
    for j,k in enumerate(ix):
        if not 0<=k<len(data):
            return [3,0,3*j+1,3*j+2]
        if not -2**31<=sum(data[i] for i in ix[:j+1])<2**31:
            return [4,0,3*j+2,3*j+3]
    return [0,sum(data[i] for i in ix),3*len(ix),3*len(ix)+1]


def review(public=PUBLIC,clean=CLEAN):
    for p,h in read(public/'sources.json').items():
        require(sha((public/'snapshot'/(p.replace('/','_')+'.txt')).read_bytes())==h,p)
    rows=read(public/'all.json')
    by={r['name']:r for r in rows}
    stage_a=read(public/'a.json')
    require(len(by)==len(rows)==98 and rows[:len(stage_a)]==stage_a and len(stage_a)==66,'gate')
    calls=defaultdict(dict)
    elapsed=Counter()
    writes=Counter()
    for i,line in enumerate(gzip.open(public/'raw.jsonl.gz'),1):
        r=json.loads(line)
        role,name=r['role'],r['name']
        require(r['seq']==i and r['code']==0 and role not in calls[name],name)
        elapsed[role]+=r['wall_ns']
        writes[role]+=r['write_ns']
        if role not in ('compile','version'):
            calls[name][role]={k:base64.b64decode(v,validate=True) for k,v in r['raw'].items()}
            if role=='native-generator':
                calls[name][role]['options']=list(map(int,r['args'][1:4]))
        else:
            del calls[name]
    require(set(calls)==set(by),'missing processes')
    out={}
    source={}
    image={}
    payload={}
    statuses=Counter()
    for key,entry in calls.items():
        receipt=by[key]
        which,=[k for k in entry if k.startswith('s0-')]
        request=nums(entry[which]['request.txt'])
        label=json.loads(entry[which]['stdout'])
        require(label['fault'] is None and label['stats']['steps']==receipt['s0_steps']
                and not label['stats']['live_buffers'] and not label['stats']['live_bytes'],key)
        seq=list(map(int,label['output']))
        if which=='s0-seed':
            source[key]=request
            require(seq==lower(request) and len(seq)==receipt['words'],key,'boot')
            out[key]=seq
        elif which=='s0-machine':
            native=entry['native-generator']
            meta=nums(native['stderr'])
            result=nums(native['stdout'])
            body=nums(native['image'])
            data=nums(native['source'])
            require(request==native['options']+[len(body)]+body+data,key,'rewritten')
            require(seq==meta[:4]+result and meta[4:]==receipt['qpc'] and
                    meta[:4]==[receipt[k] for k in ('status','ticks','staged','starts')],key,'paths')
            require(len(result)==receipt['words'] and sum(receipt['freq'].values())==meta[1]
                    and sha(native['stdout'])==receipt['sha256'],key,'cost')
            require((not native['stdout']) if meta[0] else meta[2]==len(result),key,'partial')
            image[key],source[key],out[key],payload[key]=body,data,result,native['stdout']
            statuses[meta[0]]+=1
        else:
            require(seq[-4:]==receipt['result'] and seq[:-4]==list(range(seq[-1])),key,'PC')
            if key.startswith('literal-'):
                require(seq[-3]==int(key[len('literal-'):]),key)
                require(request[3:]==out[key.replace('literal-','constant-')],key)
                continue
            native=entry['native-consumer']
            require(nums(native['stdin'])==request and nums(native['stdout'])==seq,key,'use')
            generator=key[4:] if key.startswith('use-') else 'retry-clean'
            code=out[generator]
            n=request[2]
            data=request[3+n:]
            if key=='wrong-constant':
                require(request[5]!=code[2] and seq[-3]==data[1]!=data[0],key)
                continue
            require(request[:3]==[3,8192,len(code)] and request[3:3+n]==code,key,'link')
            require(seq[-4:]==expected(source[generator],data),key,'math')
    asm=source['seed-assembler']
    good=lower(asm)
    for k in ('g1','g2','rename','restore'):
        require(lower(source[k])==good==out[k]==image[k],k,'not same body')
    require(source['g1']==source['g2']==asm!=source['rename'] and payload['g2']==payload['g1']
            ==(public/'g2.txt').read_bytes(),'generation')
    for k in ('pull','stream'):
        require(lower(source['seed-'+k])==out['rebuild-'+k]==image['third-'+k]
                and image['rebuild-'+k]==good,k)
    for k in ('negative-build','negative-rebuild'):
        require(lower(source[k])==out[k]!=good,k)
    require(out['negative-build']==out['negative-rebuild']==image['negative-rebuild']
            ==image['negative-wrong'] and image['negative-clean']==good
            and source['negative-clean']==source['negative-wrong']
            and by['negative-clean']['status']==7 and out['negative-wrong']==[4,0,0,0],
            'false acceptance')
    totals={}
    for mode,method in [(5,'pull'),(6,'stream')]:
        cases=[k for k in by if k.startswith('sum-') and k.endswith('-'+str(mode))]
        require(len(cases)==11,'pairs')
        for k in cases:
            ix=source[k]
            require(image[k]==out['seed-'+method] and ix==source[k[:-1]+'5']
                    and out[k]==out[k[:-1]+'6'] and len(out[k])==12*len(ix)+4,k,'plan')
            require(out[k][-4:]==[4,3,0,0] and all(
                out[k][12*j:12*j+12]==[0,1,index,0,1,2,1,0,2,3,3,2]
                for j,index in enumerate(ix)),k,'projection')
        sums={f:sum(by[k][f] for k in cases) for f in ('ticks','starts','words','s0_steps')}
        sums['native_ns']={key:sum(round(1e9*by[k]['qpc'][j]/by[k]['qpc'][0]) for k in cases)
                           for j,key in enumerate(('read','load','execute','write'),1)}
        totals[method]=sums
    require(set(statuses)==set(range(8)),'fault classes')
    inputs=read(clean/'inputs.json')
    for f,h in inputs['required'].items():
        require(sha((ROOT/f).read_bytes())==h,f)
    stages={}
    for key,rc in [('normal',0),('damage',11),('padding',13),('recovery',0)]:
        directory=clean/key
        job=read(directory/'job.json')
        require(job['code']==rc and job['before']['guest.exe']==inputs['guest_sha256'],key)
        for file in ('original.words','reverse.ma','data.txt'):
            require(job['before'][file]==sha((directory/file).read_bytes()),key,file)
        for file in ('examples/b2/assembler.ma','experiments/b2/chain.cmd'):
            require(job['before'][Path(file).name]==inputs['required'][file],key,file)
        task=(directory/'reverse.ma').read_bytes()
        seed=(directory/'original.words').read_bytes()
        require((seed==payload['g2'])==(key!='damage') and
                lower(nums(task))==lower(nums((clean/'normal/reverse.ma').read_bytes())),key,'source')
        stages[key]={}
        for i,label in enumerate(('g3','g4','task','result')):
            info=directory/(label+'.status')
            raw=directory/(label+'.words')
            if rc and i>rc-11:
                require(not info.exists() and not raw.exists(),key,'unexpected continuation')
                continue
            v=nums(info.read_bytes())[:4]
            stages[key][label]=v
            if rc and i==rc-11:
                require(v==([2,0,0,0] if rc==11 else [5,65536,28,1]) and not raw.read_bytes(),
                        key,'fault')
            else:
                require(v[0]==0 and v[2]==len(nums(raw.read_bytes())),key,'receipt')
                if i<2:
                    require(raw.read_bytes()==seed,key,'rebuild')
                elif i==2:
                    require(nums(raw.read_bytes())==lower(nums(task)),key,'assembly')
                else:
                    require(nums(raw.read_bytes())==nums((directory/'data.txt').read_bytes())[::-1],
                            key,'reverse')
    return dict(ccl_calls=len(by),processes=sum(map(len,calls.values()))+3,
                elapsed_ns=elapsed,write_ns=writes,generator_status=statuses,paired=totals,
                image_words=len(good),native_sha256=sha(payload['g2']),bad_image_sha256=sha(payload['negative-rebuild']),
                negative_fixed_point=True,standalone=stages)


if __name__=='__main__':
    print(json.dumps(review(),indent=2))
