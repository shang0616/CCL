"""Bounded integer-input acceptance. New batches only; retain failures and raw logs."""
from pathlib import Path
import argparse
import inspect
import json
import os
import re
import shutil
import sys
import entry_build as entry
import playground_model as model
from probe_support import run, save_record

ROOT = entry.ROOT


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id', required=True)
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,60}', args.run_id):
        parser.error('one ASCII batch name required')
    out = ROOT / 'docs/evidence/bound-input' / args.run_id
    work = ROOT / 'target/bound-input-verification' / args.run_id
    entry_run = ROOT / 'target/entry-build' / ('input-' + args.run_id)
    if out.exists() or work.exists() or entry_run.exists():
        parser.error('batch exists; refusing to overwrite')
    out.mkdir(parents=True, exist_ok=False)
    work.mkdir(parents=True, exist_ok=False)
    shutil.copyfile(Path(__file__), out / 'recorder.py')
    names = set(entry.ENTRY_FILES + entry.BUILD_FILES + [
        'experiments/native-core/v2/emit_c.py', 'experiments/native-core/v2/runtime.h',
        'experiments/native-core/v2/host_input.h', 'tools/probe_support.py',
        'tools/native_functions_probe.py', 'tools/verify_bound_input.py',
        'docs/rfc/0004-host-bound-integer-input-v1.md'])
    for directory in ['compiler', 'runtime', 'locales', '.cargo', 'tests', 'examples/bound-input']:
        names.update(p.relative_to(ROOT).as_posix() for p in (ROOT / directory).rglob('*')
            if p.is_file() and '__pycache__' not in p.parts)
    manifest = {name: entry.sha(ROOT / name) for name in sorted(names) if (ROOT / name).is_file()}
    names = set(manifest)
    for name in names:
        dest = out / 'inputs' / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)
    commands, checks = [], []

    def command(name, argv, timeout=150, env=None, expected_exit=0):
        r = run(argv, ROOT, timeout, env)
        row = save_record(out, name, r)
        row['name'] = name
        row['passed'] = r['exit_code'] == expected_exit and not r['timed_out']
        if 'unittest' in [str(x) for x in argv]:
            count = re.search(r'Ran (\d+) tests?', r['stderr'])
            row['tests'] = int(count[1]) if count else 0
        if name.startswith('rust-test'):
            row['tests'] = sum(int(n) for n in re.findall(r'test result: ok\. (\d+) passed;', r['stdout']))
        commands.append(row)
        print(name, row['passed'], flush=True)
        return r

    def check(name, passed, details=None):
        checks.append(dict(name=name, passed=bool(passed), details=details))

    ps = ['powershell.exe', '-NoProfile', '-File', ROOT / 'tools/cargo.ps1']
    command('rust-build-debug', [*ps, 'build', '--locked'])
    command('rust-test-debug', [*ps, 'test', '--locked'])
    command('rust-test-release', [*ps, 'test', '--release', '--locked'])
    # Native-rejection tests also use the real release CLI executable.
    command('rust-build-release', [*ps, 'build', '--release', '--locked'])
    env = os.environ.copy()
    env.update(BOUND_INPUT_LOGS=str(out / 'runtime'), BOUND_INPUT_WINDOW_LOGS=str(out / 'window'),
        ENTRY_REVIEW_WORK=str(work / 'entry-review'), ENTRY_REVIEW_LOGS=str(out / 'entry-review'),
        S4_NATIVE_LOGS=str(work / 'existing-native'), S6_TEST_WORK=str(work / 'fixtures'), S6_TEST_LOGS=str(out / 'fixtures'))
    suites = [('input-runtime-and-window', 'test_bound_input.py'),
        ('entry-build-contract', 'test_entry_build.py'), ('entry-review', 'test_playground_review.py'),
        ('response-diagnostics', 'test_playground_response.py'), ('existing-window', 'test_playground.py'),
        ('existing-native', 'test_playground_native.py'), ('existing-native-rejection', 'test_native_subset.py')]
    for name, pattern in suites:
        command(name, [sys.executable, '-X', 'utf8', '-m', 'unittest', 'discover', '-s', 'tests', '-p', pattern, '-v'], env=env)

    source = ROOT / 'examples/bound-input/statistics-zh.cclng'
    data = ROOT / 'examples/bound-input/numbers.txt'
    before_entries = set((ROOT / 'target/entry-build').glob('*'))
    for mode in ['interpret', 'native']:
        r = command('pinned-cli-' + mode, [sys.executable, '-X', 'utf8', ROOT / 'tools/run_program.py', source,
            '--mode', mode, '--input', data, '--json'])
        try:
            payload = json.loads(r['stdout'])
            check('pinned-cli-output-' + mode, payload['output'] == ['6', '44', '-5', '20', '2'] and payload['fault'] is None)
        except (ValueError, KeyError) as error:
            check('pinned-cli-output-' + mode, False, str(error))
    # Actual PowerShell -> Cargo -> pinned compiler -> GUI worker, not just a
    # process-created event. Initialization is recorded separately by S6 code.
    command('pinned-powershell-window', ['powershell.exe', '-NoProfile', '-File', ROOT / 'tools/playground.ps1',
        '--run-id', 'input-' + args.run_id, '--smoke-test'])
    for folder in sorted(set((ROOT / 'target/entry-build').glob('*')) - before_entries):
        if (folder / 'receipt.json').exists():
            destination = out / 'production-entry' / folder.name
            destination.mkdir(parents=True, exist_ok=True)
            for path in folder.iterdir():
                if path.is_file():
                    shutil.copyfile(path, destination / path.name)
    try:
        pinned, identity = entry.validate_receipt(entry_run / 'receipt.json')
        ready = json.loads((entry_run / 'window-ready.json').read_text('utf-8'))
        launch = json.loads((entry_run / 'launch.json').read_text('utf-8'))
        smoke = json.loads((entry_run / 'bound-input-smoke.json').read_text('utf-8'))
        check('real-pinned-input-both-modes-and-initialized-window', ready['gui_constructed'] and ready['identity_verified']
            and launch['gui_ready'] and launch['exit_code'] == 0 and smoke['compiler'] == str(pinned)
            and smoke['compiler_sha256'] == identity['binary']['sha256']
            and [r['mode'] for r in smoke['results']] == ['interpret', 'native']
            and all(r['exit_code'] == 0 and r['payload']['output'] == ['6', '44', '-5', '20', '2'] for r in smoke['results']))
    except (OSError, ValueError, KeyError, entry.EntryError) as error:
        check('real-pinned-input-both-modes-and-initialized-window', False, str(error))

    cli = ROOT / 'target/debug/ccl.exe'
    command('source-check', [cli, 'check', source, '--json'])
    ccir = out / 'statistics.ccir'
    command('ir-export', [cli, 'emit-ir', source, '--output', ccir])
    command('ir-check', [cli, 'check-ir', ccir, '--json'])
    bad = out / 'invalid-data.txt'
    bad.write_bytes(b'1\nnope\n')
    command('human-cli-input-diagnostic', [cli, 'run', source, '--input', bad], expected_exit=1)
    pairs = json.loads((out / 'runtime/pairs.json').read_text('utf-8'))
    check('all-input-parity-records', len(pairs) >= 70 and all(r.get('passed') and all(r['checks'].values()) for r in pairs), dict(cases=len(pairs)))
    identity = []
    emitter = model.native_emitter()
    for batch, strategy in [('functions-eager-02', 'eager'), ('functions-final-01', 'cold')]:
        folder = ROOT / 'docs/evidence/s2/native' / batch
        for path in sorted(folder.glob('*.c')):
            program = json.loads((folder / (path.stem + '-emit.stdout.log')).read_text('utf-8'))
            import hashlib
            current = hashlib.sha256(emitter.lower(program, strategy).encode()).hexdigest()
            identity.append(dict(old_c=path.relative_to(ROOT).as_posix(), strategy=strategy, current_sha256=current,
                historical_sha256=entry.sha(path), matched=current == entry.sha(path)))
    entry.write_json(out / 'codegen-identity.json', identity)
    check('old84-c-artifacts-byte-identical', len(identity) == 84 and all(r['matched'] for r in identity))
    check('eager-default', inspect.signature(emitter.lower).parameters['span_strategy'].default == 'eager')
    history = json.loads((ROOT / 'docs/evidence/bound-input/historical-evidence-manifest.json').read_text('utf-8'))
    changed = [p for p, h in history['files'].items() if not (ROOT / p).is_file() or entry.sha(ROOT / p) != h]
    check('all-published-evidence-unchanged', not changed and len(history['files']) == 26000, changed)
    check('tested-inputs-still-current', all(entry.sha(ROOT / p) == h for p, h in manifest.items()))
    check('no-published-test-executable', not any(p.suffix.lower() in ('.exe', '.dll', '.o', '.pyc') for p in out.rglob('*')))
    report = dict(passed=all(r['passed'] for r in commands + checks), commands=commands, checks=checks,
        source_manifest=manifest, compiler_binary_sha256=dict(debug=entry.sha(cli), release=entry.sha(ROOT / 'target/release/ccl.exe')),
        rust_integration_tests_per_configuration=next(r.get('tests', 0) for r in commands if r['name'] == 'rust-test-debug'),
        python_tests=sum(r.get('tests', 0) for r in commands if 'rust-test' not in r['name']),
        parity_cases=len(pairs), scope='host-bound UTF-8 I64 input v1, not general file IO',
        new_registry='s0-bound-input-v1', native_full_backend=False, native_text_output_added=False,
        runtime_unit_probe_is_manual=True, performance_experiments=False, performance_ranking_claim=None,
        new_human_tests=0, learnability_validated=False, eager_default_changed=False, d13_status='Recommended; not Accepted')
    entry.write_json(out / 'results.json', report)
    print(json.dumps(dict(passed=report['passed'], rust_tests=report['rust_integration_tests_per_configuration'],
        python_tests=report['python_tests'], parity_cases=len(pairs), failures=[r for r in checks if not r['passed']]), ensure_ascii=False))
    return 0 if report['passed'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
