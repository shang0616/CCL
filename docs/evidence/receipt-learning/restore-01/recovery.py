"""Fresh-process checkpoint tests on the development world only. No new score."""
import sys, os, time, traceback, shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'v1'))
from run import (STORE, Meter, Session, put, append, sources, hashes, digest, get, rows,
                 check_seal, require, size)

def exercise(s):
    from chain import restore, observe, choose, sha
    from world import World
    from audit import Audit, rebuild
    src = STORE/'dev-01'
    w = 'w00'
    path = src/(w+'.jsonl')
    head = get(src/'checkpoint.json')[w]['head']
    old = rows(src/'test.jsonl')[0]
    assert old['key']=='w00/17/conditional'
    q = old['request']
    start = time.perf_counter()
    errors = []
    for issue in ['wrong-world','bad-head','broken-parent','schema','payload']:
        fake = rows(path)
        if issue=='broken-parent':
            fake[7]['parent']='0'*64
        if issue=='schema':
            fake[7]['schema']='receipts/2'
        if issue=='payload':
            fake[7]['event']['receipt']['value'] ^= 1
        trial = s.dir/(issue+'.jsonl')
        for row in fake:
            append(trial,row)
        try:
            restore(trial,head if issue!='bad-head' else '0'*64,'w01' if issue=='wrong-world' else w)
        except RuntimeError as err:
            errors.append([issue,str(err)])
        else:
            raise AssertionError(issue)
    put(s.dir/'rejected.json',errors)
    data = get(src/(w+'.json'))
    assert sha(data)==get(src/'checkpoint.json')[w]['env']
    for name in ['from-disk','revoke','restore']:
        # Copy-on-write fork. A retraction affects future statistics only.
        hist,io = restore(path,head,w)
        if name=='revoke':
            hist += [dict(x,kind=8) for x in hist if x['c']==q['c'] and x['arm']==0
                     and x['t']==x['receipt']['v']]
        env = World(data)
        for _ in range(17):
            env.step()
        dec = choose(s,name,q,hist)
        ev,proof = observe(s,name,q,dec['arm'],set(),env.read)
        append(s.dir/'recovery.jsonl',dict(key=name,request=q,parent=head,read_s=io,
               history=hist,choice=dec,event=ev,proof=proof))
    audit = Audit(s.dir)
    for row in rows(s.dir/'recovery.jsonl'):
        key = row['key']
        audit.choice(key,row['choice'],q,row['history'])
        audit.fact(key,q,row['event'],row['proof'])
        assert row['event']['receipt']==rebuild(data,q,row['choice']['arm'])
        if key!='revoke':
            assert row['event']==old['event']
            for col in ['choice','proof']:
                assert row[col]==dict(old[col],call=row[col]['call'])
    assert not audit.calls and not audit.tickets
    check_seal(src)
    put(s.dir/'checked.json',dict(seconds=time.perf_counter()-start,timing=audit.timing,
                                  archive=digest((src/'seal.json').read_bytes()),old=old))

def main():
    job = Meter()
    prior = dict(cpu=0,wall=0,calls=0)
    for d in STORE.iterdir():
        check_seal(d)
        e = get(d/'end.json')
        for k in prior:
            prior[k]+=e[k]
    require(prior['cpu']<830 and prior['wall']<1720 and prior['calls']<=1594
            and size(STORE)<57*2**20 and not sys.flags.optimize,'budget')
    folder = STORE/'restore-01'
    folder.mkdir()
    status = 'error'
    try:
        files = sources()
        assert files==get(STORE/'dev-01'/'start.json')['files']
        shutil.copyfile(__file__,folder/'recovery.py')
        put(folder/'start.json',dict(prior=prior,files=files,pid=os.getpid(),start=time.time()))
        exercise(Session(folder,'restore'))
        assert sources()==files
        status='ok'
    except BaseException:
        (folder/'failure.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
    finally:
        attempts = folder/'attempts.jsonl'
        count = len(rows(attempts)) if attempts.exists() else 0
        result = dict(**job.sample(),calls=count,status=status,finish=time.time())
        put(folder/'end.json',result)
        put(folder/'seal.json',hashes(folder))
        print(result)

if __name__=='__main__':
    main()
