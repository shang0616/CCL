"""Static requests, direct-table control and source ledger. No linker or executable image."""
from zipfile import ZipFile
import re
from capture import (HERE,ROOT,SOURCE,BASIC,PRIOR,CASES,LIMIT,old,need,read,digest,encode,assemble)
from experiments.b10.review import inspect,decide

FILES=list(dict.fromkeys(BASIC+old.FILES+[PRIOR/'review/report.json',PRIOR/'run/objects.zip',
    PRIOR/'run/raw.jsonl.gz',SOURCE,HERE/'review.py',HERE/'protocol.py',HERE/'probe.py']))


def origin(ref):
    key,mode=ref.split('/')
    return (int(mode),*read(old.B8/'cases.json')['programs'][key])


def ledger():
    # B9's two mode-identical objects are distinguished only by the archived case association.
    idx=read(PRIOR/'index.json')
    need(idx['decision']=='interrupted_at_empty_input','B9 boundary')
    for p in (PRIOR/'review/report.json',PRIOR/'run/objects.zip',PRIOR/'run/raw.jsonl.gz',
              old.HERE/'cases.json',old.HERE/'common.py',old.HERE/'review.py'):
        need(idx['sha256'][p.relative_to(ROOT).as_posix()]==digest(p),'old receipt',p)
    leaves=old.history()
    offsets=read(PRIOR/'review/report.json')['cases']
    providers={}
    keys={k.rstrip('~?') for _,_,group,_ in CASES['cases'] for k in group}
    with ZipFile(PRIOR/'run/objects.zip') as bundle:
        for key in sorted(keys):
            pair=old.manifest(key,leaves)
            blob=bundle.read(key+'.obj')
            need(old.check(blob,pair)['offsets']==offsets[key]['offsets'],'provider',key)
            # An ordinary contiguous direct table, independent of COFF record order.
            pos=0
            table={}
            for (label,data),(name,ref) in zip(pair,old.PACK['pairs'][key],strict=True):
                need(name==label,'source')
                table[name]=(pos,origin(ref))
                pos+=((len(data)+15)//16)*16
            providers[key]=(blob,pair,table)
    need(providers['moved'][0]==providers['twin'][0] and
         providers['moved'][2]!=providers['twin'][2],'witness')
    return providers


def provider(db,token):
    blob,pair,table=db[token.rstrip('~?')]
    if token.endswith('~'):
        p=int.from_bytes(blob[8:12],'little')
        blob=blob[:p]+blob[p+18:p+36]+blob[p:p+18]+blob[p+36:]
        old.check(blob,pair)
    if token.endswith('?'):
        table={name:(offset,None) for name,(offset,_) in table.items()}
    return blob,table


def mutation(blob,kind):
    u=lambda i:int.from_bytes(blob[i:i+4],'little')
    buf=bytearray(blob)
    rel=u(164)
    if kind=='index':
        buf[rel+4:rel+8]=blob[12:16]  # one past the symbol array
    elif kind=='auxiliary':
        # Forge an apparently ordinary primary record in the .file auxiliary slot.
        syms=u(8)
        need(buf[syms+17]==1,'fixture needs auxiliary')
        target=syms+18*u(rel+4)
        buf[syms+18:syms+36]=blob[target:target+18]
        buf[rel+4:rel+8]=(1).to_bytes(4,'little')
    elif kind=='kind':
        buf[rel+8]=2
    elif kind=='addend':
        buf[u(160)+u(rel)]=1
    elif kind=='cut':
        return blob[:-1]
    else:
        raise ValueError(kind)
    return bytes(buf)


def llvm(data):
    text=data.decode('ascii').replace('\r','')
    need('Format: COFF-x86-64' in text and 'Section (4) .rdata {' in text,'format')
    row,=re.findall(r'0x([0-9A-Fa-f]+) IMAGE_REL_AMD64_ADDR64 ([a-z]+) \((\d+)\)',text)
    return int(row[0],16),row[1],int(row[2])


def consumer(call,key,q):
    blob,dump=assemble(call,key,*q)
    actual=inspect(blob)
    need(actual==llvm(dump) and actual[:2]==tuple(q[:2]),'consumer',key)
    return blob


def pack(data):
    return [len(data),*data]


def request(slot,name,want,blob,group):
    # Only the harness creates this frame. Offsets stay on the evaluator side.
    packet=[slot,*pack(name.encode()),*pack(want),*pack(blob),len(group)]
    for obj,table in group:
        packet+=pack(obj)
        for label,(_,source) in reversed(table.items()):
            packet+=pack(label.encode())+pack(source or ())
    return packet


def compare(call,key,packet,expected):
    out=call('check/'+key,'s0',['run',SOURCE.name,'--no-project','--input','frame.txt','--json',
             '--steps',str(LIMIT['s0_steps_per_call'])],{'frame.txt':encode(packet)})
    actual=old.receipt(out)
    need(actual==expected,key,actual,expected)
    return actual


def preflight(call,db,dry):
    checked=[]
    for i,(slot,ref) in enumerate(((0,'dry'),(8,'exampletarget'))):
        blob,dump=dry[i]
        query=inspect(blob)
        need(query[:2]==(slot,ref) and query==llvm(dump),'dry',i)
        checked.append(query)
    # Move the undefined symbol away from the last position. Following the wrong
    # index now finds a definition in .rdata instead of an external reference.
    blob=dry[0][0]
    rel=int.from_bytes(blob[164:168],'little')
    n=checked[0][2]
    syms=int.from_bytes(blob[8:12],'little')
    p=syms+18*n
    stale=blob[:p-18]+blob[p:p+18]+blob[p-18:p]+blob[p+18:]
    moved=stale[:rel+4]+(n-1).to_bytes(4,'little')+stale[rel+8:]
    need(inspect(moved)==(0,'dry',n-1),'index correction')
    for key,data,status in [('index-updated',moved,[2]),('stale',stale,[-1]),
                            ('auxiliary',mutation(blob,'auxiliary'),[-1])]:
        if status==[-1]:
            try:
                inspect(data)
            except ValueError:
                pass
            else:
                raise ValueError(key,'expected rejection')
        compare(call,key,request(0,'dry',origin('x_y/1'),data,[provider(db,'prefix')]),status)
    # Hand predictions checked independently before primary CCL cases.
    for token,target,code in [('moved','k129/1',[0,0,0]),('twin','k129/1',[5]),
                              ('moved?','k129/1',[4]),('exchange','x_y/1',[5])]:
        need(decide(0,'alpha',origin(target),(0,'alpha',0),[provider(db,token)[1]])==code,token)
    need(db['base'][2]['beta'][0]==16 and db['moved'][2]['beta'][0]==32,'hand offsets')
    return dict(dry=checked,corrected_index=n-1,planned=len(CASES['cases']),tools=2*len(CASES['queries']))


def execute(call):
    db=ledger()
    inputs={k:consumer(call,k,q) for k,q in CASES['queries'].items()}
    rows={}
    for key,q,items,target in CASES['cases']:
        slot,name,_=CASES['queries']['a' if q in ('retarget','shift') else q]
        want=origin(target)
        blob=inputs[q]
        group=[provider(db,t) for t in items]
        tables=[t for _,t in group]
        # Strong direct control knows the request and the independent provider table.
        # It cannot see post-request edits to the real reference.
        direct=decide(slot,name,want,(slot,name,0),tables)
        if key in CASES['changes']:
            blob=mutation(blob,key)
            try:
                inspect(blob)
            except ValueError:
                query=None
            else:
                raise ValueError(key,'mutation passed reference')
            expected=by_name=[-1]
        else:
            query=inspect(blob)
            expected=decide(slot,name,want,query,tables)
            ignore=[{k:(off,want) for k,(off,_) in table.items()} for table in tables]
            by_name=decide(slot,name,want,query,ignore)
        packet=request(slot,name,want,blob,group)
        result=compare(call,key,packet,expected)
        rows[key]=dict(receipt=result,request=[slot,name],query=list(query) if query else None,
                       direct=direct,by_name=by_name,frame_words=len(packet),providers=items)
    need(len(rows)==len(CASES['cases']),'reused case name')
    return rows
