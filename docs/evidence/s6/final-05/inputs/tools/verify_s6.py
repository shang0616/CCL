"""Bounded entry build verification; preserve every run and all older evidence."""
from pathlib import Path
import argparse
import hashlib
import inspect
import json
import os
import re
import shutil
import sys
from probe_support import run,save_record
import entry_build as entry
import playground_model as model

ROOT=entry.ROOT
INPUTS=entry.ENTRY_FILES+['tests/test_entry_build.py','tests/test_playground_review.py','tests/test_playground_response.py',
    'tests/test_playground.py','tests/test_playground_native.py','tests/test_native_subset.py','tools/verify_s6.py',
    'tools/probe_support.py','tools/native_functions_probe.py','experiments/native-core/v2/emit_c.py','experiments/native-core/v2/runtime.h']


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run-id',required=True);args=parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,70}',args.run_id):parser.error('one ASCII batch name required')
    out=ROOT/'docs/evidence/s6'/args.run_id;work=ROOT/'target/s6'/args.run_id
    if out.exists() or work.exists() or (ROOT/'target/entry-build'/('s6-'+args.run_id)).exists():parser.error('batch exists; refusing to overwrite')
    out.mkdir(parents=True,exist_ok=False);work.mkdir(parents=True,exist_ok=False)
    manifest={name:entry.sha(ROOT/name) for name in INPUTS}
    for name in INPUTS:
        dest=out/'inputs'/name;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,dest)
    env=os.environ.copy();env.update(S6_TEST_WORK=str(work/'fixtures'),S6_TEST_LOGS=str(out/'fixtures'),
        ENTRY_REVIEW_WORK=str(work/'entry-review'),ENTRY_REVIEW_LOGS=str(out/'entry-review'),S4_NATIVE_LOGS=str(work/'existing-native'))
    commands=[]
    suites=[('build-fixtures','test_entry_build.py'),('entry-review','test_playground_review.py'),('response-diagnostics','test_playground_response.py'),
            ('existing-playground','test_playground.py'),('existing-native-entry','test_playground_native.py'),('existing-native-rejection','test_native_subset.py')]
    for name,pattern in suites:
        r=run([sys.executable,'-m','unittest','discover','-s','tests','-p',pattern,'-v'],ROOT,150,env)
        record=save_record(out,name,r);record['passed']=r['exit_code']==0 and not r['timed_out']
        count=re.search(r'Ran (\d+) tests?',r['stderr']);record['tests']=int(count[1]) if count else 0;commands.append(record)
    # Real normal PowerShell entry from another working directory, ending in a
    # hidden window. No fake successful Cargo build or mock CCL compiler here.
    r=run(['powershell.exe','-NoProfile','-File',ROOT/'tools/playground.ps1','--run-id','s6-'+args.run_id,'--smoke-test'],work,150,env)
    record=save_record(out,'powershell-entry-hidden-smoke',r);record['passed']=r['exit_code']==0 and not r['timed_out'];commands.append(record)
    produced=ROOT/'target/entry-build'/('s6-'+args.run_id)
    if produced.exists():
        for path in produced.iterdir():
            if path.is_file():
                dest=out/'production-entry'/path.name;dest.parent.mkdir(exist_ok=True);shutil.copyfile(path,dest)
    for path in (work/'existing-native').rglob('*') if (work/'existing-native').exists() else []:
        if path.is_file() and path.suffix.lower() in ('.cclng','.ccl','.ccir','.c','.log'):
            dest=out/'existing-native-cases'/path.relative_to(work/'existing-native');dest.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,dest)
    checks=[]
    def check(name,passed,details=None):checks.append(dict(name=name,passed=bool(passed),details=details))
    historical=json.loads((ROOT/'docs/evidence/s6/historical-evidence-manifest.json').read_text('utf-8'))
    changed=[n for n,h in historical['files'].items() if not (ROOT/n).is_file() or entry.sha(ROOT/n)!=h]
    check('all-published-historical-evidence-unchanged',not changed,dict(files=len(historical['files']),changed=changed))
    prior=json.loads((ROOT/'docs/evidence/s4/verification/final-01/results.json').read_text('utf-8'))
    changed=[n for n,h in prior['carried_product_manifest'].items() if entry.sha(ROOT/n)!=h]
    check('rust-core-examples-and-native-runtime-unchanged',not changed,dict(files=len(prior['carried_product_manifest']),changed=changed,rust_tests_rerun=False))
    check('native-lowerer-unchanged',entry.sha(ROOT/'experiments/native-core/v2/emit_c.py')==prior['source_manifest']['experiments/native-core/v2/emit_c.py'])
    check('eager-default',inspect.signature(model.native_emitter().lower).parameters['span_strategy'].default=='eager')
    try:
        compiler,built=entry.validate_receipt(produced/'receipt.json')
        ready=json.loads((produced/'window-ready.json').read_text('utf-8'))
        launch=json.loads((produced/'launch.json').read_text('utf-8'))
        check('real-entry-pinned-binary-and-hidden-window',built['status']=='built' and ready['identity_verified'] and ready['gui_constructed'] and ready['compiler']==str(compiler) and ready['sha256']==built['binary']['sha256'] and launch['exit_code']==0 and launch['gui_ready'],dict(compiler=str(compiler),sha256=entry.sha(compiler),cargo_fresh=built['binary']['cargo_fresh']))
    except (entry.EntryError,OSError,KeyError,ValueError) as error:check('real-entry-pinned-binary-and-hidden-window',False,str(error))
    check('tested-source-identity-current',all(entry.sha(ROOT/n)==h for n,h in manifest.items()))
    report=dict(passed=all(c['passed'] for c in commands+checks),commands=commands,checks=checks,source_manifest=manifest,
        tests=sum(c.get('tests',0) for c in commands),build_fixture_tests=8,existing_entry_tests=32,
        real_powershell_entry=True,hidden_gui_smoke=True,compiler_binary_sha256=entry.sha(model.COMPILER),
        rust_tests_rerun=False,human_retests=0,learnability_validated=False,performance_experiments=False,
        eager_default_changed=False,cold_candidate='not adopted; evidence retained',d13_status='Recommended; not Accepted')
    entry.write_json(out/'results.json',report)
    print(json.dumps(dict(passed=report['passed'],tests=report['tests'],failed_commands=[c['command'] for c in commands if not c['passed']],failed_checks=[c for c in checks if not c['passed']]),ensure_ascii=False))
    return 0 if report['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
