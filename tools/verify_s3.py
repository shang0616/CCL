"""S3 analysis tests and unchanged-product evidence; never replace a prior run."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import subprocess
from probe_support import run,save_record

ROOT=Path(__file__).resolve().parents[1]


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-id',required=True);args=p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',args.run_id):p.error('one ASCII name required')
    out=ROOT/'docs/evidence/s3/verification'/args.run_id;out.mkdir(parents=True,exist_ok=False)
    work=ROOT/'target/span-analysis/verification'/args.run_id;work.mkdir(parents=True,exist_ok=False)
    old=json.loads((ROOT/'docs/evidence/s2/verification/final-04/report.json').read_text('utf-8'))
    product={p:h for p,h in old['source_manifest'].items() if not p.startswith('tools/') or p in ['tools/ccl.ps1','tools/cargo.ps1','tools/playground.py','tools/playground_model.py','tools/playground.ps1','tools/learnability_gui.py','tools/learnability_session.py']}
    analysis=['tools/span_analysis.py','tools/span_machine.py','tools/verify_s3.py','tests/test_span_analysis.py','experiments/span-analysis/v1/sample_child.c','experiments/span-analysis/v1/batch_driver.c']
    manifest={**product,**{p:sha(ROOT/p) for p in analysis}};commands=[];assertions=[]
    def require(name,value,details=None):assertions.append(dict(name=name,passed=bool(value),details=details))
    require('product-and-existing-tests-byte-identical',all(sha(ROOT/p)==h for p,h in product.items()),dict(files=len(product),rust_tests_not_rerun='65 per Debug/Release from unchanged S2 source snapshot'))
    require('current-compiler-image-identical',all(sha(ROOT/f'target/{c}/ccl.exe')==old['compiler_binary_sha256'][c] for c in ['debug','release']))
    env=dict(os.environ,S3_TEST_WORK=str(work),S3_TEST_LOGS=str(out/'fixture-logs'))
    for name,cmd in [('python-tests',['python','-m','unittest','discover','-s','tests','-p','test_*.py','-v']),('wpr-final-status',['wpr','-status'])]:
        r=run(cmd,ROOT,60,env);meta=save_record(out,name,r);meta.update(passed=r['exit_code']==0 and not r['timed_out']);commands.append(meta);print(name,r['exit_code'],r['stdout'][-500:],r['stderr'][-1200:])
        if name=='python-tests':
            require('all24-python-tests-really-executed','Ran 24 tests' in r['stderr'] and 'skipped' not in r['stderr'] and r['exit_code']==0)
    require('identical-mfr-source-to-S2',sha(ROOT/'docs/evidence/s3/assembly-01/mfr.cclng')==sha(ROOT/'docs/evidence/s2/performance/span-ab-01/mfr-100000.cclng'))
    batches=['assembly-01','batch-01','sampling-01','sampling-batch-01','sampling-lowrate-01','analysis-final-single','analysis-final-batch','analysis-final-lowrate']
    for name in batches:
        data=json.loads((ROOT/f'docs/evidence/s3/{name}/results.json').read_text('utf-8'));require(name,data['passed'])
        errors=[p for p,h in data['source_manifest'].items() if sha(ROOT/f'docs/evidence/s3/{name}/inputs'/p)!=h]
        require(name+'-frozen-producer-hashes',not errors,errors)
    history=json.loads((ROOT/'docs/evidence/s3/historical-evidence-manifest.json').read_text('utf-8'))
    errors=[p for p,h in history['files'].items() if sha(ROOT/p)!=h]
    require('all9136-prior-evidence-files-retained',not errors,dict(files=len(history['files']),changed=errors))
    require('current-tested-inputs-unchanged',all(sha(ROOT/p)==h for p,h in manifest.items()))
    report=dict(passed=all(x['passed'] for x in commands+assertions),client_date='2026-12-04',source_manifest=manifest,commands=commands,assertions=assertions,
        product_changed=False,eager_default_changed=False,checks_removed=False,python_tests=24,rust_tests_rerun=False,
        carried_rust_evidence='docs/evidence/s2/verification/final-04/report.json; byte-matched product and original tests',
        no_new_llvm_gpu_engineering=True,human_retests=0,scope='S3 single span-strategy analysis; governance tools are separately executed and recorded')
    (out/'results.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(dict(passed=report['passed'],failures=[x for x in commands+assertions if not x['passed']]),ensure_ascii=False))
    return 0 if report['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
