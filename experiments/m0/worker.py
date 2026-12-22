"""No scoring code, private role map or other candidate results in the worker."""
from time import perf_counter_ns as now, process_time_ns as cpu
import ctypes as c
import json
import struct
import sys
import candidate

# Cold process footprint includes the interpreter, imports, public problem and observations.
def memory():
    buf = c.create_string_buffer(80)
    if not c.windll.psapi.GetProcessMemoryInfo(c.c_void_p(-1), buf, len(buf)):
        raise c.WinError()
    peak_ws, ws, *_, pagefile, peak = struct.unpack_from('<8Q', buf, 8)
    return dict(commit_peak=peak, resident_peak=peak_ws, resident=ws, commit=pagefile)


def batch(method, public, count):
    cpu0, wall0 = cpu(), now()
    expected, counters, totals = None, None, {}
    for _ in range(count):
        states, _, metrics, times = candidate.episode(method, public)
        if expected is None:
            expected, counters = states, metrics
        elif states != expected or counters != metrics:
            raise RuntimeError("nonrepeatable episode")
        for key, value in times.items():
            totals[key] = totals.get(key, 0) + value
    return dict(cpu_ns=cpu()-cpu0, wall_ns=now()-wall0, parts_wall_ns=totals,
                counts=counters, states=states, memory=memory())


if __name__ == '__main__':
    method, count = sys.argv[1:]
    public = json.loads(sys.stdin.readline())
    for i in range(6):
        if i and sys.stdin.readline() != 'go\n':
            raise SystemExit("stopped by judge")
        startup = cpu() if i == 0 else 0
        begin = now()
        row = batch(method, public, int(count))
        print(json.dumps(dict(index=i, startup_cpu_ns=startup, begin=begin, **row),
                         separators=(',', ':')), flush=True)
