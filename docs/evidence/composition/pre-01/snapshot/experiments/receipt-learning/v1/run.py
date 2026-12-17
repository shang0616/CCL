"""Single writer. A child is a fresh Windows process in the parent's Job."""
import sys, time, os
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.extend(str(ROOT/p) for p in ('experiments/e1/v1','experiments/d0/v1'))
from meter import Meter, bind, H, D, P, w
if __name__ == '__main__':
    meter = Meter()
import hashlib, json, subprocess, traceback, shutil
from engine import BIN, E1, Q, digest, packed, Bridge
STORE = ROOT/'docs/evidence/receipt-learning'
APP = ROOT/'examples/receipt-learning/choose.cclng'
PLAN = ROOT/'docs/cognition/receipt-learning-v1.md'
EXE = '61f888198188ea2075fc0b8fee17f99bbc3915761bcd01eeb85fc1a781731948'

def require(v, why):
    if not v:
        raise RuntimeError(why)

def put(path, obj):
    with path.open('xb') as f:
        f.write(packed(obj)+b'\n')

def append(path, obj):
    with path.open('ab') as f:
        f.write(packed(obj)+b'\n')

def get(path):
    return json.loads(path.read_bytes())

def rows(path):
    return [json.loads(s) for s in path.read_bytes().splitlines()]

def size(path):
    return sum(p.stat().st_size for p in path.rglob('*') if p.is_file())

def hashes(folder):
    return {p.relative_to(folder).as_posix():digest(p.read_bytes()) for p in folder.rglob('*')
            if p.is_file() and p != folder/'seal.json'}

def check_seal(folder):
    require(get(folder/'seal.json') == hashes(folder), f'seal {folder}')

def sources():
    files = [*HERE.glob('*.py'),APP,PLAN,E1,Q,BIN,ROOT/'experiments/d0/v1/engine.py',
             ROOT/'experiments/e1/v1/oracle.py',ROOT/'experiments/e1/v1/meter.py']
    return {p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in files}

class Session:
    def __init__(self, folder, phase):
        self.dir, self.phase = folder, phase
        self.job = Meter.__new__(Meter)
        self.job.start = time.perf_counter()
        self.job.h = None
        self.job.query = bind('QueryInformationJobObject',w.BOOL,H,D,P,D,P)
        self.bridge = Bridge(self.job.sample)
        self.bridge.sources[str(APP.relative_to(ROOT))] = digest(APP.read_bytes())
        self.prev = get(folder/'start.json')['prior']
        self.count = len(rows(folder/'attempts.jsonl')) if (folder/'attempts.jsonl').exists() else 0
        self.volume = size(STORE)
        self.guard()

    def guard(self):
        m = self.job.sample()
        require(m['cpu']+self.prev['cpu'] < 886 and m['peak_commit'] <= 512*2**20,'job stop')
        require(self.volume < 60*2**20, 'storage stop')

    def call(self, role, key, values):
        self.guard()
        require(self.prev['calls'] + self.count < 1600,'calls stop')
        self.count += 1
        tag = dict(id=self.count,phase=self.phase,role=role,key=key)
        append(self.dir/'attempts.jsonl',tag)
        start = time.perf_counter()
        self.bridge.calls.clear()
        try:
            if role == 'e1':
                out = self.bridge.evidence(values,5)
            else:
                out = list(map(int,self.bridge.run(APP,values)))
            return self.count, out
        finally:
            tag.update(raw=self.bridge.calls[:],duration=time.perf_counter()-start)
            append(self.dir/'calls.jsonl',tag)
            self.volume += len(packed(tag))+1
            if self.count%16 == 0:
                self.volume = size(STORE)

def main(mode, name):
    require(mode in ('pre','smoke','dev','public','verify') and name.isascii() and
            name.replace('-','').isalnum() and name.startswith(mode+'-'),'batch name')
    STORE.mkdir(exist_ok=True)
    prior = dict(cpu=0,wall=0,peak_commit=0,calls=0)
    batches = {}
    for p in STORE.iterdir():
        check_seal(p)
        old = get(p/'end.json')
        batches[p.name] = old
        for key in prior:
            prior[key] = max(prior[key],old[key]) if key=='peak_commit' else prior[key]+old[key]
    require(prior['cpu'] < 880 and prior['wall'] < 1770 and size(STORE)<58*2**20,'prior stop')
    if mode in ('dev','public'):
        need = 'pre' if mode=='dev' else 'dev'
        require(any(k.startswith(need+'-') and v['status']=='ok' for k,v in batches.items()),need)
    if mode=='public':
        require(name=='public-01' and prior['calls']+1152 <= 1600, 'one public batch')
        require(any(k.startswith('dev-') and v['status']=='ok' and
                    get(STORE/k/'start.json')['files']==sources() for k,v in batches.items()),'changed files')
    folder = STORE/name
    folder.mkdir()
    status = 'error'
    try:
        files = sources()
        put(folder/'start.json',dict(prior=prior,mode=mode,files=files,python=sys.version,
            start=time.time(),pid=os.getpid(),platform=sys.platform,job_limit=512*2**20))
        require(digest(BIN.read_bytes())==EXE and sys.flags.optimize==0,'identity')
        for rel in files:
            if (ROOT/rel)!=BIN:
                target = folder/'snapshot'/rel
                target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(ROOT/rel,target)
        phases = dict(pre=['pre'],smoke=['smoke'],dev=['probe','teach','test','audit'],
                      public=['teach','test','audit'], verify=['verify'])[mode]
        for phase in phases:
            require(sources()==files, 'source changed')
            start = meter.sample()
            print(name,phase,start,flush=True)
            with (folder/(phase+'.txt')).open('xb') as log:
                proc = subprocess.Popen([sys.executable,'-B','-X','utf8',str(HERE/'worker.py'),
                                        str(folder),phase],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
                try:
                    while proc.poll() is None:
                        now = meter.sample()
                        require(now['wall']+prior['wall']<1790 and now['cpu']+prior['cpu']<892
                                and size(STORE)<62*2**20,'stop')
                        time.sleep(.15)
                finally:
                    if proc.poll() is None:
                        proc.kill()
                        proc.wait()
                    end = meter.sample()
                    append(folder/'phases.jsonl',dict(phase=phase,start=start,end=end,
                        pid=proc.pid,exit=proc.returncode,bytes=size(folder)))
            require(proc.returncode==0,phase)
        require(sources()==files,'identity drift')
        status = 'ok'
    except BaseException:
        (folder/'failure.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
    finally:
        attempt = folder/'attempts.jsonl'
        count = len(attempt.read_bytes().splitlines()) if attempt.exists() else 0
        seal = hashes(folder)
        end = dict(**meter.sample(),status=status,calls=count,finish=time.time())
        put(folder/'end.json',end)
        seal['end.json']=digest((folder/'end.json').read_bytes())
        put(folder/'seal.json',seal)
        print(end, 'total bytes',size(STORE))

if __name__=='__main__':
    main(*sys.argv[1:])
