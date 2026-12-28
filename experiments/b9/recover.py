"""Account for the original interrupted trace, then test only the eleven untouched frames."""
from argparse import ArgumentParser
from common import (HERE, ROOT, SOURCE, need, phase, read, write, options, digest, json)
from run_probe import ALL
from audit import audit,nonempty


def main():
    parser=ArgumentParser()
    parser.add_argument('stage',choices=('review','boundary'))
    args,base=options(parser)
    ledger=[json.loads(line) for line in (base/'usage.jsonl').read_bytes().splitlines()]
    expected=[('hand',1,True),('precheck-01',0,True),('run',14,False)]
    test=args.stage=='boundary'
    if test:
        expected.append(('review',0,True))
    need([(r['action'],r['calls'],r['passed']) for r in ledger]==expected,'phase order')
    files=ALL+[HERE/'recover.py',ROOT/'runtime/bound_input.rs']
    with phase(base,args.stage,11 if test else 0,files,args.ccl.resolve(strict=True) if test else None) as (folder,batch):
        original=read(base/'run/sources.json')
        need(original==read(base/'precheck-01/sources.json'),'preflight identity')
        for path,sha in original.items():
            p=ROOT/path
            if p.parent in (HERE,SOURCE.parent):
                need(digest(base/'run'/(p.name+'.txt'))==sha,'snapshot',path)
            if p not in (HERE/'run_probe.py',HERE/'audit.py'):
                need(digest(p)==sha,'source change',path)
        result=audit(base)
        packets=nonempty()
        need(result['interrupted'] and result['unrun']==list(packets),'failed prefix only')
        if test:
            need(result==read(base/'review/report.json') and
                 read(folder/'environment.json')==read(base/'run/environment.json') and
                 read(folder/'sources.json')==read(base/'review/sources.json'),'drift')
            for name,values in packets.items():
                need(batch.generate('boundary/'+name,SOURCE,values)==[-1],name,'expected -1')
        else:
            write(folder/'report.json',result)


if __name__=='__main__':
    main()
