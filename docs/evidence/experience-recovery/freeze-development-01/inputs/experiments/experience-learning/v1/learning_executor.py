"""Existing fixed frontend/native path, for the new application source only."""
from pathlib import Path
import json
import sys
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'experiments/active-observation/v1'))
from executor import Executor,digest,write_json
import playground_model as model

class LearningExecutor(Executor):
    def __init__(self,out,work,compiler):
        self.out,self.work,self.compiler=Path(out),Path(work),Path(compiler)
        self.source=self.out/'learner.cclng'
        self.source.write_bytes((ROOT/'examples/experience-learning/learner.cclng').read_bytes())
        self.identity=dict(source_sha256=digest(self.source),compiler_sha256=digest(self.compiler))
        emitted=self._invoke(self.out,'emit-ir',[self.compiler,'emit-ir',self.source,'--no-project'],30)
        if emitted['exit_code'] or emitted['timed_out']:raise RuntimeError('learner front end failed')
        program=json.loads(emitted['stdout']);(self.out/'learner.ccir').write_bytes(emitted['stdout'].encode())
        emitter=model.native_emitter();cpath=self.out/'learner.c';cpath.write_bytes(emitter.lower(program).encode())
        self.exe=self.work/'learner.exe';flags=emitter.flags_for(program)
        built=self._invoke(self.out,'gcc',['gcc',*flags,'-I',ROOT/'experiments/native-core/v2',cpath,'-o',self.exe,'-lm'],60)
        if built['exit_code'] or built['timed_out']:raise RuntimeError('learner GCC failed')
        self.identity['native_sha256']=digest(self.exe)
        self.compilation=dict(emit_ms=emitted['wall_ms'],gcc_ms=built['wall_ms'],binary_bytes=self.exe.stat().st_size,
            identity=self.identity,flags=flags,span_strategy='eager',manual_ir=False,full_backend=False,
            function_sizes=[dict(name=f['display'],registers=len(f['registers'])) for f in program['functions']])
        write_json(self.out/'compilation.json',self.compilation)
