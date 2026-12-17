"""Run a new public preflight once, or verify the recorded artifacts offline."""
import gzip
import hashlib
import json
import platform
import sys
import traceback
from datetime import datetime,timezone
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=ROOT/'docs/evidence/l0a'
sys.path[:0]=[str(ROOT/'experiments/e1/v1'),str(ROOT/'experiments/d0/v04')]
from meter import Meter

MIB=1024*1024
LIMITS=dict(cpu=120,wall=300,peak_commit=512*MIB,bytes=32*MIB)
def pack(value):
    return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf8')
def sha(data): return hashlib.sha256(data).hexdigest()
def load(path): return json.loads(path.read_bytes())
def now(): return datetime.now(timezone.utc).isoformat()
def manifest(p):
    return {f.name:sha(f.read_bytes()) for f in p.iterdir() if f.name!='manifest.json'}

def sources():
    old=ROOT/'docs/evidence/d0-v0.4/public-02/identity.json'
    files=load(old)['files']
    for file in [old,ROOT/'docs/cognition/l0a-preflight.md',*HERE.glob('*.py')]:
        files[file.relative_to(ROOT).as_posix()]=sha(file.read_bytes())
    assert all(sha((ROOT/k).read_bytes())==v for k,v in files.items())
    return files


def launch(resume=False):
    m=Meter()
    prior=sorted(BASE.glob('public-*'))
    previous=[load(p/'ledger.json')['job'] for p in prior]
    cpu=sum(r['cpu'] for r in previous)
    wall=sum(r['wall'] for r in previous)
    used=sum(f.stat().st_size for f in BASE.rglob('*') if f.is_file())
    if cpu>=110 or wall>=280 or used>=29*MIB: raise RuntimeError('prior budget')
    folder=BASE/f'public-{len(prior)+1:02}'
    folder.mkdir(parents=True)
    def save(name,data):
        with (folder/name).open('xb') as f: f.write(pack(data)+b'\n')
    def guard():
        job=m.sample()
        if (cpu+job['cpu']>=110 or wall+job['wall']>=280
            or job['peak_commit']>=480*MIB or
            used+sum(f.stat().st_size for f in folder.iterdir())>=29*MIB):
            raise RuntimeError('resource stop')
    result={}
    try:
        files=sources()
        save('identity.json',dict(start=now(),files=files,python=sys.version,
                                  host=platform.platform(),limits=LIMITS))
        with gzip.open(folder/'sources.json.gz','xb') as z:
            z.write(pack({k:(ROOT/k).read_text(encoding='utf8') for k in files if k.startswith('experiments/l0a/')}))
        import lexical,roles,boundary
        seen=set()
        with gzip.open(folder/'events.jsonl.gz','xb') as events,gzip.open(folder/'sets.jsonl.gz','xb') as sets:
            def log(event,**kw):
                events.write(pack(dict(kind=event,**kw))+b'\n')
            def store(values):
                values=sorted(values)
                key=sha(pack(values))
                if key not in seen:
                    seen.add(key)
                    sets.write(pack([key,values])+b'\n')
                return key
            def checkpoint(stage):
                guard()
                log('checkpoint',stage=stage,job=m.sample())
                events.flush()
                sets.flush()
            checkpoint('start')
            if resume:
                last=prior[-1]
                assert manifest(last)==load(last/'manifest.json') and (last/'stop.json').exists()
                previous_id=load(last/'identity.json')['files']
                for k in previous_id:
                    if not k.startswith('experiments/l0a/'): assert files[k]==previous_id[k]
                with gzip.open(last/'events.jsonl.gz') as stream:
                    done=[t for t in map(json.loads,stream) if t['kind']=='boundary']
                assert [t['case'] for t in done]==['no_permission','false_target','fake_request']
                assert all(t['trace']['before']==t['trace']['after'] and not t['trace']['receipts'] for t in done)
                assert done[-1]['trace']['decision']['mode']=='ask'
                result['retained_failure']=dict(source=last.name,case='fake_request',
                         expected='deny',observed='ask',parent=sha((last/'manifest.json').read_bytes()))
                log('retained_failure',**result['retained_failure'])
                result['remaining']=boundary.inspect(log,files,m.sample,start=len(done))
            else:
                for layout in range(2):
                    for flip in range(2):
                        name=f'{layout}.{flip}'
                        result[name]=lexical.analyze(layout,flip,log,store,guard)
                        checkpoint(name)
                result['ordered']=roles.analyze(log)
                checkpoint('ordered')
                result['permission']=boundary.inspect(log,files,m.sample)
            checkpoint('permission')
        assert sources()==files
        save('result.json',result)
        guard()
    except BaseException:
        save('stop.json',dict(reason=traceback.format_exc(),completed=list(result)))
        raise
    finally:
        job=m.sample()
        save('ledger.json',dict(end=now(),job=job,prior_cpu=cpu,prior_wall=wall,
                                 prior_bytes=used,completed=list(result)))
        save('manifest.json',manifest(folder))
        size=sum(f.stat().st_size for f in folder.iterdir())
        print(folder,job,size,list(result))
        assert cpu+job['cpu']<=120 and wall+job['wall']<=300 and used+size<=32*MIB and job['peak_commit']<=512*MIB


