"""Assembly and out-of-process sampling of the existing S0 span strategies.

No compiler/runtime changes. Batches refuse replacement, including failed ones.
"""
from pathlib import Path
import argparse
from datetime import datetime, timezone
import hashlib
import json
import re
import struct
import subprocess
from probe_support import run, save_record
from native_functions_probe import ROOT, FLAGS, load_emitter, equal
from mfr_workload import source_text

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


def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    a=sub.add_parser('prepare');a.add_argument('--run-id',required=True);a.add_argument('--size',type=int,default=100000)
    args=p.parse_args()
    if args.command=='prepare':return prepare(args)


if __name__=='__main__':raise SystemExit(main())
