"""Run from repository root with python -B -X utf8 experiments/e1/v1/run.py dev|freeze|formal."""
import sys,time,json,hashlib,subprocess,platform,traceback,base64
from pathlib import Path
from meter import Meter
import cases,oracle

ROOT=Path('docs/evidence/e1-v0.1')
SRC=Path('examples/e1/lineage.cclng')
OLD=Path('examples/evidence-mini/evidence-en.cclng')
DEMO=OLD.with_name('demo.txt')
HERE=Path('experiments/e1/v1')
BUILD=Path('target/entry-build/experience-directed-04')
BIN=BUILD/'bin/ccl.exe'
PLAN=Path('docs/cognition/e1-v0.1.md')
FIELDS='kind slot version source world begin end prop sign a b'.split()

def blob(obj):
    return (json.dumps(obj,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode()

def sha(b):
    return hashlib.sha256(b).hexdigest()

def put(path,b):
    with path.open('xb') as f:
        f.write(b)

def load(path):
    return json.loads(path.read_bytes())

def identity():
    receipt=load(BUILD/'receipt.json')
    files=receipt['source_before']['files']['build']
    for path,h in files.items():
        if sha(Path(path).read_bytes())!=h:
            raise RuntimeError('Build input changed: '+path)
    if sha(BIN.read_bytes())!=receipt['binary']['sha256']:
        raise RuntimeError('wrong executable')
    paths=[SRC,OLD,DEMO,PLAN,BIN,BUILD/'receipt.json',BUILD/'rustc-version.stdout.log',
           *sorted(HERE.glob('*.py'))]
    return dict(files={p.as_posix():sha(p.read_bytes()) for p in paths},
                build=files,python=sys.version,platform=platform.platform())

def frame(c,rows):
    return ints([len(rows),*c['query'],*(r[k] for r in rows for k in FIELDS)])

def ints(values):
    return ''.join(str(x)+'\n' for x in values).encode()

def states(lines):
    vals=list(map(int,lines))
    found=[]
    while vals:
        tag,size=vals[:2]
        if tag==900 or size<0 or len(vals)<2+size:
            raise ValueError('invalid legacy frame')
        if tag==200:
            found.append(vals[7])
        vals=vals[2+size:]
    if tag!=400:
        raise ValueError('missing trailer')
    return found

def projection(c):
    q=c['query'][2]
    flat=oracle.expected(c,c['rows'],flat=True)
    edges=[r for r in flat['nodes'] if r[5]==q]
    data=[1,2,len(edges)+1]
    for i,r in enumerate(edges):
        data.extend([1,i,r[3],1,r[6],0,1])
    return ints(data+[3,0,0,1]),flat

def controls(c,ref,key):
    start=time.process_time()
    timer=time.perf_counter()
    data,flat=projection(c)
    q=c['query'][2]
    active={}
    for r in c['rows']:
        if r['kind']==10:
            del active[r['slot']]
        else:
            active[r['slot']]=r
    w,t=c['query'][:2]
    x,y,z=c['query'][4:]
    claims={r['sign'] or (1 if x+y==z else -1) for r in active.values() if r['prop']==q and
            r['world']==w and r['begin']<=t<=r['end']}
    ignore=int(1 in claims)+2*int(-1 in claims)
    votes=[r[6] for r in ref['nodes'] if r[5]==q]
    last=0 if not votes else (1 if votes[-1]==1 else 2)
    prep=time.process_time()-start
    prep_wall=time.perf_counter()-timer
    out=call(key+'-mini',OLD,data)
    actual=states(out['output'])
    if actual!=[flat['answer'][3]]:
        raise ValueError('legacy projection mismatch')
    return dict(row_only=actual[0],last=last,ignore=ignore,refuse=0,projection_cpu=prep,projection_wall=prep_wall)

def total_bytes():
    return sum(p.stat().st_size for p in ROOT.rglob('*') if p.is_file())

def guard():
    now=meter.sample()
    if prior_cpu+now['cpu']>585 or prior_wall+now['wall']>1780 or total_bytes()>62*1024**2:
        raise RuntimeError('stop reserve reached')

def call(key,source,data,fault=False):
    guard()
    file=batch/(key+'.txt')
    put(file,data)
    command=[str(BIN),'run',str(source),'--input',str(file),'--no-project','--json',
             '--steps','1' if fault else '2000000','--output-bytes','65536']
    before=meter.sample()
    with subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
        timeout=False
        try:
            raw,err=p.communicate(timeout=5)
        except subprocess.TimeoutExpired:
            timeout=True
            p.kill()
            raw,err=p.communicate()
    after=meter.sample()
    record=dict(key=key,command=command,input_sha=sha(data),exit=p.returncode,timeout=timeout,
                stdout64=base64.b64encode(raw).decode(),stderr64=base64.b64encode(err).decode(),
                job_cpu_delta=after['cpu']-before['cpu'],wall=after['wall']-before['wall'],
                job_peak_to_date=after['peak_commit'])
    with (batch/'calls.jsonl').open('ab') as f:
        f.write(blob(record))
    if timeout or err or p.returncode!=int(fault):
        raise RuntimeError(f'{key} process failure: {raw[:400]!r} {err[:200]!r}')
    got=json.loads(raw)
    if got['stats']['live_buffers'] or got['stats']['live_bytes']:
        raise RuntimeError('live buffers at exit')
    if fault:
        if got['fault']['code']!='E_STEPS' or got['output']:
            raise RuntimeError('wrong injected fault')
    elif got['fault'] is not None:
        raise RuntimeError('unexpected fault')
    return got

def examine(c,key):
    trace=[]
    result=dict(id=key,trace=trace,hand=c['hand'],passed=False)
    try:
        rows=c['rows']
        for n in range(min(1,len(rows)),len(rows)+1):
            prefix=rows[:n]
            data=frame(c,prefix)
            item=dict(n=n)
            trace.append(item)
            start=time.process_time()
            timer=time.perf_counter()
            oracle.verify_input(c,prefix,data)
            try:
                ref=oracle.expected(c,prefix)
            except ValueError:
                ref={'reject':True}
            if c['inject']:
                ref={'fault':'E_STEPS'}
            item['expected']=ref
            item['oracle_cpu']=time.process_time()-start
            item['oracle_wall']=time.perf_counter()-timer
            out=call(f'{key}-{n:02d}',SRC,data,c['inject'])
            got={'fault':out['fault']['code']} if out['fault'] else oracle.decode(out['output'])
            item.update(actual=got,match=got==ref)
            if 'answer' in got:
                lines=[str(x) for node in ref['nodes'] for x in [110,*node]]
                lines.extend(['200',*map(str,ref['answer']),ref['text']])
                item['match'] &= lines==out['output']
        result['label']=oracle.label(got)
        if 'answer' in ref and ref['answer'][4]==0:
            compare=controls(c,ref,key)
            result['controls']=compare
            result['different']={k:compare[k]!=ref['answer'][3] for k in ('row_only','last','ignore','refuse')}
        result['passed']=all(r['match'] for r in trace) and result['label']==c['hand']
    except Exception:
        result['error']=traceback.format_exc()
    return result

def run(group):
    demo=states(call('legacy-demo',OLD,DEMO.read_bytes())['output'])
    if demo!=[0,1,3,2,3,1]:
        raise ValueError(('legacy demo',demo))
    results=[]
    for i,c in enumerate(group):
        guard()
        result=examine(c,f'{i//4+1:02d}-{i%4+1}')
        results.append(result)
        with (batch/'results.jsonl').open('ab') as f:
            f.write(blob(result))
        if not result['passed']:
            print(result.get('error',result.get('label','missing'))[:900])
            if len(results)<=2 and 'error' in result:
                break
    differences={k:[r['id'] for r in results if r.get('different',{}).get(k)]
                 for k in ('row_only','last','ignore','refuse')}
    passed=len(group)==len(results) and all(r['passed'] for r in results)
    if phase=='formal':
        passed=passed and all(differences.values()) and '01-2' in differences['row_only']
    return dict(passed=passed,demo=demo,planned=len(group),attempted=len(results),
                missing=len(group)-len(results),matched=sum(r['passed'] for r in results),
                differences=differences)

def execute():
    guard()
    stamp=identity()
    put(batch/'identity.json',blob(stamp))
    if phase=='dev':
        for path in [SRC,PLAN,*HERE.glob('*.py')]:
            put(batch/(path.name+'.source.txt'),path.read_bytes())
    if phase=='dev':
        group=cases.public()
        put(batch/'public.json',blob(group))
        return run(group)
    freeze=ROOT/'freeze'
    if phase=='freeze':
        import formal_cases
        group=formal_cases.formal()
        if len(group)!=48 or not load(sorted(ROOT.glob('dev-*/summary.json'))[-1])['passed']:
            raise ValueError('development gate')
        def key(c):
            return blob({k:v for k,v in c.items() if k!='hand'})
        if len(set(map(key,group)))!=48 or set(map(key,group)) & set(map(key,cases.public())):
            raise ValueError('overlap or duplicates')
        put(batch/'cases.json',blob(group))
        for name in stamp['files']:
            if name!=BIN.as_posix():
                dst=batch/'inputs'/name
                dst.parent.mkdir(exist_ok=True,parents=True)
                put(dst,Path(name).read_bytes())
        manifest={p.relative_to(batch).as_posix():sha(p.read_bytes()) for p in batch.rglob('*') if p.is_file()}
        put(batch/'manifest.json',blob(manifest))
        return dict(passed=True,seal=sha(blob(manifest)))
    manifest=freeze/'manifest.json'
    if sha(manifest.read_bytes())!=sys.argv[2] or not load(freeze/'summary.json')['passed']:
        raise ValueError('bad seal')
    for name,h in load(manifest).items():
        if sha((freeze/name).read_bytes())!=h:
            raise ValueError('changed frozen bytes')
    if stamp!=load(freeze/'identity.json'):
        raise ValueError('source or platform changed')
    report=run(load(freeze/'cases.json'))
    if identity()!=stamp:
        raise RuntimeError('identity changed')
    return dict(report,seal=sys.argv[2])

if __name__=='__main__':
    phase=sys.argv[1]
    if phase not in ('dev','freeze','formal'):
        raise ValueError(phase)
    ROOT.mkdir(parents=True,exist_ok=True)
    old=[load(p/'summary.json') for p in ROOT.iterdir() if p.is_dir()]
    prior_cpu=sum(r['cpu'] for r in old)
    prior_wall=sum(r['wall'] for r in old)
    if phase=='dev' and (ROOT/'freeze').exists():
        raise RuntimeError('closed')
    batch=ROOT/(f'dev-{len(old)+1:02d}' if phase=='dev' else phase)
    meter=Meter()
    batch.mkdir()
    try:
        summary=execute()
    except Exception:
        summary=dict(passed=False,error=traceback.format_exc())
    summary.update(argv=sys.argv,utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),
                   bytes_before_summary=total_bytes(),**meter.sample())
    put(batch/'summary.json',blob(summary))
    print(blob(summary).decode())
    sys.exit(0 if summary['passed'] else 1)
