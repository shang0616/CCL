"""Record current S0 improvements; preserve historical S0/D13 data and failed runs."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import time
from probe_support import run,save_record

ROOT=Path(__file__).resolve().parents[1]
if (ROOT/'docs/evidence/s1/verification.json').exists():
    raise SystemExit('S1 evidence is frozen at ac59ac5. Use tools/verify_s2.py for a new immutable batch; do not overwrite S1 history.')
P=argparse.ArgumentParser();P.add_argument('--run-id',default=time.strftime('%Y%m%d-%H%M%S'));args=P.parse_args()
if Path(args.run_id).name!=args.run_id:raise SystemExit('invalid run-id')
OUT=ROOT/'docs/evidence/s1/verification'/args.run_id;OUT.mkdir(parents=True,exist_ok=False)
WORK=ROOT/'target/verification-s1'/args.run_id;WORK.mkdir(parents=True,exist_ok=True)
ENV=dict(os.environ,RUSTUP_HOME=str(ROOT/'.tools/rustup'),CARGO_HOME=str(ROOT/'.tools/cargo'))
ENV['PATH']=str(ROOT/'.tools/cargo/bin')+os.pathsep+ENV['PATH']
CARGO=ROOT/'.tools/cargo/bin/cargo.exe'
EXE=ROOT/'target/debug/ccl.exe'
commands=[];assertions=[]


def sources():
    paths=[]
    for folder,patterns in [('compiler',['*.rs']),('runtime',['*.rs']),('tests',['*.rs','*.py']),('examples',['*.ccl','*.cclng','*.toml'])]:
        for pattern in patterns:paths+=list((ROOT/folder).rglob(pattern))
    paths += [ROOT/p for p in ['Cargo.toml','Cargo.lock','rust-toolchain.toml','.cargo/config.toml','locales/registry.json','tools/cargo.ps1','tools/ccl.ps1','tools/learnability_session.py']]
    return {str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(set(paths))}


manifest=sources()
def record(name,cmd,expected=0,timeout=120):
    print('CHECK',name,flush=True)
    r=run(cmd,ROOT,timeout,ENV);meta=save_record(OUT,name,r);meta.update(name=name,expected_exit=expected,passed=r['exit_code']==expected and not r['timed_out']);commands.append(meta)
    if not meta['passed']:print(r['stdout'][-1500:],r['stderr'][-1500:],flush=True)
    return r
def require(name,condition,detail=None):assertions.append(dict(name=name,passed=bool(condition),detail=detail))

record('rust-version',[ROOT/'.tools/cargo/bin/rustc.exe','-vV'])
record('format',[CARGO,'fmt','--all','--check'])
for configuration,flags in [('debug',[]),('release',['--release'])]:
    record('build-'+configuration,[CARGO,'build','--locked',*flags])
    result=record('tests-'+configuration,[CARGO,'test','--locked',*flags])
    require('original49-'+configuration,'49 passed; 0 failed' in result['stdout'])
    require('file9-'+configuration,'9 passed; 0 failed' in result['stdout'])
    require('depth4-'+configuration,'4 passed; 0 failed' in result['stdout'])
    require('guidance3-'+configuration,'3 passed; 0 failed' in result['stdout'])
    record('robustness-'+configuration,['python','tools/robustness_probe.py','--phase','after','--configuration',configuration,'--binary',ROOT/f'target/{configuration}/ccl.exe'])
record('study-harness-tests',['python','-m','unittest','discover','-s','tests','-p','test_study_criteria.py','-v'])
metadata=record('dependency-metadata',[CARGO,'metadata','--locked','--format-version','1'])
packages=json.loads(metadata['stdout'])['packages']
(OUT/'dependencies.json').write_text(json.dumps(dict(scope='locked license/version metadata, no vulnerability scan claim',packages=[{k:p.get(k) for k in ['name','version','license','source']} for p in packages]),indent=2)+'\n',encoding='utf-8')
record('dependency-tree',[CARGO,'tree','--locked'])
projections=[]
for tag,file in [('en','statistics.cclng'),('zh-CN','统计.cclng')]:
    path=ROOT/'examples/d13'/file
    record('new-check-'+tag,[EXE,'check',path,'--json'])
    r=record('new-run-'+tag,[EXE,'run',path,'--json']);o=json.loads(r['stdout'])
    require('new-output-'+tag,o['output']==['5050','2550','100'] and not o['fault'])
    r=record('new-canonical-'+tag,[EXE,'emit-ir',path,'--canonical']);projections.append(json.loads(r['stdout']))
    ir=OUT/(tag+'.ccir')
    record('new-export-'+tag,[EXE,'emit-ir',path,'--output',ir,'--json'])
    record('new-check-ir-'+tag,[EXE,'check-ir',ir,'--json'])
    record('new-reject-ir-run-'+tag,[EXE,'run',ir,'--json'],1)
    record('new-reject-source-check-ir-'+tag,[EXE,'check-ir',path,'--json'],1)
require('new-bilingual-canonical',projections[0]==projections[1])
for locale in ['en','zh-CN']:
    r=record('historical-source-'+locale,[EXE,'run',ROOT/f'examples/{locale}/statistics.ccl','--locale',locale,'--json'])
    require('legacy-output-'+locale,json.loads(r['stdout'])['output']==['5050','2550','100'])
record('powershell-unicode',['powershell','-NoProfile','-File',ROOT/'tools/ccl.ps1','run',ROOT/'examples/d13/统计.cclng','--json'])
for name,text in [('user-function','#!ccl locale=en\nfn value() -> I64:\n    return 1\nfn main():\n    print(value())\n'),('float-output','#!ccl locale=en\nfn main():\n    print(1.0)\n'),('text-output','#!ccl locale=en\nfn main():\n    print("not native C syntax")\n')]:
    path=WORK/(name+'.cclng');path.write_text(text,encoding='utf-8');out=WORK/(name+'.c')
    record('native-unsupported-'+name,['python','experiments/native-core/v1/emit_c.py',path,'--compiler',EXE,'--output',out],1)
    require('unsupported-no-output-'+name,not out.exists())
require('tested-inputs-unchanged',sources()==manifest)
report=dict(client_date='2026-12-04',passed=all(r['passed'] for r in commands) and all(a['passed'] for a in assertions),
    commands=commands,assertions=assertions,rust_integration_tests_per_configuration=65,python_study_regressions=3,
    configurations=['debug','release'],human_participants=1,learnability_validated=False,
    source_manifest=manifest,compiler_binary_sha256={c:hashlib.sha256((ROOT/f'target/{c}/ccl.exe').read_bytes()).hexdigest() for c in ['debug','release']},
    evidence_directory=str(OUT.relative_to(ROOT)).replace('\\','/'),
    scope='current compiler/files/depth/guidance checks; native performance and actual human session have separate versioned evidence',
    limitations=['D13 not Accepted','no full native backend or GPU/cognitive runtime','one assisted participant is not mastery evidence','finite robustness cases are not a universal proof'])
(OUT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(ROOT/'docs/evidence/s1/verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(ROOT/'docs/evidence/s1/source-manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(passed=report['passed'],commands=len(commands),assertions=len(assertions),failed_commands=[r['name'] for r in commands if not r['passed']],failed_assertions=[a['name'] for a in assertions if not a['passed']]),ensure_ascii=False))
raise SystemExit(0 if report['passed'] else 1)