def check(folder):
    assert manifest(folder)==load(folder/'manifest.json')
    files=load(folder/'identity.json')['files']
    with gzip.open(folder/'sources.json.gz') as z: snapshot=json.load(z)
    for k,digest in files.items():
        assert sha(snapshot[k].encode() if k in snapshot else (ROOT/k).read_bytes())==digest
    stopped=(folder/'stop.json').exists()
    if not stopped: assert files==sources()
    with gzip.open(folder/'sets.jsonl.gz') as z:
        sets=dict(json.loads(line) for line in z)
    assert all(sha(pack(v))==k and sorted(set(v))==v for k,v in sets.items())
    from boundary import raw
    from collections import Counter
    tally=Counter()
    scores=Counter()
    groups=Counter()
    with gzip.open(folder/'events.jsonl.gz') as z:
        for line in z:
            t=json.loads(line)
            k=t['kind']
            tally[k]+=1
            if k=='views': assert pack(t['visible'])==pack(t['mirror'])
            if k=='sets':
                assert t['forward']==t['matching']
                assert len(sets[t['forward']])==t['count_a']==t['count_b']
            if k=='order_sets': assert t['forward']==t['inverse']
            if k=='predictions':
                for model,y in t['outputs'].items():
                    scores[t['world'],t['group'],model]+=int(t['target']==y)
            if k=='boundary':
                tr=t['trace']
                groups[tr['decision']['mode']]+=1
                for call in tr['ccl']: groups[raw(call,files)]+=1
    if stopped:
        error=load(folder/'stop.json')['reason'].strip().splitlines()[-1]
        print(folder.name,'STOP',error,dict(tally))
        return
    result=load(folder/'result.json')
    if 'retained_failure' in result:
        fail=result['retained_failure']
        assert sha((BASE/fail['source']/'manifest.json').read_bytes())==fail['parent']
        assert tally['boundary']==3 and dict(groups)==result['remaining']
        print(folder.name,'remaining only',dict(groups),'previous mismatch preserved')
        return
    assert dict(groups)==result['permission']
    for (w,g,model),n in scores.items(): assert result[w]['scores'][g][model]==n
    assert tally['views']==4 and tally['sets']==4*(64+63+15+12) and tally['predictions']==64
    assert tally['order_item']==80 and tally['order_sets']==10 and tally['boundary']==6
    print(folder.name,'OK',dict(tally),len(sets),'unique sets',dict(groups))


if __name__=='__main__':
    if not __debug__: sys.exit('assertions required')
    if sys.argv[1:]==['run']: launch()
    elif sys.argv[1:]==['resume']: launch(True)
    elif sys.argv[1:]==['verify'] and list(BASE.glob('public-*')):
        for batch in sorted(BASE.glob('public-*')): check(batch)
    else: sys.exit('run.py run | resume | verify')
