"""Only static objects. No linking or loading. Use a new --trial identifier to reproduce."""
from argparse import ArgumentParser
from zipfile import ZipFile,ZipInfo
from time import perf_counter_ns
import json

from common import (FILES, HERE, SOURCE, EMIT, PACK, frame, read, write, sources, history, stream,
                    leaf, invalid, manifest, need, phase, check, options)
from audit import audit,llvm,template,table,exercise,nonempty
from hand import fixture

ALL=[*FILES,HERE/'run_probe.py',HERE/'audit.py']


def asm(pair):
    # No offsets or raw COFF header given to either writer.
    lines=['.text','.p2align 4,0x90']
    for label,blob in pair:
        lines.extend(['.globl '+label,label+':','.byte '+','.join(map(str,blob)),'.p2align 4,0x90'])
    return ('\n'.join(lines)+'\n').encode('ascii')


def external(batch,name,pair):
    batch.call('as/'+name,'as',['--64','-o','as.obj','pair.s'],{'pair.s':asm(pair)})
    obj=(batch.work/'as.obj').read_bytes()
    return llvm(batch.llvm('control/'+name,obj),pair,False)


def preflight(base,folder,batch):
    pairs=history()
    items={row['name']:raw for row,raw in stream(base/'hand/raw.jsonl.gz')}
    original=manifest('base',pairs)
    expected=llvm(items['hand']['stdout'],original,True)
    need(items['hand']['pair.obj']==fixture(original),'hand input')
    # Require the reader to report exactly the wrong binding under the original names.
    wrong=[('beta',original[0][1]),('alpha',original[1][1])]
    swapped=llvm(items['swap']['stdout'],wrong,False)
    need(swapped['offsets']==dict(alpha=16,beta=0),'unobserved swap')
    # Separate dry fixture for the external control. The main cases are still untouched.
    control=[('firstlabel',pairs['k129/1']),('second',pairs['x_y/1'])]
    other=external(batch,'dry',control)
    need(other['offsets']==dict(firstlabel=0,second=32),'as dry')
    need(len(PACK['pairs'])==11 and len(PACK['fresh'])==2 and len(invalid(original))==12,'counts')
    write(folder/'plan.json',dict(first=expected,swap=swapped,gnu=other,
          labels=list(PACK['pairs']),calls=2+11+11,excluded='empty file fails at S0 input before frame',tool_calls=11*3))


def run(folder,batch):
    leaves=history()
    for key,p in PACK['fresh'].items():
        blob=bytes(batch.generate('fresh/'+key,EMIT,[1]+p))
        leaf.check(p,blob)
        leaves[key]=blob
    objects={}
    timing={}
    with ZipFile(folder/'objects.zip','x') as archive:
        for name in PACK['pairs']:
            pair=manifest(name,leaves)
            start=perf_counter_ns()
            packet=frame(pair)
            encoded=bytes(packet)
            tab_ns=perf_counter_ns()-start
            need(table(encoded)==pair,'table')
            seq=batch.generate('object/'+name,SOURCE,packet)
            obj=objects[name]=bytes(seq)
            start=perf_counter_ns()
            decision=check(obj,pair)
            check_ns=perf_counter_ns()-start
            archive.writestr(ZipInfo(name+'.obj'),obj)
            observed=llvm(batch.llvm('inspect/'+name,obj),pair,True)
            other=external(batch,name,pair)
            need(observed['offsets']==other['offsets']==decision['offsets'],name,'offsets')
            start=perf_counter_ns()
            copied=template(objects['base'],pair)
            timing[name]=dict(table_ns=tab_ns,check_ns=check_ns,template_ns=perf_counter_ns()-start)
            if copied is not None:
                check(copied,pair)
    for key,frame_in in nonempty().items():
        need(batch.generate('invalid/'+key,SOURCE,frame_in)==[-1],key,'invalid')
    write(folder/'timing.json',timing)
    write(folder/'mutants.json',exercise(objects,leaves))
    need(batch.seq==57,'call count')


def main():
    parser=ArgumentParser()
    parser.add_argument('stage',choices=('precheck','run','review'))
    args,base=options(parser)
    ledger=[json.loads(line) for line in (base/'usage.jsonl').read_bytes().splitlines()]
    passed=[r['action'] for r in ledger if r['passed']]
    need(passed[0]=='hand' and sources(FILES)==read(base/'hand/sources.json'),'hand drift')
    stage=args.stage
    if stage=='precheck':
        need(passed==['hand'],'precheck order')
        stage=f'precheck-{len(ledger):02}'
    else:
        need(len(passed)>1 and passed[1].startswith('precheck-') and
             passed[2:]==([] if stage=='run' else ['run']),'phase order')
        need(sources(ALL)==read(base/passed[1]/'sources.json'),'input drift')
    exe=args.ccl.resolve(strict=True) if stage!='review' else None
    with phase(base,stage,24 if stage=='run' else 0,ALL,exe) as (folder,batch):
        if batch is not None:
            need(read(folder/'environment.json')==read(base/'hand/environment.json'),'tool change')
        if stage=='review':
            report=audit(base)
            need(report['controls']==read(base/'run/mutants.json'),'mutation drift')
            write(folder/'report.json',report)
        elif stage=='run':
            run(folder,batch)
        else:
            preflight(base,folder,batch)


if __name__=='__main__':
    main()
