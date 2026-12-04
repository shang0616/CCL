"""Run the CCL-selected observation loop; graph data stays in the local environment."""
from pathlib import Path
import argparse
import json
import re
import shutil
import sys
import time
import entry_build

ROOT=entry_build.ROOT
sys.path.insert(0,str(ROOT/'experiments/active-observation/v1'))
from executor import Executor,write_json
from environment import StaticGraph
from study import execute_episode


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--world',type=Path,required=True)
    p.add_argument('--start',type=int,required=True)
    p.add_argument('--target',type=int,required=True)
    p.add_argument('--budget',type=int,required=True)
    p.add_argument('--strategy',choices=['bfs','dfs','random'],default='bfs')
    p.add_argument('--seed',type=int,default=7)
    p.add_argument('--run-id',default='user-'+str(time.time_ns()))
    args=p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,60}',args.run_id):p.error('one ASCII batch name required')
    folder=ROOT/'target/active-observation-user'/args.run_id
    if folder.exists():p.error('batch exists; refusing to overwrite')
    folder.mkdir(parents=True,exist_ok=False)
    try:
        world=json.loads(args.world.read_text('utf-8-sig'));StaticGraph(world['nodes'],world['edges'])
        n=world['nodes']
        if not 0<=args.start<n or not 0<=args.target<n or not 0<=args.budget<=n or not 0<=args.seed<=2147483647:
            raise ValueError('node, budget or strategy seed out of range')
        began=time.perf_counter()
        receipt=entry_build.prepare_build(run_id='active-'+args.run_id)
        compiler,_=entry_build.validate_receipt(receipt)
        executor=Executor(folder,folder,compiler)
        preparation=(time.perf_counter()-began)*1000
        public=dict(round_id=1,nodes=n,start=args.start,target=args.target,budget=args.budget,
            strategy={'bfs':1,'dfs':2,'random':3}[args.strategy],seed=args.seed)
        result=execute_episode(executor,folder,'round',world,public)
        write_json(folder/'entry.json',dict(receipt=str(receipt),preparation_ms=preparation,
            paired_round_ms=result['end_to_end_ms'],setup_included_total_ms=(time.perf_counter()-began)*1000))
        labels={'proved':'已提交有观察依据的非空路径','unknown':'未知','runtime_failure':'运行失败','protocol_failure':'协议失败','environment_failure':'环境失败'}
        print(labels[result['status']])
        if result['status']=='unknown':print('停止原因：'+('前沿耗尽' if result['reason']==1 else '观察预算耗尽'))
        print('逻辑观察次数：'+str(result['observations'])+'；解释/本机配对决策次数：'+str(result['decisions']))
        print('原始输入、动作、反馈和账本：'+str(folder))
        return 0 if result['passed'] else 1
    except (OSError,ValueError,RuntimeError,entry_build.EntryError) as error:
        write_json(folder/'entry-failure.json',dict(error=str(error)))
        print(str(error),file=sys.stderr);return 1


if __name__=='__main__':raise SystemExit(main())
