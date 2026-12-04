"""Independent bounded processes; immutable batches include every input and raw log.

The historical deep-ir case is a top-level type rejection. A typed nested-field
case and a separately labelled generic JSON parser harness cover different paths.
"""
from pathlib import Path
import argparse
import ctypes
from datetime import datetime, timezone
import hashlib
import json
import os
import re
import subprocess
from probe_support import run, save_record

ROOT = Path(__file__).resolve().parents[1]


def reserve_output(run_id=None, output_dir=None):
    if output_dir is not None:
        path = Path(output_dir).resolve()
    else:
        run_id = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S-%fZ') if run_id is None else run_id
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}', run_id):
            raise ValueError('run-id must be a single ASCII name (1..80 characters)')
        path = ROOT / 'docs/evidence/s2/robustness' / run_id
    path.mkdir(parents=True, exist_ok=False)
    return path


def display_path(path):
    try:return str(path.relative_to(ROOT)).replace('\\','/')
    except ValueError:return str(path).replace('\\','/')


def cases(phase):
    result = []
    def add(name, source, expected=None, flags=None, command='run', coverage='source -> typed IR -> interpreter', message=None, probe=False, column=None):
        result.append(dict(name=name, source=source, expected=expected, flags=flags or [], command=command,
                           coverage=coverage, expected_message=message, expected_parser_column=column, generic_parser_probe=probe))
    for n in [32, 1000, 10000, 30000]:
        add('left-'+str(n), 'fn main():\n    print('+' + '.join(['1']*n)+')\n', None if n==32 else 'E_AST_DEPTH')
    for n in [16,500]:
        add('nested-'+str(n), 'fn main():\n    print('+'('*n+'1'+')'*n+')\n',None if n==16 else 'E_PARSE')
    add('large-literal', 'fn main():\n    let a = ['+','.join(['1']*10000)+']\n    print(sum(a))\n')
    add('large-range-quota','fn main():\n    let a = 0..1000000\n    print(sum(a))\n','E_QUOTA',['--quota-bytes','1024'])
    recursion='fn recur(n: I64) -> I64:\n    return recur(n + 1)\nfn main():\n    print(recur(0))\n'
    add('calls-default',recursion,'E_DEPTH')
    add('calls-unbounded-request',recursion,'E_LIMIT_CONFIG',['--depth','100000'])
    add('steps-exhausted','fn main():\n    let a = [1, 2, 3]\n    while true:\n        print(sum(a))\n','E_STEPS',['--steps','100'])
    add('bad-input','fn main():\n    let = [\n','E_PARSE')
    add('deep-block','fn main():\n'+''.join('    '*(i+1)+'if true:\n' for i in range(100))+'    '*101+'print(1)\n','E_DEPTH')
    if phase=='after':
        for cmd in ['check','emit-ir']:
            add(cmd+'-long-left','fn main():\n    print('+' + '.join(['1']*10000)+')\n','E_AST_DEPTH',command=cmd)
        add('deep-ir','['*500+'0'+']'*500,'E_IR',command='check-ir',
            coverage='historical root array: typed Program rejection before deep parsing',message='invalid type: sequence')
        prefix='{"schema":"ccl.core.s0.v1","registry_version":"s0-v1","entry":0,"functions":[{"display":"main","params":[],"result":"Unit","slots":[],"registers":[],"blocks":[{"instructions":[{"op":{"Constant":{"dst":0,"value":{"Text":'
        add('deep-ir-known-field',prefix+'['*500+'0'+']'*500+'}}}}]}]}]}','E_IR',command='check-ir',
            # serde reports its consumed cursor, before consuming the '[' lookahead.
            coverage='typed Program.functions[].blocks[].instructions[].op.Constant.value.Text reached; rejects sequence at String leaf',message='expected a string',column=len(prefix))
        add('deep-json-parser','['*500+'0'+']'*500,'E_IR',command='check-ir',probe=True,
            coverage='generic serde_json::Value recursive parser harness, NOT typed CCL loader or IR verification',message='recursion limit exceeded',column=128)
        add('deep-manifest','fn main():\n    print(1)\n','E_MANIFEST_SYNTAX',command='check')
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--phase',choices=['before','after'],required=True)
    p.add_argument('--binary',type=Path,required=True)
    p.add_argument('--configuration',choices=['debug','release'],default='debug')
    group=p.add_mutually_exclusive_group()
    group.add_argument('--run-id')
    group.add_argument('--output-dir',type=Path)
    p.add_argument('--json-probe',type=Path,help='generic library parser harness binary; required in after phase')
    p.add_argument('--timeout-seconds',type=float,default=12)
    args=p.parse_args()
    exe=args.binary.resolve()
    probe=(args.json_probe or ROOT/f'target/{args.configuration}/examples/ir-json-probe.exe').resolve()
    if not exe.is_file() or (args.phase=='after' and not probe.is_file()):
        p.error('build the compiler and cargo build --example ir-json-probe [--release] first')
    if not 0 < args.timeout_seconds <= 60:
        p.error('timeout must be in (0,60] seconds')
    try:
        out=reserve_output(args.run_id,args.output_dir)
    except (OSError,ValueError) as e:
        p.error('batch refused without overwriting history: '+str(e))
    inputs=out/'inputs'; inputs.mkdir()
    # A snapshot binds the actual recorder to its evidence.
    (out/'recorder-at-execution.py').write_bytes(Path(__file__).read_bytes())
    if os.name=='nt': ctypes.windll.kernel32.SetErrorMode(0x0001|0x0002|0x8000)
    records=[]
    for case in cases(args.phase):
        name=case['name']; command_name=case['command']
        file=inputs/(name+('.ccir' if command_name=='check-ir' else '.cclng'))
        data=case['source'].encode('utf-8');file.write_bytes(data)
        flags=list(case['flags'])
        if name=='deep-manifest':
            manifest=inputs/'deep.toml'
            manifest.write_bytes(('manifest_version=1\nx='+'['*2000+'0'+']'*2000).encode())
            flags+=['--project',str(manifest)]
        command=([probe,file] if case['generic_parser_probe'] else
                 [exe,command_name,file,'--json',*([] if command_name=='check-ir' else ['--locale','en']),*flags])
        r=run(command,ROOT,timeout=args.timeout_seconds)
        logs=save_record(out,name,r)
        try: payload=json.loads(r['stdout'])
        except json.JSONDecodeError: payload={}
        diag=payload.get('diagnostic') or payload.get('fault') or {}
        controlled=not r['timed_out'] and r['exit_code'] in (0,1,2) and bool(payload)
        passed=(r['exit_code']==0 and not diag) if case['expected'] is None else (r['exit_code']==1 and diag.get('code')==case['expected'])
        passed=passed and controlled and (case['expected_message'] is None or case['expected_message'] in diag.get('message',''))
        if case['expected_parser_column'] is not None:
            passed=passed and diag.get('message','').endswith('at line 1 column '+str(case['expected_parser_column']))
        if payload.get('stats'):passed=passed and payload['stats']['live_buffers']==payload['stats']['live_bytes']==0
        records.append(dict(name=name,coverage=case['coverage'],generic_parser_probe=case['generic_parser_probe'],
            input=display_path(file),input_sha256=hashlib.sha256(data).hexdigest(),input_bytes=len(data),
            controlled=controlled,diagnostic=diag,expected_after_repair=case['expected'],expected_message=case['expected_message'],expected_parser_column=case['expected_parser_column'],
            passed_after_repair=bool(passed),output=payload.get('output'),stats=payload.get('stats'),**logs))
        print(name,'exit',r['exit_code'],'timeout',r['timed_out'],'diagnostic',diag.get('code'),'passed',bool(passed),flush=True)
    report=dict(phase=args.phase,configuration=args.configuration,compiler_binary_sha256=hashlib.sha256(exe.read_bytes()).hexdigest(),
        json_probe_binary_sha256=hashlib.sha256(probe.read_bytes()).hexdigest() if probe.is_file() else None,
        commit_at_execution=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        independent_processes=True,timeout_seconds=args.timeout_seconds,scope='finite adversarial inputs, NOT a stack-safety proof; paths separately labelled',
        records=records,crashes=sum(not r['controlled'] for r in records),all_after_repair_expectations_pass=all(r['passed_after_repair'] for r in records))
    (out/'results.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print('RESULT',report['all_after_repair_expectations_pass'],out)
    return 0 if args.phase=='before' or report['all_after_repair_expectations_pass'] else 1


if __name__=='__main__':raise SystemExit(main())
