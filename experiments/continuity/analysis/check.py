"""Read-only accounting; no policy rerun, no new batch, no writes."""
from pathlib import Path
import base64,json,hashlib,time
from collections import Counter

root=Path(__file__).resolve().parents[3]
store=root/'docs/evidence/continuity'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def get(p):
    return json.loads(p.read_bytes())
def lines(p):
    return [json.loads(s) for s in p.read_bytes().splitlines()]
def check(ok):
    if not ok:
        raise ValueError("accounting mismatch")

def main():
    start=time.process_time()
    cpu=wall=peak=calls=volume=0
    for d in sorted(store.iterdir()):
        files=[p for p in d.rglob('*') if p.is_file()]
        check(get(d/'seal.json')=={p.relative_to(d).as_posix():sha(p)
                                  for p in files if p!=d/'seal.json'})
        volume+=sum(p.stat().st_size for p in files)
        status=get(d/'end.json')
        print(d.name,status['status'],status['calls'],status['cpu'],status['wall'])
        cpu+=status['cpu']
        wall+=status['wall']
        peak=max(peak,status['peak_commit'])
        calls+=status['calls']
    print('cumulative',calls,round(cpu,6),round(wall,6),peak,volume)
    d=store/'public-01'
    for name in ('score.json','outcomes.jsonl'):
        check(sha(d/name)==sha(store/'verify-01'/name))
    for key,value in get(d/'start.json')['files'].items():
        check(sha(root/key)==value)
    print('public seal',sha(d/'seal.json'))
    scores=get(d/'score.json')['scores']
    events=lines(d/'outcomes.jsonl')
    check(len(events)==552)
    tally=Counter()
    for event in events:
        for m,v in event['predictions'].items():
            status='hold' if v is None else 'ok' if v==event['truth'] else 'bad'
            tally[m,status]+=1
    for m,v in scores['all'].items():
        a,b,c=(tally[m,s] for s in ('ok','bad','hold'))
        check([a,b,c,a-3*b-(240 if m=='noProbe' else 264)]==v)
        check([sum(scores['b'+str(k)][m][i] for k in range(12)) for i in range(4)]==v)
        print(m,v, [scores['family'+str(f)][m][-1] for f in range(3)])
    logs=lines(d/'calls.jsonl')
    for t in ('learn','e1'):
        calls=[r for r in logs if r['role']==t]
        print(t,len(calls),round(sum(r['duration'] for r in calls),5),
              sum(json.loads(base64.b64decode(r['raw'][0]['stdout64']))['stats']['steps'] for r in calls))
    states=[get(d/f'state-{i}.json') for i in range(9)]
    print('pids',[r['pid'] for r in states],'restored seconds',sum(r['load_seconds'] for r in states[1:]))
    print('checkpoint bytes',[r['bytes'] for r in lines(d/'sessions.jsonl')])
    print('check CPU',time.process_time()-start)
if __name__=='__main__':
    main()
