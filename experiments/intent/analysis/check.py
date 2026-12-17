"""Read-only checks against sealed totals, paired decisions and finite source cohorts."""
from pathlib import Path
from collections import Counter
import base64,hashlib,json,time
ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence/intent'
def load(f):
    return json.loads(f.read_bytes())
def read(d,name):
    return [json.loads(line) for line in (d/(name+'.jsonl')).read_bytes().splitlines()]
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def check(v):
    if not v:
        raise ValueError('audit mismatch')
def main():
    start=time.process_time()
    cpu=wall=peak=calls=volume=0
    for b in sorted(STORE.iterdir()):
        files=[p for p in b.rglob('*') if p.is_file()]
        check({p.relative_to(b).as_posix():sha(p) for p in files if p!=b/'seal.json'}==load(b/'seal.json'))
        v=load(b/'end.json')
        cpu+=v['cpu']
        wall+=v['wall']
        peak=max(peak,v['peak_commit'])
        calls+=v['calls']
        volume+=sum(p.stat().st_size for p in files)
    print('total',calls,cpu,wall,peak,volume)
    d=STORE/'public-01'
    for rel,h in load(d/'start.json')['files'].items():
        check(sha(ROOT/rel)==h)
    check(sha(d/'score.json')==sha(STORE/'verify-01/score.json'))
    print('manifest',sha(d/'seal.json'))
    score=load(d/'score.json')
    print('criteria',{k:v for k,v in score.items() if k not in ('report','changed')})
    for name,m in score['report'].items():
        a=m['all']
        check(sum(g['net'] for g in m['sites'])==sum(g['net'] for g in m['rounds'])==a['net'])
        print(name,[a.get(k,0) for k in ('correct','result_mismatch','result_dispute','hold',
                             'purpose','recipient','wait','fees','net')],[x['net'] for x in m['sites']])
    calls=read(d,'calls')
    stats=Counter()
    roles=Counter()
    durations=Counter()
    for x in calls:
        group=(x['role'],x['key'].split('/')[0][-1])
        info=json.loads(base64.b64decode(x['raw'][0]['stdout64']))
        stats[group]+=info['stats']['steps']
        roles[group]+=1
        durations[group]+=x['duration']
    print('calls, steps, seconds',[(k,roles[k],stats[k],round(durations[k],5)) for k in roles])
    turns=read(d,'turns')
    for j,m in enumerate(('learn','missing')):
        seq=[t for t in turns if t['tag'].split('/')[0][-1]==str(j)]
        events=Counter(t['status'] for t in seq)
        z=score['report'][m]['all']
        check(events['delivered']+events['answer']==z['correct'] and
              events['dispute']+events['mismatch']==z['mistake'] and
              sum(t['cost'] for t in seq)==z['fees'] and
              sum(t['net'] or 0 for t in seq)==z['net'])
        for t in seq:
            if t['status']=='dispute':
                check([a['status'] for a in t['moves']]==['dispute','returned'] and
                      t['moves'][1]['box']==t['before'][9])
        print(m,events,Counter((t['act'],t['reply']) for t in seq if t['status']=='open'))
    cards=load(d/'draw.json')['stations']
    same=Counter()
    rights=Counter()
    for station in cards:
        profiles=[]
        for pack in station['requests']:
            profiles.append({tuple(x['visible'][1:3]):x['actual'] for x in pack})
        for c,y in profiles[0].items():
            if profiles[1][c]!=-2:
                same['people']+=int(y!=profiles[1][c])
                same['pairs']+=1
            same['changed']+=int(y!=profiles[2][c])
        for r in station['requests'][3]:
            if not r['visible'][5]:
                rights[r['actual']]+=1
    print('paired context',same,'without grant',rights)
    print('checks CPU',time.process_time()-start)
if __name__=='__main__':
    main()
