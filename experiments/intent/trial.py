"""No state passed by memory between sessions. The previous worker must exit first."""
import sys,subprocess,secrets
from launch import lab,HERE
from run import digest,append,require,rows,put

def play(s,dev):
    from market import source
    seeds=['dev-only'] if dev else [secrets.token_hex(24) for _ in range(6)]
    put(s.dir/'draw.json',dict(seeds=seeds,stations=[source(seed,'D' if dev else f'H{i}')
        for i,seed in enumerate(seeds)]))
    prev='empty'
    for n in range(4):
        start=s.job.sample()
        with (s.dir/f'worker-{n}.txt').open('xb') as out:
            proc=subprocess.run([sys.executable,'-B','-X','utf8',str(HERE/'episode.py'),str(s.dir),
                str(n),str(int(dev)),prev],stdout=out,stderr=subprocess.STDOUT,cwd=lab.ROOT,
                timeout=min(150,875-start['wall']-s.prev['wall']))
        require(proc.returncode==0,'worker '+str(n))
        end=s.job.sample()
        state=s.dir/f'state-{n}.json'
        key=digest(state.read_bytes())
        append(s.dir/'sessions.jsonl',dict(index=n,parent=prev,sha=key,bytes=state.stat().st_size,
            cpu=end['cpu']-start['cpu'],wall=end['wall']-start['wall'],exit=proc.returncode))
        prev=key
        s.count=len(rows(s.dir/'attempts.jsonl'))
        s.volume=lab.size(lab.STORE)
        s.guard()

    if dev:
        challenge(s)

def challenge(s):
    from episode import decide,move
    from market import original
    memory=[[0,0,1,1,11]]
    owner=original()[0]
    z=[0,0,1,-1,0,1,3,0,8,owner,3001,3002]
    risky=z.copy()
    risky[8]=24
    missing=z.copy()
    missing[3:5]=[1,-1]
    blocked=z.copy()
    blocked[3:6]=[1,0,0]
    k,v=decide(s,'dev/probe',0,memory,[z,risky,missing,blocked])
    require([a[3] for a in v]==[2,3,4,0],'risk or authority')
    grant=dict(nonce='probe',item=1,version=1,holder=owner,issuer=owner,
              status='open',mask=48,intent='请交付')
    moves=move(grant,v[0][4],dict(actual=0,to=0),z,set())
    require(moves[-1]['box']==owner,'return')
    missing[4]=1
    last,a=decide(s,'dev/target',0,memory,[missing])
    require(a[0][-2:]==[2,3002],'new recipient')
    put(s.dir/'directed.json',dict(calls=[k,last],issued=v,restored=moves,target=a))
