"""Small local entry. Reuse F's measured process, call log, E1 and seals."""
import sys, os, time, traceback, shutil
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT/'experiments/receipt-learning/v1'
sys.path.append(str(OLD))
import run as base
from run import Meter, require, put, get, rows, size, digest, check_seal, hashes
APP = base.APP = ROOT/'examples/applicability/learn.cclng'
STORE = base.STORE = ROOT/'docs/evidence/applicability'

def files():
    paths = [*HERE.glob('*.py'), HERE/'contract.md', OLD/'run.py', OLD/'chain.py',
             OLD/'world.py', base.BIN, base.E1, base.Q, ROOT/'experiments/d0/v1/engine.py',
             ROOT/'experiments/e1/v1/meter.py',ROOT/'experiments/e1/v1/oracle.py']
    if APP.exists():
        paths.append(APP)
    return {p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in paths}

class Session(base.Session):
    def guard(self):
        m = self.job.sample()
        require(m['cpu']+self.prev['cpu'] < 405 and m['wall']+self.prev['wall'] < 880
                and self.volume < 29*2**20 and self.prev['calls']+self.count < 1000, 'resource stop')

def main(name):
    job = Meter()
    mode = name.split('-')[0]
    require(mode in ('pre','dev','public','verify') and name.isascii() and
            name.replace('-','').isalnum() and not sys.flags.optimize,'batch')
    STORE.mkdir(exist_ok=True)
    prior = dict(cpu=0,wall=0,calls=0)
    ok = {}
    for b in STORE.iterdir():
        check_seal(b)
        end = get(b/'end.json')
        for k in prior:
            prior[k] += end[k]
        if end['status']=='ok':
            ok[b.name] = get(b/'start.json')['files']
    src = files()
    require(prior['cpu']<405 and prior['wall']<880 and size(STORE)<29*2**20,'budget')
    require(digest(base.BIN.read_bytes())==base.EXE,'binary')
    if mode in ('dev','public'):
        require(any(n.startswith('pre-') and all(src.get(k)==v for k,v in ref.items())
                    for n,ref in ok.items()),'preflight')
    if mode=='public':
        require(name=='public-01' and prior['calls']+750<=1000 and any(
            n.startswith('dev-') and v==src for n,v in ok.items()),'same source gate')
    if mode=='verify':
        require(ok.get('public-01')==src,'comparison source')
    d = STORE/name
    d.mkdir()
    status = 'error'
    try:
        put(d/'start.json',dict(prior=prior,files=src,mode=mode,python=sys.version,
                               pid=os.getpid(),start=time.time(),job_limit=512*2**20))
        for rel in src:
            if ROOT/rel!=base.BIN:
                dest = d/'snapshot'/rel
                dest.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/rel,dest)
        if mode=='pre':
            from preflight import check
            check(d)
        else:
            from audit import review
            if mode!='verify':
                from trial import play
                s = Session(d,mode)
                s.job = job
                play(s,mode=='dev')
                s.guard()
            review(STORE/'public-01' if mode=='verify' else d,d,mode=='dev')
        require(src==files() and size(STORE)<31*2**20,'drift or size')
        status = 'ok'
    except BaseException:
        (d/'failure.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
    finally:
        seal = hashes(d)
        p = d/'attempts.jsonl'
        v = dict(**job.sample(),status=status,finish=time.time(),calls=len(rows(p)) if p.exists() else 0)
        put(d/'end.json',v)
        seal['end.json'] = digest((d/'end.json').read_bytes())
        put(d/'seal.json',seal)
        print(name,v,size(STORE),flush=True)

if __name__=='__main__':
    main(*sys.argv[1:])
