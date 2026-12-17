"""Cost and falsification diagnostics, no CCL execution or grading changes."""
from pathlib import Path
import sys, os, time, traceback, shutil, subprocess, gzip, csv
sys.path.insert(0,str(Path(__file__).parent/'v1'))
from run import Meter,get,rows,put,STORE,check_seal,hashes,packed,require,size,digest
from collections import Counter

def diagnostics(folder):
    d = STORE/'public-01'
    state = get(d/'state.json')
    lesson = get(d/'lessons.json')
    scores = get(d/'score.json')
    main = state[:64]
    assert len(state)==96 and len(lesson)==192
    tests = rows(d/'test.jsonl')
    agency = {}
    for b in ['conditional','empty','global','wrong']:
        group = [r for r in tests if r['request']['branch']==b]
        assert len(group)==96
        values = Counter()
        for i,(x,r) in enumerate(zip(state,group)):
            if i>=64:
                break
            p = r['proof']
            arm = r['event']['arm']
            values.update(queries=1,unknown=int(p['answer'] is None),
                 wrong=int(p['answer']!=None and p['answer']!=x['truth']),
                 missed=int(not x['ok'][arm] and x['ok'][1-arm]),
                 abstain=int(bool(x['ok'][arm]) and p['answer']==None),
                 neither=int(not any(x['ok'])),
                 same_value_stale=int(not x['ok'][arm] and x['available'][arm]['value']==x['truth']),
                 high=int(arm==x['high']),equal_margin=int(r['choice']['margin']==0))
        agency[b]=values
    difference = {}
    for b in ['empty','wrong','global','law','recent','frequency','A','B']:
        difference[b]=dict(Counter(str(x['points']['conditional']-x['points'][b]) for x in main))
    costs = {}
    for segment,sub in [('main',lesson[:128]),('global',lesson[128:160]),('null',lesson[160:])]:
        costs[segment] = dict(queries=len(sub),hits=sum(x['ok'] for x in sub),
           law=sum(x['both'][x['high'] or 0]['v']==int(x['key'].split('/')[1]) for x in sub),
           best_fixed=max(sum(x['both'][i]['v']==int(x['key'].split('/')[1]) for x in sub) for i in (0,1)))
    paid = rows(d/'teach.jsonl')
    loads = rows(d/'loads.jsonl')
    calls = rows(d/'calls.jsonl')
    io = dict(bytes=sum(x['bytes'] for x in loads),min_bytes=min(x['bytes'] for x in loads),
              max_bytes=max(x['bytes'] for x in loads),read=sum(x['read_s'] for x in loads),
              write=sum(x['write_s'] for x in paid),clock=sum(x['clock_s'] for x in loads))
    timing={}
    for c in calls:
        phase=c['phase']+'/'+c['role']
        if c['phase']=='test':
            phase+='/'+c['key'].split('/')[-1]
        x=c['raw'][0]
        timing.setdefault(phase,Counter()).update(n=1,cpu=x['job_cpu'],wall=x['wall'],bridge=c['duration'])
    changes = rows(STORE/'dev-01/change.jsonl')
    post = changes[8:]
    drift = dict(extra_reads=len(post),wrong_preferences=sum(
        x['update']['arm']==0 for x in changes[7:-1]),after=[x['update']['arm'] for x in post],
        hits=sum(x['proof']['answer'] is not None for x in post))
    put(folder/'costs.json',dict(agency=agency,difference=difference,teaching=costs,io=io,timing=timing,drift=drift))
    with (folder/'decisions.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f)
        names=list(state[0]['points'])
        w.writerow(['world','t','load','item','fast','A current','B current','chosen','truth']+names)
        for x in state:
            w.writerow([x['world'],x['t'],x['public']['c'],x['public']['item'],x['high'],*x['ok'],
                        x['arms']['conditional'],x['truth']]+[x['points'][m] for m in names])
    assert scores['primary']['conditional']==64-agency['conditional']['unknown']

def main():
    job=Meter()
    log = {}
    for d in STORE.iterdir():
        check_seal(d)
        log[d.name]=dict(**get(d/'end.json'),bytes=size(d),seal=digest((d/'seal.json').read_bytes()))
    require(sum(x['cpu'] for x in log.values())<870 and sum(x['wall'] for x in log.values())<1760
            and size(STORE)<54*2**20 and not sys.flags.optimize,'budget')
    folder=STORE/'account-01'
    folder.mkdir()
    status='error'
    try:
        put(folder/'prior.json',log)
        for p in [Path(__file__),Path(__file__).with_name('view.py')]:
            shutil.copyfile(p,folder/p.name)
        with (folder/'demo.txt').open('xb') as f:
            subprocess.run([sys.executable,'-B','-X','utf8',str(Path(__file__).with_name('view.py'))],
                           stdout=f,stderr=subprocess.STDOUT,check=True,timeout=6)
        diagnostics(folder)
        count=0
        with gzip.open(folder/'calls.jsonl.gz','wb') as out:
            for name,entry in sorted(log.items()):
                if entry['calls']:
                    calls=rows(STORE/name/'calls.jsonl')
                    assert len(calls)==entry['calls']
                    for x in calls:
                        out.write(packed(dict(batch=name,**x))+b'\n')
                        count+=1
        with gzip.open(folder/'calls.jsonl.gz','rb') as src:
            assert sum(1 for _ in src)==count
        status='ok'
    except BaseException:
        (folder/'failure.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
    finally:
        result = dict(**job.sample(),status=status,calls=0,finish=time.time())
        put(folder/'end.json',result)
        put(folder/'seal.json',hashes(folder))
        print(result)

if __name__=='__main__':
    main()
