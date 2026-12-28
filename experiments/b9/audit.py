"""Second reader and offline accounting. No tool invocation, linking or native execution."""
from collections import Counter
from base64 import b64decode
from pathlib import Path
import gzip
from hashlib import sha256
from zipfile import ZipFile
import json
import re
import sys

from common import (BASE, PACK, FLAGS, read, frame, invalid, history, leaf, manifest, need, check,
                    receipt, stream)
from hand import rejected


def llvm(output,pair,strict):
    """Take offsets and section bytes from the tool's view, not the COFF reader."""
    text=output.decode('ascii').replace('\r','')
    need('Format: COFF-x86-64' in text and 'Relocations [\n]' in text,'format')
    blocks=re.findall(r'^  Section \{\n(.*?)^  \}',text,re.M|re.S)
    section,=[b for b in blocks if 'Name: .text ' in b]
    need('IMAGE_SCN_ALIGN_16BYTES' in section and 'IMAGE_SCN_CNT_CODE' in section,'section')
    buf=bytearray()
    for off,words in re.findall(r'^\s*([0-9a-fA-F]+): ([0-9a-fA-F ]+)\s*\|',section,re.M):
        need(int(off,16)==len(buf),'section offset')
        buf+=bytes.fromhex(words)
    entries={}
    for part in re.findall(r'^  Symbol \{\n(.*?)^  \}',text,re.M|re.S):
        if 'StorageClass: External (0x2)' not in part:
            continue
        name=re.search(r'Name: (\S+)',part)[1]
        need(name not in entries and 'Section: .text (' in part,'symbol',name)
        entries[name]=int(re.search(r'Value: (\S+)',part)[1],0)
    need(len(entries)==len(pair)==2,'names')
    cursor=0
    pads=[]
    for name,data in pair:
        need(entries.get(name)==cursor and buf[cursor:cursor+len(data)]==data,'binding',name)
        end=cursor+len(data)
        cursor=(end+15)//16*16
        pads.extend(buf[end:cursor])
    need(len(buf)==cursor,'text size')
    if strict:
        need(len(blocks)==1 and all(b==144 for b in pads) and list(entries)==sorted(entries),
             'CCL order or padding')
    return dict(offsets=entries,section_bytes=len(buf),single_nop=all(b==144 for b in pads))


def template(seed,pair):
    """A free, reusable 2 x 16 fixture. No offsets, sizes or string table rebuilt."""
    if any(len(name)>8 or len(data)>16 for name,data in pair):
        return None
    buf=bytearray(seed)
    for j,(name,data) in enumerate(pair):
        pos=60+16*j
        buf[pos:pos+16]=data.ljust(16,b'\x90')
        field=92+18*j
        buf[field:field+8]=name.encode().ljust(8,b'\0')
    return bytes(buf)


def table(packet):
    it=iter(packet)
    records=[]
    for _ in range(2):
        label=bytes(next(it) for _ in range(next(it)))
        data=bytes(next(it) for _ in range(next(it)))
        records.append((label.decode('ascii'),data))
    need(not list(it),'length table')
    return records


def exercise(objects,leaves):
    # Counterfactual byte changes are made only in memory, never executed.
    bad={}
    def attempt(key,label,blob):
        bad[label]=dict(case=key,hex=blob.hex(),reason=rejected(blob,manifest(key,leaves)))
    b=objects['base']
    changed=bytearray(b)
    changed[100],changed[118]=16,0
    attempt('base','swapped-entries',bytes(changed))
    attempt('base','substituted-bodies',objects['exchange'])
    attempt('base','padding',b[:75]+b'\0'+b[76:])
    attempt('base','truncated',b[:-1])
    attempt('base','wrong-section',b[:104]+b'\x02'+b[105:])
    attempt('base','overstated-symbol-count',b[:12]+b'\x03'+b[13:])
    attempt('base','trailing',b+b'\0')
    moved=objects['moved']
    attempt('moved','stale-offset',moved[:134]+b'\x10'+moved[135:])
    long=objects['prefix']
    attempt('prefix','name-interior',long[:96]+b'\x05'+long[97:])
    attempt('prefix','shared-name',long[:114]+long[96:100]+long[118:])
    # COFF correspondence permits symbol-order changes. The emitter has a separate ordering policy.
    check(b[:92]+b[110:128]+b[92:110]+b[128:],manifest('base',leaves))
    need(objects['moved']==objects['twin'],'same byte control')
    return bad


def interrupted_input(base):
    # The trace is a failed prefix. The ordinary stream checker accepts only exits of zero.
    with gzip.open(base/'run/raw.jsonl.gz','rb') as log:
        records=[json.loads(line) for line in log]
    row=records[-1]
    raw={k:b64decode(v,validate=True) for k,v in row['raw'].items()}
    need(len(records)==row['seq']==47 and row['name']=='invalid/empty' and row['code']==1
         and row['role']=='s0-b9' and row['args'][1:]==['run','coff.cclng','--no-project',
         '--input','frame.txt','--json','--steps','24000000'],'interruption')
    doc=json.loads(raw.pop('stdout'))
    need(raw=={'frame.txt':b'','stdin':b'','stderr':b''} and doc['output']==[]
         and doc['fault']['code']=='E_INPUT_EMPTY' and doc['stats']['steps']==1
         and doc['stats']['live_buffers']==doc['stats']['live_bytes']==0,'empty fault')
    need('invalid/empty' in read(base/'run/error.json')['traceback'] and
         not any((base/'run'/f).exists() for f in ['timing.json','mutants.json']),'failed prefix')
    return doc['fault']['code']


