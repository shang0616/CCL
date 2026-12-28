"""Read back the interrupted B6 run. Never starts S0, updates a grant or repairs evidence."""
from base64 import b64decode
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import sys
from time import perf_counter_ns

from binding import HERE, ROOT, CASES, program, check_product, require

sys.path.insert(0, str(ROOT))
from experiments.b5 import budget
from experiments.b5.budget import digest, read, write
from experiments.b5.semantics import expected

BASE = ROOT / 'docs/evidence/b6'


def audit(base):
    predictions = read(base/'precheck/predictions.json')
    calls = read(base/'run/calls.json')
    cases = {k:(kind,n) for k,kind,n,*_ in CASES['samples']}
    application, products = {}, {}
    cost = defaultdict(Counter)
    checks = {}
    elapsed = 0
    with gzip.open(base/'run/raw.jsonl.gz') as f:
        for seq, line in enumerate(f,1):
            row = json.loads(line)
            name = row['name']
            key, route, stage = name.split('/')
            packet = list(map(int,b64decode(row['raw']['frame.txt']).split()))
            doc = json.loads(b64decode(row['raw']['stdout']))
            out = list(map(int,doc['output']))
            require(seq == row['seq'] and expected(packet)[0] == out, name)
            metadata = calls[name]
            require(metadata == dict(header=out[:4], steps=doc['stats']['steps'],
                        peak=doc['stats']['peak_bytes'], input_bytes=len(b64decode(row['raw']['frame.txt'])),
                        stdout_bytes=len(b64decode(row['raw']['stdout']))), 'stats', name)
            if stage == 'gen':
                require(packet[10:10+packet[4]] == program(route), 'generator source', name)
                products[key,route] = out[4:]
                proto = CASES['prototypes']['A' if key == 'fault' else cases[key][0]]
                n = 2 if key == 'fault' else cases[key][1]
                start = perf_counter_ns()
                verdict = check_product(proto,n,out[4:])
                elapsed += perf_counter_ns()-start
                checks[name] = verdict
                require(verdict == ('wrong' if key=='fault' else 'loop' if route=='H' else 'flat'), name)
            else:
                app = packet[10:10+packet[4]]
                given = CASES['prototypes'][cases[key][0]] if route == 'W' else (
                    program('M') if route == 'M' else products[key,route])
                require(app == given and out == predictions['predictions'][key][route], 'handoff', name)
                application[key,route] = out
            if key not in ('fuel','fault'):
                c = cost[route + '/' + stage]
                c.update(calls=1, steps=metadata['steps'], fetch=out[1],
                         input_bytes=metadata['input_bytes'], stdout_bytes=metadata['stdout_bytes'],
                         process_ns=row['wall_ns'], write_ns=row['write_ns'],
                         intermediate_words=out[2] if stage=='gen' else 0)
                c['peak_bytes'] = max(c['peak_bytes'],metadata['peak'])
    require(len(calls)==seq==83 and len(application)==49 and len(products)==34, 'scope')
    src = CASES['prototypes']['A']
    a = products['both','G']
    require(check_product(src,2,a,len(a)//4-1)=='unknown' and
            check_product(src,2,a[:-1])=='invalid' and
            check_product(src,2,products['fault','first'],shared_error=0)=='flat', 'controls')
    require(application['both','G']==application['fuel','G'] and application['fuel','H']==[5,10,1,0], 'boundary')
    return dict(completed=False, calls=seq, applications=len(application), generators=len(products),
                missing='fault/last/gen', sufficient_budget_cost=cost, offline_binding_checks=checks,
                offline_check_ns=elapsed, tight_limit={r:application['fuel',r] for r in 'GWHRM'})


if __name__ == '__main__':
    if sys.argv[1:] == ['--record']:
        budget.HERE, budget.BASE = HERE, BASE
        with budget.action('audit') as (folder, _, __):
            from review import review
            write(folder/'sources.json', {p.relative_to(ROOT).as_posix():digest(p)
                                          for p in (HERE/'review.py', HERE/'audit.py')})
            write(folder/'costs.json',audit(BASE))
            write(folder/'independent.json',review(BASE))
    elif len(sys.argv)==1:
        saved = read(BASE/'audit/costs.json')
        actual = audit(BASE)
        actual.pop('offline_check_ns')
        saved.pop('offline_check_ns')
        require(saved == actual, 'audit drift')
        from review import review
        require(review(BASE) == read(BASE/'audit/independent.json'), 'review drift')
        print('B6 records consistent. Incomplete run. 83/84, missing fault/last/gen.')
    else:
        raise SystemExit('expected no arguments for offline review')
