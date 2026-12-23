"""Audit saved process records, without importing the harness or using the CCL entry."""
from base64 import b64decode
from collections import Counter
from hashlib import sha256
from pathlib import Path
import gzip
import json
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT/'docs/evidence/b4'
sys.path.insert(0,str(ROOT))
from experiments.b2d import oracle


def require(ok, *detail):
    if not ok:
        raise ValueError(detail)


def read(p):
    return json.loads(p.read_bytes())


def numbers(data):
    return list(map(int,data.split()))


def source_result(src,data,fuel,cap,slots):
    # Run *source rows*, following names to declaration sites. No image PC or lowering.
    rows = [src[i:i+4] for i in range(0,len(src),4)]
    labels = {a:index for index,(op,a,_,__) in enumerate(rows) if not op}
    store = {0:len(data)}
    memory = {}
    staged = []
    pc = ticks = 0

    def finish(code,ret=0):
        return [code,ticks,len(staged),ret]+([] if code else staged)
    while ticks<fuel:
        op,a,b,c = rows[pc]
        pc += 1
        if not op:
            continue
        ticks += 1
        x,y = store.get(a,0),store.get(b,0)
        if op==1:
            store[a] = b
        elif op==2:
            if not 0<=y<len(data):
                return finish(3)
            store[a] = data[y]
        elif op==3:
            if not -(1<<31)<=x+y<(1<<31):
                return finish(4)
            store[a] = x+y
        elif op==4:
            if x<y:
                pc = labels[c]
        elif op==5:
            return finish(7 if x else 0,x)
        elif op==6:
            if len(staged)==cap:
                return finish(6)
            staged.append(x)
        elif op in (7,8):
            if not 0<=y<slots:
                return finish(8)
            if op==7:
                store[a] = memory.get(y,0)
            else:
                memory[y] = x
        else:
            raise ValueError('unknown row')
    return finish(5)


def classify(req):
    invalid = [1,0,0,0]
    if len(req)<8:
        return invalid
    ver,mode,s,i,n,f,c,m = req[:8]
    if (ver!=1 or mode!=8 or s not in range(4,601,4) or i not in range(4,513,4)
            or n not in range(601) or f not in range(65537) or c not in range(513)
            or m not in range(301) or len(req)!=8+s+i+n or
            any(v.bit_length()>32 or v not in range(-2**31,2**31) for v in req[8:])):
        return invalid
    source,image,data = parts(req)
    if not oracle.legal(image,8):
        return [2,0,0,0]
    if oracle.assemble(source)!=image:
        return [9,0,0,0]
    return source_result(source,data,f,c,m)


def parts(req):
    a = 8+req[2]
    b = a+req[3]
    return req[8:a],req[a:b],req[b:]


def unpack(row):
    return {k:b64decode(v,validate=True) for k,v in row['raw'].items()}


def inputs(folder,failed=False):
    with zipfile.ZipFile(folder/'snapshot.zip') as z:
        source = read(folder/'sources.json')
        require(sorted(z.namelist())==sorted(source),'snapshot members')
        for k,h in source.items():
            require(sha256(z.read(k)).hexdigest()==h,k)
            if failed and k=='examples/b4/verify_run.cclng':
                continue  # The E_NAME snapshot predates the variable rename.
            current = sha256((ROOT/k).read_bytes()).hexdigest()
            if current!=h:
                # Only the two offline readers have a recorded post-run revision.
                require(k in ('experiments/b4/review.py','experiments/b4/check_link.py'),k,'changed')
                change = read(BASE/'audit-correction.json')['readers'][k]
                require(change=={'snapshot':h,'current':current},k,'reader drift')
    with gzip.open(folder/'raw.jsonl.gz') as stream:
        logs = [json.loads(line) for line in stream]
    require([r['seq'] for r in logs]==list(range(1,len(logs)+1)),'sequence')
    require([r['role'] for r in logs[:2]]==['version','compile'],'build')
    require(all(not r['code'] for r in (logs[:-1] if failed else logs)),'exit')
    require(sum(r['role'].startswith('s0-') for r in logs)==read(folder/'final.json')['calls'],'calls')
    return logs[2:]


