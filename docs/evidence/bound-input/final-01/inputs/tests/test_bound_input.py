"""Real Rust/C-runtime input parity and existing window integration; no user study."""
from pathlib import Path
import hashlib
import inspect
import json
import os
import sys
import time
import tkinter as tk
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import playground
import playground_model as model
from native_functions_probe import equal
from probe_support import run, save_record

READ = '#!ccl locale=en\nfn main():\n    let data = read_ints()\n    print(sum(data))\n    print(len(data))\n'
REPEAT = '#!ccl locale=en\nfn main():\n    var a = read_ints()\n    let b = read_ints()\n    set(mut a, 0, 99)\n    print(sum(b))\n    print(sum(a))\n'
LOADER = '#!ccl locale=en\nfn load() -> Array<I64>:\n    let local = [9]\n    return read_ints()\nfn main():\n    let prior = [8]\n    let data = load()\n    print(sum(data))\n'


class BoundInputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.logs = Path(os.environ.get('BOUND_INPUT_LOGS', model.ROOT / 'target' / ('input-tests-' + str(time.time_ns()))))
        cls.logs.mkdir(parents=True, exist_ok=False)
        cls.work = model.ROOT / 'target/bound-input-tests' / hashlib.sha256(str(cls.logs.resolve()).encode()).hexdigest()[:20]
        cls.work.mkdir(parents=True, exist_ok=False)
        cls.compiler = Path(os.environ.get('BOUND_INPUT_COMPILER', model.COMPILER))
        cls.emitter = model.native_emitter()
        cls.records = []
        cls.programs = {}
        sources = dict(read=READ, repeat=REPEAT, loader=LOADER,
            statistics=(model.ROOT / 'examples/bound-input/statistics-zh.cclng').read_text('utf-8'),
            english=(model.ROOT / 'examples/bound-input/statistics-en.cclng').read_text('utf-8'))
        for name, source in sources.items():
            folder = cls.logs / name
            folder.mkdir()
            path = folder / 'program.cclng'
            path.write_bytes(source.encode('utf-8'))
            emitted = run([cls.compiler, 'emit-ir', path, '--no-project'], model.ROOT, 20)
            save_record(folder, 'emit', emitted)
            if emitted['exit_code'] or emitted['timed_out']:
                raise AssertionError(emitted)
            program = json.loads(emitted['stdout'])
            (folder / 'program.ccir').write_bytes(emitted['stdout'].encode('utf-8'))
            cpath = folder / 'program.c'
            cpath.write_bytes(cls.emitter.lower(program).encode('utf-8'))
            exe = cls.work / (name + '.exe')
            built = run(['gcc', *cls.emitter.flags_for(program), '-I', model.ROOT / 'experiments/native-core/v2', cpath, '-o', exe, '-lm'], model.ROOT, 60)
            save_record(folder, 'build', built)
            if built['exit_code'] or built['timed_out']:
                raise AssertionError(built)
            cls.programs[name] = (path, exe)

    def pair(self, name, data=None, *, program='statistics', flags=(), expected=None, fault=None, line=None, path=None, prior_allocations=0):
        folder = self.logs / name
        folder.mkdir(exist_ok=False)
        if data is not None:
            path = folder / '中文 整数数据.txt'
            path.write_bytes(data)
        arguments = (['--input', str(path.resolve())] if path is not None else []) + list(flags)
        source, exe = self.programs[program]
        native = run([exe, *arguments], model.ROOT, 20)
        reference = run([self.compiler, 'run', source, '--no-project', '--json', *arguments], model.ROOT, 20)
        record = dict(name=name, program=program, flags=arguments,
            native=save_record(folder, 'native', native), reference=save_record(folder, 'reference', reference),
            input_sha256=hashlib.sha256(path.read_bytes()).hexdigest() if path and path.is_file() else None)
        self.records.append(record)
        try:
            self.assertFalse(native['timed_out'] or reference['timed_out'])
            n, r = json.loads(native['stdout']), json.loads(reference['stdout'])
            checks = equal(n, r, native['exit_code'], reference['exit_code'])
            checks['input_location'] = (n.get('fault') or {}).get('input') == (r.get('fault') or {}).get('input')
            record['checks'] = checks
            self.assertTrue(all(checks.values()), checks)
            self.assertEqual((r.get('fault') or {}).get('code'), fault)
            if expected is not None:
                self.assertEqual(r['output'], expected)
            if fault and fault.startswith('E_INPUT'):
                self.assertEqual(r['fault']['input']['line'], line)
                self.assertEqual(r['fault']['input']['file'], str(path.resolve()) if path else None)
                text = source.read_text('utf-8')
                call = '读取整数输入()' if program == 'statistics' else 'read_ints()'
                self.assertEqual(r['fault']['span']['start'], len(text[:text.index(call)].encode('utf-8')))
                self.assertEqual(r['stats']['allocation_attempts'], prior_allocations)
                self.assertEqual(r['output'], [])
            record['passed'] = True
            return r
        except Exception as error:
            record.update(passed=False, error=str(error))
            raise
        finally:
            (self.logs / 'pairs.json').write_bytes((json.dumps(self.records, ensure_ascii=False, indent=2) + '\n').encode('utf-8'))

    def test_bilingual_statistics_and_change_only_data(self):
        first = b'-5\n10\n10\n11\n20\n-2\n'
        for program in ('statistics', 'english'):
            self.pair('normal-' + program, first, program=program, expected=['6', '44', '-5', '20', '2'])
        self.pair('other-data', b'-3\n-3\n0\n12\n', expected=['4', '6', '-3', '12', '1'])
        self.pair('all-equal-threshold', b'10\n10', expected=['2', '20', '10', '10', '0'])
        self.pair('single-negative', b'-12', expected=['1', '-12', '-12', '-12', '0'])

    def test_encoding_newlines_signs_and_boundaries(self):
        self.pair('bom-crlf', b'\xef\xbb\xbf \t-5\t\r\n+10\r\n0011\r\n', expected=['3', '16', '-5', '11', '1'])
        self.pair('i64-bounds', b'-9223372036854775808\n+9223372036854775807\n-0\n', expected=['3', '-1', '-9223372036854775808', '9223372036854775807', '1'])

    def test_invalid_rows_are_not_skipped(self):
        for i, row in enumerate([b'', b' \t', b'1.5', b'1,000', b'#comment', b'1 #comment', b'+', b'--1', b'1 2', b'1\r2', '１'.encode(), '十二'.encode(), b'\x00', b'\xef\xbb\xbf2']):
            with self.subTest(row=row):
                self.pair('bad-row-' + str(i), b'1\n' + row + b'\n3\n', fault='E_INPUT_LINE', line=2)
        self.pair('bare-cr', b'1\r', fault='E_INPUT_LINE', line=1)
        for i, row in enumerate([b'9223372036854775808', b'-9223372036854775809', b'9' * 80]):
            self.pair('range-' + str(i), b'1\n' + row, fault='E_INPUT_RANGE', line=2)

    def test_utf8_validation_precedes_integer_validation(self):
        for i, invalid in enumerate([b'\xff', b'\xc0\xaf', b'\xed\xa0\x80', b'\xf4\x90\x80\x80', b'\xe2', b'\xe2\n\x80']):
            self.pair('utf8-' + str(i), b'not-a-number\n' + invalid, fault='E_INPUT_ENCODING', line=2)

    def test_empty_missing_unbound_and_directory(self):
        self.pair('empty', b'', fault='E_INPUT_EMPTY')
        self.pair('bom-empty', b'\xef\xbb\xbf', fault='E_INPUT_EMPTY')
        self.pair('unbound', fault='E_INPUT_UNBOUND')
        self.pair('missing', path=self.work / '不存在.txt', fault='E_INPUT_IO')
        self.pair('directory', path=self.work, fault='E_INPUT_IO')

    def test_byte_and_element_limits(self):
        self.pair('too-many-bytes', b'0' * 1048577, fault='E_INPUT_BYTES')
        self.pair('exact-byte-limit', b'0' + b' ' * 1048575, flags=['--steps', '2000000'], expected=['1', '0', '0', '0', '0'])
        self.pair('too-many-elements', b'0\n' * 10001, fault='E_INPUT_ELEMENTS', line=10001)
        self.pair('exact-element-limit', b'0\n' * 10000, expected=['10000', '0', '0', '0', '0'])

    def test_array_quota_and_allocation_cleanup(self):
        for name, flags, code in [('quota', ['--quota-bytes', '23'], 'E_QUOTA'), ('allocation', ['--fail-allocation', '1'], 'E_ALLOC')]:
            r = self.pair(name, b'1\n2\n3', flags=flags, fault=code, expected=[])
            self.assertIsNone(r['fault']['input']['line'])
            self.assertEqual(r['stats']['allocations'], 0)
        r = self.pair('second-allocation-fault', b'1\n2\n3', program='repeat', flags=['--fail-allocation', '2'], fault='E_ALLOC', expected=[])
        self.assertEqual(r['stats']['allocations'], 1)
        self.assertEqual(r['stats']['freed_buffers'], 1)

    def test_repeated_reads_are_independent_without_deep_copy(self):
        r = self.pair('repeat-data', b'1\n2\n3', program='repeat', expected=['6', '104'])
        self.assertEqual(r['stats']['allocations'], 2)
        self.assertEqual(r['stats']['explicit_copy_elements'], 0)

    def test_prefix_sum_overflow_has_source_arithmetic_position(self):
        r = self.pair('prefix-overflow', b'9223372036854775807\n1\n-1\n', fault='E_OVERFLOW', expected=[])
        self.assertIsNone(r['fault'].get('input'))
        self.assertGreater(len(r['fault']['trace']), 0)

    def test_input_fault_propagates_across_calls_and_cleans_prior_owners(self):
        self.pair('loader-success', b'1\n2\n3', program='loader', expected=['6'])
        r = self.pair('loader-invalid', b'1\nnope', program='loader', fault='E_INPUT_LINE', line=2, prior_allocations=2)
        self.assertEqual(r['stats']['freed_buffers'], 2)
        self.assertGreater(len(r['fault']['trace']), 0)
        self.pair('loader-quota', b'1\n2\n3', program='loader', flags=['--quota-bytes', '16'], fault='E_QUOTA', expected=[])

    def test_native_runtime_snapshot_survives_external_file_change(self):
        # Handwritten runtime unit probe, not compiler-produced C or a new backend.
        folder = self.logs / 'native-runtime-snapshot-unit'
        folder.mkdir()
        path = self.work / 'snapshot.txt'
        path.write_bytes(b'1\n2\n3')
        literal = json.dumps(str(path), ensure_ascii=True)
        cpath = folder / 'runtime-unit.c'
        cpath.write_text('#define CCL_HOST_INPUT 1\n#include "runtime.h"\nint main(void) {\n'
            'Context c=new_context(); c.input_path=' + literal + ';\n'
            'Ref a=read_bound_i64(&c); unsigned char *snapshot=c.input_bytes;\n'
            'FILE *f=fopen(' + literal + ',"wb"); if(!f)return 3; fputs("9",f); fclose(f);\n'
            'Ref b=read_bound_i64(&c); bool ok=!c.fault && a.buffer!=b.buffer && snapshot==c.input_bytes\n'
            '&& a.buffer->len==3 && b.buffer->len==3 && b.buffer->data[0]==1;\n'
            'drop_ref(&c,&b);drop_ref(&c,&a);release_input(&c);\n'
            'ok=ok && !c.live_buffers && !c.live_bytes && !c.input_bytes;\n'
            'puts(ok?"snapshot, independent owners and cleanup: pass":"fail");return ok?0:1; }\n', encoding='utf-8')
        exe = self.work / 'snapshot-unit.exe'
        built = run(['gcc', *self.emitter.STRICT_C_FLAGS, '-I', model.ROOT / 'experiments/native-core/v2', cpath, '-o', exe, '-lm'], model.ROOT, 60)
        save_record(folder, 'build', built)
        self.assertEqual(built['exit_code'], 0, built)
        result = run([exe], model.ROOT, 20)
        save_record(folder, 'run', result)
        self.assertEqual(result['exit_code'], 0, result)
        self.assertFalse(result['timed_out'])

    def test_every_short_read_step_budget_preserves_cleanup_and_fault(self):
        r = self.pair('step-success', b'1\n2\n3', program='read', expected=['6', '3'])
        faults = set()
        for budget in range(r['stats']['steps'] + 2):
            # Only the last two budgets can succeed. Earlier faults include byte
            # charging, partial fill (unpublished owner), and post-read operations.
            code = 'E_STEPS' if budget < r['stats']['steps'] else None
            row = self.pair('step-' + str(budget), b'1\n2\n3', program='read', flags=['--steps', str(budget)], fault=code)
            if row['fault']:
                faults.add(row['fault']['code'])
        self.assertEqual(faults, {'E_STEPS'})

    def test_eager_remains_default_and_old_c_stays_identical(self):
        self.assertEqual(inspect.signature(self.emitter.lower).parameters['span_strategy'].default, 'eager')
        archive = model.ROOT / 'docs/evidence/s4/verification/final-01/source/experiments/native-core/v2/emit_c.py'
        # A historical emitter copy is loaded, never modified or regenerated.
        if not archive.is_file():
            archive = model.ROOT / 'docs/evidence/bound-input/historical-s6-source/experiments/native-core/v2/emit_c.py'
        import importlib.util
        spec = importlib.util.spec_from_file_location('bound_input_old_emitter', archive)
        old = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(old)
        # Check a freshly emitted ordinary program; historical multi-case C
        # identity is also verified by verify_bound_input.py.
        path = model.ROOT / 'examples/start/05-functions.cclng'
        emitted = run([self.compiler, 'emit-ir', path], model.ROOT, 20)
        save_record(self.logs, 'ordinary-emit', emitted)
        program = json.loads(emitted['stdout'])
        self.assertEqual(program['registry_version'], 's0-v1')
        self.assertEqual(self.emitter.lower(program), old.lower(program))


