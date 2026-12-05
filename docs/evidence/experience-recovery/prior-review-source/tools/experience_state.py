"""Read-only cold restore of a frozen experimental chain, with real CCL checks."""
from pathlib import Path
import argparse
import json
import re
import sys
import time
import entry_build

ROOT=entry_build.ROOT
sys.path.insert(0,str(ROOT/'experiments/experience-learning/v1'))
from learning_executor import LearningExecutor
from learning_runner import service,response
from learning_store import Journal,sha,save,read
import learning_wire as w

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--chain',type=Path,required=True);p.add_argument('--freeze',type=Path,required=True)
    p.add_argument('--run-id',default='inspect-'+str(time.time_ns()));a=p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,60}',a.run_id):p.error('one ASCII batch name')
    out=ROOT/'target/experience-state'/a.run_id
    if out.exists():p.error('batch exists; refusing overwrite')
    out.mkdir(parents=True)
    frozen=read(a.freeze)
    for name,h in frozen['source_manifest'].items():
        if sha(ROOT/name)!=h:raise RuntimeError('frozen experiment source changed')
    entry_build.validate_receipt(frozen['build_receipt'])
    e=LearningExecutor.from_record(frozen['artifacts']['learner'],out)
    identity=read(a.chain/'identity.json');j=Journal(a.chain,identity)
    with j.writer():
        recovered=j.recover();state=recovered['state']
        before=recovered['commit_sha256']
        checked=response(service(e,w.request(state,3,3),out/'validate'))
        chosen=response(service(e,w.request(state,1,2),out/'select'))
        if checked['state']!=state or chosen['state']!=state or j.recover()['commit_sha256']!=before:raise RuntimeError('read-only restore changed state')
    result=dict(state=state,committed_version=recovered['version'],training_complete=recovered['complete'],
        selected_policy=chosen['arm'],commit_sha256=before,read_only=True,observation_rounds=0,identity=e.identity)
    save(out/'result.json',result);print(json.dumps(result,ensure_ascii=False));return 0

if __name__=='__main__':raise SystemExit(main())
