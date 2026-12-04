"""Current immutable verification batch; S0/S1 evidence is checked as history."""
from pathlib import Path
import argparse
from datetime import datetime,timezone
import hashlib
import json
import os
import re
import subprocess
import sys
from probe_support import run,save_record
from native_functions_probe import load_emitter,FLAGS,equal

ROOT=Path(__file__).resolve().parents[1]


def sources():
    paths=[]
    for folder,patterns in [('compiler',['*.rs']),('runtime',['*.rs']),('tests',['*.rs','*.py']),('examples',['*.ccl','*.cclng','*.toml']),('tools',['*.py','*.ps1']),('experiments/native-core/v2',['*.py','*.h']),('experiments/validation',['*.rs'])]:
        for pattern in patterns:paths+=list((ROOT/folder).rglob(pattern))
    paths += [ROOT/p for p in ['Cargo.toml','Cargo.lock','rust-toolchain.toml','.cargo/config.toml','locales/registry.json','启动CCL.cmd']]
    return {str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-id',required=True);args=p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',args.run_id):p.error('one ASCII name required')
    out=ROOT/'docs/evidence/s2/verification'/args.run_id;out.mkdir(parents=True,exist_ok=False)
    work=ROOT/'target/verification-s2'/args.run_id;work.mkdir(parents=True,exist_ok=False)
    manifest=sources();commands=[];assertions=[]
    env=dict(os.environ,RUSTUP_HOME=str(ROOT/'.tools/rustup'),CARGO_HOME=str(ROOT/'.tools/cargo'))
    env['PATH']=str(ROOT/'.tools/cargo/bin')+os.pathsep+env['PATH'];cargo=ROOT/'.tools/cargo/bin/cargo.exe'
    exe=ROOT/'target/debug/ccl.exe'
    def record(name,command,expected=0,timeout=60):
        print('CHECK',name,flush=True)
        r=run(command,ROOT,timeout,env);meta=save_record(out,name,r);meta.update(name=name,expected_exit=expected,passed=r['exit_code']==expected and not r['timed_out']);commands.append(meta)
        if not meta['passed']:print(r['stdout'][-1200:],r['stderr'][-1200:],flush=True)
        return r
    def require(name,value,detail=None):assertions.append(dict(name=name,passed=bool(value),detail=detail))
    record('rust-version',[ROOT/'.tools/cargo/bin/rustc.exe','-vV'])
    record('format',[cargo,'fmt','--all','--check'])
    for configuration,flags in [('debug',[]),('release',['--release'])]:
        record('build-'+configuration,[cargo,'build','--locked','--bins','--examples',*flags])
        r=record('tests-'+configuration,[cargo,'test','--locked',*flags])
        require('existing65-'+configuration,all(f'{n} passed; 0 failed' in r['stdout'] for n in [49,9,4,3]))
        runid=args.run_id+'-'+configuration
        command=['python',ROOT/'tools/robustness_probe.py','--phase','after','--configuration',configuration,'--binary',ROOT/f'target/{configuration}/ccl.exe','--run-id',runid]
        record('robustness-'+configuration,command)
        before={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'docs/evidence/s2/robustness'/runid).rglob('*') if p.is_file()}
        reject=record('robustness-existing-batch-'+configuration,command,expected=2)
        after={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (ROOT/'docs/evidence/s2/robustness'/runid).rglob('*') if p.is_file()}
        require('refuse-existing-without-touching-'+configuration,before==after and 'without overwriting history' in reject['stderr'])
    r=record('python-regressions',['python','-m','unittest','discover','-s','tests','-p','test_*.py','-v'])
    require('python-15-actual','Ran 15 tests' in r['stderr'] and r['exit_code']==0)
    record('playground-hidden-smoke',['python',ROOT/'tools/playground.py','--smoke-test'])
    record('robustness-explicit-output',['python',ROOT/'tools/robustness_probe.py','--phase','after','--binary',exe,'--output-dir',out/'显式 输出批次'])
    # Exercise the external timeout mechanism, distinct from a CCL Fault.
    killed=run([sys.executable,'-u','-c','import time; print("before timeout", flush=True); time.sleep(5)'],ROOT,timeout=0.25)
    killmeta=save_record(out,'timeout-harness-selftest',killed)
    require('external-timeout-kills-and-retains-log',killed['timed_out'] and killed['exit_code']!=0 and 'before timeout' in killed['stdout'],killmeta)
    projections=[]
    for tag,name in [('en','statistics.cclng'),('zh-CN','统计.cclng')]:
        path=ROOT/'examples/d13'/name
        record('check-'+tag,[exe,'check',path,'--json'])
        r=record('run-'+tag,[exe,'run',path,'--json']);require('output-'+tag,json.loads(r['stdout'])['output']==['5050','2550','100'])
        r=record('canonical-'+tag,[exe,'emit-ir',path,'--canonical']);projections.append(json.loads(r['stdout']))
        ir=out/(tag+'.ccir');record('export-'+tag,[exe,'emit-ir',path,'--output',ir,'--json'])
        record('check-ir-'+tag,[exe,'check-ir',ir,'--json'])
        record('reject-ir-run-'+tag,[exe,'run',ir,'--json'],expected=1)
        record('reject-source-ir-'+tag,[exe,'check-ir',path,'--json'],expected=1)
    require('bilingual-canonical',projections[0]==projections[1])
    emitter=load_emitter()
    for name in ['reuse','fault','consumption']:
        canonical=[]
        for locale in ['en','zh-CN']:
            prefix=name+'-'+locale;source=ROOT/f'examples/{locale}/{name}.ccl'
            ir=record('function-ir-'+prefix,[exe,'emit-ir',source,'--locale',locale]);core=json.loads(ir['stdout'])
            projection=record('function-canonical-'+prefix,[exe,'emit-ir',source,'--locale',locale,'--canonical']);canonical.append(json.loads(projection['stdout']))
            cpath=out/(prefix+'.c');cpath.write_bytes(emitter.lower(core).encode());native=work/(prefix+'.exe')
            record('function-native-build-'+prefix,['gcc',*FLAGS,'-I',ROOT/'experiments/native-core/v2',cpath,'-o',native,'-lm'])
            expected=1 if name=='fault' else 0
            nr=record('function-native-run-'+prefix,[native],expected=expected)
            rr=record('function-interpreter-'+prefix,[exe,'run',source,'--locale',locale,'--json'],expected=expected)
            checks=equal(json.loads(nr['stdout']),json.loads(rr['stdout']),nr['exit_code'],rr['exit_code'])
            require('bilingual-function-differential-'+prefix,all(checks.values()),checks)
        require('bilingual-function-canonical-'+name,canonical[0]==canonical[1])
    record('powershell-unicode',['powershell','-NoProfile','-File',ROOT/'tools/ccl.ps1','run',ROOT/'examples/start/05-functions.cclng','--json'])
    # V1's rejection is historical, V2 is exercised by actual native differential batches.
    text='#!ccl locale=en\nfn value() -> I64:\n    return 1\nfn main():\n    print(value())\n'
    src=work/'user-function.cclng';src.write_bytes(text.encode())
    record('v1-still-rejects-functions',['python',ROOT/'experiments/native-core/v1/emit_c.py',src,'--output',work/'v1.c','--compiler',exe],expected=1)
    record('v2-accepts-functions',['python',ROOT/'experiments/native-core/v2/emit_c.py',src,'--output',work/'v2.c','--compiler',exe])
    refusal=record('v2-output-no-overwrite',['python',ROOT/'experiments/native-core/v2/emit_c.py',src,'--output',work/'v2.c','--compiler',exe],expected=1)
    require('v2-output-refusal','E_NATIVE_SUBSET' in refusal['stdout'])
    # Current eager generated bytes are identical to all executed eager-02 inputs.
    emitter=load_emitter();unchanged=[]
    prior=ROOT/'docs/evidence/s2/native/functions-eager-02'
    for cpath in prior.glob('*.c'):
        core=json.loads((prior/(cpath.stem+'-emit.stdout.log')).read_text('utf-8'))
        if emitter.lower(core,'eager').encode()!=cpath.read_bytes():unchanged.append(cpath.name)
    require('current-eager-generated-code-identical-to-executed-42',len(list(prior.glob('*.c')))==42 and not unchanged,unchanged)
    old=json.loads((ROOT/'docs/evidence/s2/historical-evidence-manifest.json').read_text('utf-8'))
    changed=[name for name,h in old['files'].items() if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=h]
    require('all-historical-evidence-byte-identical',not changed,dict(files=len(old['files']),changed=changed))
    require('tested-inputs-unchanged',sources()==manifest)
    report=dict(client_date='2026-12-04',baseline_commit='ac59ac5',commit_at_execution=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        passed=all(x['passed'] for x in commands+assertions),commands=commands,assertions=assertions,source_manifest=manifest,
        compiler_binary_sha256={c:hashlib.sha256((ROOT/f'target/{c}/ccl.exe').read_bytes()).hexdigest() for c in ['debug','release']},
        rust_integration_tests_per_configuration=65,python_tests=15,human_participants_total=1,new_participant_tests=0,learnability_validated=False,
        d13_accepted=False,scope='S2 engineering batch, language S0; native and performance records referenced separately')
    (out/'report.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(dict(passed=report['passed'],commands=len(commands),assertions=len(assertions),failures=[x for x in commands+assertions if not x['passed']]),ensure_ascii=False))
    return 0 if report['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
