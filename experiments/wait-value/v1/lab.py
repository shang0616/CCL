"""F v0.3. Bounded batches based on the F v0.2 Job and ledger entry point."""
from pathlib import Path
import sys, time, traceback, shutil, os
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
OLD=ROOT/'experiments/receipt-learning/v1'
sys.path.append(str(OLD))
import run as infra
from run import Meter, check_seal, hashes, size, get, put, rows, append, digest, packed, require
V2=ROOT/'experiments/recheck/v1'
sys.path.insert(1,str(V2))
STORE=ROOT/'docs/evidence/wait-value'
PLAN=ROOT/'docs/cognition/wait-value-v1.md'
APP=ROOT/'examples/wait-value/plan.cclng'
infra.APP,infra.STORE=APP,STORE

def files():
    src=[*HERE.glob('*.py'),V2/'live.py',V2/'policies.py',V2/'judge.py',ROOT/'examples/recheck/schedule.cclng',PLAN,OLD/'run.py',OLD/'chain.py',OLD/'world.py',
         infra.E1,infra.BIN,infra.Q,ROOT/'experiments/d0/v1/engine.py',
         ROOT/'experiments/e1/v1/meter.py',ROOT/'experiments/e1/v1/oracle.py']
    if APP.exists():
        src.append(APP)
    return {f.relative_to(ROOT).as_posix():digest(f.read_bytes()) for f in src}

class Session(infra.Session):
    def guard(self):
        super().guard()
        require(self.job.sample()['wall']+self.prev['wall']<1775,'wall budget')
    def checkpoint(self):
        self.volume=size(STORE)
        self.guard()

def main(name):
    job=Meter()
    mode=name.split('-')[0]
    require(mode in ['pre','dev','public','verify','analysis'] and name.isascii()
        and name.replace('-','').isalnum() and not sys.flags.optimize,'invalid mode')
    STORE.mkdir(exist_ok=True)
    prev=dict(cpu=0,wall=0,calls=0)
    ok=[]
    for f in STORE.iterdir():
        check_seal(f)
        v=get(f/'end.json')
        for k in prev:
            prev[k]+=v[k]
        if v['status']=='ok':
            ok.append(f)
    require(prev['cpu']<870 and prev['wall']<1760 and size(STORE)<55*2**20,'prior stop')
    d=STORE/name
    d.mkdir()
    status='error'
    try:
        sources=files()
        put(d/'start.json',dict(prior=prev,files=sources,start=time.time(),python=sys.version,
                 pid=os.getpid(),mode=mode,job_limit=512*2**20))
        require(digest(infra.BIN.read_bytes())==infra.EXE,'binary identity')
        for rel in sources:
            if ROOT/rel!=infra.BIN:
                target=d/'snapshot'/rel
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/rel,target)
        if mode=='pre':
            from exact import check
            check(d)
        elif mode in ('public','dev'):
            require(any(x.name.startswith('pre-') and get(x/'start.json')['files'][PLAN.relative_to(ROOT).as_posix()]
                     ==digest(PLAN.read_bytes()) for x in ok),'pre required')
            if mode=='public':
                require(name=='public-01' and prev['calls']+920<=1600,'public gate')
                require(any(x.name.startswith('dev-') and get(x/'start.json')['files']==sources for x in ok),'same-source dev gate')
            from trial import play
            s=Session(d,mode)
            s.job=job
            play(s,mode=='dev')
            s.checkpoint()
            from verify import review
            review(d,d,mode=='dev')
        elif mode=='verify':
            from verify import review
            review(STORE/'public-01',d,False)
        else:
            from aggregate import summarize
            summarize(STORE/'public-01',d)
        require(files()==sources,'source drift')
        status='ok'
    except BaseException:
        (d/'failure.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
    finally:
        path=d/'attempts.jsonl'
        total=len(path.read_bytes().splitlines()) if path.exists() else 0
        seal=hashes(d)
        result=dict(**job.sample(),calls=total,status=status,finish=time.time())
        put(d/'end.json',result)
        seal['end.json']=digest((d/'end.json').read_bytes())
        put(d/'seal.json',seal)
        print(name,result,size(STORE),flush=True)

if __name__=='__main__':
    sys.modules['lab']=sys.modules[__name__]
    main(*sys.argv[1:])
