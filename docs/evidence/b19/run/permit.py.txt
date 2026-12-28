"""Independent host check for one bounded caller, prior to any consumption."""
from base64 import b64decode
from dataclasses import dataclass
import gzip
from hashlib import sha256
import json
from pathlib import Path
import re

from experiments.b18 import link
from experiments.b18.review import certify

ROOT = Path(__file__).resolve().parents[2]
HISTORY = ROOT/'docs/evidence/b18/run/raw.jsonl.gz'


@dataclass(frozen=True)
class Record:
    source: bytes
    words: tuple
    seq: int

    @property
    def origin(self):
        return int(sha256(self.source).hexdigest()[:7],16)


def evidence():
    """Decode S0 bytes, not the old controller's table of chosen records."""
    bank, controls = {}, {}
    originals = link.sources()
    with gzip.open(HISTORY) as log:
        for row in map(json.loads,log):
            key = row['name']
            if not key.startswith(('seed/','rebuild/','direct/')) or key == 'seed/stalled':
                continue
            raw = row['raw']
            frame = tuple(map(int,b64decode(raw['frame.txt'],validate=True).splitlines()))
            result = json.loads(b64decode(raw['stdout'],validate=True))
            link.need(row['code']==0 and not result['fault'],key)
            output = list(map(int,result['output']))
            if key.startswith('direct/'):
                controls[key[7:]] = (frame,output)
                continue
            label, name = key.split('/')
            if label == 'rebuild':
                if name != 'exact':
                    continue
                n = frame[0]
                link.need(frame[1:n+1]==bank['exact'].words,'wrong antecedent')
                frame = frame[n+1:]
            source = bytes(frame[7:])
            tape = output[output.index(-20)+1:]
            link.need(frame[:7]==(6,*b'prefix') and source==originals[name]
                      and certify(source,tape) and len(tape)==54,'untrusted provider',key)
            bank[('again_' if label=='rebuild' else '')+name] = Record(source,tuple(tape),row['seq'])
    link.need(len({r.source for r in bank.values()}) == len({r.origin for r in bank.values()}) == 7
              and len(bank)==8 and all(r.origin>0 for r in bank.values()), 'source collision')
    return bank,controls


def demand(caller,declared):
    # Enforce the entire authorized template, not just the call fragments.
    pieces = (link.LIB+link.REST).encode().split(b'prefix(')
    pattern = rb'([a-z]{1,12})\('.join(map(re.escape,pieces))
    m = re.fullmatch(pattern,caller)
    if not m or len(set(m.groups()))!=1:
        return None
    name = m[1].decode()
    matches = [r for r in declared if r[0]==name]
    return matches[0] if len(matches)==1 else None


def behavior(source):
    """Classify *source* in the previously certified B18 grammar, without reading opcodes."""
    body = source.split(b'fn prefix(')[1].split(b'fn locate(')[0]
    if b'>=' in body or b' = 1\n' in body or b'+2\n' in body:
        return set()
    if b'if key[' in body:
        return {1}
    return {1,3} if b'while cursor > 0:' in body else {1,2}


def authorize(caller,declared,offered,proposal,delivery,worker):
    # 'offered' is an immutable snapshot of the inventory for this request.
    req = demand(caller,declared)
    if not req or len(proposal)!=3:
        return 'request'
    alias,role,pin,_ = req
    if tuple(proposal[:2]) != (role,pin):
        return 'request'
    if proposal[2] not in offered:
        return 'membership'
    if delivery != offered[proposal[2]]:
        return 'delivery'
    if pin and delivery.origin != pin:
        return 'source'
    if not certify(delivery.source,list(delivery.words)) or role not in behavior(delivery.source):
        return 'behavior'
    expected = link.programs()['worker'].replace(b'dispatch(',alias.encode()+b'(')
    if worker != expected:
        return 'consumer'
    return 'allow'
