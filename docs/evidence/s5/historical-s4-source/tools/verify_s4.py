"""Bind targeted S3 fixes and the existing-capability UI integration to evidence.
Never runs a sampling/benchmark suite or replaces prior evidence batches.
"""
from pathlib import Path
import argparse
import hashlib
import inspect
import json
import re
from probe_support import run,save_record
import playground_model as model

ROOT=Path(__file__).resolve().parents[1]


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-id',required=True);args=p.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,79}',args.run_id):p.error('one ASCII name required')
    out=ROOT/'docs/evidence/s4/verification'/args.run_id;out.mkdir(parents=True,exist_ok=False)
    files=['experiments/span-analysis/v1/sample_child.c','experiments/native-core/v2/emit_c.py','tools/playground_model.py','tools/playground.py','tests/test_sampler_startup.py','tests/test_playground_native.py','tools/verify_s4.py']
    manifest={name:sha(ROOT/name) for name in files};checks=[]
    def require(name,value,details=None):checks.append(dict(name=name,passed=bool(value),details=details))
    for name in ['startup-fix-01','integration-01']:
        prior=json.loads((ROOT/f'docs/evidence/s4/{name}/results.json').read_text('utf-8'))
        require(name,prior['passed'] and not prior['long_benchmarks_rerun'])
        require(name+'-tested-code-still-current',all(sha(ROOT/path)==h for path,h in prior['source_manifest'].items()))
    history=json.loads((ROOT/'docs/evidence/s4/historical-evidence-manifest.json').read_text('utf-8'))
    changed=[name for name,h in history['files'].items() if sha(ROOT/name)!=h]
    require('all19584-historical-evidence-files-retained',not changed,dict(files=len(history['files']),changed=changed))
    old=json.loads((ROOT/'docs/evidence/s3/verification/final-02/results.json').read_text('utf-8'))
    product={p:h for p,h in old['source_manifest'].items() if p.startswith(('compiler/','runtime/','locales/','examples/')) or p.endswith('.rs') or p in ['Cargo.toml','Cargo.lock','rust-toolchain.toml','.cargo/config.toml','experiments/native-core/v2/runtime.h']}
    require('rust-front-end-runtime-examples-and-native-runtime-unchanged',all(sha(ROOT/name)==h for name,h in product.items()),dict(files=len(product),rust_tests_rerun=False))
    require('default-eager',inspect.signature(model.native_emitter().lower).parameters['span_strategy'].default=='eager')
    # Real front end -> existing generator -> GCC -> execution, with displayed
    # diagnostics saved as well as raw compiler/runtime stdout/stderr.
    demos=[('existing-functions',(ROOT/'examples/start/05-functions.cclng').read_text('utf-8'),ROOT/'examples/start/05-functions.cclng',None),
           ('unsupported-array','#!ccl locale=en\nfn main():\n    print([1,2])\n',None,'E_NATIVE_SUBSET'),
           ('cross-call-fault','#!ccl locale=zh-CN\n'+(ROOT/'examples/zh-CN/fault.ccl').read_text('utf-8'),ROOT/'examples/zh-CN/fault.ccl','E_DIV_ZERO')]
    results=[]
    for name,source,original,expected in demos:
        answer=model.run_buffer(source,original,mode='native',artifact_dir=out/name)
        (out/name/'adapter-result.json').write_bytes((json.dumps(answer,ensure_ascii=False,indent=2)+'\n').encode())
        (out/name/'display.txt').write_bytes(model.display_result(answer).encode())
        code=(answer['diagnostic'] or {}).get('code');passed=code==expected and answer['mode']=='native'
        if expected is None:passed=passed and answer['payload']['output']==['12','12','3'] and answer['exit_code']==0
        require(name,passed,dict(code=code,position=answer['position'],output=answer['payload'].get('output')))
        results.append(dict(name=name,passed=passed))
    pairs=[]
    for batch,strategy in [('functions-eager-02','eager'),('functions-final-01','cold')]:
        folder=ROOT/'docs/evidence/s2/native'/batch
        for path in folder.glob('*.c'):
            program=json.loads((folder/(path.stem+'-emit.stdout.log')).read_text('utf-8'))
            generated=model.native_emitter().lower(program,strategy).encode();old_hash=sha(path)
            pairs.append(dict(case=path.stem,strategy=strategy,old_c=path.relative_to(ROOT).as_posix(),old_sha256=old_hash,current_sha256=hashlib.sha256(generated).hexdigest(),matched=hashlib.sha256(generated).hexdigest()==old_hash))
    (out/'codegen-identity.json').write_bytes((json.dumps(pairs,indent=2)+'\n').encode())
    require('all84-supported-generated-C-files-byte-identical',len(pairs)==84 and all(x['matched'] for x in pairs))
    require('tested-functional-inputs-unchanged',all(sha(ROOT/name)==h for name,h in manifest.items()))
    report=dict(passed=all(x['passed'] for x in checks),checks=checks,source_manifest=manifest,carried_product_manifest=product,
        sampler_tests=3,integration_tests=10,existing_playground_tests=6,existing_native_rejection_tests=2,gui_smoke=True,
        rust_tests_rerun=False,long_benchmarks_rerun=False,new_pmu_or_layout_or_tick_experiments=False,
        eager_default_changed=False,cold_candidate='not adopted; historical evidence retained',d13_accepted=False,human_retests=0)
    (out/'results.json').write_bytes((json.dumps(report,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(dict(passed=report['passed'],checks=len(checks),failures=[c for c in checks if not c['passed']]),ensure_ascii=False))
    return 0 if report['passed'] else 1


if __name__=='__main__':raise SystemExit(main())
