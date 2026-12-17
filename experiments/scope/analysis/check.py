"""Inspect the existing runs. Does not start an experiment or write results."""
import time,json,hashlib,base64
from collections import Counter
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
STORE=ROOT/'docs/evidence/scope'
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):
    return json.loads(p.read_bytes())
def rows(p):
    return [json.loads(s) for s in p.read_bytes().splitlines()]
def check(ok):
    if not ok:
        raise ValueError('cross-check failed')

def main():
    start=time.process_time()
    cpu=wall=peak=n=volume=0
    for folder in sorted(STORE.iterdir()):
        files=[p for p in folder.rglob('*') if p.is_file()]
        check(read(folder/'seal.json')=={p.relative_to(folder).as_posix():sha(p) for p in files
                                       if p!=folder/'seal.json'})
        v=read(folder/'end.json')
        cpu+=v['cpu']
        wall+=v['wall']
        peak=max(peak,v['peak_commit'])
        n+=v['calls']
        volume+=sum(p.stat().st_size for p in files)
    print('cumulative',n,cpu,wall,peak,volume)
    d=STORE/'public-01'
    for key,value in read(d/'start.json')['files'].items():
        check(sha(ROOT/key)==value)
    print('public',sha(d/'seal.json'))
    check(sha(d/'score.json')==sha(STORE/'verify-01/score.json'))
    v=read(d/'score.json')
    print(v['paired'],v['delta'],v['adopt'])
    calls=rows(d/'calls.jsonl')
    actions=rows(d/'actions.jsonl')
    plans=rows(d/'plans.jsonl')
    for name,r in v['report'].items():
        g=r['groups']['all']
        check(g['net']==8*(g['done']+g['history']-g.get('dispute',0))-g['scope']-g['current'])
        print(name,g,[r['groups'][x]['net'] for x in ('tickets','meetings','steady','drift','once','silent')])
    for i,label in enumerate(('scope','simple')):
        def belongs(key):
            return key.split('/')[0].endswith(str(i))
        a=[r for r in actions if belongs(r['key'])]
        check(sum(r['credit'] for r in a)==v['report'][label]['groups']['all']['net'])
        q=[t for r in plans if belongs(r['key']) for t in r['questions']]
        check(sum(len(t['mutants']) for t in q)==len(q)*3)
        print(label,len(q),len(set(t['text'] for t in q)),Counter(t['response'] for t in q if '适用范围' in t['text']))
        groups=Counter()
        for t in a:
            if t['status']=='history':
                key=t['key'].split('/')[0]+'/0'
                original=next(x for x in a if x['key']==key and x['slot']==t['slot'])
                check(original['status']=='done' and original['decision'][5]==t['decision'][5])
            if t['status']=='dispute':
                check(len(t['result'])==2)
            groups[t['status']]+=1
        print('actions',groups)
        for role in ('scope','e1','without'):
            records=[r for r in calls if belongs(r['key']) and
                ('without' if r['key'].endswith('/without') else r['role'])==role]
            print(role,len(records),sum(json.loads(base64.b64decode(r['raw'][0]['stdout64']))['stats']['steps']
                                for r in records),round(sum(r['duration'] for r in records),4))
    print('check CPU',time.process_time()-start)
if __name__=='__main__':
    main()
