"""Trusted callers and destinations. Never send labels or paths to the planner."""
from base64 import b64decode
import gzip
import json
from pathlib import Path
import re

from experiments.b18 import link
from experiments.b18.link import once, need
from experiments.b18.protocol import request, targets
from experiments.b19.permit import HISTORY, evidence

HERE = Path(__file__).resolve().parent
CASES = json.loads((HERE/'cases.json').read_bytes())
PLANNER = link.EX/'b20/thread.cclng'
VM = link.EX/'b18/machine.cclng'


def caller(kind):
    lower = once(link.REST,'    print(status)','    print(-20)\n    print(status)')
    src = link.LIB+(link.BUILD if kind in ('build','buildrelay') else lower)
    if kind=='relay':
        src = once(src,'let a = locate(d)','let a = relay(d)')
        src += '\nfn relay(d: Array<I64>) -> I64:\n    return locate(d)\n'
    elif kind in ('bridge','buildrelay'):
        src = src.replace('prefix(','probe(')
        src += ('\nfn probe(z: Array<I64>, x: I64, k: Array<I64>) -> Bool:\n'
                '    return prefix(z,x,k)\n')
    elif kind=='rename':
        src = src.replace('locate(','search(').replace('lower(','unpack(')
    elif kind=='comments':
        src = once(src,'    let a = locate(d)',
                   '    # fn tape( and ghost(d) and prefix(d,p,last)\n'
                   '    let a = locate(d) # lower(d,mut t) and locate(d)')
    elif kind in ('pair','swap'):
        active,other = ('route','spare') if kind=='pair' else ('spare','route')
        src = once(src,'    let a = locate(d)',
                   f'    let ignored = {other}(d)\n    let a = {active}(d)')
        for name in ('route','spare'):
            body = 'locate(d)' if name==active else 'letters(d,0)'
            src += f'\nfn {name}(d: Array<I64>) -> I64:\n    return {body}\n'
    elif kind in ('parameter','local'):
        name = 'locate' if kind=='parameter' else 'letters'
        start = src.index('fn '+name+'(')
        end = src.index('\nfn ',start)
        src = src[:start]+re.sub(r'\bd\b','tape',src[start:end])+src[end:]
    elif kind=='entry':
        src = once(src,'fn main():\n','fn main():\n    let tape = 1\n')
    elif kind=='missing':
        src = once(src,'let a = locate(d)','let a = absent(d)')
    elif kind=='duplicate':
        src += '\nfn locate(d: Array<I64>) -> I64:\n    return 0\n'
    else:
        need(kind in ('plain','build'),'caller',kind)
    return src.encode('ascii')


def history():
    bank, controls = evidence()
    with gzip.open(HISTORY) as log:
        for row in map(json.loads,log):
            if row['name'].startswith('observed_seed/'):
                target = row['name'].split('/')[1]
                raw = row['raw']
                frame = tuple(map(int,b64decode(raw['frame.txt'],validate=True).splitlines()))
                doc = json.loads(b64decode(raw['stdout'],validate=True))
                values = list(map(int,doc['output']))
                need(not doc['fault'] and row['code']==0 and
                     tuple(values[values.index(-20)+1:])==bank[target].words,'seed reference')
                controls['seed/'+target] = frame,values
    return bank,controls


def downstream(target):
    role,label = target.split('/')
    if role=='seed':
        return request('prefix',link.sources()[label])
    return request(*targets()[label])


def fixed(source):
    """Strong static-name control: ignore comments, keep all B18 route names."""
    edits = []
    for m in re.finditer(rb'#[^\n]*|\b(?:locate|lower|build|expr|prefix)\(',source):
        if not m[0].startswith(b'#'):
            edits.extend([m.end(),1 if source[m.start()-3:m.start()]==b'fn ' else 2])
    return [1,len(edits)//2,*edits]


def assemble(source,edits):
    """Apply the proposed positions in order without resolving any name."""
    pieces = []
    cursor = 0
    for pos,kind in zip(edits[2::2],edits[3::2],strict=True):
        need(cursor<pos<=len(source) and kind in (1,2),'edit bounds')
        pieces.extend([source[cursor:pos],b'tape,' if kind==2 else b'tape: Array<I64>, '])
        cursor = pos
    body = b''.join([*pieces,source[cursor:]])
    entry = link.ENTRY.replace('FRAME','d').encode('ascii')
    body = once(body,b'    let d = read_ints()\n',entry)
    return body+b'\n'+once(VM.read_bytes(),b'fn dispatch(',b'fn prefix(')
