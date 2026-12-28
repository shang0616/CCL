"""Trusted, bounded source check and delivery gate. Never invoked by the CCL generator."""
from dataclasses import dataclass
import re

from experiments.b18 import link, review
from experiments.b18.link import need, once
from experiments.b20 import verify
from experiments.b20.workload import VM


@dataclass(frozen=True)
class Request:
    raw: bytes
    policy: str
    packet: tuple


@dataclass(frozen=True)
class Delivery:
    frame: tuple
    policy: str
    packet: tuple
    output: tuple


def split(raw):
    start, = (m.start() for m in re.finditer(rb"^fn prefix\(",raw,re.M))
    stop = raw.index(b"\n\n",start)+2
    return start,raw[start:stop],raw[:start]+raw[stop:]


def policy(raw,words,rule):
    # Establish the whole B18 grammar before reasoning about these few lines.
    if not review.certify(raw,words):
        return 'translation'
    block = split(raw)[1]
    lines = [s.replace(b' ',b'') for s in block.splitlines()]
    name = lines[3][3:].split(b'=')[0]
    start = lines[3].split(b'=')[1]
    # Under decode(), reverse always decrements by one before its comparison.
    forward = start==b'0' and lines[7]==name+b'='+name+b'+1'
    if b'>=' in lines[1] or not (forward or start==b'len(key)'):
        return 'coverage'
    if rule=='any' or (rule=='forward' and forward and lines[5].startswith(b'ifd[')):
        return 'allow'
    return 'order'


def permit(request,delivery,seed=None):
    """Derive all constraints from the pinned request, never from a task label."""
    raw = request.raw
    vm = VM.read_bytes()
    header = (len(vm),*vm,*raw)
    if seed is not None:
        if policy(raw,list(seed),request.policy)!='allow':
            return 'seed',None,None
        header = (*seed,*header)
    if delivery.frame!=header:
        return 'frame',None,None
    if delivery.policy!=request.policy:
        return 'contract',None,None
    if delivery.packet!=request.packet:
        return 'input',None,None
    start,block,rest = split(raw)
    out = delivery.output
    if out[:3]!=(1,start,len(block)):
        return 'boundary',None,None
    edits = verify.plan(rest,'need')
    if edits==[-1] or out[3:2+len(edits)]!=tuple(edits[1:]):
        return 'plan',None,None
    payload = out[2+len(edits):]
    if not payload or not all(0<=x<128 for x in payload):
        return 'image',None,None
    image = bytes(payload)
    matches = re.findall(rb"^    let tape = \[([0-9,]+)\]$",image,re.M)
    if len(matches)!=1 or not re.fullmatch(rb"\d{1,2}(?:,\d{1,2}){53}",matches[0]):
        return 'image',None,None
    words = list(map(int,matches[0].split(b',')))
    if seed is not None and tuple(words)!=seed:
        return 'seed',None,None
    # Reconstruct even the denied image. A correct caller cannot certify the tape.
    ref = verify.worker(rest,edits)
    ref = once(ref,b'\n    print(status)\n',b'\n    print(-20)\n    print(status)\n')
    literal = ','.join(map(str,words))
    ref = once(ref,link.ENTRY.replace('FRAME','d').encode(),
               f'    let tape = [{literal}]\n    let d = read_ints()\n'.encode())
    if image!=ref:
        return 'image',None,None
    decision = policy(raw,words,request.policy)
    return decision,words,image if decision=='allow' else None