def audit(folder):
    logs = inputs(folder)
    rows = read(folder/'rows.json')
    requests,results,metrics = {},{},{}
    counts = Counter()
    statuses = Counter()
    for record in logs:
        name,role = record['name'],record['role']
        raw = unpack(record)
        counts[role] += 1
        if role=='native':
            a = record['args']
            image = numbers(raw['image'])
            req = [int(a[1]),int(a[2]),int(a[3]),len(image),int(a[6])]+image+numbers(raw['source'])
            meta = numbers(raw['stderr'])
            require(req==requests[name] and len(meta)==9 and meta[4:]==rows[name]['qpc']
                    and meta[:4]+numbers(raw['stdout'])==results[name],name,'C99')
            continue
        req = numbers(raw['request.txt'])
        report = json.loads(raw['stdout'])
        actual = list(map(int,report['output']))
        stats = report['stats']
        require(name not in results and report['fault'] is None and
                not stats['live_bytes'] and not stats['live_buffers'],name)
        if role=='s0-checked':
            require(record['args'][2]=='verify_run.cclng' and name.startswith(('check/','frame/')),name)
            expected = classify(req)
            statuses[expected[0]] += 1
        else:
            require(record['args'][2]=='machine.cclng' and req[0]==8,name)
            _,fuel,cap,length,slots = req[:5]
            expected = oracle.replay(req[5:5+length],req[5+length:],8,fuel,cap,slots)[0]
        require(actual==expected and actual[:4]==rows[name]['state']
                and len(actual)-4==rows[name]['committed'],name,'receipt')
        for field,key in [('steps','s0_steps'),('peak_bytes','peak_bytes')]:
            require(stats[field]==rows[name][key],name,key)
        requests[name],results[name] = req,actual
        metrics[name] = [stats['steps'],stats['peak_bytes'],len(raw['request.txt']),record['wall_ns']]
    require(set(rows)==set(results) and counts=={'s0-checked':57,'s0-producer':13,
            's0-machine':24,'native':24},'coverage',counts)
    paired = {}
    for name in requests:
        if not name.startswith('direct/'):
            continue
        key = name[7:]
        other = 'check/'+key
        fused = requests[other]
        src,img,data = parts(fused)
        require(requests[name]==[8,fused[5],fused[6],len(img),fused[7]]+img+data,key,'different request')
        if key.startswith('bug-'):
            require(results[other]==[9,0,0,0] and results[name][0]==0,key)
        else:
            require(results[name]==results[other],name)
            paired[key] = dict(direct=metrics[name],checked=metrics[other])
    # Bind all links by actual words, including the source passed as the producer's data.
    good = results['make/reverse'][4:]
    bad = results['make/bug'][4:]
    require(results['make/reverse']==results['make/again'] and results['make/bug']==results['make/bug-again']
            and [(i,x,y) for i,(x,y) in enumerate(zip(good,bad,strict=True)) if x!=y]==[(27,1,7)],'repeat')
    t = numbers((ROOT/'docs/evidence/b2d/public-01/table.words').read_bytes())
    for name in (k for k in requests if k.startswith('make/')):
        req = requests[name]
        generator = req[5:5+req[3]]
        target = oracle.assemble(req[5+req[3]:])
        if name.startswith('make/bug'):
            require(generator==t[:335]+[1]+t[336:] and target==good,name)
        else:
            require(generator==t and target==results[name][4:],name)
    for key in ['pair','empty','one','changed','tight']:
        s,i,d = parts(requests['check/'+key])
        require(i==good and parts(requests['check/bug-'+key])==(s,bad,d)
                and s==requests['make/reverse'][5+len(t):]==requests['make/bug'][5+len(t):],key)
    for key in ('table2','child'):
        s,i,d = parts(requests['check/'+key])
        if key=='table2':
            require(s==requests['make/table2'][5+len(t):] and i==results['make/table2'][4:] and i!=t,key)
        else:
            require(s==parts(requests['check/table2'])[2] and i==results['check/table2'][4:]
                    and d==[12,-5] and results['check/child'][4:]==[24],key)
    require(results['check/restore']==results['check/pair'] and
            requests['check/restore']==requests['check/pair'],'restore')
    require(all(results['check/'+k][4:]==[v] for k,v in
                [('alias',24),('first',16),('unused',24),('maximum',-2147483648),('count',2)]),'outputs')
    require(len(requests['check/maximum'])==1720,'maximum')
    require(sum(n for k,n in statuses.items() if k in (1,2,9))==38 and
            sum(1 for k,v in results.items() if k.startswith('check/') and v[0] and v[2]==1)==7,'refusals')
    policy = read(folder/'policy.json')
    require(len(policy)==10 and all(x is True for x in policy.values()),'policy records')
    return dict(calls=len(rows),counts=dict(counts),status={str(k):v for k,v in sorted(statuses.items())},
                source_runs=len(paired),before_fetch_rejections=38,failed_after_stage=7,policy_records=len(policy),
                wrong_word=[27,1,7],chain=[len(results['make/table2'])-4,len(results['check/table2'])-4,24],
                cost_fields=['s0_steps','peak_bytes','input_bytes','wall_ns'],
                costs=paired,build={k:metrics[k] for k in metrics if k.startswith('make/')},
                controls={k:results[k] for k in results if k.startswith(('direct/bug-','check/bug-'))})


def history():
    f = BASE/'public-01'
    logs = inputs(f,True)
    require(len(logs)==2 and logs[-1]['code']==1 and
            json.loads(unpack(logs[-1])['stdout'])['diagnostic']['code']=='E_NAME','failure')
    return audit(BASE/'public-02')


if __name__=='__main__':
    if sys.argv[1:]==['--record']:
        from experiments.e1.v1.meter import Meter
        meter = Meter()
        try:
            result = history()
            with (BASE/'review.json').open('x',encoding='utf8') as out:
                json.dump(result,out,indent=2)
                out.write('\n')
        finally:
            with (BASE/'audit-meter.jsonl').open('a',encoding='utf8') as out:
                print(json.dumps(meter.sample()),file=out)
    elif len(sys.argv)==1:
        result = history()
        require(result==read(BASE/'review.json'),'audit drift')
    else:
        if len(sys.argv)!=2 or not sys.argv[1].isascii() or not sys.argv[1].replace('-','').isalnum():
            raise SystemExit('expected a local batch name')
        result = audit(BASE/sys.argv[1])
        for field,value in read(BASE/'review.json').items():
            if field not in ('costs','build'):
                require(result[field]==value,field)
    print(result['counts'],result['status'])
