"""Opportunity check only. No CCL run or historical batch."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT / 'docs/evidence/b3'
OLD = ROOT / 'docs/evidence/b2d/public-01'
sys.path.insert(0, str(ROOT / 'experiments/b2d'))
import oracle
sys.path.insert(0, str(ROOT / 'experiments/b2'))
from run import Meter, digest, put, parse, check

SIZES = (224, 225, 384, 385, 576, 577)


def main():
    meter = Meter()
    BASE.mkdir(exist_ok=False)
    paths = [HERE/'contract.json', HERE/'precheck.py', OLD/'vm.words', OLD/'table.words',
             ROOT/'examples/b2d/table.ma', ROOT/'experiments/b2d/oracle.py',
             ROOT/'experiments/e1/v1/meter.py', ROOT/'experiments/b2/run.py']
    vm = parse((OLD/'vm.words').read_bytes())
    check(len(vm) == 352, 'vm')
    rows = []
    for n in SIZES:
        frame = [16, 4, 1, 0, 0, 2, n-1, 0, 1, 3, 2, 0, 5, 3, 0, 0, 4, 1, 0, 0]
        # Predict cost from full materialization, even when the physical frame will not fit.
        data = [352, 65536, 1, 16] + vm + frame + list(range(n))
        actual = oracle.replay(vm, data, 8, 65536, 1, 32)[0]
        fits = [len(data) <= 600, len(data)+352 <= 1112, len(data)-352 <= 600]
        rows.append(dict(n=n, logical=len(data), fits=fits, expanded=actual))
    table = len(parse((OLD/'table.words').read_bytes()))
    source = len(parse((ROOT/'examples/b2d/table.ma').read_bytes()))
    # The 11 fetch/decode ops at pcs 20..30 execute for each guest instruction.
    result = dict(inputs={p.relative_to(ROOT).as_posix():digest(p) for p in paths},
                  rows=rows, table_frame=352+4+table+source, dispatch_lower_bound=11*8956,
                  proceed=any(r['fits']==[False,False,True] and r['expanded'][0]==0
                              and r['expanded'][4:]==[r['n']-1] for r in rows),
                  calls=0, **meter.sample())
    put(BASE/'precheck.json', result)
    print(rows, result['proceed'])


if __name__ == '__main__':
    main()
