"""Public probe. Replays require a fresh --trial name. Original stages are append-only."""
import argparse
from pathlib import Path
import re

from bench import ROOT, ENV, batch, need, write


def memory(rows):
    events = []
    for k, slot, version, val, world, lo, hi, query in rows:
        if k > 0:
            events += [k,slot,version,0 if k==10 else slot,world,lo,hi,query,val,0,0]
    n = len(events)//11
    return [n,1,5,0,n,0,0,0,*events]


def pre(folder, call):
    maxima = [int(call('max/'+str(i),'stats',ns)[3]) for i,ns in enumerate(([4],[4,9]))]
    need(maxima == [4,9], maxima)
    stale = call('old','use',[1,maxima[0],4,9])
    fresh = call('current','use',[1,maxima[1],4,9])
    need(stale==['E_BOUNDS'] and fresh==['5'],stale,fresh)
    rows = [(1,1,1,1,1,1,9,0),(4,2,1,-1,1,1,9,0),(1,3,1,-1,2,1,9,0),
            (1,4,1,-1,1,1,9,0),(10,4,1,0,0,0,0,0)]
    states = [int(call('state/'+str(i),'memory',memory(rows[:i]))[-4]) for i in range(1,6)]
    need(states==[1,1,1,3,1],states)
    used = [call('try/'+str(i),'use',[s,4,4]) for i,s in enumerate(states)]
    need(used==[['2'],['2'],['2'],['0'],['2']],used)
    write(folder/'result.json',dict(maxima=maxima,stale=stale,fresh=fresh,states=states,used=used))


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('stage',choices=['pre','open','resume','isolate','audit'])
    p.add_argument('--exe',type=Path,default=Path(ENV['s0']))
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--trial')
    group.add_argument('--record',action='store_true')
    opt = p.parse_args()
    if opt.record:
        base = ROOT/'docs/evidence/reuse'
    else:
        need(re.fullmatch('[a-zA-Z0-9_-]{1,40}',opt.trial), 'trial name')
        base = ROOT/'target'/('reuse-'+opt.trial)
    with batch(base,opt.stage,opt.exe.resolve()) as (folder,call):
        if opt.stage=='pre':
            pre(folder, call)
        else:
            from series import run
            run(folder,call,opt.stage,memory)