def nonempty():
    wrong=invalid(manifest('base',history()))
    need(wrong.pop('empty')==[] and len(wrong)==11 and all(wrong.values()),'remaining inputs')
    return wrong


def audit_boundary(base):
    it=iter(stream(base/'boundary/raw.jsonl.gz'))
    steps={}
    for name,packet in nonempty().items():
        row,raw=next(it)
        need(row['name']=='boundary/'+name and row['role']=='s0-b9' and
             row['args'][1:]==['run','coff.cclng','--no-project','--input','frame.txt',
                               '--json','--steps','24000000'] and
             list(map(int,raw['frame.txt'].split()))==packet and receipt(raw['stdout'])==[-1],
             'boundary',name)
        steps[name]=json.loads(raw['stdout'])['stats']['steps']
    need(not list(it),'extra boundary call')
    return steps


def audit(base):
    leaves=history()
    stats=Counter()
    it=iter(stream(base/'run/raw.jsonl.gz'))
    def take(key,role):
        row,raw=next(it)
        need(row['name']==key and row['role']==role,key)
        return row,raw
    def s0(name,entry,values):
        row,raw=take(name,'s0-b9')
        need(row['args'][1:]==['run',entry,'--no-project','--input','frame.txt','--json',
                               '--steps','24000000'],name,'command')
        need(list(map(int,raw['frame.txt'].split()))==values,name,'frame')
        doc=json.loads(raw['stdout'])
        stats[name.split('/')[0]]+=doc['stats']['steps']
        return receipt(raw['stdout']),row['wall_ns']
    def external(label,pair,obj=None):
        row,raw=take(label,'static')
        need(row['args'][1:]==FLAGS,label,'reader args')
        if obj is not None:
            need(raw['pair.obj']==obj,label,'handoff')
        return llvm(raw['stdout'],pair,obj is not None),raw['pair.obj'],row['wall_ns']

    for key,p in PACK['fresh'].items():
        out,_=s0('fresh/'+key,'emit.cclng',[1]+p)
        leaves[key]=bytes(out)
        leaf.check(p,leaves[key])
    cases={}
    objects={}
    with ZipFile(base/'run/objects.zip') as archive:
        need(archive.namelist()==[k+'.obj' for k in PACK['pairs']],'archive members')
        for key in PACK['pairs']:
            pair=manifest(key,leaves)
            packet=frame(pair)
            need(table(bytes(packet))==pair,'table')
            seq,ns=s0('object/'+key,'coff.cclng',packet)
            obj=objects[key]=bytes(seq)
            need(archive.read(key+'.obj')==obj,key,'archive identity')
            layout=check(obj,pair)
            observed,_,tool_ns=external('inspect/'+key,pair,obj)
            row,raw=take('as/'+key,'static')
            need(row['args'][1:]==['--64','-o','as.obj','pair.s'] and
                 b'.org' not in raw['pair.s'] and raw['pair.s'].count(b'.p2align')==3,key,'assembler')
            other,as_obj,other_ns=external('control/'+key,pair)
            need(layout['offsets']==observed['offsets']==other['offsets'],key,'offsets')
            patched=template(objects['base'],pair)
            if patched is not None:
                check(patched,pair)
            cases[key]=dict(**layout,table=len(packet),object=len(obj),assembler=len(as_obj),
                    template=patched is not None,assembler_single_nop=other['single_nop'],
                    ccl_ns=ns,as_ns=row['wall_ns'],llvm_ns=tool_ns,control_llvm_ns=other_ns,
                    sha256=sha256(obj).hexdigest())
    pending=nonempty()
    failed=(base/'run/error.json').exists()
    if failed:
        fault=interrupted_input(base)
        it.close()
        stats['input_fault']=1
    else:
        fault=None
        for name,packet in pending.items():
            out,_=s0('invalid/'+name,'coff.cclng',packet)
            need(out==[-1],name,'invalid accepted')
        need(not list(it),'extra invocation')
    need([cases[k]['offsets']['beta'] for k in ('base','aligned','moved')]==[16,16,32],'crossing')
    return dict(cases=cases, steps=dict(stats),input_fault=fault,interrupted=failed,
                invalid=[] if failed else list(pending),unrun=list(pending) if failed else [],
                controls=exercise(objects,leaves),
                distinct=len(set(objects.values())),template=sum(r['template'] for r in cases.values()))


if __name__=='__main__':
    base=Path(sys.argv[1]) if len(sys.argv)>1 else BASE
    actual=audit(base)
    need(actual==read(base/'review/report.json'),'audit drift')
    if actual['interrupted']:
        steps=audit_boundary(base)
        need(list(steps)==actual['unrun'],'boundary coverage')
        print('interrupted',actual['input_fault'],'separate boundary',len(steps),sum(steps.values()))
    print('cases',len(actual['cases']),'distinct',actual['distinct'],'steps',actual['steps'],
          'invalid',len(actual['invalid']),'controls',len(actual['controls']),'template',actual['template'])
