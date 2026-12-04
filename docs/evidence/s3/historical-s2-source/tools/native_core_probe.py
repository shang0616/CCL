"""Differential tests and measurements of actual automatic Core IR subset lowering."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import os
import statistics
import subprocess
import time
from probe_support import run,save_record

ROOT=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser()
parser.add_argument('--run-id',default=time.strftime('p2-%Y%m%d-%H%M%S'))
parser.add_argument('--compiler',type=Path,default=ROOT/'target/debug/ccl.exe')
args=parser.parse_args()
if Path(args.run_id).name!=args.run_id: raise SystemExit('run-id must be a name')
OUT=ROOT/'docs/evidence/s1/native'/args.run_id
OUT.mkdir(parents=True,exist_ok=False)
WORK=ROOT/'target/native-core'/args.run_id;WORK.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location('ccl_native_emitter',ROOT/'experiments/native-core/v1/emit_c.py')
emitter=importlib.util.module_from_spec(spec);spec.loader.exec_module(emitter)
cases={
 'scalars':('    print(7 * 6)\n    print(-7 / 3)\n    print(-7 % 3)\n',[]),
 'range-sum-reuse':('    let a = -2..3\n    print(sum(a))\n    print(sum(a))\n    print(len(a))\n',[]),
 'empty-ranges':('    let a = 3..1\n    let b = []\n    print(sum(a))\n    print(sum(b))\n',[]),
 'i64-max-range':('    let a = 9223372036854775806..9223372036854775807\n    print(sum(a))\n',[]),
 'clone-mutate':('    let a = 0..1000\n    var b = clone(a)\n    set(mut b, 0, 9)\n    print(sum(a))\n    print(sum(b))\n',[]),
 'overflow-order':('    print(9223372036854775807 + 1 - 1)\n',[]),
 'overflow-negative':('    let a = -9223372036854775808\n    print(-a)\n',[]),
 'overflow-division':('    print(-9223372036854775808 / -1)\n',[]),
 'overflow-remainder':('    print(-9223372036854775808 % -1)\n',[]),
 'divide-zero':('    print(1 / 0)\n',[]),
 'bounds-negative':('    let a = [1, 2]\n    print(a[-1])\n',[]),
 'bounds-write':('    var a = [1, 2]\n    set(mut a, 2, 4)\n',[]),
 'quota':('    let a = 0..10\n    print(sum(a))\n',['--quota-bytes','7']),
 'allocate-first':('    let a = 0..10\n    print(sum(a))\n',['--fail-allocation','1']),
 'allocate-second':('    let a = 0..10\n    let b = clone(a)\n    print(sum(b))\n',['--fail-allocation','2']),
 'clone-steps':('    let a = 0..10\n    let b = clone(a)\n    print(sum(b))\n',['--steps','20']),
 'output-budget':('    let a = [1,2]\n    print(sum(a))\n',['--output-bytes','1']),
 'strict-f64':('    let a = 1e16 + 1.0\n    print(a - 1e16 == 0.0)\n    let x = 1.0000000074505806\n    let y = 0.9999999925494194\n    let product = x * y\n    print(product - 1.0 == 0.0)\n    let nan = 0.0 / 0.0\n    print(nan != nan)\n    print(1.0 / -0.0 < 0.0)\n',[]),
}
records=[]
for name,(body,flags) in cases.items():
    source=OUT/(name+'.cclng');source.write_text('#!ccl locale=en\nfn main():\n'+body,encoding='utf-8')
    emitted=run([args.compiler,'emit-ir',source],ROOT)
    generated_record=save_record(OUT,name+'-emit-ir',emitted)
    try:
        if emitted['exit_code']: raise RuntimeError(emitted['stdout']+emitted['stderr'])
        core=json.loads(emitted['stdout'])
        c=emitter.lower(core)
        cpath=OUT/(name+'.c');cpath.write_text(c,encoding='utf-8')
        exe=WORK/(name+'.exe')
        build=run(['gcc','-std=c11','-O2','-fno-fast-math','-ffp-contract=off','-fexcess-precision=standard','-I',ROOT/'experiments/native-core/v1',cpath,'-o',exe,'-lm'],ROOT)
        build_record=save_record(OUT,name+'-build',build)
        if build['exit_code']: raise RuntimeError(build['stderr'])
        native=run([exe,*flags],ROOT);reference=run([args.compiler,'run',source,'--json',*flags],ROOT)
        nr=save_record(OUT,name+'-native',native);rr=save_record(OUT,name+'-reference',reference)
        n=json.loads(native['stdout']);r=json.loads(reference['stdout'])
        fields=['steps','allocation_attempts','allocations','freed_buffers','live_buffers','live_bytes','peak_bytes','explicit_copy_elements']
        equivalent=n['output']==r['output'] and native['exit_code']==reference['exit_code']
        equivalent=equivalent and (n['fault']or{}).get('code')==(r['fault']or{}).get('code')
        equivalent=equivalent and (n['fault']or{}).get('span')==(r['fault']or{}).get('span')
        equivalent=equivalent and all(n['stats'][f]==r['stats'][f] for f in fields)
        records.append(dict(name=name,passed=equivalent,input_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
            core_ir_sha256=hashlib.sha256(emitted['stdout'].encode()).hexdigest(),generated_c_sha256=hashlib.sha256(cpath.read_bytes()).hexdigest(), generated_c_logical_sha256=hashlib.sha256(c.encode()).hexdigest(), generated_c_hash_representation='raw file bytes; logical LF text hash separate',
            compiler=generated_record,build=build_record,native=nr,reference=rr,native_result=n,reference_result=r,
            compile_ms=emitted['wall_ms']+build['wall_ms'],binary_bytes=exe.stat().st_size))
    except Exception as e:
        records.append(dict(name=name,passed=False,error=str(e),compiler=generated_record))
    print(name,records[-1]['passed'],flush=True)
report=dict(automatic_core_ir_subset_codegen=True,full_native_backend=False,manual_ir=False,
    configuration='strict-s0-v1 single-entry subset, IR step checks retained',
    source_compiler_sha256=hashlib.sha256(args.compiler.read_bytes()).hexdigest(),
    records=records,passed=all(r['passed'] for r in records),performance_ranking_claim=None,
    limitations=['single function only','no imported external IR execution','no native user-call cleanup support','no GPU','F64 values tested via comparisons; no F64 output formatting'])
(OUT/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('RESULT',report['passed'],str(OUT/'results.json'))
raise SystemExit(0 if report['passed'] else 1)
