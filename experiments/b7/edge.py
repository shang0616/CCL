"""One post-review falsification. Never append a case to the B7 comparison.

Use the same cumulative budget. One legal pair, three calls at most, in order:
rebuild it with T, verify it with B4, run V to its original limit. No application
on the V path. Stop there even if the old receiver cannot classify the response.
"""
import argparse
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from run_probe import (Batch, budget, BASE, ROOT, HERE, ENV, B4, V, M, T, APP, BUILD,
                       FULL, words, manifest, machine, direct, verifier, bind, link,
                       require, digest, read, write)
from review import records, verify_execution


def material(base):
    rows=iter(records(base/'run/raw.jsonl.gz'))
    a,b=next(rows),next(rows)
    require((a.name,b.name)==('seed/T','seed/V'),'seeds')
    labels=[*range(47,13,-1),48,*range(13,0,-1),*range(49,115)]
    src=[x for k in labels for x in (0,k,0,0)]+[5,1,0,0]
    inv=sum(prior>k for j,k in enumerate(labels) for prior in labels[:j])
    n=len(labels)
    pairs=n*(n-1)//2
    # Per-label fixed work, plus repeated comparisons with preceding names.
    t=52+34*n+4*pairs+inv
    v=55+19*n+10*pairs-inv
    require(len(set(labels))==n==114 and inv==1094 and v==FULL+1,'hand count')
    return a.result[4:],b.result[4:],src,dict(labels=n,inversions=inv,t=t,v=v)


def inspect(base):
    t,v,s,counts=material(base)
    first,ref,last=records(base/'countercheck/raw.jsonl.gz')
    image=first.result[4:]
    data=verifier(s,image)
    require([r.name for r in (first,ref,last)]==['edge/T','edge/B4','edge/V'],'calls')
    require(first.frame==machine(t,s,BUILD) and ref.frame==direct(s,image,[],APP)
            and last.frame==machine(v,data,[FULL,1,0]),'inputs')
    require([first.program,ref.program,last.program]==[M.name,B4.name,M.name],'entries')
    verify_execution(first,words(T),t,s,BUILD)
    verify_execution(ref,s,image,[],APP)
    verify_execution(last,words(V),v,data,[FULL,1,0])
    require(first.result==[0,counts['t'],4,0,4,1,0,0] and ref.result==[0,1,0,0]
            and last.result==[5,FULL,1,0],'unexpected evidence')
    request=bind(s,image,[],FULL)
    try:
        status=link(request,True,request,last.result,archived=True)
    except ValueError as error:
        require(error.args==('unusable verification response',last.result),'different exception')
        status='unclassified'
    require(link(request,True,request,last.result)=='unresolved','offline receiver regression')
    return dict(hand=counts,words=len(data),baseline=ref.result,validator=last.result,
                observed=status,expected='unresolved',application_calls=0,
                s0_steps=sum(r.steps for r in (first,ref,last)))


def run(base,exe):
    budget.HERE,budget.BASE=HERE,base
    require(manifest()==read(base/'run/sources.json') and digest(exe)==read(ENV)['s0'],'identity')
    require(read(base/'review/independent.json')['calls']==77,'previous run')
    with budget.action('countercheck',3) as (folder,account,meter):
        t,v,s,counts=material(base)
        write(folder/'plan.json',dict(hand=counts,source=s,limit=FULL,expected=[5,FULL,1,0],
              s0=digest(exe),script=digest(Path(__file__)),raw=digest(base/'run/raw.jsonl.gz')))
        with TemporaryDirectory(dir=ROOT/'target',prefix='b7-edge-') as tmp:
            work=Path(tmp)
            for name,program in [('reference',B4),('machine',M)]:
                (work/name).mkdir()
                (work/name/program.name).write_bytes(program.read_bytes())
            with gzip.open(folder/'raw.jsonl.gz','wt',encoding='utf8') as stream:
                batch=Batch(exe,work,meter,stream,account)
                try:
                    product=batch.send('edge/T',M,machine(t,s,BUILD))
                    require(product[:4]==[0,counts['t'],4,0],'build',product)
                    image=product[4:]
                    reply=batch.send('edge/B4',B4,direct(s,image,[],APP))
                    require(reply==[0,1,0,0],'baseline',reply)
                    batch.send('edge/V',M,machine(v,verifier(s,image),[FULL,1,0]))
                finally:
                    write(folder/'cost.json',batch.cost)
        result=inspect(base)
        write(folder/'finding.json',result)
        print(result)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--trial')
    parser.add_argument('--ccl',type=Path,default=ROOT/'target/gen2-governance-01/build/release/ccl.exe')
    args=parser.parse_args()
    base=BASE
    if args.trial is not None:
        require(args.trial.isascii() and args.trial.isalnum(),'trial')
        base=ROOT/'target'/('b7-'+args.trial)
        require(base.resolve().parent==(ROOT/'target').resolve(),'path')
    if args.record:
        run(base,args.ccl.resolve(strict=True))
    else:
        result=inspect(base)
        require(result==read(base/'countercheck/finding.json'),'changed')
        print(json.dumps(result))