class InputWindowTests(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.app = playground.Playground(self.root)
        self.root.update()
        self.logs = Path(os.environ.get('BOUND_INPUT_WINDOW_LOGS', model.ROOT / 'target' / ('input-window-' + str(time.time_ns()))))
        self.logs.mkdir(parents=True, exist_ok=False)
        self.work = model.ROOT / 'target/bound-input-window' / hashlib.sha256(str(self.logs.resolve()).encode()).hexdigest()[:20]
        self.work.mkdir(parents=True, exist_ok=False)
        self.observed = model.run_buffer
        self.count = 0
        def observe(source, original=None, **kwargs):
            self.count += 1
            if kwargs.get('mode') == 'native':
                kwargs['artifact_dir'] = self.work / ('native-' + str(self.count))
            result = self.observed(source, original, **kwargs)
            if kwargs.get('artifact_dir'):
                destination = self.logs / ('native-' + str(self.count))
                destination.mkdir()
                for path in kwargs['artifact_dir'].iterdir():
                    if path.is_file() and path.suffix.lower() in ('.cclng', '.ccir', '.c', '.log'):
                        import shutil
                        shutil.copyfile(path, destination / path.name)
            (self.logs / ('result-' + str(self.count) + '.json')).write_bytes((json.dumps(result, ensure_ascii=False, indent=2) + '\n').encode())
            return result
        self.patch = patch.object(model, 'run_buffer', side_effect=observe)
        self.patch.start()

    def tearDown(self):
        self.patch.stop()
        self.app.closed = True
        for timer in self.root.tk.splitlist(self.root.tk.call('after', 'info')):
            self.root.after_cancel(timer)
        self.root.destroy()

    def run_mode(self, mode):
        (self.app.native_button if mode == 'native' else self.app.run_button).invoke()
        deadline = time.monotonic() + 30
        while self.app.busy and time.monotonic() < deadline:
            self.root.update()
            time.sleep(0.01)
        self.assertFalse(self.app.busy)
        self.assertIsNotNone(self.app.result, self.app.output.get('1.0', 'end'))
        return self.app.result

    def test_window_binds_runs_changes_data_and_locates_source_not_data(self):
        self.app.open_statistics()
        self.root.update()
        source = self.app.editor.get('1.0', 'end-1c')
        original = self.app.current.read_bytes()
        for name, output in [('numbers.txt', ['6', '44', '-5', '20', '2']), ('other-numbers.txt', ['4', '6', '-3', '12', '1'])]:
            path = model.ROOT / 'examples/bound-input' / name
            with patch.object(playground.filedialog, 'askopenfilename', return_value=str(path)):
                self.app.choose_input()
            self.assertIsNone(self.app.result)
            self.assertEqual(self.app.editor.get('1.0', 'end-1c'), source)
            for mode in ('interpret', 'native'):
                self.assertEqual(self.run_mode(mode)['payload']['output'], output)
        bad = self.logs / '第九行 错误.txt'
        bad.write_bytes(b'1\n' * 8 + b'nope\n')
        self.app.bind_input(bad)
        for mode in ('interpret', 'native'):
            result = self.run_mode(mode)
            self.assertEqual(result['diagnostic']['input']['line'], 9)
            self.assertEqual(result['diagnostic']['code'], 'E_INPUT_LINE')
            self.assertNotEqual(result['position']['line'], 9)
            self.assertEqual(self.app.editor.index('insert'), result['position']['tk_index'])
            self.assertTrue(self.app.editor.get(result['position']['tk_index'], 'end').startswith('读取整数输入()'))
            self.assertIn('第 9 行', self.app.output.get('1.0', 'end'))
        self.app.bind_input(None)
        self.assertIsNone(self.app.result)
        self.assertFalse(self.app.editor.tag_ranges('error'))
        self.assertEqual(self.run_mode('interpret')['diagnostic']['code'], 'E_INPUT_UNBOUND')
        self.assertEqual(self.app.current.read_bytes(), original)


if __name__ == '__main__':
    unittest.main()
