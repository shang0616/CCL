"""B19 local probe. 'audit --record' only reads existing files."""
from argparse import ArgumentParser
from base64 import b64encode,b64decode
from collections import Counter
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import gzip
import json
import os
import platform
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.b5 import budget
from experiments.b5.budget import digest,read,write
from experiments.b18.probe import ENV,FILES as OLD,encode,parse
from experiments.b18.link import need
from experiments.b19.permit import HISTORY
from experiments.b19.protocol import SELECT,programs,run

BASE = ROOT/'docs/evidence/b19'
LIMIT = read(HERE/'contract.json')['limits']
PARENT = HISTORY.parents[1]/'index.json'
LOCAL = [SELECT,*(HERE/p for p in ('cases.json','contract.json','permit.py','protocol.py','probe.py'))]
FILES = [*LOCAL,PARENT,HISTORY,*OLD]
PLANNED = dict(precheck=13,run=73,complete=69,review=0)


def sources():
    return {p.relative_to(ROOT).as_posix():digest(p) for p in FILES}


def command(exe,program):
    return [exe,'run',program+'.cclng','--no-project','--input','frame.txt',
            '--json','--steps',str(LIMIT['s0_steps_per_call'])]


def identity():
    return {key:sha256(data).hexdigest() for key,data in programs().items()}


def load_rows(folder):
    with gzip.open(folder/'raw.jsonl.gz') as stream:
        rows = list(map(json.loads,stream))
    need(all(row['seq']==i for i,row in enumerate(rows,1)),'sequence drift')
    return rows


def prefix(base):
    # Only the four existing calls. Do not launch a second process for any of them.
    failed = base/'run'
    need(digest(failed/'raw.jsonl.gz')=='b1617880d89d92ec8365bbd2fd5555484bd7ab250576ae61253b8ae4e516dc87'
         and digest(failed/'sources.json')=='0a1241775763574f4976e5ead4804672372648446c8636f957d94b3d9aa9f722'
         and "KeyError: 'main_faults'" in read(failed/'error.json')['traceback'],'different failure')
    old = read(failed/'sources.json')
    need(old==read(base/phase(base)/'sources.json') and
         {k for k,v in sources().items() if old.get(k)!=v}==
         {'experiments/b19/probe.py','experiments/b19/protocol.py'},'changed experiment')
    for p in LOCAL:
        need(digest(failed/(p.name+'.txt'))==old[p.relative_to(ROOT).as_posix()],'snapshot')
    need((failed/'protocol.py.txt').read_bytes().replace(b"C[group+'_faults']",b"C['pre_faults' if pre else 'faults']")
         ==(HERE/'protocol.py').read_bytes(),'protocol changes beyond key')
    data = load_rows(failed)
    need([r['name'] for r in data]==['fixed/forward','use_fixed/forward','inspect/forward','use_inspect/forward'],
         'unexpected prefix')
    return data


def unpack(row,env,name,program,words):
    raw = {k:b64decode(v,validate=True) for k,v in row['raw'].items()}
    need(row['name']==name and row['cwd']==program and
         row['args']==command(env['s0'],program) and not raw['stdin'] and not raw['stderr'] and
         raw['frame.txt']==encode(words),'trace drift',name)
    (status,result),stats = parse(row['code'],raw['stdout'],raw['stderr'])
    need(status=='OK','fault',name)
    return result,stats,raw


def execute(folder,exe,account,meter,pre,limit):
    need(digest(exe)==read(ENV)['s0'],'S0')
    env = dict(s0=str(exe),sha256=digest(exe),python=sys.version,platform=platform.platform(),
               path='',programs=identity())
    write(folder/'environment.json',env)
    if not pre:
        need(env==read(folder.parent/phase(folder.parent)/'environment.json'),'environment changed')
    saved = prefix(folder.parent) if folder.name=='complete' else []
    prior = {r['name'] for r in saved}
    if prior:
        need(env==read(folder.parent/'run/environment.json'),'prefix environment')
    images = programs()
    with TemporaryDirectory(dir=ROOT/'target',prefix='b19-') as tmp, gzip.open(
            folder/'raw.jsonl.gz','wt',encoding='utf8') as log:
        def call(name,program,words):
            if saved:
                return unpack(saved.pop(0),env,name,program,words)[0]
            need(name not in prior,'attempt to repeat historical process')
            need(account['calls']<limit,'call cap')
            data = encode(words)
            need(len(words)<=10000 and len(data)<=1048576,'oversize')
            wd = Path(tmp)/program
            wd.mkdir(exist_ok=True)
            args = command(str(exe),program)
            start = perf_counter_ns()
            path = wd/args[2]
            path.write_bytes(images[program])
            (wd/'frame.txt').write_bytes(data)
            tick = perf_counter_ns()
            account['calls'] += 1
            try:
                child = subprocess.run(args,cwd=wd,input=b'',capture_output=True,timeout=30,
                                       env=dict(SystemRoot=os.environ['SystemRoot'],PATH=''))
                code,out,err = child.returncode,child.stdout,child.stderr
            except subprocess.TimeoutExpired as exc:
                code,out,err = 'timeout',exc.stdout or b'',exc.stderr or b''
            row = dict(seq=account['calls'],name=name,args=args,cwd=program,code=code,
                       write_ns=tick-start,wall_ns=perf_counter_ns()-tick,meter=meter.sample(),
                       raw={k:b64encode(v).decode() for k,v in
                            {'frame.txt':data,'stdout':out,'stderr':err,'stdin':b''}.items()})
            print(json.dumps(row,separators=(',',':')),file=log,flush=True)
            need(digest(path)==env['programs'][program] and (wd/'frame.txt').read_bytes()==data
                 and set(wd.iterdir())=={path,wd/'frame.txt'},'input drift')
            (status,result),_ = parse(code,out,err)
            need(status=='OK','S0 fault',name,status)
            return result
        result = run(call,pre)
        need(not saved,'unused prefix')
        write(folder/'results.json',result)
    need(digest(exe)==env['sha256'],'executable changed')


