"""A two-level status convention for one designated interpreter, in a separate batch."""
import json

import probe
from probe import EX, HERE, BASE, oracle, parse, encode, put, check

PRIOR=BASE/'public-01'
PINNED=(PRIOR/'vm.words').read_bytes()


def admit(machine,frame,slots):
    if machine!=PINNED or len(frame)<4 or len(frame)+len(parse(machine))+4>600:
        return False
    size,fuel,cap,space,*tail=frame
    return (0<=fuel<=65536 and 0<=cap<=512 and 0<=space<=268 and slots==space+32
            and 0<size<=len(tail) and oracle.legal(tail[:size],8)
            and all(x in oracle.I32 for x in frame))


def trial(b):
    b.prepare()
    table=(PRIOR/'table.words').read_bytes()
    check(parse(PINNED)==oracle.assemble(parse((EX/'interpreter.ma').read_bytes())),'image mismatch')
    ok,outer=b.assemble('build-layer',table,parse((EX/'layer.ma').read_bytes()),8)
    check(ok==0,'assembly')
    (b.folder/'outer.words').write_bytes(outer)
    ret=[4,1,0,0]
    emit=[5,1,0,0]
    for key,tail,fuel,cap,reason in [
        ('input',[1,2,1,0]+ret,6,1,3),('bound',[7,2,1,0]+ret,6,1,8),
        ('claim',[0,2,8,0,4,2,0,0],6,1,7),('minimum',[0,2,-2147483648,0,4,2,0,0],6,1,7),
        ('quota',ret,1,1,5),('output',emit+ret,6,1,6),
        ('overflow',[0,2,2147483647,0,2,2,2,2]+ret,6,1,4),('success',ret,2,1,0)]:
        body=emit+tail
        data=[len(body),fuel,cap,0,*body]
        check(admit(PINNED,data,32),key)
        request=[len(parse(PINNED)),65536,512,16,*parse(PINNED),*data]
        for method,executor in [('ordinary',PINNED),('typed',outer)]:
            name=method+'/'+key
            status,payload=b.execute(name,executor,request,8,32)
            expected=reason if reason in (0,4) else 7
            detail=0 if reason in (0,4) else 7 if method=='ordinary' else reason+16
            check(status==expected and b.table[name]['state'][2:]==[1,detail]
                  and parse(payload)==([] if reason else [0]),name,'outcome')
    # Limit the middle layer itself, while leaving the application's fuel intact.
    data=[4,20,1,0,*ret]
    check(admit(PINNED,data,32),'limits')
    for key,executor in [('ordinary',PINNED),('typed',outer)]:
        name=key+'/middle'
        status,empty=b.execute(name,executor,[len(parse(PINNED)),1,512,16,*parse(PINNED),*data],8,32)
        check(not empty and status==7 and b.table[name]['state'][3]==5,name)
    mimic=encode([0,2,8,0,4,2,0,0])
    altered=parse(PINNED)
    altered[2]=-5
    rejected={'mimic':admit(mimic,data,32),'altered':admit(encode(altered),data,32),
              'slots':admit(PINNED,data,31),'malformed':admit(PINNED,[4,3,1,0,99,1,0,0],32)}
    check(not any(rejected.values()),'boundary')
    put(b.folder/'admission.json',rejected)
    # Pure, isolated arithmetic control. No output or machine state is adopted.
    st,empty=b.execute('untrusted-control',outer,[8,10,1,0,*parse(mimic)],8,16)
    check(st==7 and not empty and b.table['untrusted-control']['state'][3]==24,'mimic')
    print({k:r['state'] for k,r in b.table.items()})


if __name__=='__main__':
    check(json.loads((BASE/'public-02/final.json').read_bytes())['verdict']=='complete','requires challenge')
    probe.INPUTS.extend([HERE/'layer.py',HERE/'layer.json',EX/'layer.ma',PRIOR/'table.words',PRIOR/'vm.words'])
    probe.exercise=trial
    probe.main()
