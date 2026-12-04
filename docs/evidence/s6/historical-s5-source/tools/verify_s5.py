"""Review the existing unified entry; preserve every batch, without benchmarks."""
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
import playground_model as model

ROOT=Path(__file__).resolve().parents[1]
INPUTS=['tools/playground_model.py','tools/playground.py','tests/test_playground_review.py',
        'tests/test_playground_response.py',
        'tests/test_playground.py','tests/test_playground_native.py','tests/test_native_subset.py',
        'tools/verify_s5.py','experiments/native-core/v2/emit_c.py','experiments/native-core/v2/runtime.h']


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id',required=True)
    parser.add_argument('--baseline',action='store_true',help='record the new review regressions before repairs; failure is retained, not reclassified as success')
    args=parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',args.run_id):parser.error('one ASCII batch name required')
    out=ROOT/'docs/evidence/s5'/args.run_id;work=ROOT/'target/s5'/args.run_id
    if out.exists() or work.exists():parser.error('batch already exists; refusing to overwrite evidence or work products')
    out.mkdir(parents=True,exist_ok=False);work.mkdir(parents=True,exist_ok=False)
    manifest={name:sha(ROOT/name) for name in INPUTS}
    for name in INPUTS:
        target=out/'inputs'/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/name,target)
    commands=[]
    env=os.environ.copy();env.update(ENTRY_REVIEW_WORK=str(work/'new-tests'),ENTRY_REVIEW_LOGS=str(out/'review-cases'),S4_NATIVE_LOGS=str(work/'existing-native'))
    suites=[('entry-review','test_playground_review.py')]
    if not args.baseline:suites += [('response-diagnostics','test_playground_response.py'),('existing-playground','test_playground.py'),('existing-native-entry','test_playground_native.py'),('existing-native-rejection','test_native_subset.py')]
    for name,pattern in suites:
        r=run([sys.executable,'-m','unittest','discover','-s','tests','-p',pattern,'-v'],ROOT,120,env)
        item=save_record(out,name,r);item['passed']=r['exit_code']==0 and not r['timed_out']
        found=re.search(r'Ran (\d+) tests?',r['stderr']);item['tests']=int(found[1]) if found else 0
        commands.append(item)
    if not args.baseline:
        r=run([sys.executable,'tools/playground.py','--smoke-test'],ROOT,90,env)
        item=save_record(out,'existing-hidden-smoke',r);item['passed']=r['exit_code']==0 and not r['timed_out'];commands.append(item)
    # Keep the existing native tests' exact IR/C/build/runtime logs, not executables.
    for path in sorted((work/'existing-native').rglob('*')) if (work/'existing-native').exists() else []:
        if path.is_file() and path.suffix.lower() in ('.cclng','.ccl','.ccir','.c','.log'):
            target=out/'existing-native-cases'/path.relative_to(work/'existing-native')
            target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(path,target)
    checks=[]
    def check(name,passed,details=None):checks.append(dict(name=name,passed=bool(passed),details=details))
    history=json.loads((ROOT/'docs/evidence/s5/historical-evidence-manifest.json').read_text('utf-8'))
    changed=[n for n,h in history['files'].items() if not (ROOT/n).is_file() or sha(ROOT/n)!=h]
    check('all-previously-published-evidence-unchanged',not changed,dict(files=len(history['files']),changed=changed))
    s4=json.loads((ROOT/'docs/evidence/s4/verification/final-01/results.json').read_text('utf-8'))
    changed=[n for n,h in s4['carried_product_manifest'].items() if sha(ROOT/n)!=h]
    check('rust-core-examples-and-native-runtime-unchanged',not changed,dict(files=len(s4['carried_product_manifest']),changed=changed,rust_tests_rerun=False))
    check('native-lowerer-unchanged-from-S4',sha(ROOT/'experiments/native-core/v2/emit_c.py')==s4['source_manifest']['experiments/native-core/v2/emit_c.py'])
    check('eager-default-unchanged',inspect.signature(model.native_emitter().lower).parameters['span_strategy'].default=='eager')
    check('tested-functional-inputs-unchanged',all(sha(ROOT/n)==h for n,h in manifest.items()))
    report=dict(passed=all(c['passed'] for c in commands+checks),baseline=args.baseline,
        scope='Unified entry consistency and related repairs; no compiler semantics or performance changes',commands=commands,checks=checks,
        source_manifest=manifest,compiler_binary_sha256=sha(model.COMPILER),
        total_tests=sum(c.get('tests',0) for c in commands),hidden_gui_smoke=not args.baseline,
        human_retests=0,learnability_validated=False,performance_experiments=False,long_benchmarks_rerun=False,
        eager_default_changed=False,cold_candidate='not adopted; S3 evidence and unresolved causes retained',d13_status='Recommended; not Accepted')
    (out/'results.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(passed=report['passed'],baseline=args.baseline,tests=report['total_tests'],failed_commands=[c['command'] for c in commands if not c['passed']],failed_checks=[c for c in checks if not c['passed']]),ensure_ascii=False))
    return 0 if report['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
