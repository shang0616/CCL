"""Assembly and out-of-process sampling of the existing S0 span strategies.

No compiler/runtime changes. Batches refuse replacement, including failed ones.
"""
from pathlib import Path
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import re
import random
import statistics
import struct
import subprocess
from probe_support import run, save_record
from native_functions_probe import ROOT, FLAGS, load_emitter, equal
from mfr_workload import source_text
from span_machine import summarize_main, function_hash, instruction_roles

EVIDENCE=ROOT/'docs/evidence/s3'


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def reserve(name):
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',name):raise ValueError('one ASCII batch name required')
    out=EVIDENCE/name;out.mkdir(parents=True,exist_ok=False)
    work=ROOT/'target/span-analysis'/name;work.mkdir(parents=True,exist_ok=False)
    return out,work


def freeze(out,paths):
    manifest={}
    for path in paths:
        path=Path(path);name=path.relative_to(ROOT).as_posix();manifest[name]=digest(path)
        dest=out/'inputs'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(path.read_bytes())
    return manifest


def parse_disassembly(text):
    """Keep real instruction addresses/bytes and DWARF source locations separately."""
    functions=[];current=None;location=None
    for line in text.splitlines():
        m=re.fullmatch(r'([0-9a-fA-F]+) <(.+)>:',line.strip())
        if m:
            current=dict(name=m[2],address=int(m[1],16),instructions=[]);functions.append(current);location=None;continue
        m=re.match(r'^(.*\.(?:c|h)):(\d+)(?: \(discriminator \d+\))?$',line)
        if m:location=dict(file=m[1],line=int(m[2]));continue
        m=re.match(r'^\s*([0-9a-fA-F]+):\s+((?:[0-9a-fA-F]{2}\s+)+)\s*(\S+)(?:\s+(.*))?$',line)
        if m and current:
            raw=bytes.fromhex(m[2]);current['instructions'].append(dict(address=int(m[1],16),bytes=raw.hex(),size=len(raw),mnemonic=m[3],operands=m[4] or '',source=location))
    for f in functions:
        ins=f['instructions'];f['end']=max((i['address']+i['size'] for i in ins),default=f['address'])
        f['instruction_count']=len(ins);f['code_bytes']=sum(i['size'] for i in ins)
    return functions


def pe_image(path):
    raw=Path(path).read_bytes();pe=struct.unpack_from('<I',raw,0x3c)[0]
    if raw[pe:pe+4]!=b'PE\0\0' or struct.unpack_from('<H',raw,pe+4)[0]!=0x8664:raise ValueError('x64 PE executable required')
    sections=struct.unpack_from('<H',raw,pe+6)[0];optional_size=struct.unpack_from('<H',raw,pe+20)[0];optional=pe+24
    if struct.unpack_from('<H',raw,optional)[0]!=0x20b:raise ValueError('PE32+ required')
    base=struct.unpack_from('<Q',raw,optional+24)[0];start=optional+optional_size
    for i in range(sections):
        off=start+i*40;name=raw[off:off+8].rstrip(b'\0')
        if name==b'.text':
            virtual_size,rva,size,offset=struct.unpack_from('<IIII',raw,off+8)
            text=raw[offset:offset+virtual_size]
            return dict(image_base=base,text_rva=rva,text_virtual_bytes=virtual_size,text_sha256=hashlib.sha256(text).hexdigest())
    raise ValueError('missing .text')


