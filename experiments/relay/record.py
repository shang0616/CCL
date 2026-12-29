"""External test bench only. S0 runs from two ordinary files, stdout goes directly to a new file."""
import argparse
from base64 import b64encode
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.b5.budget import Meter, read, write, digest

EX = ROOT/'examples/relay'
BIN = read(ROOT/'docs/evidence/b25/integration/environment.json')
LIMIT = read(HERE/'contract.json')['limits']


def check(ok, *detail):
    if not ok:
        raise ValueError(detail)


def pack(items):
    return ''.join(str(n)+'\n' for n in items).encode('ascii')


def words(data):
    return list(map(int,data.splitlines()))


def pre(call):
    values = words((EX/'start.ints').read_bytes())
    check(values[:5]==[311,1,3,2,4],'demo header')
    whole = call('continuous',pack([311,1,3,0,*values[4:]]))
    # Independent hand examples: action 3 crosses the boundary for max,
    # action 1 reverses the parity sampled by the vote implementation.
    trial = words(call('all',pack([311,1,4,0,*values[4:]])))
    start = 6+8*values[4]
    check(trial[start+10:start+14]==[1,3,4,9] and trial[start+30:start+34]==[2,1,1,3],trial)
    check(trial[start+60+29]==2,'stable negative')
    packet = None
    for i in range(4):
        packet = call('resume'+str(i),None if i else pack(values))
    check(packet==whole and words(whole)[-2]==1, 'restoration mismatch')
    check(call('repeat',None)==whole,'closed packet changed')
    for k,data in [('version',[311,2,*values[2:]]),('short',words(whole)[:-1]),
                   ('kind',[*values[:6],9,*values[7:]]),('seal',words(whole)[:-1]+[1])]:
        check(words(call(k,pack(data)))==[900],k)
    fake = words(whole)
    fake[start+4] = 1 if fake[start+4]!=1 else 0
    h = 0
    for v in fake[:-1]:
        h = (h*257+v+2)%1000000007
    check(words(call('relabel',pack([*fake[:-1],h])))==[900],'replay did not reject false decision')
    return dict(done=True,sha256=sha256(whole).hexdigest())


def public(call):
    shapes = [(1,[4,4,4,4,4,9]),(2,[1,1,1,1,1,-1]),(1,[2,11,3,6,4,5]),(2,[0,1,-1,0,1,0])]
    for j,(domain,x) in enumerate(shapes):
        tasks = [[domain,m,*x[i:],*x[:i]] for i in range(6) for m in range(5)]
        for order in (0,1):
            payload = sum(tasks if not order else tasks[::-1],[])
            for method in range(6):
                key = f'{j}/{order}/{method}'
                data = pack([311,1,method,0,30,*payload])
                out = call(key,data)
                check(words(out)[-2]==1,'incomplete',key)
                if order==0:
                    stats = json.loads(call(key+'/stats',data,True))
                    check(words(out)==list(map(int,stats['output'])) and not stats['fault'],key)
                if method==3:
                    packet = call(key+'/part0',pack([311,1,method,13,30,*payload]))
                    step = 1
                    while words(packet)[-2]!=1 and step<5:
                        packet = call(key+'/part'+str(step),None)
                        step += 1
                    check(packet==out,'different end state',key)
    return dict(blocks=4,orders=2,methods=6)


