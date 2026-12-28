"""Continue the untouched interrupted translation batch; don't resubmit the prefix."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from experiments.b25 import probe as p
from experiments.b25.protocol import unit
from experiments.b18.link import need,once
from experiments.b5.budget import read,write,digest

UNPACK = p.EX/'b16/unpack.cclng'
NEW = [Path(__file__).resolve(),UNPACK]
RAW = '1019f224460bf05ffe3f5bf4485f76d5e2840dcde71269d85d22f96e286e1f24'
ERROR = '62e88cf3facc02d4becd7fbc67e48b0fac776d30d8932d073c11ce519f1c46a2'
ORIGINAL = p.run_stage


def transport(program,frame):
    need(program==unit('check') and len(frame)==10497,'unexpected oversize')
    data = bytes(frame)
    words = [len(data),*(int.from_bytes(data[i:i+4],'little') for i in range(0,len(data),4))]
    rebuilt = b''.join(x.to_bytes(4,'little') for x in words[1:])
    need(rebuilt[:len(data)]==data and not any(rebuilt[len(data):]),'roundtrip')
    return once(program,b'    let d = read_ints()\n',UNPACK.read_bytes()),words


def dispatch(stage,call,base):
    if stage!='translation':
        return ORIGINAL(stage,call,base)
    prior = p.records(base/'translation')[0] if base==p.BASE else {}
    keys = list(prior)
    done = []
    def resume(label,program,frame):
        pos = len(done)
        done.append(label)
        if pos<len(keys):
            need(keys[pos]==label and prior[label][:2]==(program,frame),'prior drift',label)
            return prior[label][2:]
        if label=='reject/duplicate':
            need(pos==23,'unexpected interruption point')
            program,frame = transport(program,frame)
        return call(label,program,frame)
    result = ORIGINAL(stage,resume,base)
    need(len(done)==27 and done[23]=='reject/duplicate','coverage')
    return result


def check_prefix(base):
    folder = base/'translation'
    need(digest(folder/'raw.jsonl.gz')==RAW and digest(folder/'error.json')==ERROR
         and read(folder/'environment.json')==read(base/'precheck-01/environment.json')
         and all((folder/(path.name+'.txt')).read_bytes()==path.read_bytes() for path in p.LOCAL),
         'failed prefix changed')
    return p.records(folder)[1]


def audit(base,names):
    report = p.audit(base,names[:4])
    if base==p.BASE:
        cost = check_prefix(base)
        report['interrupted'] = dict(calls=sum(v['calls'] for v in cost.values()),costs=cost)
    return report


def main():
    parser = ArgumentParser()
    parser.add_argument('stage',choices=p.ORDER)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--record',action='store_true')
    mode.add_argument('--trial')
    parser.add_argument('--ccl',type=Path,default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    args = parser.parse_args()
    stage = args.stage
    base = p.BASE
    if args.trial is not None:
        need(args.trial.isascii() and args.trial.isalnum(),'trial name')
        base = ROOT/'target'/('b25-'+args.trial)
        need(base.resolve().parent==(ROOT/'target').resolve(),'trial dir')
    p.budget.HERE,p.budget.BASE = p.HERE,base
    history = base/'usage.jsonl'
    rows = [json.loads(r) for r in history.read_bytes().splitlines()] if history.exists() else []
    interrupted = base==p.BASE
    if interrupted:
        need(stage!='precheck' and [(r['action'],r['passed'],r['calls']) for r in rows[:2]]==
             [('precheck-01',True,16),('translation',False,23)],'wrong prefix')
        check_prefix(base)
    steps = ['precheck-01','suffix' if interrupted else 'translation','transfer','integration','review']
    done = [r['action'] for r in rows if r['passed']]
    index = p.ORDER.index(stage)
    need(done==steps[:index] and len(rows)==index+int(interrupted),'order or retry')
    def sources():
        return {**p.sources(),**{path.relative_to(ROOT).as_posix():digest(path) for path in NEW}}
    current = sources()
    for row in rows:
        old = interrupted and row['action'] in ('precheck-01','translation')
        need(read(base/row['action']/'sources.json')==(p.sources() if old else current),'source drift')
    p.run_stage = dispatch
    try:
        if stage=='audit':
            report = audit(base,steps)
            need(report==read(base/'review/report.json'),'review drift')
            print(json.dumps(report))
            return
        cap = 4 if interrupted and stage=='translation' else p.C['cost_limits'].get(stage,0)
        with p.budget.action(steps[index],cap) as (folder,account,meter):
            write(folder/'sources.json',current)
            try:
                if stage=='review':
                    write(folder/'report.json',audit(base,steps))
                else:
                    p.execute(folder,stage,args.ccl.resolve(strict=True),meter,account,cap,done[0] if done else None)
                need(sources()==current,'source drift')
            except BaseException:
                for path in [*p.LOCAL,*NEW]:
                    (folder/(path.name+'.txt')).write_bytes(path.read_bytes())
                raise
    finally:
        p.run_stage = ORIGINAL


if __name__=='__main__':
    main()
