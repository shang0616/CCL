"""Cold S0 processes and replay adapted from B20; keep Fault outputs and UTF-8 messages."""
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
from experiments.b18.probe import ENV,encode
from experiments.b25.protocol import EX,C,TOOLS,Batch

BASE = ROOT/'docs/evidence/b25'
LOCAL = [*(EX/'b25'/f'{name}.cclng' for name in ('header','lower','check','link','reader','apply')),
         *(HERE/p for p in ('contract.json','cases.json','external.json','integration.py','review.py','protocol.py','probe.py'))]
PARENTS = [ROOT/f'docs/evidence/b{i}/index.json' for i in (16,24)]
FILES = [*LOCAL,*PARENTS,*TOOLS.values(),ENV,EX/'b16/lower.cclng',
         *(ROOT/'experiments'/p for p in ('b16/review.py','b18/link.py','b18/probe.py','b18/protocol.py',
                                         'b18/cases.json','b18/review.py','b5/budget.py','e1/v1/meter.py'))]
LIMIT = read(HERE/'contract.json')['limits']
ORDER = ['precheck','translation','transfer','integration','review','audit']


def sources():
    return {p.relative_to(ROOT).as_posix():digest(p) for p in FILES}


def parse(code,out,err):
    need(code in (0,1) and not err,'process',code,err[:150])
    doc = json.loads(out)
    need('stats' in doc,'compile',doc.get('diagnostic'))
    stats = doc['stats']
    status = doc['fault']['code'] if doc['fault'] else 'OK'
    need(code==int(status!='OK') and status in ('OK','E_OVERFLOW','E_BOUNDS')
         and stats['live_bytes']==stats['live_buffers']==0,'S0',status)
    return (status,doc['output']),stats


def argv(exe):
    return [exe,'run','unit.cclng','--no-project','--input','frame.txt','--json',
            '--steps',str(LIMIT['s0_steps_per_call'])]


def records(folder):
    env = read(folder/'environment.json')
    records = {}
    costs = {}
    with gzip.open(folder/'raw.jsonl.gz') as log:
        for row in map(json.loads,log):
            k = row['name']
            need(k not in records and row['seq']==len(records)+1 and
                 row['args']==argv(env['s0']),'call identity',k)
            data = {key:b64decode(value,validate=True) for key,value in row['raw'].items()}
            (status,words),stats = parse(row['code'],data['stdout'],data['stderr'])
            frame = list(map(int,data['frame.txt'].splitlines()))
            need(not data['stdin'] and data['frame.txt']==encode(frame),'wire',k)
            records[k] = data['unit.cclng'],frame,status,words
            cost = costs.setdefault(k.split('/')[0],Counter())
            cost.update(calls=1,steps=stats['steps'],faults=int(status!='OK'),program_bytes=len(data['unit.cclng']),
                        input_bytes=len(data['frame.txt']),output_bytes=len(data['stdout']),
                        process_ns=row['wall_ns'],write_ns=row['write_ns'])
            cost['peak_buffer'] = max(cost['peak_buffer'],stats['peak_bytes'])
    return records,costs


def run_stage(stage,call,base):
    batch = Batch(call)
    if stage in ('transfer','integration'):
        start = perf_counter_ns()
        upstream,_ = records(base/'translation')
        batch.ns['history'] = perf_counter_ns()-start
        getattr(batch,stage)(upstream)
    else:
        getattr(batch,stage)()
    return dict(rows=batch.rows,ns=batch.ns)


def execute(folder,stage,exe,meter,account,cap,pre):
    env = dict(s0=str(exe),sha256=digest(exe),platform=platform.platform(),python=sys.version,path='')
    need(env['sha256']==read(ENV)['s0'],'executable identity')
    write(folder/'environment.json',env)
    if pre:
        need(env==read(folder.parent/pre/'environment.json'),'environment drift')
    args = argv(str(exe))
    with TemporaryDirectory(dir=ROOT/'target',prefix='b25-') as tmp, gzip.open(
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
            return parse(code,out,err)[0]
        result = run_stage(stage,call,folder.parent)
        need(digest(exe)==env['sha256'],'executable drift')
        write(folder/'results.json',result)


def replay(base,folder,stage):
    raw,costs = records(folder)
    keys = list(raw)
    seen = set()
    def call(k,program,frame):
        need(k not in seen and keys[len(seen)]==k and raw[k][:2]==(program,frame),'delivery',k)
        seen.add(k)
        return raw[k][2:]
    actual = run_stage(stage,call,base)
    saved = read(folder/'results.json')
    need(len(seen)==len(raw) and actual['rows']==saved['rows'] and actual['ns'].keys()==saved['ns'].keys(),'report')
    ns = Counter()
    for k,v in saved['ns'].items():
        need(type(v) is int and v>=0,'timer')
        ns[k.split('/')[0]] += v
    rows = saved['rows']
    return dict(costs=costs,calls=len(raw),ns=ns,
                outcomes=Counter(str(v['result']) if type(v['result']) is str else 'OK'
                                 for k,v in rows.items() if k.startswith('use/')),
                applications={k:[v['calls'],len(v['reads'])] for k,v in rows.items() if k.startswith('app/')})


def audit(base,passed):
    report = {}
    for stage,folder in zip(ORDER[:4],passed[:4],strict=True):
        env = read(base/folder/'environment.json')
        need(env['sha256']==read(ENV)['s0'] and env==read(base/passed[0]/'environment.json'),'environment')
        report[stage] = replay(base,base/folder,stage)
    return report


def main():
    parser = ArgumentParser()
    parser.add_argument('stage',choices=ORDER)
    parser.add_argument('--ccl',type=Path,default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--record',action='store_true')
    mode.add_argument('--trial')
    args = parser.parse_args()
    base = BASE
    if args.trial is not None:
        need(args.trial.isascii() and args.trial.isalnum(),'trial')
        base = ROOT/'target'/('b25-'+args.trial)
        need(base.resolve().parent==(ROOT/'target').resolve(),'trial dir')
    budget.HERE,budget.BASE = HERE,base
    history = base/'usage.jsonl'
    rows = [json.loads(r) for r in history.read_bytes().splitlines()] if history.exists() else []
    passed = [r['action'] for r in rows if r['passed']]
    current = sources()
    for parent in PARENTS:
        for p,h in read(parent)['sha256'].items():
            if p in current:
                need(current[p]==h,'dependency',p)
    stage = args.stage
    action = stage
    cap = C['cost_limits'].get(stage,0)
    if stage=='precheck':
        need(not passed and sum(r['calls'] for r in rows)+sum(C['cost_limits'].values())<=LIMIT['ccl_calls'],'room')
        action = f'precheck-{len(rows)+1:02}'
    else:
        need(passed and passed[0].startswith('precheck-') and passed[1:]==ORDER[1:ORDER.index(stage)]
             and all(read(base/p/'sources.json')==current for p in passed),'sequence or drift')
    if stage=='audit':
        result = audit(base,passed)
        need(read(base/'review/report.json')==result,'audit drift')
        print(json.dumps(result))
        return
    with budget.action(action,cap) as (folder,account,meter):
        write(folder/'sources.json',current)
        try:
            if stage=='review':
                write(folder/'report.json',audit(base,passed))
            else:
                execute(folder,stage,args.ccl.resolve(strict=True),meter,account,cap,passed[0] if passed else None)
            need(current==sources(),'source drift')
        except BaseException:
            for p in LOCAL:
                (folder/(p.name+'.txt')).write_bytes(p.read_bytes())
            raise


if __name__=='__main__':
    main()
