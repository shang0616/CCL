"""Read-only M0 ledger reduction. No candidate code or execution on import."""
import gzip
import hashlib
import json
from pathlib import Path
from statistics import median
from fractions import Fraction

METHODS = ('AF','AI','BF','BI','TF','TI')


def require(test, message):
    if not test:
        raise ValueError(message)


def audit(folder):
    read = lambda p: json.loads((folder/p).read_bytes())
    cases = read('starts.json')
    expected = read('oracle.json')
    pre = read('preflight.json')
    require(pre['passed'] and pre['starts_sha256'] == hashlib.sha256(
            (folder/'starts.json').read_bytes()).hexdigest(), 'starting identities')
    families = {shape:[i for i,c in enumerate(cases) if c['shape']==shape]
                for shape in ('chain','balanced','fanout')}
    require(len(cases)==len(expected)==len({x['seed'] for x in cases})==24, "start count")
    require(all(len(g)==8 for g in families.values()), "family count")
    measured = {}
    with gzip.open(folder/'audit.jsonl.gz', 'rt',encoding='utf-8') as f:
        for line in f:
            a = json.loads(line)
            i, m = a['instance'], a['method']
            require(a['states']==expected[i] and len(a['steps'])==12, 'audit disagreement')
            require([t['version'] for t in a['steps']] == list(range(7))+[6]*5, 'versions')
            require(all(not t['diff'] for t in a['steps'][7:]), 'invalid write')
            measured[i,m] = a
    require(len(measured)==144,'audit pairs')
    ordered = [(i,m,k) for i,x in enumerate(cases) for m in x['order'] for k in range(6)]
    samples = {}
    with (folder/'batches.jsonl').open(encoding='utf-8') as f:
        for line,key in zip(f,ordered,strict=True):
            row = json.loads(line)
            i,m,b = key
            require(key==(row['instance'], row['method'],row['index']), 'order')
            require(row['states']==expected[i] and measured[i,m]['counts']==row['counts'], 'state')
            require(row['repeats']==pre['estimates'][str(cases[i]['size'])]['count'], 'work')
            samples.setdefault((i,m), []).append(row)
    tick = read('identity.json')['timer']['min_ns']
    starts = []
    for (i,m), batches in samples.items():
        hot = batches[1:]
        n = hot[0]['repeats']
        unit = 1000*6*n  # us per successful revision including initial build, rejection and rollback
        per = [b['cpu_ns']/unit for b in hot]
        wall = [b['wall_ns']/unit for b in hot]
        cold = batches[0]
        require(all(x > 0 for x in wall), "invalid wall timing")
        starts.append(dict(instance=i, method=m, shape=cases[i]['shape'], size=cases[i]['size'],
                           domain=cases[i]['kind'].split('-')[0],
                           hot_cpu_us=median(per), hot_wall_us=median(wall),
                           low=max(min(per)-tick/unit,0), high=max(per)+tick/unit,
                           cold_cpu_us=cold['cpu_ns']/unit, startup_cpu_ms=cold['startup_cpu_ns']/1e6,
                           startup_wall_ms=cold['launch_to_start_ns']/1e6,
                           charge_ns=sum(b['cpu_ns']+b['startup_cpu_ns'] for b in batches),
                           peak=max(b['memory']['commit_peak'] for b in batches),
                           rss=max(b['memory']['resident_peak'] for b in batches),
                           parts={k:median(b['parts_wall_ns'][k]/unit for b in hot)
                                  for k in hot[0]['parts_wall_ns']}, **cold['counts']))
    summary = {}
    for m in METHODS:
        cells = [r for r in starts if r['method']==m]
        summary[m] = dict(
            median={k:median(r[k] for r in cells) for k in
                    ('hot_cpu_us','hot_wall_us','cold_cpu_us','startup_wall_ms','startup_cpu_ms',
                     'wire','reads','recomputed','queries','project_bytes')},
            by_size={n:{k:median(r[k] for r in cells if r['size']==n)
                        for k in ('hot_wall_us','hot_cpu_us','recomputed','wire')} for n in (32,256)},
            parts_us={k:median(r['parts'][k] for r in cells) for k in cells[0]['parts']},
            commit=max(r['peak'] for r in cells), rss=max(r['rss'] for r in cells),
            total_cpu_s=sum(r['charge_ns'] for r in cells)/1e9,
            replay_ms=sum(t['replay_ns'] for i in range(24) for t in measured[i,m]['steps'])/1e6)
    matrix = {(r['instance'],r['method']): r for r in starts}

    def ratio(x, y):
        return Fraction(x,y) if y > 0 else float('inf')

    def pair(m, base, ids):
        both = [(matrix[i,m],matrix[i,base]) for i in ids]
        # Paired work counts agree. Divide integer batch times before unit conversion.
        def hot(i, k):
            return [b['cpu_ns'] for b in samples[i,k][1:]]
        raw = [(hot(i,m),hot(i,base)) for i in ids]
        ratios = [ratio(median(x),median(y)) for x,y in raw]
        low = median(ratio(max(0,min(x)-tick),max(y)+tick) for x,y in raw)
        high = median(ratio(max(x)+tick,min(y)-tick) for x,y in raw)
        return dict(median=float(median(ratios)), low=float(low), high=float(high),
                    censored=sum(not median(x) or not median(y) for x,y in raw),
                    separated=high < 1, worst=float(max(ratios)), best=float(min(ratios)),
                    wall=median(x['hot_wall_us']/y['hot_wall_us'] for x,y in both),
                    wins=sum(k<1 for k in ratios))

    pairs = {}
    for method in METHODS:
        for control in METHODS:
            if method != control:
                pairs[method+'/'+control] = {s:pair(method,control,g) for s,g in families.items()}
    controls = [m for m in METHODS if m != 'BI']
    gate = {}
    for c in controls:
        cells = list(pairs['BI/'+c].values())
        wins = [f for f in cells if f['median'] <= .8]
        gate[c] = dict(speed=len(wins)>=2 and max(r['median'] for r in cells)<=1.1,
                       identifiable_wins=sum(r['separated'] and not r['censored'] for r in wins),
                       amortized=summary['BI']['total_cpu_s'] < summary[c]['total_cpu_s'])
    memory = summary['BI']['commit'] / min(summary[m]['commit'] for m in METHODS if m[0]!='B')
    expand = memory<=1.5 and all(r['speed'] and r['identifiable_wins']>=2 and r['amortized']
                               for r in gate.values())
    result = dict(scope='M0 public only; no architecture selection, learning or v2 validation',
                  starts=starts, summary=summary, pairs=pairs, gate=gate, memory_ratio=memory,
                  expand=expand, timed_episodes=sum(r['repeats'] for b in samples.values() for r in b),
                  timed_batches=len(ordered), pairs_checked=len(samples), timer_tick_ns=tick)
    # A zero denominator means the clock could not discriminate, never report infinite precision.
    return json.loads(json.dumps(result).replace('Infinity','null'))


if __name__ == '__main__':
    import sys
    folder = Path(sys.argv[1])
    data = audit(folder)
    saved = json.loads((folder/'results.json').read_bytes())
    if 'censored' in saved['pairs']['BI/AF']['balanced']:
        require(data == saved, "reduction drift")
    else:
        require(all(data[k]==v for k,v in saved.items() if k not in ('gate','pairs')),
                "historical ledger drift outside known timing correction")
        print('Historical floating-point reduction preserved. Reporting corrected precision.')
    print(json.dumps(dict(pairs=data['pairs_checked'], gate=data['gate'], expand=data['expand'])))
