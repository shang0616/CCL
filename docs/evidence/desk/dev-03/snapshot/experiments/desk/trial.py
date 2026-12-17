"""New interpreter process for each session, within the R1 Job. No expected labels sent."""
from pathlib import Path
import json,sys,subprocess,os
from launch import HERE,lab
from run import require,put,get,append,packed
from cases import DEV,PUBLIC

def worker(name):
    import deskcore
    from deskcore import Desk,Memory
    d=lab.STORE/name
    require(d.parent==lab.STORE and not (d/'seal.json').exists() and (d/'start.json').is_file(),'batch')
    data=json.loads(sys.stdin.buffer.read())
    s=lab.Session(d,get(d/'start.json')['mode'])
    session=Desk(s,Memory(d/'local.json'))
    actual=deskcore.change
    invoked=[]
    def counted(*args):
        result=actual(*args)
        invoked.append([session.serial,list(args),result])
        return result
    deskcore.change=counted
    last=data['prev']
    log=[]
    for line in data['commands']:
        if line in ('@','@space','@punct'):
            line='确认 '+last+{'@':'','@space':' ','@punct':'。'}[line]
        resp=session.respond(line)
        last=resp.get('token',last)
        entry=dict(input=line,response=resp,text=session.doc,scope=session.scope(),
                   revision=session.rev,events=len(session.mem.records),calls=s.count)
        append(d/'turns.jsonl',entry)
        log.append(entry)
    result=dict(pid=os.getpid(),log=log,prev=last,writes=session.writes,invoked=invoked,
                records=session.mem.records)
    sys.stdout.buffer.write(packed(result))

def play(s,dev):
    last='not-issued'
    for i,case in enumerate(DEV if dev else PUBLIC):
        proc=subprocess.run([sys.executable,'-B','-X','utf8','-c',
             'from trial import worker;import sys;worker(sys.argv[1])',s.dir.name],cwd=HERE,
             input=packed(dict(commands=[r[0] for r in case],prev=last)),capture_output=True,timeout=45)
        if proc.returncode:
            put(s.dir/f'failure-{i}.json',dict(stderr=proc.stderr.decode(),exit=proc.returncode))
            raise RuntimeError(proc.stderr.decode())
        result=json.loads(proc.stdout)
        put(s.dir/f'session-{i}.json',result)
        s.count=result['log'][-1]['calls']
        s.guard()
        last=result['prev']
