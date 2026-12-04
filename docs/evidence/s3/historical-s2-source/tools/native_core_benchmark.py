"""Finite strictly checked task comparisons, split by observation/budget profile."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import os
import platform
import statistics
import time
from probe_support import run,save_record

ROOT=Path(__file__).resolve().parents[1]
P=argparse.ArgumentParser();P.add_argument('--run-id',default=time.strftime('benchmark-%Y%m%d-%H%M%S'));args=P.parse_args()
if Path(args.run_id).name!=args.run_id: raise SystemExit('invalid run-id')
OUT=ROOT/'docs/evidence/s1/native'/args.run_id;OUT.mkdir(parents=True,exist_ok=False)
WORK=ROOT/'target/native-core'/args.run_id;WORK.mkdir(parents=True,exist_ok=True)
EXPERIMENT=ROOT/'experiments/native-core/v1'
CCL=ROOT/'target/release/ccl.exe'
ENV=dict(os.environ,RUSTUP_HOME=str(ROOT/'.tools/rustup'),CARGO_HOME=str(ROOT/'.tools/cargo'))
ENV['PATH']=str(ROOT/'.tools/cargo/bin')+os.pathsep+ENV['PATH']
RUSTC=ROOT/'.tools/cargo/bin/rustc.exe'
spec=importlib.util.spec_from_file_location('native_emitter',EXPERIMENT/'emit_c.py');emitter=importlib.util.module_from_spec(spec);spec.loader.exec_module(emitter)
flags=['-O2','-fno-fast-math','-ffp-contract=off','-I',EXPERIMENT]
records=[];builds=[];errors=[]


def tracked(name,command,timeout=90,env=None):
    r=run(command,ROOT,timeout,env)
    meta=save_record(OUT,name,r)
    if r['exit_code']: errors.append(dict(name=name,exit=r['exit_code'],stderr=r['stderr']))
    return r,meta


def source_text(task,n):
    if task==0: body=f'    let data = 0..{n}\n    print(sum(data))\n'
    elif task==2: body=f'    let data = 0..{n}\n    let copy = clone(data)\n    print(sum(copy))\n    print(sum(data))\n'
    else: body=f'''    let data = 0..{n}
    var mapped = clone(data)
    for i in 0..len(mapped):
        let value = mapped[i] * 2 + 1
        set(mut mapped, i, value)
    var filtered = 0..{n}
    var count = 0
    for i in 0..len(mapped):
        let value = mapped[i]
        if value % 3 == 0:
            set(mut filtered, count, value)
            count = count + 1
    var total = 0
    for i in 0..count:
        total = total + filtered[i]
    print(total)
    print(count)
'''
    return '#!ccl locale=en\nfn main():\n'+body


def native_build(name,source):
    start=time.perf_counter_ns()
    ir,ir_meta=tracked(name+'-emit-ir',[CCL,'emit-ir',source])
    if ir['exit_code']: raise RuntimeError(ir['stderr'])
    cpath=OUT/(name+'.c');cpath.write_text(emitter.lower(json.loads(ir['stdout'])),encoding='utf-8')
    exe=WORK/(name+'.exe')
    r,meta=tracked(name+'-gcc',['gcc','-std=c11',*flags,'-fexcess-precision=standard',cpath,'-o',exe,'-lm'])
    if r['exit_code']: raise RuntimeError(r['stderr'])
    builds.append(dict(name=name,backend='CCL automatic Core IR subset -> C -> GCC',wall_ms=(time.perf_counter_ns()-start)/1e6,
        binary_bytes=exe.stat().st_size,source_compile=ir_meta,native_compile=meta,
        input_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),generated_sha256=hashlib.sha256(cpath.read_bytes()).hexdigest()))
    return exe


def reference_build(task,n):
    cpp=WORK/f'cpp-{task}-{n}.exe'
    r,meta=tracked(f'cpp-{task}-{n}-build',['g++','-std=c++17',*flags,f'-DCCL_BENCH_N={n}',f'-DCCL_BENCH_TASK={task}',EXPERIMENT/'reference.cpp','-o',cpp,'-lm'])
    if r['exit_code']: raise RuntimeError(r['stderr'])
    builds.append(dict(name=f'cpp-{task}-{n}',backend='C++ checked std::vector reference',wall_ms=r['wall_ms'],binary_bytes=cpp.stat().st_size,command=meta))
    rust_source=OUT/f'rust-{task}-{n}.rs'
    rust_source.write_text((EXPERIMENT/'reference.rs').read_text(encoding='utf-8').replace('@N@',str(n)).replace('@TASK@',str(task)),encoding='utf-8')
    rust=WORK/f'rust-{task}-{n}.exe'
    r,meta=tracked(f'rust-{task}-{n}-build',[RUSTC,'--edition=2024','--crate-name','ccl_reference','-C','opt-level=2','-C','overflow-checks=yes',rust_source,'-o',rust],env=ENV)
    if r['exit_code']: raise RuntimeError(r['stderr'])
    builds.append(dict(name=f'rust-{task}-{n}',backend='Rust checked Vec reference',wall_ms=r['wall_ms'],binary_bytes=rust.stat().st_size,command=meta))
    return cpp,rust


try:
    versions={name:run(command,ROOT,env=ENV)['stdout'] for name,command in [('gcc',['gcc','--version']),('g++',['g++','--version']),('rustc',[RUSTC,'-vV'])]}
    for task,label in [(0,'sequential-sum'),(1,'map-filter-reduce'),(2,'allocation-copy')]:
        for n in [1000,10000,100000]:
            source=OUT/f'{label}-{n}.cclng';source.write_text(source_text(task,n),encoding='utf-8')
            native=native_build(f'{label}-{n}',source);cpp,rust=reference_build(task,n)
            total=n*(n-1)//2
            selected=[2*i+1 for i in range(n) if (2*i+1)%3==0]
            expected=[str(total)] if task==0 else [str(total),str(total)] if task==2 else [str(sum(selected)),str(len(selected))]
            for backend,command,profile in [('CCL-interpreter',[CCL,'run',source,'--json'],'strict-s0 + IR budget + event observation'),
                ('CCL-native-subset',[native],'strict-s0 + IR budget, no resource event strings'),
                ('C++-reference',[cpp],'strict-common + algorithm step budget'),('Rust-reference',[rust],'strict-common + algorithm step budget')]:
                samples=[];raw=[];last=None
                for i in range(25):
                    result=run([*command,'--steps','100000000'],ROOT,timeout=30)
                    payload=json.loads(result['stdout'])
                    if result['exit_code'] or payload['output']!=expected or payload['fault'] or payload['stats']['live_buffers'] or payload['stats']['live_bytes']:
                        errors.append(dict(workload=label,size=n,backend=backend,iteration=i,command=result,payload=payload));raise RuntimeError('benchmark correctness failure')
                    if i>=5:
                        samples.append(result['wall_ms']);raw.append(dict(wall_ms=result['wall_ms'],peak_working_set_bytes=result['peak_working_set_bytes'],kernel_ns=payload.get('kernel_ns')))
                    last=payload
                q=statistics.quantiles(samples,n=4,method='inclusive')
                kernels=[s['kernel_ns'] for s in raw if s['kernel_ns'] is not None]
                peaks=[s['peak_working_set_bytes'] for s in raw if s['peak_working_set_bytes'] is not None]
                records.append(dict(workload=label,size=n,backend=backend,profile=profile,expected_output=expected,
                    source=str(source.relative_to(ROOT)).replace('\\','/'),input_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
                    command=[str(c) for c in command]+['--steps','100000000'],samples=raw,median_wall_ms=statistics.median(samples),iqr_wall_ms=q[2]-q[0],
                    median_kernel_ns=statistics.median(kernels) if kernels else None,median_peak_working_set_bytes=statistics.median(peaks) if peaks else None,
                    runtime_stats=last['stats']))
                print(label,n,backend,'PASS',round(statistics.median(samples),3),'ms',flush=True)
            if task==0 and n==1000:
                cross=[]
                for case,body,caseflags,expected_code,expected_out in [
                    ('overflow','    let a = [1]\n    print(7)\n    print(9223372036854775807 + 1)\n',[], 'E_OVERFLOW',['7']),
                    ('divzero','    let a = [1]\n    print(7)\n    print(1 / 0)\n',[], 'E_DIV_ZERO',['7']),
                    ('bounds','    let a = [1]\n    print(7)\n    print(a[1])\n',[], 'E_BOUNDS',['7']),
                    ('allocate-first','    let a = [1]\n    print(7)\n    let b = clone(a)\n    print(sum(b))\n',['--fail-allocation','1'],'E_ALLOC',[]),
                    ('allocate-second','    let a = [1]\n    print(7)\n    let b = clone(a)\n    print(sum(b))\n',['--fail-allocation','2'],'E_ALLOC',['7']),
                    ('quota','    let a = [1]\n    print(7)\n    let b = clone(a)\n    print(sum(b))\n',['--quota-bytes','7'],'E_QUOTA',[]),
                    ('strict-f64',"    let a = 1e16 + 1.0\n    print(a - 1e16 == 0.0)\n    let x = 1.0000000074505806\n    let y = 0.9999999925494194\n    let p = x * y\n    print(p - 1.0 == 0.0)\n    let z = 0.0 / 0.0\n    print(z != z)\n    print(1.0 / -0.0 < 0.0)\n",[],None,['true']*4),
                ]:
                    f=OUT/f'cross-{case}.cclng';f.write_text('#!ccl locale=en\nfn main():\n'+body,encoding='utf-8');artifact=native_build('cross-'+case,f)
                    reference_case='allocate' if case.startswith('allocate') or case=='quota' else case
                    for backend,cmd in [('CCL-interpreter',[CCL,'run',f,'--json']),('CCL-native-subset',[artifact]),('C++-reference',[cpp,'--case',reference_case]),('Rust-reference',[rust,'--case',reference_case])]:
                        result=run([*cmd,*caseflags],ROOT);payload=json.loads(result['stdout'])
                        passed=(payload['fault'] or {}).get('code')==expected_code and payload['output']==expected_out and payload['stats']['live_buffers']==0 and payload['stats']['live_bytes']==0
                        cross.append(dict(case=case,backend=backend,passed=passed,payload=payload,execution=save_record(OUT,'cross-'+case+'-'+backend,result)))
                        if not passed: errors.append(cross[-1]);raise RuntimeError('cross-reference semantic failure')
                (OUT/'cross-semantics.json').write_text(json.dumps(cross,indent=2)+'\n',encoding='utf-8')
except Exception as error:
    errors.append(dict(error=str(error)))
report=dict(passed=not errors,automatic_core_ir_subset_codegen=True,full_native_backend=False,manual_ir=False,
    compiler_binary_sha256=hashlib.sha256(CCL.read_bytes()).hexdigest(),
    experiment_source_sha256={str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in EXPERIMENT.glob('*') if p.is_file()},
    warmups=5,repetitions=20,records=records,builds=builds,errors=errors,versions=locals().get('versions'),platform=platform.platform(),
    profiles_are_not_interchangeable=True,ranking_claim=None,precision='checked I64 and separate strict binary64 correctness cases',
    overflow_checks=True,bounds_checks=True,reduction='input order, left to right',
    faults='common numeric/index/quota/detectable allocation failure codes and cleanup tested on all four paths',
    native_compilation_scope='CCL emit-ir process + in-process Python lowering/file write + GCC process; Python interpreter startup excluded',
    interpreter_time_scope='process startup + file/config + parse/check/IR verification + execution + output JSON; no isolated kernel timer',
    native_kernel_scope='array allocation/initialization/copy/compute/output preparation/cleanup; excludes process startup and final JSON I/O',
    memory_scope='Windows PeakWorkingSetSize per measured process, payload peak separately; working set is not allocation bytes; compiler driver peaks exclude child cc1/linker processes',
    build_parallelism='sequential per artifact; no LTO or target-cpu=native',battery_thermal_control='not controlled; finite feasibility measurements only',
    cpp_rust_budget_difference='algorithm-element step budget differs from CCL IR instruction steps; reported in separate profiles',
    limitations=['no native user calls or GPU','not a whole-language performance ranking','CCL interpreter event log overhead retained','strict floating correctness checked, no floating throughput benchmark'])
(OUT/'benchmark.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('BENCHMARK',report['passed'],str(OUT/'benchmark.json'))
raise SystemExit(0 if report['passed'] else 1)
