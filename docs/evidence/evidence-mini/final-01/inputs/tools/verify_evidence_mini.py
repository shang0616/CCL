"""Finite evidence micro-world acceptance. Preserve every batch, including failure."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import inspect
import json
import os
import platform
import re
import shutil
import statistics
import sys
import time

import entry_build as entry
from probe_support import run, save_record

ROOT = entry.ROOT
DIRECTORY = ROOT / 'experiments/evidence-mini/v1'
spec = importlib.util.spec_from_file_location('evidence_acceptance_harness', DIRECTORY / 'harness.py')
harness = importlib.util.module_from_spec(spec)
spec.loader.exec_module(harness)
FROZEN = ['docs/cognition/evidence-mini-v0.1.md', 'tests/test_evidence_mini.py',
    'tools/view_evidence_mini.py', 'tools/verify_evidence_mini.py'] + [p.relative_to(ROOT).as_posix()
    for directory in [DIRECTORY, ROOT / 'examples/evidence-mini'] for p in sorted(directory.iterdir())
    if p.is_file() and p.suffix in ('.py', '.cclng', '.txt')]


def inputs():
    return {name: entry.sha(ROOT / name) for name in FROZEN}


def summarize(rows):
    metrics = {}
    for row in rows:
        for key, value in row.get('interpret_grade', {}).get('metrics', {}).items():
            metrics[key] = metrics.get(key, 0) + value
    metrics['query_state_accuracy'] = metrics.get('query_states_correct', 0) / metrics['queries'] if metrics.get('queries') else None
    metrics['determinate_completion_rate'] = metrics.get('determinate_completed', 0) / metrics['determinate_queries'] if metrics.get('determinate_queries') else None
    return metrics


def gui_smoke(out, work, compiler):
    """Real old window methods consuming the new program; no participant task."""
    import tkinter as tk
    from unittest.mock import patch
    import playground
    import playground_model as model
    folder = out / 'window'
    folder.mkdir()
    root = tk.Tk()
    root.withdraw()
    app = playground.Playground(root, compiler)
    observed = model.run_buffer
    results = []
    def observe(source, original=None, **kwargs):
        number = len(results)
        if kwargs.get('mode') == 'native':
            kwargs['artifact_dir'] = work / ('window-native-' + str(number))
        result = observed(source, original, **kwargs)
        if kwargs.get('artifact_dir'):
            dest = folder / ('native-' + str(number))
            dest.mkdir()
            for path in kwargs['artifact_dir'].iterdir():
                if path.suffix.lower() in ('.cclng', '.ccir', '.c', '.log'):
                    shutil.copyfile(path, dest / path.name)
        harness.write_json(folder / ('result-' + str(number) + '.json'), result)
        results.append(result)
        return result
    try:
        app.load(ROOT / 'examples/evidence-mini/evidence.cclng', confirm=False)
        app.bind_input(ROOT / 'examples/evidence-mini/demo.txt')
        root.update()
        with patch.object(model, 'run_buffer', side_effect=observe):
            for mode in ['interpret', 'native']:
                app.run(mode)
                deadline = time.monotonic() + 35
                while app.busy and time.monotonic() < deadline:
                    root.update()
                    time.sleep(.01)
                assert not app.busy and app.result and app.result['exit_code'] == 0
                case = next(c for c in harness.load('cases').directed() if c['name'] == 'demo')
                assert harness.load('reference').grade(case['values'], app.result['payload'])['passed']
            bad = folder / '非法整数.txt'
            bad.write_bytes(b'1\nnope\n')
            app.bind_input(bad)
            app.run('interpret')
            deadline = time.monotonic() + 25
            while app.busy and time.monotonic() < deadline:
                root.update()
                time.sleep(.01)
            assert not app.busy and app.result['diagnostic']['code'] == 'E_INPUT_LINE'
            assert app.result['diagnostic']['input']['line'] == 2
            assert app.result['position']['line'] != 2 and app.editor.tag_ranges('error')
        return dict(passed=True, compiler=str(compiler), compiler_sha256=entry.sha(compiler),
            initialized=True, both_modes=True, source_and_data_positions_separate=True, participant_test=False)
    finally:
        app.closed = True
        for timer in root.tk.splitlist(root.tk.call('after', 'info')):
            root.after_cancel(timer)
        root.destroy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id', required=True)
    parser.add_argument('--phase', choices=['directed', 'freeze', 'final'], required=True)
    parser.add_argument('--directed-report', type=Path)
    parser.add_argument('--freeze', type=Path)
    parser.add_argument('--seed', type=int, default=0xCC1E2026)
    args = parser.parse_args()
    if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,60}', args.run_id):
        parser.error('one ASCII batch name required')
    out = ROOT / 'docs/evidence/evidence-mini' / args.run_id
    work = ROOT / 'target/evidence-mini' / args.run_id
    if out.exists() or work.exists():
        parser.error('batch exists; refusing to overwrite')
    out.mkdir(exist_ok=False)
    work.mkdir(parents=True, exist_ok=False)
    manifest = inputs()
    for name in manifest:
        dest = out / 'inputs' / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)
    if args.phase == 'freeze':
        if not args.directed_report:
            parser.error('freeze requires --directed-report')
        report = json.loads(args.directed_report.read_text('utf-8'))
        if not report['passed'] or report['phase'] != 'directed' or report['source_manifest'] != manifest:
            parser.error('directed report must pass and bind exactly the current frozen sources')
        frozen = dict(schema='ccl.evidence-mini.freeze.v0.1', source_manifest=manifest,
            directed_report=str(args.directed_report.resolve()), directed_report_sha256=entry.sha(args.directed_report),
            seed=args.seed, heldouts_generated=False, baseline='40f8052074c15210c5978450549222bbef407f93101c235c1457dd57eaa67391')
        harness.write_json(out / 'freeze.json', frozen)
        print(json.dumps(dict(frozen=True, files=len(manifest), seed=args.seed, heldouts_generated=False)))
        return 0
    freeze = None
    if args.phase == 'final':
        if not args.freeze:
            parser.error('final requires --freeze')
        freeze = json.loads(args.freeze.read_text('utf-8'))
        if freeze['source_manifest'] != manifest or freeze['heldouts_generated']:
            parser.error('frozen sources changed or invalid freeze')
    commands, checks, rows = [], [], []
    def command(name, argv, timeout=60):
        result = run(argv, ROOT, timeout)
        row = save_record(out, name, result)
        row.update(name=name, passed=result['exit_code'] == 0 and not result['timed_out'])
        commands.append(row)
        return result
    def check(name, passed, details=None):
        checks.append(dict(name=name, passed=bool(passed), details=details))
    command('reference-and-viewer-tests', [sys.executable, '-X', 'utf8', '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_evidence_mini.py', '-v'])
    command('gcc-version',['gcc','--version'])
    command('cpu-identity',['powershell.exe','-NoProfile','-Command','Get-CimInstance Win32_Processor | Select-Object Name,NumberOfCores,NumberOfLogicalProcessors | ConvertTo-Json -Compress'])
    command('memory-identity',['powershell.exe','-NoProfile','-Command','Get-CimInstance Win32_ComputerSystem | Select-Object TotalPhysicalMemory | ConvertTo-Json -Compress'])
    receipt = entry.prepare_build(run_id='evidence-' + args.run_id)
    compiler, identity = entry.validate_receipt(receipt)
    destination = out / 'production-entry'
    destination.mkdir()
    for path in receipt.parent.iterdir():
        if path.is_file():
            shutil.copyfile(path, destination / path.name)
    runner = harness.Runner(out, work, compiler)
    cases = harness.load('cases')
    for case in cases.directed():
        row = runner.case(case)
        rows.append(row)
        print(case['name'], row['passed'], flush=True)
    if args.phase == 'final':
        # First generation happens here, after directed development and freeze.
        heldout = cases.holdouts(freeze['seed'])
        holdout_manifest = []
        for case in heldout:
            path = out / 'heldout-inputs' / (case['name'] + '.txt')
            path.parent.mkdir(exist_ok=True)
            path.write_bytes(harness.encode(case['values']))
            holdout_manifest.append(dict(name=case['name'], input_sha256=entry.sha(path), metadata={k:v for k,v in case.items() if k!='values'}))
        harness.write_json(out / 'holdout-manifest.json', dict(seed=freeze['seed'], freeze_file=str(args.freeze),
            freeze_sha256=entry.sha(args.freeze), generator_sha256=manifest['experiments/evidence-mini/v1/cases.py'], cases=holdout_manifest,
            use='generated only after freeze; not used for debugging', cryptographically_blinded=False))
        for case in heldout:
            row = runner.case(case, 'holdout')
            rows.append(row)
            print(case['name'], row['passed'], flush=True)
        demo = next(c for c in cases.directed() if c['name']=='demo')
        sample = next(r for r in rows if r['name']=='demo' and r['section']=='directed')
        allocations = sample['interpret_stats']['allocation_attempts']
        for index in range(1, allocations + 2):
            case = dict(demo, name='allocation-' + str(index))
            rows.append(runner.case(case, 'resource', ['--fail-allocation', str(index)], 'E_ALLOC' if index<=allocations else None))
        peak = sample['interpret_stats']['peak_bytes']
        for quota in [0, peak-1, peak]:
            rows.append(runner.case(dict(demo,name='quota-'+str(quota)), 'resource', ['--quota-bytes',str(quota)], 'E_QUOTA' if quota<peak else None))
        steps = sample['interpret_stats']['steps']
        for budget in sorted({0,1,200,steps//2,steps-1,steps}):
            rows.append(runner.case(dict(demo,name='steps-'+str(budget)), 'resource', ['--steps',str(budget)], 'E_STEPS' if budget<steps else None))
        rows.append(runner.case(dict(demo,name='output-budget'), 'resource', ['--output-bytes','8'], 'E_OUTPUT'))
        rows.append(runner.case(dict(demo,name='depth-budget'), 'resource', ['--depth','0'], 'E_DEPTH'))
        for name, raw, code in [('empty',b'','E_INPUT_EMPTY'),('invalid-utf8',b'1\n\xff','E_INPUT_ENCODING'),
            ('not-integer',b'1\nnope','E_INPUT_LINE'),('i64-range',b'9223372036854775808','E_INPUT_RANGE')]:
            rows.append(runner.case(dict(name=name,raw=raw), 'input-fault', expected_fault=code))
        for name in ['verification-cost-base','verification-cost-with-candidate']:
            case = next(c for c in cases.directed() if c['name']==name)
            for index in range(4):
                row = runner.case(dict(case,name=name+'-'+str(index)), 'timing')
                row.update(timing_role=name, warmup=index==0)
                rows.append(row)
        window = gui_smoke(out,work,compiler)
        harness.write_json(out / 'window-result.json', window)
        check('existing-window-with-pinned-compiler-new-program', window['passed'])
        for mode in ['interpret','native']:
            r = command('normal-cli-'+mode, [sys.executable,'-X','utf8',ROOT/'tools/run_program.py',ROOT/'examples/evidence-mini/evidence.cclng',
                '--mode',mode,'--input',ROOT/'examples/evidence-mini/demo.txt','--steps','20000000','--json'],90)
            payload = json.loads(r['stdout'])
            check('normal-cli-independent-grade-'+mode, runner.reference.grade(demo['values'],payload)['passed'])
        view = command('view-real-output', [sys.executable,'-X','utf8',ROOT/'tools/view_evidence_mini.py',out/'normal-cli-interpret.stdout.log'])
        check('readable-support-state-viewer', '仅正支持' in view['stdout'] and '冲突' in view['stdout'] and '未知' in view['stdout'])
    # Check/emit/IR and bilingual canonical identity for the same real program.
    canonical = []
    for name in ['evidence.cclng','evidence-en.cclng']:
        result = command('canonical-'+name, [compiler,'emit-ir',ROOT/'examples/evidence-mini'/name,'--canonical'])
        canonical.append(json.loads(result['stdout']))
    check('bilingual-canonical-ir-equivalent', canonical[0]==canonical[1])
    command('check-produced-ir', [compiler,'check-ir',out/'program.ccir','--json'])
    carried = json.loads((ROOT/'docs/evidence/bound-input/final-01/results.json').read_text('utf-8'))
    unchanged = [p for p,h in carried['source_manifest'].items() if entry.sha(ROOT/p)!=h]
    check('accepted-product-inputs-unchanged', not unchanged, dict(changed=unchanged, rust_tests_rerun=False, carried_rust_tests=76))
    check('pinned-binary-matches-accepted-rust', entry.sha(compiler)==carried['compiler_binary_sha256']['debug'])
    check('eager-default', inspect.signature(harness.model.native_emitter().lower).parameters['span_strategy'].default=='eager')
    history = json.loads((ROOT/'docs/evidence/evidence-mini/historical-evidence-manifest.json').read_text('utf-8'))
    changed = [p for p,h in history['files'].items() if entry.sha(ROOT/p)!=h]
    check('all-published-evidence-preserved', not changed, dict(files=len(history['files']),changed=changed))
    check('frozen-source-identity-current', inputs()==manifest)
    primary = [r for r in rows if r['section'] in ('directed','holdout')]
    metrics = summarize(primary)
    check('not-an-all-unknown-test-suite', metrics.get('determinate_queries',0)>0 and metrics.get('unknown_queries',0)>0 and metrics.get('conflict_queries',0)>0)
    timings = []
    for role in ['verification-cost-base','verification-cost-with-candidate']:
        samples = [r for r in rows if r.get('timing_role')==role and not r['warmup']]
        if samples:
            timings.append(dict(role=role, repetitions=len(samples), warmups=1,
                interpret_wall_ms=[r['interpret']['wall_ms'] for r in samples],native_wall_ms=[r['native']['wall_ms'] for r in samples],
                native_runtime_ns=[r['native_runtime_ns'] for r in samples],
                steps=[r['interpret_stats']['steps'] for r in samples],payload_peak_bytes=[r['interpret_stats']['peak_bytes'] for r in samples]))
    report = dict(phase=args.phase, passed=all(r['passed'] for r in rows+checks+commands), source_manifest=manifest,
        rows=rows, checks=checks, commands=commands, metrics=metrics,
        directed_metrics=summarize([r for r in primary if r['section']=='directed']),
        holdout_metrics=summarize([r for r in primary if r['section']=='holdout']),
        compilation=runner.compilation, timings=timings,
        measurement_scope='subprocess wall includes startup/front-end/input/runtime/output; native internal kernel_ns includes input and CCL execution, excludes JSON emission; candidate pair includes protocol/allocation/output, not isolated checker',
        freeze_sha256=entry.sha(args.freeze) if args.freeze else None, heldouts_generated=args.phase=='final',
        compiler_sha256=entry.sha(compiler), baseline='40f8052074c15210c5978450549222bbef407f93101c235c1457dd57eaa67391',
        invalidation='global epoch invalidation and full query recomputation; no incremental algorithm',
        main_reference='full current-base transitive closure recomputed for every query',
        runtime_or_language_changed=False, full_cognitive_runtime=False, persistent_memory=False,
        efficiency_advantage_verified=False, architecture_superiority_claim=None, real_world_zero_hallucination_claim=False,
        new_human_tests=0, d13_status='Recommended; not Accepted', eager_default_changed=False,
        environment=dict(platform=platform.platform(),python=platform.python_version()))
    harness.write_json(out/'results.json',report)
    print(json.dumps(dict(passed=report['passed'],phase=args.phase,cases=len(rows),metrics=metrics,
        failures=[r.get('name') for r in rows+checks+commands if not r['passed']]),ensure_ascii=False))
    return 0 if report['passed'] else 1


if __name__=='__main__':
    raise SystemExit(main())
