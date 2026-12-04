"""Actual CCL executions, then independent evaluation. No host event execution."""
from pathlib import Path
import hashlib
import importlib.util
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools'))
from probe_support import run, save_record
from native_functions_probe import equal
import playground_model as model


def load(name):
    spec = importlib.util.spec_from_file_location('evidence_mini_' + name, Path(__file__).with_name(name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_json(path, value):
    with Path(path).open('x', encoding='utf-8', newline='\n') as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write('\n')


def encode(values):
    return (''.join(str(value) + '\n' for value in values)).encode('utf-8')


class Runner:
    def __init__(self, out, work, compiler):
        self.out, self.work, self.compiler = Path(out), Path(work), Path(compiler)
        self.reference = load('reference')
        self.source = self.out / 'program.cclng'
        self.source.write_bytes((ROOT / 'examples/evidence-mini/evidence.cclng').read_bytes())
        self.commands = []
        emitted = self.invoke(self.out, 'emit-ir', [self.compiler, 'emit-ir', self.source, '--no-project'])
        if emitted['exit_code'] or emitted['timed_out']:
            raise RuntimeError('front end failed; retained emit-ir logs')
        program = json.loads(emitted['stdout'])
        (self.out / 'program.ccir').write_bytes(emitted['stdout'].encode('utf-8'))
        emitter = model.native_emitter()
        self.generated = self.out / 'program.c'
        self.generated.write_bytes(emitter.lower(program).encode('utf-8'))
        self.exe = self.work / 'program.exe'
        built = self.invoke(self.out, 'gcc', ['gcc', *emitter.flags_for(program), '-I', ROOT / 'experiments/native-core/v2',
            self.generated, '-o', self.exe, '-lm'], 60)
        if built['exit_code'] or built['timed_out']:
            raise RuntimeError('GCC failed; retained source and logs')
        self.compilation = dict(emit_ms=emitted['wall_ms'], gcc_ms=built['wall_ms'],
            binary_bytes=self.exe.stat().st_size, binary_sha256=hashlib.sha256(self.exe.read_bytes()).hexdigest(),
            functions=[dict(name=f['display'], registers=len(f['registers']), slots=len(f['slots']), blocks=len(f['blocks'])) for f in program['functions']],
            flags=emitter.flags_for(program), span_strategy='eager', manual_ir=False, full_native_backend=False)
        write_json(self.out / 'compilation.json', self.compilation)

    def invoke(self, out, name, command, timeout=30):
        result = run(command, ROOT, timeout)
        row = save_record(out, name, result)
        self.commands.append(row)
        return result

    def case(self, case, section='directed', flags=(), expected_fault=None):
        folder = self.out / section / case['name']
        folder.mkdir(parents=True, exist_ok=False)
        path = folder / '输入 事件.txt'
        path.write_bytes(case.get('raw', encode(case.get('values', []))))
        write_json(folder / 'case.json', {k:v for k,v in case.items() if k != 'raw'})
        budget = ['--steps', '20000000'] if '--steps' not in flags else []
        r = self.invoke(folder, 'interpret', [self.compiler, 'run', self.source, '--no-project', '--input', path, '--json', *budget, *flags])
        n = self.invoke(folder, 'native', [self.exe, '--input', path, *budget, *flags])
        result = dict(name=case['name'], section=section, input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            flags=[*budget, *flags], expected_fault=expected_fault,
            interpret={k:v for k,v in r.items() if k not in ('stdout','stderr')},
            native={k:v for k,v in n.items() if k not in ('stdout','stderr')})
        try:
            rr, nn = json.loads(r['stdout']), json.loads(n['stdout'])
            checks = equal(nn, rr, n['exit_code'], r['exit_code'])
            checks['input_location'] = (nn.get('fault') or {}).get('input') == (rr.get('fault') or {}).get('input')
            checks['no_external_timeout'] = not r['timed_out'] and not n['timed_out']
            checks['intended_fault'] = (rr.get('fault') or {}).get('code') == expected_fault
            if expected_fault is None:
                result['evaluation_ns'] = {}
                for mode, payload in [('interpret', rr), ('native', nn)]:
                    start = time.perf_counter_ns()
                    result[mode + '_grade'] = self.reference.grade(case['values'], payload)
                    result['evaluation_ns'][mode] = time.perf_counter_ns() - start
                checks['independent_evaluation'] = result['interpret_grade']['passed'] and result['native_grade']['passed']
                expectations = self.reference.expected(case['values'])
                if case.get('manual_states') is not None:
                    checks['manual_states'] = case['manual_states'] == [x['payload'][5] for x in expectations if x['kind'] == 200]
                if case.get('manual_reasons') is not None:
                    checks['manual_reasons'] = case['manual_reasons'] == [x['payload'][6] for x in expectations if x['kind'] == 300]
                if case.get('manual_protocol') is not None:
                    checks['manual_protocol'] = expectations[-1]['kind'] == 900 and expectations[-1]['payload'][0] == case['manual_protocol']
            else:
                checks['fault_exit'] = r['exit_code'] == n['exit_code'] == 1
                result['semantic_grade'] = 'not an unknown answer; expected controlled runtime failure'
            result.update(checks=checks, passed=all(checks.values()),
                interpret_stats=rr.get('stats'), native_stats=nn.get('stats'),
                native_runtime_ns=nn.get('kernel_ns'), fault=rr.get('fault'))
        except (ValueError, KeyError, TypeError) as error:
            result.update(passed=False, error=str(error))
        write_json(folder / 'assessment.json', result)
        return result
