"""Post hoc check of an unexpected tie using the delivered logs only."""
import sys, time, traceback, shutil
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/'v1'))
from run import Meter, STORE, rows, get, require, size, check_seal, hashes, put
from itertools import product
from fractions import Fraction

def run(folder):
    public=STORE/'public-01'
    states=get(public/'state.json')
    out=[]
    for k,z,c in product(range(4),range(2),range(2)):
        w=f'w{k}{z}'
        # Read the raw persisted arm records in reverse; no access to future or RNG.
        history=rows(public/(w+'.jsonl'))
        last=[]
        for a in (0,1):
            event=next(d['event'] for d in reversed(history)
                       if d['event']['arm']==a and d['event']['c']==c)
            last.append([event['t'],event['receipt']['v']])
        recent=int(last[0][0]!=last[0][1] and last[1][0]==last[1][1])
        decisions=[r for r in states if r['world']==w and r['public']['c']==c]
        assert len(decisions)==4
        assert all(r['offline']['recent']==recent==r['arms']['conditional']==r['high'] for r in decisions)
        out.append(dict(world=w,condition=c,last=last,arm=recent))
    # In a pair, both last-sample choices correct iff the fast-B side chooses B
    # and the fast-A side chooses A. The two sides reuse the same independent draws.
    cases=[]
    for ua,ub in product(range(5),repeat=2):
        a_side=int((ub<1)>(ua<4))
        b_side=int((ub<4)>(ua<1))
        cases.append([ua,ub,a_side,b_side])
    both=Fraction(sum(a==0 and b==1 for _,_,a,b in cases),25)
    preferred=Fraction(sum((a==0)+(b==1) for _,_,a,b in cases),50)
    assert both==Fraction(3,5) and preferred==Fraction(4,5)
    put(folder/'recent.json',dict(last=out,pairs=cases,both=str(both),one=str(preferred),
         all_eight=float(both**8),expected=float((preferred*4+1-preferred)/5)))
    # Redact receipt content, employer identity, and side. Compare legal observations
    # and every live CCL selection frame with feedback fields masked.
    raw=rows(public/'calls.jsonl')
    test=rows(public/'test.jsonl')
    by={r['key']:r for r in test}
    masked=0
    for x in test:
        key=x['key']
        if key[2]!='0' or key[1]=='5':
            continue
        y=by[key[:2]+'1'+key[3:]]
        assert dict(x['request'],world=y['request']['world'])==y['request']
        def hide(r):
            frame=raw[r['choice']['call']-1]['raw'][0]['input'][:]
            for j in range(4,len(frame),5):
                assert frame[j]==1
                frame[j+4]=None
            return frame
        assert hide(x)==hide(y)
        masked+=1
    assert masked==160
    assert len(set(r['key'] for r in rows(public/'commits.jsonl')))==576
    # Demand invariance of all public outputs with the same chooser input.
    same={}
    for row in raw:
        r=row['raw'][0]
        if row['role']!='e1':
            assert same.setdefault(r['sha'],r['stdout64'])==r['stdout64']
    put(folder/'isolation.json',dict(equal_without_age=masked,unique_frames=len(same),
           chooser_invocations=576,commits=576))
    import subprocess
    with (folder/'example.txt').open('xb') as f:
        subprocess.run([sys.executable,'-B','-X','utf8',str(Path(__file__).with_name('view.py')),'w00','19'],
                       check=True,stdout=f,stderr=subprocess.STDOUT,timeout=5)

def main():
    job=Meter()
    done=[]
    for batch in STORE.iterdir():
        check_seal(batch)
        done.append(get(batch/'end.json'))
    require(sum(x['cpu'] for x in done)<870 and sum(x['wall'] for x in done)<1760
            and size(STORE)<57*2**20 and not sys.flags.optimize,'budget')
    d=STORE/'contrast-01'
    d.mkdir()
    status='error'
    try:
        shutil.copyfile(__file__,d/'contrast.py')
        run(d)
        status='ok'
    except BaseException:
        (d/'failure.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
    finally:
        result = dict(**job.sample(),status=status,calls=0,finish=time.time())
        put(d/'end.json',result)
        put(d/'seal.json',hashes(d))
        print(result)

if __name__=='__main__':
    main()
