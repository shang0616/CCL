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