def run(base,stage,exe):
    meter = Meter()
    path = base/stage
    path.mkdir(exist_ok=False,parents=True)
    ledger = base/'usage.jsonl'
    past = [json.loads(s) for s in ledger.read_bytes().splitlines()] if ledger.exists() else []
    files = [EX/'main.cclng',EX/'start.ints',HERE/'contract.json',HERE/'record.py',
             ROOT/'experiments/b5/budget.py',ROOT/'experiments/e1/v1/meter.py']
    if (HERE/'audit.py').is_file():
        files.append(HERE/'audit.py')
    account = dict(stage=stage,passed=False,calls=0,python=sys.version,platform=list(sys.getwindowsversion()),
                   s0=digest(exe),source={f.relative_to(ROOT).as_posix():digest(f) for f in files})
    def guard():
        used = meter.sample()
        for k in ('cpu','wall'):
            check(used[k]+sum(p[k] for p in past)<LIMIT[k+'_s']-8,k)
        check(used['peak_commit']<=LIMIT['peak_mib']*2**20,'memory')
        check(sum(p.stat().st_size for p in base.rglob('*') if p.is_file())<(LIMIT['output_mib']-1)*2**20,'bytes')
    try:
        check(account['s0']==BIN['sha256'],'interpreter')
        guard()
        if stage.startswith('public'):
            check(any(p['passed'] and p['stage'].startswith('pre') and all(
                digest(ROOT/k)==h for k,h in p['source'].items()) for p in past),'preflight required')
        if stage.startswith('audit'):
            from audit import verify
            result = verify(base)
        else:
            (ROOT/'target').mkdir(exist_ok=True)
            with TemporaryDirectory(dir=ROOT/'target',prefix='relay-') as tmp,(path/'calls.jsonl').open('xb') as log:
                folder = Path(tmp)
                (folder/'main.cclng').write_bytes((EX/'main.cclng').read_bytes())
                def call(key,data,machine=False):
                    guard()
                    n = account['calls']
                    check(n+sum(p['calls'] for p in past)<LIMIT['calls'],'calls')
                    source = folder/(f'{n}.in' if data is not None else f'{n-1}.out')
                    if data is not None:
                        source.write_bytes(data)
                    target = folder/f'{n}.out'
                    args = [str(exe),'run','main.cclng','--no-project','--input',source.name,
                            '--steps',str(LIMIT['steps'])]+(['--json'] if machine else [])
                    account['calls'] += 1
                    with target.open('xb') as sink:
                        start = perf_counter_ns()
                        try:
                            proc = subprocess.run(args,cwd=folder,env=dict(SystemRoot=os.environ['SystemRoot'],PATH=''),
                                                  stdin=subprocess.DEVNULL,stdout=sink,stderr=subprocess.PIPE,timeout=6)
                            code,err = proc.returncode,proc.stderr
                        except subprocess.TimeoutExpired as e:
                            code,err = 'timeout',e.stderr or b''
                        elapsed = perf_counter_ns()-start
                    out = target.read_bytes()
                    row = dict(key=key,seq=n,args=args,code=code,ns=elapsed,
                               input=b64encode(source.read_bytes()).decode(),out=b64encode(out).decode(),
                               err=b64encode(err).decode())
                    log.write((json.dumps(row,separators=(',',':'))+'\n').encode())
                    log.flush()
                    check(code==0,key,err[:450],out[:170])
                    return out
                result = pre(call) if stage.startswith('pre') else public(call)
                check(digest(folder/'main.cclng')==digest(EX/'main.cclng'),'drift')
        write(path/'result.json',result)
        guard()
        account['passed'] = True
    except BaseException:
        (path/'failure.txt').write_bytes(traceback.format_exc().encode()[:8192])
        write(path/'snapshot.json',{name:(ROOT/name).read_text('utf8') for name in account['source']})
        raise
    finally:
        account.update(meter.sample())
        with ledger.open('ab') as f:
            f.write((json.dumps(account)+'\n').encode())
        print({k:v for k,v in account.items() if k!='source'})


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage')
    parser.add_argument('--exe',type=Path,default=Path(BIN['s0']))
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--record',action='store_true')
    mode.add_argument('--trial')
    args = parser.parse_args()
    check(re.fullmatch(r'(pre|public|audit)-\d\d',args.stage),'stage')
    check(args.record or re.fullmatch('[A-Za-z0-9_-]+',args.trial),'trial')
    base = ROOT/'docs/evidence/relay' if args.record else ROOT/'target'/('relay-'+args.trial)
    run(base,args.stage,args.exe.resolve())
