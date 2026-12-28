"""B20 Job accounting and raw S0 records. 'audit --record' performs no S0 calls."""
from argparse import ArgumentParser
from base64 import b64decode,b64encode
from collections import Counter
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
from experiments.b18.link import need
from experiments.b18.probe import ENV,FILES as OLD,encode,parse
from experiments.b19.permit import HISTORY
from experiments.b20.protocol import batch,summarize
from experiments.b20.workload import PLANNER

BASE = ROOT/'docs/evidence/b20'
LIMIT = read(HERE/'contract.json')['limits']
PARENTS = [ROOT/f'docs/evidence/b{i}/index.json' for i in (18,19)]
LOCAL = [PLANNER,*(HERE/p for p in ('contract.json','cases.json','verify.py','workload.py','protocol.py','probe.py'))]
FILES = [*LOCAL,*PARENTS,HISTORY,ROOT/'experiments/b19/permit.py',*OLD]


def sources():
    return {p.relative_to(ROOT).as_posix():digest(p) for p in FILES}


def argv(exe):
    return [exe,'run','unit.cclng','--no-project','--input','frame.txt','--json',
            '--steps',str(LIMIT['s0_steps_per_call'])]


def execute(folder,pre,exe,meter,account,cap):
    env = dict(s0=str(exe),sha256=digest(exe),platform=platform.platform(),python=sys.version,path='')
    need(env['sha256']==read(ENV)['s0'],'executable identity')
    write(folder/'environment.json',env)
    if not pre:
        need(env==read(next(folder.parent.glob('precheck-*/results.json')).parent/'environment.json'),'environment')
    args = argv(str(exe))
    with TemporaryDirectory(dir=ROOT/'target',prefix='b20-') as tmp, gzip.open(
            folder/'raw.jsonl.gz','wt',encoding='utf8') as stream:
        def call(key,program,frame):
            data = encode(frame)
            need(account['calls']<cap and len(frame)<=10000 and len(data)<=1048576,'limit',key)
            wd = Path(tmp)/str(account['calls']+1)
            wd.mkdir()
            files = {'unit.cclng':program,'frame.txt':data}
            start = perf_counter_ns()
            for name,content in files.items():
                (wd/name).write_bytes(content)
                need((wd/name).read_bytes()==content,'input drift',key)
            tick = perf_counter_ns()
            account['calls'] += 1
            try:
                child = subprocess.run(args,cwd=wd,env=dict(SystemRoot=os.environ['SystemRoot'],PATH=''),
                                       input=b'',capture_output=True,timeout=30)
                code,out,err = child.returncode,child.stdout,child.stderr
            except subprocess.TimeoutExpired as exc:
                code,out,err = 'timeout',exc.stdout or b'',exc.stderr or b''
            row = dict(seq=account['calls'],name=key,args=args,code=code,write_ns=tick-start,
                       wall_ns=perf_counter_ns()-tick,meter=meter.sample(),raw={
                       k:b64encode(v).decode() for k,v in {**files,'stdout':out,'stderr':err,'stdin':b''}.items()})
            print(json.dumps(row,separators=(',',':')),file=stream,flush=True)
            need({p.name:p.read_bytes() for p in wd.iterdir()}==files,'unexpected files',key)
            (status,result),_ = parse(code,out,err)
            need(status=='OK','fault',key,status)
            return result
        result = batch(call,pre)
        need(digest(exe)==env['sha256'],'executable drift')
        write(folder/'results.json',result)


def replay(folder,pre):
    env = read(folder/'environment.json')
    need(env['sha256']==read(ENV)['s0'] and env['path']=='','identity')
    with gzip.open(folder/'raw.jsonl.gz') as f:
        log = list(map(json.loads,f))
    costs,seen = {},set()
    def call(key,program,frame):
        i = len(seen)
        row = log[i]
        data = {k:b64decode(v,validate=True) for k,v in row['raw'].items()}
        need(row['seq']==i+1 and key not in seen and row['name']==key and row['args']==argv(env['s0'])
             and data['unit.cclng']==program and data['frame.txt']==encode(frame)
             and not data['stdin'] and not data['stderr'],'trace',key)
        seen.add(key)
        (status,result),stats = parse(row['code'],data['stdout'],data['stderr'])
        need(status=='OK','fault',key)
        cost = costs.setdefault(key.split('/')[0],Counter())
        cost.update(calls=1,steps=stats['steps'],program_bytes=len(program),input_bytes=len(data['frame.txt']),
                    process_ns=row['wall_ns'],write_ns=row['write_ns'])
        cost['peak_buffer'] = max(cost['peak_buffer'],stats['peak_bytes'])
        return result
    rebuilt = batch(call,pre)
    saved = read(folder/'results.json')
    need(len(seen)==len(log) and rebuilt['rows']==saved['rows']
         and rebuilt['ns'].keys()==saved['ns'].keys() and all(type(x) is int and x>=0 for x in saved['ns'].values()),
         'ledger')
    return dict(processes=len(log),costs=costs,**summarize(saved))


def audit(base,pre):
    need(read(base/pre/'environment.json')==read(base/'run/environment.json'),'runtime drift')
    return dict(precheck=replay(base/pre,True),main=replay(base/'run',False))


def main():
    parser = ArgumentParser()
    parser.add_argument('stage',choices=['precheck','run','review','audit'])
    parser.add_argument('--ccl',type=Path,default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--record',action='store_true')
    mode.add_argument('--trial')
    args = parser.parse_args()
    base = BASE
    if args.trial is not None:
        need(args.trial.isascii() and args.trial.isalnum(),'trial')
        base = ROOT/'target'/('b20-'+args.trial)
        need(base.resolve().parent==(ROOT/'target').resolve(),'trial dir')
    budget.HERE,budget.BASE = HERE,base
    ledger = base/'usage.jsonl'
    rows = [json.loads(r) for r in ledger.read_bytes().splitlines()] if ledger.exists() else []
    passed = [r['action'] for r in rows if r['passed']]
    current = sources()
    for parent in PARENTS:
        for path,h in read(parent)['sha256'].items():
            if path in current:
                need(h==current[path],'parent artifact drift',path)
    stage = args.stage
    cap = {'precheck':16,'run':77,'review':0,'audit':0}[stage]
    action = stage
    if stage=='precheck':
        need(not passed and sum(r['calls'] for r in rows)+cap+77<=LIMIT['ccl_calls'],'precheck order or budget')
        action = f'precheck-{len(rows)+1:02}'
    else:
        order = ['run','review','audit']
        need(passed and passed[0].startswith('precheck-') and passed[1:]==order[:order.index(stage)]
             and all(current==read(base/k/'sources.json') for k in passed),'sequence or sources')
        if stage=='audit':
            report = audit(base,passed[0])
            need(report==read(base/'review/report.json'),'review drift')
            print(json.dumps(report))
            return
    with budget.action(action,cap) as (folder,account,meter):
        write(folder/'sources.json',current)
        try:
            if stage=='review':
                write(folder/'report.json',audit(base,passed[0]))
            else:
                execute(folder,stage=='precheck',args.ccl.resolve(strict=True),meter,account,cap)
            need(current==sources(),'source drift')
        except BaseException:
            for p in LOCAL:
                (folder/(p.name+'.txt')).write_bytes(p.read_bytes())
            raise


if __name__=='__main__':
    main()