def replay(folder,pre):
    env = read(folder/'environment.json')
    need(env['sha256']==read(ENV)['s0'] and env['programs']==identity() and env['path']=='','identity')
    prior = prefix(folder.parent) if folder.name=='complete' else []
    log = prior + load_rows(folder)
    seen = set()
    costs = {}
    def call(name,program,words):
        i = len(seen)
        row = log[i]
        need(name not in seen,'duplicate')
        result,stats,raw = unpack(row,env,name,program,words)
        seen.add(name)
        cost = costs.setdefault(name.split('/')[0],Counter())
        cost.update(calls=1,steps=stats['steps'],process_ns=row['wall_ns'],write_ns=row['write_ns'],
                    input_bytes=len(raw['frame.txt']),stdout_bytes=len(raw['stdout']))
        cost['buffer'] = max(cost['buffer'],stats['peak_bytes'])
        return result
    actual = run(call,pre)
    saved = read(folder/'results.json')
    need(len(log)==len(seen)==PLANNED['precheck' if pre else 'run'] and actual['rows']==saved['rows']
         and actual['gate_ns'].keys()==saved['gate_ns'].keys() and
         all(type(t) is int and t>=0 for t in [saved['registry_ns'],*saved['gate_ns'].values()]),'ledger')
    rows = saved['rows']
    gates = Counter(r['gate'] for k,r in rows.items() if k.startswith('fault/'))
    recovered = {r['name'] for r in prior}
    return dict(costs=costs,denied=gates,registry_ns=saved['registry_ns'],
                replayed_gate_ns={k:t for k,t in saved['gate_ns'].items() if k in recovered},
                authorization_ns={s:sum(t for k,t in saved['gate_ns'].items() if k.startswith(s+'/') and k not in recovered)
                                  for s in ('fixed','inspect','fault')},
                additional=[k[8:] for k,r in rows.items() if k.startswith('inspect/') and 'result' in r
                            and 'result' not in rows['fixed/'+k[8:]]],
                results={s:Counter(str(r['result'][0]) for k,r in rows.items()
                                   if k.startswith(s+'/') and 'result' in r) for s in ('fixed','inspect')})


def phase(base):
    return next(p.name for p in base.glob('precheck-*') if (p/'results.json').exists()
                and not (p/'error.json').exists())


def audit(base):
    pre = base/phase(base)
    last = base/('complete' if base==BASE else 'run')
    need(read(pre/'environment.json')==read(base/'run/environment.json')==read(last/'environment.json'),'environment mismatch')
    return dict(precheck=replay(pre,True),main=replay(last,False))


def main():
    parser = ArgumentParser()
    parser.add_argument('stage',choices=['precheck','run','complete','review','audit'])
    parser.add_argument('--ccl',type=Path,default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--record',action='store_true')
    mode.add_argument('--trial')
    args = parser.parse_args()
    base = BASE
    if args.trial is not None:
        need(args.trial.isascii() and args.trial.isalnum(),'trial')
        base = ROOT/'target'/('b19-'+args.trial)
        need(base.resolve().parent==(ROOT/'target').resolve(),'trial dir')
    budget.HERE,budget.BASE = HERE,base
    ledger = base/'usage.jsonl'
    rows = [json.loads(r) for r in ledger.read_bytes().splitlines()] if ledger.exists() else []
    passed = [r['action'] for r in rows if r['passed']]
    current = sources()
    for path,h in read(PARENT)['sha256'].items():
        if path in current:
            need(current[path]==h,'B18 artifact drift',path)
    stage = args.stage
    if stage=='precheck':
        need(not passed and sum(r['calls'] for r in rows)+86<=LIMIT['ccl_calls'],'precheck order or cap')
        action = f'precheck-{len(rows)+1:02}'
    else:
        action = stage
        order = ['complete' if base==BASE else 'run','review','audit']
        if base==BASE:
            prefix(base)
        need(stage in order and passed==[phase(base)]+order[:order.index(stage)] and
             all(current==read(base/k/'sources.json') for k in (passed[1:] if base==BASE else passed)),
             'phase order or inputs')
        if stage=='audit':
            report = audit(base)
            need(report==read(base/'review/report.json'),'report drift')
            print(json.dumps(report))
            return
    count = PLANNED[stage]
    with budget.action(action,count) as (folder,account,meter):
        write(folder/'sources.json',current)
        try:
            if stage=='review':
                write(folder/'report.json',audit(base))
            else:
                execute(folder,args.ccl.resolve(strict=True),account,meter,stage=='precheck',count)
            need(current==sources() and account['calls']==count,'drift or call plan')
        except BaseException:
            for p in LOCAL:
                (folder/(p.name+'.txt')).write_bytes(p.read_bytes())
            raise


if __name__=='__main__':
    main()
