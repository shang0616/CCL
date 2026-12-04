"""One workload, one optimization: eager versus cold instruction span updates.

Counter instrumentation is a separate profile, never used as throughput data.
All batches, warmups, results, logs, generated files and failures are retained.
"""
from pathlib import Path
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
import platform
import random
import re
import statistics
import time
from probe_support import run,save_record
from native_functions_probe import ROOT,FLAGS,load_emitter,FIELDS,equal
from mfr_workload import source_text


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-id',default=datetime.now(timezone.utc).strftime('cost-%Y%m%dT%H%M%S-%fZ'))
    p.add_argument('--strategies',nargs='+',choices=['eager','cold'],default=['eager'])
    p.add_argument('--sizes',type=int,nargs='+',default=[1000,100000])
    p.add_argument('--profile-only',action='store_true')
    args=p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',args.run_id) or any(n<1 or n>100000 for n in args.sizes):p.error('invalid batch name or size')
    out=ROOT/'docs/evidence/s2/performance'/args.run_id;out.mkdir(parents=True,exist_ok=False)
    work=ROOT/'target/mfr-cost'/args.run_id;work.mkdir(parents=True,exist_ok=False)
    compiler=ROOT/'target/release/ccl.exe';emitter=load_emitter();records=[];builds=[];profiles=[];errors=[]
    frozen={}
    for path in [Path(__file__),ROOT/'tools/native_functions_probe.py',ROOT/'tools/mfr_workload.py',ROOT/'tools/probe_support.py',ROOT/'experiments/native-core/v2/emit_c.py',ROOT/'experiments/native-core/v2/runtime.h']:
        key=str(path.relative_to(ROOT)).replace('\\','/');frozen[key]=hashlib.sha256(path.read_bytes()).hexdigest()
        dest=out/'inputs'/key;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(path.read_bytes())
    def tracked(name,command,**kwargs):
        r=run(command,ROOT,**kwargs);meta=save_record(out,name,r)
        if r['exit_code'] or r['timed_out']:raise RuntimeError(json.dumps(meta))
        return r,meta
    try:
        versions={name:run(command,ROOT)['stdout'] for name,command in [('gcc',['gcc','--version']),('python',['python','--version'])]}
        for n in args.sizes:
            src=out/f'mfr-{n}.cclng';src.write_bytes(source_text(1,n).encode())
            ir,irmeta=tracked(f'{n}-emit',[compiler,'emit-ir',src]);core=json.loads(ir['stdout'])
            selected=[2*i+1 for i in range(n) if (2*i+1)%3==0];expected=[str(sum(selected)),str(len(selected))]
            reference,refmeta=tracked(f'{n}-interpreter',[compiler,'run',src,'--json','--steps','100000000'])
            ref=json.loads(reference['stdout']);assert ref['output']==expected and not ref['fault']
            executables={}
            for strategy in args.strategies:
                start=time.perf_counter_ns();c=emitter.lower(core,strategy);lower_ms=(time.perf_counter_ns()-start)/1e6
                cp=out/f'mfr-{n}-{strategy}.c';cp.write_bytes(c.encode())
                for instrumented in [True,False]:
                    name=f'{n}-{strategy}'+('-profile' if instrumented else '')
                    exe=work/(name+'.exe');flags=FLAGS+(['-DCCL_COST_PROFILE=1'] if instrumented else [])
                    r,meta=tracked(name+'-build',['gcc',*flags,'-I',ROOT/'experiments/native-core/v2',cp,'-o',exe,'-lm'])
                    builds.append(dict(name=name,size=n,strategy=strategy,instrumented=instrumented,source_to_ir=irmeta,lower_ms=lower_ms,
                        gcc=meta,total_compile_ms=ir['wall_ms']+lower_ms+r['wall_ms'],binary_bytes=exe.stat().st_size,generated_c_bytes=cp.stat().st_size))
                    if instrumented:
                        pr,pm=tracked(name+'-counts',[exe,'--steps','100000000','--events','1']);payload=json.loads(pr['stdout'])
                        checks=equal(payload,ref,0,0)
                        profiles.append(dict(size=n,strategy=strategy,passed=all(checks.values()),checks=checks,counts=payload['cost_profile'],
                            stats=payload['stats'],record=pm,not_used_for_throughput=True))
                        assert all(checks.values()),checks
                    else:executables[strategy]=exe
            if args.profile_only:continue
            # Same instruction checks/counters, different event observation profiles are separate rows.
            configs=[(strategy,events) for strategy in args.strategies for events in [0,1]]
            samples={cfg:[] for cfg in configs};rng=random.Random(731+n)
            for iteration in range(25):
                order=list(configs);rng.shuffle(order)
                for strategy,events in order:
                    rr,meta=tracked(f'{n}-{strategy}-events{events}-{iteration}',[executables[strategy],'--steps','100000000','--events',str(events)])
                    payload=json.loads(rr['stdout']);checks=equal(payload,ref,0,0,events=bool(events))
                    assert all(checks.values()),checks
                    samples[(strategy,events)].append(dict(iteration=iteration,warmup=iteration<5,kernel_ns=payload['kernel_ns'],wall_ms=rr['wall_ms'],
                        peak_working_set_bytes=rr['peak_working_set_bytes'],record=meta,stats=payload['stats']))
            for (strategy,events),all_samples in samples.items():
                measured=[x for x in all_samples if not x['warmup']]
                ks=[x['kernel_ns']/1e6 for x in measured];ws=[x['wall_ms'] for x in measured]
                def iqr(values):q=statistics.quantiles(values,n=4,method='inclusive');return q[2]-q[0]
                records.append(dict(size=n,strategy=strategy,profile=f'strict-S0 IR steps + eight counters; bounded resource events={events}; cost instrumentation off',
                    events=events,measured_samples=20,warmups=5,samples=all_samples,median_kernel_ms=statistics.median(ks),iqr_kernel_ms=iqr(ks),
                    median_wall_ms=statistics.median(ws),iqr_wall_ms=iqr(ws),median_peak_working_set_bytes=statistics.median(x['peak_working_set_bytes'] for x in measured),
                    expected_output=expected,input_sha256=hashlib.sha256(src.read_bytes()).hexdigest()))
                print(n,strategy,'events',events,'kernel ms',round(statistics.median(ks),4),'end-to-end ms',round(statistics.median(ws),3),flush=True)
    except Exception as e:errors.append(str(e))
    report=dict(workload='same S1 map/filter/reduce only',optimization='instruction source-span traffic only; no tick/check removal',
        hypothesis='eager metadata stores may contribute overhead; counts alone cannot assign time fractions',
        compiler_binary_sha256=hashlib.sha256(compiler.read_bytes()).hexdigest(),source_sha256=frozen,
        environment=dict(os=platform.platform(),processor=platform.processor(),versions=locals().get('versions',{}),power_thermal_controlled=False),
        records=records,builds=builds,profiles=profiles,errors=errors,passed=not errors and all(x['passed'] for x in profiles),
        profiles_are_not_interchangeable=True,ranking_claim=None,
        kernel_scope='compiled entry function including payload allocation/copy/IR ticks/cleanup; excludes context initialization, CLI options and JSON emission',
        end_to_end_scope='one process launch, options, context initialization, kernel, JSON output; interpreter has no separate kernel timing',
        limitations=['one Windows machine, no platform claim','counter instrumentation perturbs code; counts are NOT time fractions','no new C++/Rust speed ranking; historical cross-language rows remain separately scoped','not a complete native backend','wall time noise and timer resolution affect small inputs'])
    (out/'results.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print('RESULT',report['passed'],out,errors)
    return 0 if report['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
