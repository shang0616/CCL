"""No state passed by memory between sessions. The previous worker must exit first."""
import sys,subprocess
from launch import lab,HERE
from run import digest,append,require,rows

def play(s,dev):
    prev='empty'
    for n in range(14):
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

    replay(s)

def replay(s):
    # Read-only controls after all live commitments. Never submit these proposals to the desk.
    log=rows(s.dir/'calls.jsonl')
    for r in log:
        if r['role']!='act':
            continue
        data=r['raw'][0]['input'].copy()
        if data[0]==1:
            data[0]=0
            s.call('replay',r['key'],data)
        elif data[1]==21 and data[2]==4 and data[-4]==-1:
            # Second packet. Remove issuer identities, then remove only its prior signatures.
            anon=data.copy()
            for i in range(1,5):
                anon[-9*i+8]=0
            s.call('anonymous',r['key'],anon)
            s.call('erase',r['key'],[0,17,4]+data[3:105]+data[-36:])
