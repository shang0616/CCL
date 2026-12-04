"""Reuse the accepted pinned Rust frontend and finite Core IR -> C -> GCC path."""
from pathlib import Path
import hashlib
import json
import sys
import time

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'tools'))
import playground_model as model
from probe_support import run,save_record


def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_json(path,value):
    with Path(path).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,ensure_ascii=False,indent=2);f.write('\n')


class Executor:
    def __init__(self,out,work,compiler):
        self.out,self.work,self.compiler=Path(out),Path(work),Path(compiler)
        self.source=self.out/'agent.cclng'
        self.source.write_bytes((ROOT/'examples/active-observation/agent.cclng').read_bytes())
        self.identity=dict(source_sha256=digest(self.source),compiler_sha256=digest(self.compiler))
        emitted=self._invoke(self.out,'emit-ir',[self.compiler,'emit-ir',self.source,'--no-project'],30)
        if emitted['exit_code'] or emitted['timed_out']:raise RuntimeError('CCL front end failed')
        program=json.loads(emitted['stdout']);(self.out/'agent.ccir').write_bytes(emitted['stdout'].encode())
        emitter=model.native_emitter();cpath=self.out/'agent.c'
        cpath.write_bytes(emitter.lower(program).encode())
        self.exe=self.work/'agent.exe'
        flags=emitter.flags_for(program)
        built=self._invoke(self.out,'gcc',['gcc',*flags,'-I',ROOT/'experiments/native-core/v2',cpath,'-o',self.exe,'-lm'],60)
        if built['exit_code'] or built['timed_out']:raise RuntimeError('GCC failed')
        self.identity['native_sha256']=digest(self.exe)
        self.compilation=dict(emit_ms=emitted['wall_ms'],gcc_ms=built['wall_ms'],binary_bytes=self.exe.stat().st_size,
            identity=self.identity,flags=flags,span_strategy='eager',manual_ir=False,full_backend=False,
            function_sizes=[dict(name=f['display'],registers=len(f['registers']),slots=len(f['slots']),blocks=len(f['blocks'])) for f in program['functions']])
        write_json(self.out/'compilation.json',self.compilation)

    def artifact_record(self):
        return dict(source=str(self.source),compiler=str(self.compiler),native=str(self.exe),identity=self.identity,compilation=self.compilation)

    @classmethod
    def from_record(cls,record,out):
        self=cls.__new__(cls)
        self.source=Path(record['source']);self.compiler=Path(record['compiler']);self.exe=Path(record['native'])
        self.identity=record['identity'];self.compilation=record['compilation'];self.out=Path(out)
        for path,key in [(self.source,'source_sha256'),(self.compiler,'compiler_sha256'),(self.exe,'native_sha256')]:
            if digest(path)!=self.identity[key]:raise RuntimeError('frozen artifact absent or changed; no rebuild fallback')
        write_json(self.out/'reused-artifact-record.json',record)
        return self

    def _invoke(self,out,name,command,timeout):
        r=run(command,ROOT,timeout);meta=save_record(out,name,r)
        write_json(Path(out)/(name+'.command.json'),meta)
        return r

    def execute(self,mode,input_path,folder,remaining,config,flags=()):
        if digest(self.source)!=self.identity['source_sha256'] or digest(self.compiler)!=self.identity['compiler_sha256'] or digest(self.exe)!=self.identity['native_sha256']:
            raise RuntimeError('fixed artifact identity changed')
        args=['--input',input_path,'--steps',str(remaining),'--quota-bytes',str(config['quota_bytes']),
            '--output-bytes',str(config['output_bytes']),'--depth',str(config['depth']),*flags]
        command=[self.compiler,'run',self.source,'--no-project','--json',*args] if mode=='interpret' else [self.exe,*args]
        r=self._invoke(folder,mode,command,config['process_timeout_seconds'])
        result={k:v for k,v in r.items() if k not in ('stdout','stderr')}
        try:result['payload']=json.loads(r['stdout'])
        except (ValueError,UnicodeError):result['payload']=None
        return result
