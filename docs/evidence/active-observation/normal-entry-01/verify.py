"""Normal S6-backed entry regression, separate from frozen strategy evaluation."""
from pathlib import Path
import json
import shutil
import sys

ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'tools'))
sys.path.insert(0,str(ROOT/'experiments/active-observation/v1'))
import entry_build
import evaluator
from executor import write_json
from probe_support import run,save_record

out=Path(__file__).parent
commands=[];receipts=[];statuses={}


def archive(source,destination):
    for path in Path(source).rglob('*'):
        if path.is_file() and path.suffix.lower() not in ('.exe','.pdb','.pyc','.dll','.o'):
            target=destination/path.relative_to(source);target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('xb') as f:f.write(path.read_bytes())


def invoke(name,argv):
    before=set((ROOT/'target/entry-build').iterdir())
    result=run(argv,ROOT,90);record=save_record(out,name,result)
    created=set((ROOT/'target/entry-build').iterdir())-before
    for folder in sorted(created):
        receipt=folder/'receipt.json'
        _,identity=entry_build.validate_receipt(receipt)
        receipts.append(dict(source=str(receipt),binary_sha256=identity['binary']['sha256'],cargo_exit=identity['build']['exit_code']))
        archive(folder,out/'entry-build'/folder.name)
    record.update(name=name,passed=result['exit_code']==0 and not result['timed_out'] and len(created)==1)
    commands.append(record)
    return result,record


for strategy,expected in [('bfs','unknown'),('dfs','proved')]:
    batch='delivery-'+strategy+'-01'
    result,record=invoke(strategy,[sys.executable,'-X','utf8',ROOT/'tools/run_active_observation.py',
        '--world',ROOT/'examples/active-observation/demo-world.json','--start','0','--target','4','--budget','3',
        '--strategy',strategy,'--run-id',batch])
    folder=ROOT/'target/active-observation-user'/batch
    assessment=json.loads((folder/'round/assessment.json').read_text('utf-8'))
    record['passed']=record['passed'] and assessment['passed'] and assessment['status']==expected
    statuses[strategy]=assessment['status']
    archive(folder,out/strategy)
    print(strategy,record['passed'],assessment['status'],flush=True)

input_path=ROOT/'target/active-observation-user/delivery-bfs-01/round/step-00/public-input.txt'
values=[int(v) for v in input_path.read_text('utf-8').splitlines()]
for mode in ['interpret','native']:
    result,record=invoke('single-'+mode,[sys.executable,'-X','utf8',ROOT/'tools/run_program.py',
        ROOT/'examples/active-observation/agent.cclng','--mode',mode,'--input',input_path,'--steps','20000000','--json'])
    payload=json.loads(result['stdout'])
    grade=evaluator.grade_decision(values,payload,result['exit_code'])
    record['passed']=record['passed'] and grade['passed']
    record['grade']=grade
    print(mode,record['passed'],flush=True)

summary=dict(passed=all(c['passed'] for c in commands),commands=commands,receipts=receipts,
    normal_cargo_calls=len(receipts),bfs_status=statuses['bfs'],dfs_status=statuses['dfs'],
    participant_test=False,window_initialized_claim=False,
    purpose='Normal CLI Cargo/pin plus both paired example rounds and original explicit single-step modes; not additional strategy trials')
write_json(out/'results.json',summary)
print(json.dumps(dict(passed=summary['passed'],commands=len(commands),cargo_calls=len(receipts))),flush=True)
raise SystemExit(0 if summary['passed'] else 1)
