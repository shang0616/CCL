"""Predeclared, separate downstream challenge, reusing B2d's meter and budget."""
from base64 import b64decode
import gzip
import json
from pathlib import Path

import probe
from probe import BASE, EX, HERE, Product, check, encode, oracle, parse, put

PRIOR=BASE/'public-01'
CHALLENGE=[4,1,0,27011]*20+[1,2,-37,0,6,2,0,0,0,27011,0,0,1,2,92,0,6,2,0,0,5,1,0,0]


def prefix_image():
    with gzip.open(PRIOR/'raw.jsonl.gz') as f:
        entry={r['role']:b64decode(r['raw']['stdout']) for r in map(json.loads,f) if r['name']=='G2-to-P'}
    alt=list(map(int,json.loads(entry['s0-bridge'])['output'][4:]))
    check(alt==parse(entry['native']),'prefix identity')
    return Product(entry['native'],alt)


def hosted(b,key,vm,program,data,n,cap=512):
    words=parse(program)
    check(oracle.legal(words,8) and n+16<=300,'host contract')
    src=[len(words),65536,cap,n,*words,*data]
    return b.execute(key,vm,src,8,n+16)


def challenge(b):
    b.prepare()
    table=(PRIOR/'table.words').read_bytes()
    vm=(PRIOR/'vm.words').read_bytes()
    prefix=prefix_image()
    for artifact,src in ((prefix,'prefix'),(table,'table'),(vm,'interpreter')):
        check(parse(artifact)==oracle.assemble(parse((EX/(src+'.ma')).read_bytes())),src,'identity')
    expect=oracle.assemble(CHALLENGE)
    check(expect and len(CHALLENGE)==(600-len(parse(table))-4)//2,'transfer size')
    for name,program,n in [('P',prefix,0),('T',table,16)]:
        state,generated=b.execute(name+'-direct',program,CHALLENGE,8,n)
        check(state==0 and parse(generated)==expect,'standalone',name)
        state,out=hosted(b,name+'-hosted',vm,program,CHALLENGE,n)
        if state==5:
            check(not out,name,'partial')
            continue
        check(not state and out==generated,name,'artifact')
        for data,answer in [([],[-37,92]),([-3],[92])]:
            status,result=hosted(b,name+'-apply-'+str(len(data)),vm,out,data,0)
            check(status==0 and parse(result)==answer,name,'use')
    # Same valid prefix with three distinct causes for discarding it.
    for key,tail,want in [('data',[1,2,1,0,4,1,0,0],3),
                          ('cell',[6,2,1,0,4,1,0,0],8),
                          ('return',[0,2,8,0,4,2,0,0],7)]:
        program=encode([5,1,0,0]+tail)
        check(oracle.legal(parse(program),8),'known valid body')
        frame=[len(parse(program)),65536,1,0,*parse(program)]
        a,raw=b.execute(key+'-direct',program,[],8,0,cap=1)
        c,mid=hosted(b,key+'-once',vm,program,[],0,1)
        d,last=hosted(b,key+'-twice',vm,vm,frame,16)
        check(a==want and c==d==7 and not (raw or mid or last),key,'wrong commit')
    print({k:v['state'] for k,v in b.table.items()})


if __name__=='__main__':
    check(json.loads((PRIOR/'final.json').read_bytes())['verdict']=='complete','prior')
    probe.INPUTS.extend([HERE/'composition.py',HERE/'composition.json',PRIOR/'table.words',PRIOR/'vm.words',
                         PRIOR/'raw.jsonl.gz'])
    probe.exercise=challenge
    probe.main()
