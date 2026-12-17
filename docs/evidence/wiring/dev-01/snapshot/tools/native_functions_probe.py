"""Finite native v2 differential evidence, including full call cleanup and faults."""
from pathlib import Path
import argparse
import ast
import hashlib
import importlib.util
import json
import os
import re
from datetime import datetime, timezone
from probe_support import run, save_record

ROOT=Path(__file__).resolve().parents[1]
FIELDS=['steps','allocation_attempts','allocations','freed_buffers','live_buffers','live_bytes','peak_bytes','explicit_copy_elements']
FLAGS=['-std=c11','-O2','-fno-fast-math','-ffp-contract=off','-fexcess-precision=standard']+(['-Wl,--stack,8388608'] if os.name=='nt' else [])


def load_emitter():
    spec=importlib.util.spec_from_file_location('ccl_native_v2',ROOT/'experiments/native-core/v2/emit_c.py')
    emitter=importlib.util.module_from_spec(spec);spec.loader.exec_module(emitter)
    return emitter


def equal(native, reference, ncode, rcode, events=True):
    nf=native.get('fault') or {};rf=reference.get('fault') or {}
    checks=dict(output=native['output']==reference['output'],exit_code=ncode==rcode,
                fault=all(nf.get(k)==rf.get(k) for k in ['code','span','trace']),
                stats=all(native['stats'][k]==reference['stats'][k] for k in FIELDS),
                cleaned=native['stats']['live_buffers']==native['stats']['live_bytes']==0)
    if events:checks['cleanup_order']=native['resource_events']==reference['stats']['resource_events']
    return checks


