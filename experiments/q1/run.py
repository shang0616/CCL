"""Windows x64. Default replay writes only to a fresh directory under target/."""
import time
START = time.perf_counter()

import hashlib
import json
from pathlib import Path
import struct
import sys
import tempfile
import traceback

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from experiments.e1.v1 import meter as job


def measured(limit):
    # Reuse E1's Windows job, lowering its commit limit before loading the probe.
    meter = job.Meter()
    buf = job.c.create_string_buffer(144)
    struct.pack_into('<I', buf, 16, 0x200)
    struct.pack_into('<Q', buf, 120, limit)
    set_limit = job.bind('SetInformationJobObject', job.w.BOOL, job.H, job.D, job.P, job.D)
    job.check(set_limit(meter.h, 9, buf, 144))
    job.check(meter.query(meter.h, 9, buf, 144, None))
    assert struct.unpack_from('<Q', buf, 120)[0] == limit
    return meter


def encode(obj):
    return (json.dumps(obj, ensure_ascii=False, separators=(',', ':')) + '\n').encode()


def main():
    if not __debug__ or sys.argv[1:] not in ([], ['--record']):
        raise SystemExit('Use python -B -X utf8 experiments/q1/run.py [--record]')
    if sys.argv[1:]:
        out = ROOT / 'docs/evidence/q1/public-01'
        out.mkdir(parents=True, exist_ok=False)
    else:
        (ROOT / 'target').mkdir(exist_ok=True)
        out = Path(tempfile.mkdtemp(dir=ROOT / 'target', prefix='q1-'))
    print(out)
    sources = [f'experiments/q1/{name}' for name in ('contract.json', 'run.py', 'probe.py', 'reference.py')]
    sources.append('experiments/e1/v1/meter.py')
    contract = json.loads((ROOT / sources[0]).read_bytes())
    limits = contract['limits']
    cap = limits['peak_mib'] << 20
    meter = None
    log = dict(ok=False, rows=0, python=sys.version, windows=list(sys.getwindowsversion()),
               sha256={p:hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in sources})

    def sample():
        state = meter.sample() if meter else {}
        log.update(cpu_s=max(state.get('cpu', 0), time.process_time()), wall_s=time.perf_counter()-START,
                   peak_commit=state.get('peak_commit'))

    def guard(size):
        sample()
        if (log['cpu_s'] >= limits['cpu_s'] or log['wall_s'] >= limits['wall_s']
                or log['peak_commit'] > cap or size + 65536 > limits['output_mib'] << 20):
            raise RuntimeError('preflight budget exhausted')

    try:
        meter = measured(cap)
        from experiments.q1.probe import run
        with (out / 'events.jsonl').open('xb') as stream:
            def emit(*row):
                data = encode(row)
                guard(stream.tell() + len(data))
                stream.write(data)
                log['rows'] += 1

            report = encode(run(contract, emit))
            guard(stream.tell() + len(report))
        (out / 'report.json').write_bytes(report)
        guard(sum(p.stat().st_size for p in out.iterdir()))
        log['ok'] = True
    except BaseException:
        (out / 'failure.txt').write_bytes(traceback.format_exc().encode()[:16384])
        raise
    finally:
        log['bytes_before_usage'] = sum(p.stat().st_size for p in out.iterdir())
        sample()
        (out / 'usage.json').write_bytes(encode(log))
        print(log)


if __name__ == '__main__':
    main()
