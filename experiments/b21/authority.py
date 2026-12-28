"""Independent pinned request and pre-execution authorization. Never used to fill candidate output."""
import re

from experiments.b18 import link
from experiments.b18.link import need, once
from experiments.b20 import verify


def source(kind):
    original = link.B16.read_bytes()
    if kind=='original':
        return original
    definition = link.ORIGINAL.encode()
    if kind=='missing':
        return once(original,definition,b'')
    if kind=='duplicate':
        return original+b'\n'+definition
    if kind=='altered':
        return once(original,b'var j = 0\n    while j < len(key)',b'var j = 1\n    while j < len(key)')
    if kind=='collision':
        return once(original,b'fn main():\n',b'fn main():\n    let tape = 1\n')
    need(kind in ('end','comments','relay','renamed','combined'),'unknown caller')
    if kind in ('end','combined'):
        original = once(original,definition,b'')+b'\n'+definition
    if kind in ('comments','combined'):
        original = once(original,b'fn letters(',b'# fn prefix( and locate( and fn main():\nfn letters(')
        original = once(original,b'    let a = locate(d)\n',b'    let a = locate(d) # prefix(d,p,tape)\n')
    if kind in ('relay','combined'):
        original = once(original,b'let a = locate(d)',b'let a = through(d)')
        original += b'\nfn through(d: Array<I64>) -> I64:\n    return locate(d)\n'
    if kind in ('renamed','combined'):
        original = original.replace(b'locate(',b'search(').replace(b'lower(',b'unpack(')
    return original


def split_check(raw,output):
    # Recompute the required slice using full original bytes and anchored definitions.
    matches = list(re.finditer(rb'^fn prefix\(',raw,re.M))
    if len(matches)!=1:
        need(output==[-1],'should have refused split')
        return 'definition'
    start = matches[0].start()
    original = link.ORIGINAL.encode()
    if not raw.startswith(original,start):
        return 'body'
    if output!=[1,start,len(original),*original,*raw[:start],*raw[start+len(original):]]:
        return 'boundary'
    return 'allow'


def authorize(task,method,bank,controls,record,image,packet):
    # This verifier knows the trusted task independently of submitted source, program and input.
    _,kind,target = task
    raw = source(kind)
    if raw.count(link.ORIGINAL.encode())!=1:
        return 'definition'
    body = raw.replace(link.ORIGINAL.encode(),b'')
    edits = verify.plan(body,'need')
    if edits==[-1]:
        return 'caller'
    expected = bank[target.split('/')[0]]
    if record!=expected:
        return 'receipt'
    direct,_ = controls[target]
    required = verify.worker(body,edits)
    required = once(required,b'\n    print(status)\n',b'\n    print(-20)\n    print(status)\n')
    if method=='dynamic':
        direct = (len(expected.words),*expected.words,*direct)
    else:
        need(method in ('static','fixed'),'unrecognized method')
        words = ','.join(str(w) for w in expected.words)
        line = f'    let tape = [{words}]\n    let d = read_ints()\n'.encode()
        required = once(required,link.ENTRY.replace('FRAME','d').encode(),line)
    if image!=required:
        return 'image'
    if packet!=direct:
        return 'input'
    return 'allow'