def examples():
    cases=[]
    def add(name,stage,source,flags=None,expected_output=None,expected_fault=None,sweep=False):
        cases.append(dict(name=name,stage=stage,source='#!ccl locale=en\n'+source,flags=flags or [],
            expected_output=expected_output,expected_fault=expected_fault,sweep=sweep))
    # Keep all 18 S1 v1 cases; their historical evidence and lowerer are unchanged.
    tree=ast.parse((ROOT/'tools/native_core_probe.py').read_text('utf-8'))
    previous=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='cases' for t in n.targets))
    for name,(body,flags) in previous.items():add('v1-'+name,'existing-main','fn main():\n'+body,flags)
    add('scalar-forward','scalar','fn main():\n    print(add(2, 4))\nfn add(x: I64, y: I64) -> I64:\n    return x + y\n',expected_output=['6'],sweep=True)
    add('recursive-factorial','scalar','fn fact(n: I64) -> I64:\n    if n == 0:\n        return 1\n    return n * fact(n - 1)\nfn main():\n    print(fact(6))\n',expected_output=['720'])
    add('mutual-bool','scalar','fn even(n: I64) -> Bool:\n    if n == 0:\n        return true\n    return odd(n - 1)\nfn odd(n: I64) -> Bool:\n    if n == 0:\n        return false\n    return even(n - 1)\nfn main():\n    print(even(6))\n    print(odd(6))\n',expected_output=['true','false'])
    add('float-return','scalar','fn multiply(x: F64, y: F64) -> F64:\n    return x * y\nfn difference(x: F64, y: F64) -> F64:\n    return x - y\nfn main():\n    print(difference(multiply(1.0000000074505806, 0.9999999925494194), 1.0) == 0.0)\n',expected_output=['true'])
    add('unit-return','scalar','fn show(n: I64):\n    print(n)\n    return\nfn main():\n    show(8)\n',expected_output=['8'])
    add('left-to-right','scalar','fn echo(n: I64) -> I64:\n    print(n)\n    return n\nfn combine(x: I64, y: I64) -> I64:\n    return x + y\nfn main():\n    print(combine(echo(1), echo(2)))\n',expected_output=['1','2','3'],sweep=True)
    add('read-reuse','readonly','fn total(data: Array<I64>) -> I64:\n    return sum(data)\nfn main():\n    let a = [2,4,6]\n    print(total(a))\n    print(total(a))\n    print(len(a))\n',expected_output=['12','12','3'],sweep=True)
    add('nested-read','readonly','fn total(data: Array<I64>) -> I64:\n    return sum(data)\nfn combine(a: Array<I64>, n: I64) -> I64:\n    return sum(a) + n\nfn main():\n    let a = [1,2,3]\n    print(combine(a, total(a)))\n',expected_output=['12'])
    add('read-temporary','readonly','fn total(read data: Array<I64>) -> I64:\n    return sum(data)\nfn main():\n    print(total([2,4,6]))\n',expected_output=['12'],sweep=True)
    add('mut-nested','mutable','fn inner(mut data: Array<I64>):\n    set(mut data, 0, 10)\nfn change(mut data: Array<I64>):\n    inner(mut data)\nfn main():\n    var a = [2,4,6]\n    print(sum(a))\n    change(mut a)\n    print(sum(a))\n    print(len(a))\n',expected_output=['12','20','3'],sweep=True)
    add('take-reassign','consume','fn finish(take data: Array<I64>) -> I64:\n    return sum(data)\nfn main():\n    var a = [1,2,3]\n    print(finish(take a))\n    a = [4,5]\n    print(sum(a))\n',expected_output=['6','9'],sweep=True)
    add('take-fresh','consume','fn finish(take data: Array<I64>) -> I64:\n    return sum(data)\nfn main():\n    print(finish([1,2,3]))\n',expected_output=['6'])
    add('return-owned','owned-return','fn make(n: I64) -> Array<I64>:\n    return 0..n\nfn forward(take data: Array<I64>) -> Array<I64>:\n    return take data\nfn main():\n    let a = forward(make(4))\n    print(sum(a))\n    print(len(a))\n',expected_output=['6','4'],sweep=True)
    add('return-clone','owned-return','fn copy(data: Array<I64>) -> Array<I64>:\n    return clone(data)\nfn main():\n    let a = [1,2,3]\n    var b = copy(a)\n    set(mut b, 0, 10)\n    print(sum(a))\n    print(sum(b))\n',expected_output=['6','15'],sweep=True)
    add('nested-owned','owned-return','fn copy(data: Array<I64>) -> Array<I64>:\n    return clone(data)\nfn sum_copy(data: Array<I64>) -> I64:\n    return sum(copy(data))\nfn main():\n    let a = [2,4,6]\n    print(sum_copy(a))\n    print(sum(a))\n',expected_output=['12','12'],sweep=True)
    add('branch-owned','owned-return','fn choose(yes: Bool) -> Array<I64>:\n    if yes:\n        return [1,2]\n    return [3,4]\nfn main():\n    let a = choose(true)\n    let b = choose(false)\n    print(sum(a))\n    print(sum(b))\n',expected_output=['3','7'])
    add('callee-overflow','fault','fn inner(data: Array<I64>) -> I64:\n    let local = [7,8]\n    return sum(data) + sum(local)\nfn middle(data: Array<I64>) -> I64:\n    return inner(data)\nfn main():\n    let a = [9223372036854775807]\n    print(9)\n    print(middle(a))\n',expected_output=['9'],expected_fault='E_OVERFLOW',sweep=True)
    add('mut-effects-fault','fault','fn change(mut data: Array<I64>):\n    set(mut data, 0, 10)\n    print(sum(data))\n    set(mut data, 9, 0)\nfn main():\n    var a = [1,2]\n    change(mut a)\n',expected_output=['12'],expected_fault='E_BOUNDS')
    add('take-allocation-fault','fault','fn copy(take data: Array<I64>) -> Array<I64>:\n    let local = [7]\n    return clone(data)\nfn main():\n    let a = [1,2]\n    let b = copy(take a)\n    print(sum(b))\n',['--fail-allocation','3'],expected_fault='E_ALLOC')
    add('read-temp-fault','fault','fn boom(data: Array<I64>) -> I64:\n    let local = [8]\n    return data[9]\nfn main():\n    print(boom([1,2,3]))\n',expected_fault='E_BOUNDS',sweep=True)
    add('depth-cleanup','fault','fn recur(take data: Array<I64>, n: I64) -> I64:\n    let local = [n]\n    return recur(take data, n + 1)\nfn main():\n    let a = [1]\n    print(recur(take a, 0))\n',expected_fault='E_DEPTH')
    add('depth-zero','fault','fn main():\n    print(1)\n',['--depth','0'],expected_fault='E_DEPTH')
    add('depth-config','fault','fn main():\n    print(1)\n',['--depth','65'],expected_fault='E_LIMIT_CONFIG')
    add('arg-fault-before-call','fault','fn foo(a: Array<I64>, n: I64) -> I64:\n    print(99)\n    return sum(a) + n\nfn zero() -> I64:\n    return 1 / 0\nfn main():\n    print(foo([1,2], zero()))\n',expected_fault='E_DIV_ZERO',sweep=True)
    return cases


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-id',default=datetime.now(timezone.utc).strftime('calls-%Y%m%dT%H%M%S-%fZ'))
    p.add_argument('--compiler',type=Path,default=ROOT/'target/release/ccl.exe')
    p.add_argument('--span-strategy',choices=['eager','cold'],default='eager')
    p.add_argument('--sweep',action='store_true',help='compare every step-budget boundary on selected short programs')
    p.add_argument('--allocation-sweep',action='store_true',help='compare allocation injection and quota boundaries across calls')
    args=p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',args.run_id):p.error('run-id must be one ASCII name')
    out=ROOT/'docs/evidence/s2/native'/args.run_id;out.mkdir(parents=True,exist_ok=False)
    work=ROOT/'target/native-core-v2'/args.run_id;work.mkdir(parents=True,exist_ok=False)
    emitter=load_emitter();records=[];sweeps=[];failure_sweeps=[]
    for name in ['emit_c.py','runtime.h']:
        (out/('lowerer-'+name)).write_bytes((ROOT/'experiments/native-core/v2'/name).read_bytes())
    for path in [Path(__file__),ROOT/'tools/probe_support.py']:
        (out/('recorder-'+path.name)).write_bytes(path.read_bytes())
    for case in examples():
        name=case['name'];flags=case['flags'];path=out/(name+'.cclng');path.write_bytes(case['source'].encode())
        row=dict(name=name,stage=case['stage'],input_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        try:
            emitted=run([args.compiler,'emit-ir',path],ROOT,30);row['emit']=save_record(out,name+'-emit',emitted)
            if emitted['exit_code']:raise ValueError(emitted['stdout']+emitted['stderr'])
            core=json.loads(emitted['stdout']);generated=emitter.lower(core,args.span_strategy)
            cpath=out/(name+'.c');cpath.write_bytes(generated.encode());exe=work/(name+'.exe')
            row['generated_c_sha256']=hashlib.sha256(cpath.read_bytes()).hexdigest()
            build=run(['gcc',*FLAGS,'-I',ROOT/'experiments/native-core/v2',cpath,'-o',exe,'-lm'],ROOT,60)
            row['build']=save_record(out,name+'-build',build)
            if build['exit_code']:raise ValueError(build['stderr'])
            n=run([exe,*flags],ROOT,12);r=run([args.compiler,'run',path,'--json',*flags],ROOT,12)
            row.update(native=save_record(out,name+'-native',n),reference=save_record(out,name+'-reference',r))
            nr=json.loads(n['stdout']);rr=json.loads(r['stdout'])
            checks=equal(nr,rr,n['exit_code'],r['exit_code'])
            if case['expected_output'] is not None:checks['intended_output']=rr['output']==case['expected_output']
            if case['expected_fault'] is not None:checks['intended_fault']=(rr['fault'] or {}).get('code')==case['expected_fault']
            row.update(passed=all(checks.values()),checks=checks,native_result=nr,reference_result=rr,
                compile_ms=emitted['wall_ms']+build['wall_ms'],binary_bytes=exe.stat().st_size)
            if args.sweep and case['sweep']:
                for budget in range(rr['stats']['steps']+2):
                    nf=run([exe,'--steps',budget],ROOT,12)
                    rf=run([args.compiler,'run',path,'--json','--steps',budget],ROOT,12)
                    a=json.loads(nf['stdout']);b=json.loads(rf['stdout'])
                    ck=equal(a,b,nf['exit_code'],rf['exit_code'])
                    prefix=f'{name}-budget-{budget}'
                    sweeps.append(dict(name=name,budget=budget,passed=all(ck.values()),checks=ck,
                        native=save_record(out,prefix+'-native',nf),reference=save_record(out,prefix+'-reference',rf)))
            if args.allocation_sweep and case['sweep'] and rr['stats']['allocation_attempts']:
                configs=[('allocation',i,['--fail-allocation',str(i)]) for i in range(1,rr['stats']['allocation_attempts']+2)]
                configs += [('quota',q,['--quota-bytes',str(q)]) for q in sorted({0,7,max(0,rr['stats']['peak_bytes']-1),rr['stats']['peak_bytes']})]
                for kind,value,config in configs:
                    nf=run([exe,*config],ROOT,12);rf=run([args.compiler,'run',path,'--json',*config],ROOT,12)
                    ck=equal(json.loads(nf['stdout']),json.loads(rf['stdout']),nf['exit_code'],rf['exit_code'])
                    prefix=f'{name}-{kind}-{value}'
                    failure_sweeps.append(dict(name=name,kind=kind,value=value,passed=all(ck.values()),checks=ck,
                        native=save_record(out,prefix+'-native',nf),reference=save_record(out,prefix+'-reference',rf)))
        except Exception as e:row.update(passed=False,error=str(e))
        records.append(row);print(name,row['passed'],row.get('error','')[:180],flush=True)
    report=dict(automatic_core_ir_subset_codegen=True,manual_ir=False,full_native_backend=False,span_strategy=args.span_strategy,
        profile='IR step checks + ordered bounded resource events (1024) + eight resource counters',
        compiler_binary_sha256=hashlib.sha256(args.compiler.read_bytes()).hexdigest(),
        experiment_source_sha256={str((ROOT/'experiments/native-core/v2'/p).relative_to(ROOT)).replace('\\','/'):hashlib.sha256((ROOT/'experiments/native-core/v2'/p).read_bytes()).hexdigest() for p in ['emit_c.py','runtime.h']},
        records=records,budget_sweeps=sweeps,failure_sweeps=failure_sweeps,passed=all(x['passed'] for x in records+sweeps+failure_sweeps),
        limitations=['compiler-produced IR only; no external IR execution','no Text or Text/Array/F64 printing','per-function 512 registers/128 slots/256 blocks; <=256 functions','call depth <=64, current S0 implementation boundary','experimental C ABI; no exported language ABI/debugger/GPU'],performance_ranking_claim=None)
    (out/'results.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print('RESULT',report['passed'],'cases',len(records),'budget boundaries',len(sweeps),'allocation/quota boundaries',len(failure_sweeps),out)
    return 0 if report['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
