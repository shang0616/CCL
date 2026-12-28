"""B23 isolated batches. Only use B20's job I/O routines, with the B23 workload."""
from argparse import ArgumentParser
from pathlib import Path
import json
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.b5 import budget
from experiments.b5.budget import digest,read,write
from experiments.b18.link import need
from experiments.b20 import probe as io
from experiments.b22.probe import FILES as PRIOR
from experiments.b23.protocol import PROGRAM,batch,summarize
from experiments.b23.compare import compare

BASE = ROOT/'docs/evidence/b23'
PARENT = ROOT/'docs/evidence/b22/index.json'
LOCAL = [PROGRAM,*(HERE/p for p in ('contract.json','cases.json','authority.py','compare.py','protocol.py','probe.py'))]
FILES = [*LOCAL,PARENT,*PRIOR]
LIMIT = read(HERE/'contract.json')['limits']


def sources():
    return {p.relative_to(ROOT).as_posix():digest(p) for p in FILES}


def audit(base,pre):
    report = io.audit(base,pre)
    report['paired'] = compare(base/'run',False)
    report['pre_costs'] = compare(base/pre,True)
    return report


def process(args,base):
    ledger = base/'usage.jsonl'
    rows = [json.loads(r) for r in ledger.read_bytes().splitlines()] if ledger.exists() else []
    passed = [r['action'] for r in rows if r['passed']]
    current = sources()
    for parent in [PARENT,*io.PARENTS]:
        for p,h in read(parent)['sha256'].items():
            if p in current:
                need(current[p]==h,'historical dependency',p)
    stage = args.stage
    cap = {'precheck':15,'run':63,'review':0,'audit':0}[stage]
    action = stage
    if stage=='precheck':
        need(not passed and sum(r['calls'] for r in rows)+cap+63<=LIMIT['ccl_calls'],'room or phase')
        action = f'precheck-{len(rows)+1:02}'
    else:
        order = ['run','review','audit']
        need(passed and passed[0].startswith('precheck-') and passed[1:]==order[:order.index(stage)] and
             all(read(base/k/'sources.json')==current for k in passed),'order or source drift')
        if stage=='audit':
            report = audit(base,passed[0])
            need(report==read(base/'review/report.json'),'replay drift')
            print(json.dumps(report))
            return
    with budget.action(action,cap) as (folder,account,meter):
        write(folder/'sources.json',current)
        try:
            if stage=='review':
                write(folder/'report.json',audit(base,passed[0]))
            else:
                io.execute(folder,stage=='precheck',args.ccl.resolve(strict=True),meter,account,cap)
                if stage=='precheck':
                    need(compare(folder,True)['single']['processes']==2,'precheck alignment')
                need(account['calls']==cap,'unexpected execution count')
            need(current==sources(),'source drift')
        except BaseException:
            for p in LOCAL:
                (folder/(p.name+'.txt')).write_bytes(p.read_bytes())
            raise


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
        base = ROOT/'target'/('b23-'+args.trial)
        need(base.resolve().parent==(ROOT/'target').resolve(),'trial dir')
    # Process-local bindings only. No historical entry point, writer or folder is used.
    saved = budget.HERE,budget.BASE,io.batch,io.summarize,io.LIMIT
    try:
        budget.HERE,budget.BASE = HERE,base
        io.batch,io.summarize,io.LIMIT = batch,summarize,LIMIT
        process(args,base)
    finally:
        budget.HERE,budget.BASE,io.batch,io.summarize,io.LIMIT = saved


if __name__=='__main__':
    main()