def prepare(args):
    out,work=reserve(args.run_id);compiler=ROOT/'target/release/ccl.exe';emitter=load_emitter()
    manifest=freeze(out,[Path(__file__),ROOT/'tools/probe_support.py',ROOT/'tools/native_functions_probe.py',ROOT/'tools/mfr_workload.py',ROOT/'experiments/native-core/v2/emit_c.py',ROOT/'experiments/native-core/v2/runtime.h'])
    header=out/'inputs/experiments/native-core/v2';commands=[];builds=[];errors=[]
    def tracked(name,command,expected=0):
        r=run(command,ROOT,60);meta=save_record(out,name,r);meta['passed']=r['exit_code']==expected and not r['timed_out'];commands.append(meta)
        if not meta['passed']:raise RuntimeError(json.dumps(meta))
        return r
    try:
        for tool in ['gcc','objdump','addr2line']:tracked(tool+'-version',[tool,'--version'])
        src=out/'mfr.cclng';src.write_bytes(source_text(1,args.size).encode())
        ir=tracked('emit-ir',[compiler,'emit-ir',src]);core=json.loads(ir['stdout'])
        ref=tracked('interpreter',[compiler,'run',src,'--json','--steps','100000000']);reference=json.loads(ref['stdout'])
        for strategy in ['eager','cold']:
            cp=out/(strategy+'.c');cp.write_bytes(emitter.lower(core,strategy).encode())
            variants={}
            for debug in [False,True]:
                name=strategy+('-debug' if debug else '-plain');exe=work/(name+'.exe')
                build=tracked(name+'-build',['gcc',*FLAGS,*(['-g'] if debug else []),'-I',header,cp,'-o',exe,'-lm'])
                result=tracked(name+'-run',[exe,'--steps','100000000','--events','1']);payload=json.loads(result['stdout'])
                checks=equal(payload,reference,0,0);assert all(checks.values()),checks
                variants[name]=dict(executable=exe.relative_to(ROOT).as_posix(),executable_sha256=digest(exe),pe=pe_image(exe),compile_ms=build['wall_ms'],checks=checks)
                if debug:
                    dis=tracked(strategy+'-objdump',['objdump','-d','-l','-w','-Mintel',exe])
                    funcs=parse_disassembly(dis['stdout']);(out/(strategy+'-instructions.json')).write_bytes((json.dumps(funcs,indent=2)+'\n').encode())
                    tracked(strategy+'-gcc-assembly',['gcc',*FLAGS,'-g','-S','-fverbose-asm','-masm=intel','-I',header,cp,'-o',out/(strategy+'.s')])
                    tracked(strategy+'-optimizer-dump',['gcc',*FLAGS,'-g','-fdump-tree-optimized='+str(out/(strategy+'-optimized.txt')),'-I',header,'-c',cp,'-o',work/(strategy+'.o')])
            same=variants[strategy+'-plain']['pe']['text_sha256']==variants[strategy+'-debug']['pe']['text_sha256']
            builds.append(dict(strategy=strategy,variants=variants,debug_text_identical=same,generated_c_sha256=digest(cp)))
            assert same,'DWARF build changed .text; cannot treat it as the same measured program'
    except Exception as e:errors.append(str(e))
    report=dict(phase='prepare',baseline_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),size=args.size,
        compiler_binary_sha256=digest(compiler),source_manifest=manifest,commands=commands,builds=builds,errors=errors,passed=not errors,
        compiler_and_runtime_changed=False,eager_default_changed=False,checks_removed=False,manual_ir=False,
        scope='same automatic S0 map/filter/reduce; DWARF checked against non-DWARF .text; no new backend')
    (out/'results.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(dict(passed=report['passed'],errors=errors,evidence=str(out))))
    return 0 if report['passed'] else 1


def coff_text_sections(path):
    r=run(['objdump','-h',path],ROOT);assert r['exit_code']==0
    raw=Path(path).read_bytes();sections={}
    for line in r['stdout'].splitlines():
        m=re.match(r'^\s*\d+\s+(\.text\S*)\s+([0-9a-fA-F]+)\s+[0-9a-fA-F]+\s+[0-9a-fA-F]+\s+([0-9a-fA-F]+)\s+',line)
        if m:
            size=int(m[2],16);offset=int(m[3],16)
            sections[m[1]]=dict(bytes=size,sha256=hashlib.sha256(raw[offset:offset+size]).hexdigest())
    if not sections:raise ValueError('No COFF text sections')
    return sections


def batch(args):
    out,work=reserve(args.run_id);original=EVIDENCE/args.build_id
    old=json.loads((original/'results.json').read_text('utf-8'));assert old['passed']
    manifest=freeze(out,[Path(__file__),ROOT/'experiments/span-analysis/v1/batch_driver.c'])
    builds=[];commands=[];errors=[]
    def tracked(name,command):
        r=run(command,ROOT);commands.append(save_record(out,name,r));assert r['exit_code']==0 and not r['timed_out'],r['stderr'];return r
    try:
        for name in ['mfr.cclng','eager.c','cold.c','eager.s','cold.s']:(out/name).write_bytes((original/name).read_bytes())
        for tag in ['eager','cold']:
            obj=ROOT/'target/span-analysis'/args.build_id/(tag+'.o');assert obj.is_file()
            relink=work/(tag+'-relinked.exe')
            tracked(tag+'-relink',['gcc',*FLAGS,obj,'-o',relink,'-lm'])
            prior=next(b for b in old['builds'] if b['strategy']==tag)['variants'][tag+'-debug']
            assert pe_image(relink)['text_sha256']==prior['pe']['text_sha256'],'Object does not reproduce original executable text'
            renamed=work/(tag+'-renamed.o');tracked(tag+'-rename',['objcopy','--redefine-sym','main=ccl_profile_entry',obj,renamed])
            before=coff_text_sections(obj);after=coff_text_sections(renamed);assert before==after,'COFF instructions changed during symbol rename'
            exe=work/(tag+'-batch.exe')
            built=tracked(tag+'-batch-build',['gcc',*FLAGS,'-g',f'-DCCL_PROFILE_REPEATS={args.repeats}',ROOT/'experiments/span-analysis/v1/batch_driver.c',renamed,'-o',exe,'-lm'])
            result=tracked(tag+'-run',[exe,'--steps','100000000','--events','0'])
            rows=[json.loads(line) for line in result['stdout'].splitlines() if line.strip()];assert len(rows)==args.repeats
            assert all(row['output']==rows[0]['output'] and row['stats']==rows[0]['stats'] and not row['fault'] for row in rows)
            dis=tracked(tag+'-objdump',['objdump','-d','-l','-w','-Mintel',exe]);functions=parse_disassembly(dis['stdout'])
            (out/(tag+'-instructions.json')).write_bytes((json.dumps(functions,indent=2)+'\n').encode())
            builds.append(dict(strategy=tag,coff_text_identical=True,text_sections=before,original_object_sha256=digest(obj),renamed_object_sha256=digest(renamed),
                debug_text_identical=prior['pe']['text_sha256']==pe_image(relink)['text_sha256'],
                variants={tag+'-debug':dict(executable=exe.relative_to(ROOT).as_posix(),executable_sha256=digest(exe),pe=pe_image(exe),compile_ms=built['wall_ms'])}))
    except Exception as e:errors.append(str(e))
    report=dict(phase='batch-driver',passed=not errors,errors=errors,source_manifest=manifest,commands=commands,builds=builds,
        size=old['size'],compiler_binary_sha256=old['compiler_binary_sha256'],original_build=args.build_id,repeats=args.repeats,
        entry_symbol='ccl_profile_entry',manual_measurement_driver=True,manual_ir=False,checks_removed=False,
        scope='COFF-symbol rename of original generated main plus host repetition; each invocation retains its complete Context/budget/cleanup; link relocations differ')
    (out/'results.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(dict(passed=report['passed'],errors=errors,evidence=str(out))))
    return 0 if report['passed'] else 1


def locate_sample(ip,image_base,pe,functions):
    address=int(ip,16)-int(image_base,16)+pe['image_base']
    if not int(image_base,16):return dict(category='unmapped',address=None)
    if not pe['image_base']+pe['text_rva']<=address<pe['image_base']+pe['text_rva']+pe['text_virtual_bytes']:
        return dict(category='outside_target_text',address=address)
    for f in functions:
        if f['address']<=address<f['end']:
            for ins in f['instructions']:
                if ins['address']<=address<ins['address']+ins['size']:
                    return dict(category=f['name'],address=address,instruction=ins)
            return dict(category='unresolved_text',address=address)
    return dict(category='unresolved_text',address=address)


def summarize_trials(records):
    rows=[]
    for strategy in ['eager','cold']:
        for sampling in [0,1,2]:
            group=[r for r in records if r['strategy']==strategy and r['sampling']==sampling and r['phase']=='measurement']
            if not group:continue
            kernels=[r.get('kernel_summary_ns',r['child']['kernel_ns'])/1e6 for r in group];walls=[r['sampler']['execution_wall_us']/1000 for r in group]
            q=statistics.quantiles(kernels,n=4,method='inclusive') if len(kernels)>1 else [kernels[0]]*3
            rows.append(dict(strategy=strategy,sampling=sampling,samples=len(group),median_kernel_ms=statistics.median(kernels),iqr_kernel_ms=q[2]-q[0],
                median_child_wall_ms=statistics.median(walls),median_pause_us=statistics.median(r['sampler']['pause_total_us'] for r in group),
                median_map_query_us=statistics.median(r['sampler']['map_query_us'] for r in group)))
    return rows


def sample(args):
    out,work=reserve(args.run_id);prepared=EVIDENCE/args.build_id
    build=json.loads((prepared/'results.json').read_text('utf-8'));assert build['passed']
    compiler=ROOT/'target/release/ccl.exe'
    assert digest(compiler)==build['compiler_binary_sha256'],'compiler changed since assembly batch'
    manifest=freeze(out,[Path(__file__),ROOT/'experiments/span-analysis/v1/sample_child.c',ROOT/'tools/probe_support.py'])
    helper=work/'sample-child.exe';records=[];errors=[];commands=[];rng=random.Random(args.seed)
    try:
        built=run(['gcc','-std=c11','-O2','-Wall','-Wextra','-municode',ROOT/'experiments/span-analysis/v1/sample_child.c','-o',helper],ROOT)
        commands.append(save_record(out,'sampler-build',built))
        assert built['exit_code']==0,built['stderr']
        target={};maps={};pe={}
        for row in build['builds']:
            name=row['strategy'];variant=row['variants'][name+'-debug'];target[name]=ROOT/variant['executable']
            assert digest(target[name])==variant['executable_sha256'],'target image changed'
            maps[name]=json.loads((prepared/(name+'-instructions.json')).read_text('utf-8'));pe[name]=variant['pe']
        src=prepared/'mfr.cclng';ref=run([compiler,'run',src,'--json','--steps','100000000'],ROOT);reference=json.loads(ref['stdout'])
        commands.append(save_record(out,'interpreter-reference',ref));assert ref['exit_code']==0
        counter=0
        def one(strategy,sampling,phase):
            nonlocal counter
            prefix=f'{counter:05}-{strategy}-sample{sampling}';counter+=1
            stdout=out/(prefix+'.child.stdout.log');stderr=out/(prefix+'.child.stderr.log')
            r=run([helper,target[strategy],stdout,stderr,sampling,rng.randrange(1,2**32),args.interval_us,5000,args.events,100000000],ROOT,15)
            meta=save_record(out,prefix+'-sampler',r);payload=json.loads(r['stdout'])
            children=[json.loads(line) for line in stdout.read_bytes().decode('utf-8').splitlines() if line.strip()]
            assert len(children)==build.get('repeats',1),'Unexpected number of complete entry invocations'
            child=children[-1];checks=equal(child,reference,payload['child_exit'],ref['exit_code'],events=bool(args.events))
            checks['every_invocation_matches']=all(all(equal(value,reference,0,0,events=bool(args.events)).values()) for value in children)
            checks.update(supervisor=r['exit_code']==0 and not r['timed_out'] and not payload['timed_out'],resumed=payload['resume_errors']==0,not_truncated=not payload['truncated'])
            located=[dict(**s,location=locate_sample(s['ip'],payload['image_base'],pe[strategy],maps[strategy])) for s in payload['samples']]
            kernels=[value['kernel_ns'] for value in children]
            record=dict(strategy=strategy,sampling=sampling,phase=phase,passed=all(checks.values()),checks=checks,sampler=payload,child=child,
                iteration_kernel_ns=kernels,kernel_summary_ns=statistics.mean(kernels),within_trial_aggregation='mean of every complete entry invocation',
                samples=located,record=meta,child_stdout=stdout.relative_to(ROOT).as_posix(),child_stderr=stderr.relative_to(ROOT).as_posix())
            records.append(record)
            if not record['passed']:raise RuntimeError(prefix+': '+json.dumps(checks))
        for i in range(args.warmups+args.measure_trials):
            configs=[(s,m) for s in ['eager','cold'] for m in ([0,1,2] if args.calibrate_timer else [0,1])];rng.shuffle(configs)
            for strategy,mode in configs:one(strategy,mode,'warmup' if i<args.warmups else 'measurement')
        for i in range(args.profile_trials):
            strategies=['eager','cold'];rng.shuffle(strategies)
            for strategy in strategies:one(strategy,1,'location_only')
            if (i+1)%100==0:print('PROFILE',i+1,'/',args.profile_trials,flush=True)
    except Exception as e:errors.append(str(e))
    histogram={s:Counter() for s in ['eager','cold']};instructions={s:Counter() for s in ['eager','cold']}
    for r in records:
        if r['sampling']:
            for sample in r['samples']:
                loc=sample['location'];histogram[r['strategy']][loc['category']]+=1
                if 'instruction' in loc:instructions[r['strategy']][hex(loc['instruction']['address'])]+=1
    report=dict(phase='sample',build_batch=args.build_id,passed=not errors and all(r['passed'] for r in records),errors=errors,
        source_manifest=manifest,helper_binary_sha256=digest(helper) if helper.is_file() else None,commands=commands,records=records,
        summary=summarize_trials(records),histogram={s:dict(c) for s,c in histogram.items()},hot_addresses={s:c.most_common(80) for s,c in instructions.items()},
        seed=args.seed,interval_us=args.interval_us,events=args.events,warmups=args.warmups,measure_trials=args.measure_trials,profile_trials=args.profile_trials,repeats=build.get('repeats',1),
        modes=[0,1,2] if args.calibrate_timer else [0,1],timer_only_calibration=args.calibrate_timer,
        method='own-child main thread, randomized waitable-timer SuspendThread/GetThreadContext/ResumeThread wall-time IP samples',
        code_instrumentation=False,hardware_sampling=False,etw=False,checks_removed=False,eager_default_changed=False,
        limitations=['wall-time sampling can observe descheduled/waiting threads; not CPU retirement or precise stalled-instruction attribution',
            'source positions from optimized DWARF are approximate; raw addresses/instructions retained','startups and external modules are reported separately',
            'pause and timer/module-query overhead are measured, not assumed zero','single Windows machine; no cross-language ranking'])
    (out/'results.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(dict(passed=report['passed'],errors=errors,summary=report['summary'],histogram=report['histogram'],evidence=str(out)),ensure_ascii=False))
    return 0 if report['passed'] else 1


def analyze(args):
    out,work=reserve(args.run_id);prepared=EVIDENCE/args.build_id;sampled=EVIDENCE/args.sample_id
    build=json.loads((prepared/'results.json').read_text('utf-8'));profile=json.loads((sampled/'results.json').read_text('utf-8'))
    assert build['passed'] and profile['passed'] and profile['build_batch']==args.build_id
    manifest=freeze(out,[Path(__file__),ROOT/'tools/span_machine.py'])
    functions={};static={};roles={};hist={};hot={}
    for tag in ['eager','cold']:
        fs=json.loads((prepared/(tag+'-instructions.json')).read_text('utf-8'));functions[tag]={f['name']:f for f in fs}
        main=functions[tag][build.get('entry_symbol','main')];static[tag]=summarize_main(main,(prepared/(tag+'.s')).read_text('utf-8'),(prepared/(tag+'.c')).read_text('utf-8'))
        roles[tag]=instruction_roles(main,static[tag]['span_stack_offsets']);hist[tag]=Counter();hot[tag]=Counter()
    common=[]
    for name in ['tick','drop_ref','put_ref','get_i64.isra.0','clear_refs','allocate_ref','print_i64']:
        a=functions['eager'][name];b=functions['cold'][name]
        common.append(dict(function=name,eager_hash=function_hash(a),cold_hash=function_hash(b),identical=function_hash(a)==function_hash(b),
            eager_code_bytes=a['code_bytes'],cold_code_bytes=b['code_bytes']))
    for record in profile['records']:
        tag=record['strategy']
        for sample in record['samples']:
            loc=sample['location'];category=loc['category']
            if category==build.get('entry_symbol','main'):category=roles[tag].get(loc['instruction']['address'],'other_generated_entry')
            hist[tag][category]+=1
            if loc.get('instruction'):hot[tag][(loc['instruction']['mnemonic'],loc['instruction']['operands'])]+=1
    # Preserve interleaved trial groups during uncertainty estimation. This is a
    # descriptive paired bootstrap, not proof of independence or thermal control.
    measured=[r for r in profile['records'] if r['phase']=='measurement'];ratios={}
    modes=profile.get('modes',[0,1]);width=len(modes)*2
    for i in range(0,len(measured),width):
        group={(r['strategy'],r['sampling']):r.get('kernel_summary_ns',r['child']['kernel_ns']) for r in measured[i:i+width]}
        if len(group)!=width:continue
        for mode in modes:ratios.setdefault('cold/eager-sampling'+str(mode),[]).append(group['cold',mode]/group['eager',mode])
        for tag in ['eager','cold']:
            ratios.setdefault('sampled/unsampled-'+tag,[]).append(group[tag,1]/group[tag,0])
            if 2 in modes:
                ratios.setdefault('sampled/timer-only-'+tag,[]).append(group[tag,1]/group[tag,2])
                ratios.setdefault('timer-only/unsampled-'+tag,[]).append(group[tag,2]/group[tag,0])
    uncertainty={};rng=random.Random(314159)
    for key,values in ratios.items():
        estimates=sorted(statistics.median(rng.choices(values,k=len(values))) for _ in range(5000))
        uncertainty[key]=dict(trial_pairs=len(values),median_paired_ratio=statistics.median(values),bootstrap_95_percentile=[estimates[124],estimates[4874]],resamples=5000)
    summary=dict(phase='analyze',passed=all(r['identical'] for r in common),source_manifest=manifest,build_batch=args.build_id,sample_batch=args.sample_id,
        source_input_sha256={str((prepared/p).relative_to(ROOT)).replace('\\','/'):digest(prepared/p) for p in ['results.json','eager-instructions.json','cold-instructions.json','eager.s','cold.s']},
        sampling_result_sha256=digest(sampled/'results.json'),static=static,common_helpers=common,pc_roles={s:dict(c) for s,c in hist.items()},
        top_instructions={s:[dict(mnemonic=k[0],operands=k[1],samples=v) for k,v in c.most_common(30)] for s,c in hot.items()},
        conclusions_scope='Static sites/CFG and wall-PC samples only; no retired-instruction counts, cache/branch miss attribution, or precise cycle decomposition',
        paired_ratio_uncertainty=uncertainty,eager_default_changed=False,production_codegen_changed=False,checks_removed=False)
    (out/'results.json').write_bytes((json.dumps(summary,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(dict(passed=summary['passed'],roles=summary['pc_roles'],evidence=str(out)),ensure_ascii=False))
    return 0 if summary['passed'] else 1


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('prepare');a.add_argument('--run-id',required=True);a.add_argument('--size',type=int,default=100000)
    a=sub.add_parser('sample');a.add_argument('--run-id',required=True);a.add_argument('--build-id',required=True)
    a.add_argument('--seed',type=int,default=271828);a.add_argument('--interval-us',type=int,default=20000)
    a.add_argument('--events',type=int,choices=[0,1],default=0);a.add_argument('--warmups',type=int,default=5)
    a.add_argument('--measure-trials',type=int,default=30);a.add_argument('--profile-trials',type=int,default=1000)
    a.add_argument('--calibrate-timer',action='store_true')
    a=sub.add_parser('analyze');a.add_argument('--run-id',required=True);a.add_argument('--build-id',required=True);a.add_argument('--sample-id',required=True)
    a=sub.add_parser('batch');a.add_argument('--run-id',required=True);a.add_argument('--build-id',required=True);a.add_argument('--repeats',type=int,default=64)
    args=p.parse_args()
    if args.command=='prepare':return prepare(args)
    if args.command=='sample':return sample(args)
    if args.command=='analyze':return analyze(args)
    if args.command=='batch':return batch(args)


if __name__=='__main__':raise SystemExit(main())
