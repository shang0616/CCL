"""Static controls. Full declarations, actual references and approval are separate."""
import re
from record import CASES,SOURCE,RESOLVE,old,run,check,need
from protocol import inspect,decide,origin,pack,request,provider,ledger


def wire(export,cells):
    # No relocation index, offset, layout or alignment is sent to the emitter.
    result=[*pack(export.encode()),len(cells)]
    for x in cells:
        result.extend([0,x] if type(x) is int else [1,*pack(x.encode())])
    return result


def direct(label,cells):
    at,=[j for j,x in enumerate(cells) if type(x) is str]
    return (8*at,cells[at],int(label<cells[at]))


def tools(call,key,blob,label,cells):
    output=call(key,'llvm-readobj',old.FLAGS,{'pair.obj':blob}).decode('ascii').replace('\r','')
    offset,name,_=direct(label,cells)
    match,=re.findall(r'0x([0-9A-Fa-f]+) IMAGE_REL_AMD64_ADDR64 ([a-z]+) \((\d+)\)',output)
    signature=(int(match[0],16),match[1],int(match[2]))
    need(signature==inspect(blob) and signature[:2]==(offset,name),'LLVM index',key)
    section,=[s for s in re.findall(r'^  Section \{\n(.*?)^  \}',output,re.M|re.S) if 'Name: .rdata ' in s]
    need('IMAGE_SCN_MEM_READ' in section and 'IMAGE_SCN_MEM_WRITE' not in section and
         'IMAGE_SCN_MEM_EXECUTE' not in section,'read-only')
    data=bytes.fromhex(''.join(re.findall(r'^\s*[0-9A-Fa-f]+: ([ 0-9A-Fa-f]+)\s*\|',section,re.M)))
    expected=b''.join((x if type(x) is int else 0).to_bytes(8,'little') for x in cells)
    need(len(data) in (len(expected),16) and data==expected.ljust(len(data),b'\0'),'data',key)
    symbols=re.findall(r'^  Symbol \{\n(.*?)^  \}',output,re.M|re.S)
    exported,=[s for s in symbols if 'Name: '+label+'\n' in s]
    need('Value: 0\n' in exported and 'Section: .rdata (' in exported and
         'StorageClass: External' in exported,'export',key)
    return signature


def gnu(call,key,label,cells):
    lines=['.section .rdata,"dr"','.p2align 3','.globl '+label,label+':']
    lines.extend('.quad '+str(x) for x in cells)
    return call('gnu/'+key,'as',['--64','-o','pair.obj','pair.s'],
                {'pair.s':('\n'.join(lines)+'\n').encode()})


def fixed(seeds,label,cells):
    # Free complete templates of both widths. No header or string table edits.
    slot,name,_=direct(label,cells)
    if max(len(label),len(name))>8:
        return False
    buf=bytearray(seeds[len(cells)])
    rel=60+8*len(cells)
    for i,x in enumerate(cells):
        buf[60+i*8:68+i*8]=(0 if type(x) is str else x).to_bytes(8,'little')
    buf[rel]=slot
    for j in range(2):
        p=rel+10+18*j
        buf[p:p+8]=(label if buf[p+12] else name).encode().ljust(8,b'\0')
    check(bytes(buf),label,cells)
    return True


def controls(call,objects,db,changes):
    reports={}
    initial={k:dict(row[2]) for k,row in db.items()}
    samples={r[0]:r[1:] for r in CASES['requests']}
    for kind in changes:
        key={'wrong-slot':'before','literal':'before','other-mode':'version'}.get(kind,'one')
        label,cells,source,ref=samples[key]
        buf=bytearray(objects[key])
        slot,target,index=direct(label,cells)
        rel=60+8*len(cells)
        symbols=rel+10
        if kind=='index':
            buf[rel+4]=1-index
        if kind=='target':
            buf[symbols+index*18]=ord('d')  # alpha -> dlpha, same length
        if kind=='wrong-slot':
            buf[rel]=0
        if kind=='literal':
            buf[60]=1
        if kind=='export':
            buf[symbols+(1-index)*18]=ord('p')  # slot -> plot
        if kind=='order':
            buf[symbols:symbols+36]=buf[symbols+18:symbols+36]+buf[symbols:symbols+18]
            buf[rel+4]=1-index
        data=bytes(buf)
        try:
            check(data,label,cells)
            full=True
        except ValueError:
            full=False
        need(full==(kind not in ('index','target','wrong-slot','literal','export')),'full',kind)
        if kind=='other-mode':
            source='twin'
        if kind=='same-label':
            source='exchange'
        obj,table=provider(db,source)
        table=dict(table)  # Entries are immutable tuples. Never edit the ledger.
        if kind=='evidence-order':
            table=dict(reversed(table.items()))
        if kind.startswith('withdraw'):
            name=target if kind=='withdraw-used' else 'beta'
            table[name]=(table[name][0],None)
        want=origin(ref)
        frame=request(slot,target,want,data,[(obj,table)])
        if kind=='conflict':
            # Two contradictory source claims about the same target, in place of the two declarations.
            frame=request(slot,target,want,data,[(obj,{})])
            for evidence in (origin('y_x/1'),want):
                frame.extend(pack(target.encode())+pack(evidence))
        code={'index':-1,'target':1,'wrong-slot':1,'withdraw-used':4,'conflict':-1,
              'other-mode':5,'same-label':5,'old-layout':-1}.get(kind,0)
        expected=[code] if code else [0,0,table[target][0]]
        if kind not in ('conflict','old-layout'):
            try:
                query=inspect(data)
            except ValueError:
                need(kind=='index','unexpected malformed reference')
            else:
                need(decide(slot,target,want,query,[table])==expected,'reference',kind)
        actual=run(call,'control/'+kind,SOURCE if kind=='old-layout' else RESOLVE,frame)
        need(actual==expected,kind,actual,expected)
        need(all(db[k][2]==v for k,v in initial.items()),'ledger changed',kind)
        reports[kind]=dict(full_object=full,reference=actual)
    return reports


def compare(call,objects,changes):
    db=ledger()
    seeds={1:objects['one'],2:objects['before']}
    results={}
    for key,label,cells,token,ref in CASES['requests']:
        data=objects[key]
        expected=direct(label,cells)
        need(tools(call,'llvm/'+key,data,label,cells)==expected,'candidate',key)
        alt=gnu(call,key,label,cells)
        other=tools(call,'readgnu/'+key,alt,label,cells)
        group=provider(db,token)
        want=origin(ref)
        result=decide(*expected[:2],want,expected,[group[1]])
        for role,blob in [('own',data),('external',alt)]:
            packet=request(*expected[:2],want,blob,[group])
            actual=run(call,role+'/'+key,RESOLVE,packet)
            need(result==actual,'binding',key,role,result,actual)
            if key=='one' and role=='external':
                need(run(call,'legacy/gnu',SOURCE,packet)==result,'old reader positive')
        results[key]=dict(declaration_words=len(wire(label,cells)),size=len(data),gnu=len(alt),
            query=list(expected),gnu_index=other[2],fixed=fixed(seeds,label,cells),receipt=result)
    return dict(cases=results,controls=controls(call,objects,db,changes))
