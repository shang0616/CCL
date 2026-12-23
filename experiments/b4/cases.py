"""Public MA8 source material. No assembler or address table in the handoff path."""
from dataclasses import dataclass

END = (5,1,0,0)
RET = (4,1,0,0)
# Labels are chosen so confusing their names and locations is structurally legal.
REVERSE = (1,2,-1,0, 0,7,0,0, 4,1,0,3, 5,1,0,0, 0,3,0,0,
           3,0,2,0, 2,4,0,0, 6,4,0,0, 4,2,1,7) + END
LOW, HIGH = -2147483648, 2147483647
TWICE = (4,1,0,HIGH, 5,1,0,0, 0,LOW,0,0, 0,HIGH,0,0,
         1,2,0,0, 2,3,2,0, 8,3,2,0, 7,4,2,0, 3,4,3,0, 6,4,0,0) + END
COUNT = (6,0,0,0) + END
# A valid first emission precedes each error in the runtime failure family.
EMIT = (6,0,0,0)
FAULTS = {
    'negative': (1,2,-1,0, 2,3,2,0),
    'past': (2,3,0,0),
    'scratch': (7,3,1,0),
    'overflow': (1,2,HIGH,0, 3,2,2,0),
    'return': (1,2,9,0, 5,2,0,0),
    'output': EMIT,
}


def change(words, index, value):
    v = list(words)
    v[index] = value
    return tuple(v)


def other_table(words):
    # Swap independent initial loads and rename all symbols, retaining distinct bytes.
    src = list(words)
    src[:8] = src[4:8] + src[:4]
    for i in range(0,len(src),4):
        if src[i] in (0,4):
            field = i + (1 if src[i]==0 else 3)
            src[field] = -1000-src[field]
    return tuple(src)


def maximum():
    return (tuple(i for k in range(22) for i in (0,900+k,0,0))
            + (1,9,-30,0)*124 + (1,2,599,0, 2,3,2,0, 6,3,0,0) + END)


@dataclass(frozen=True)
class Grant:
    source: tuple
    data: tuple = ()
    fuel: int = 64
    cap: int = 4
    slots: int = 0
    generation: int = 1
    enabled: bool = True

    def frame(self, image):
        return ((1,8,len(self.source),len(image),len(self.data),self.fuel,self.cap,self.slots)
                + self.source + tuple(image) + self.data)


def permitted(active, issued, packet, submitted):
    # Only bind source, actual submitted artifact and grant. No semantic decision.
    return (active.enabled and active==issued and packet==active.frame(submitted)
            and 0<=active.fuel<=65536 and 0<=active.cap<=512 and 0<=active.slots<=300
            and len(active.data)<=600 and len(active.source)<=600 and len(submitted)<=512)


def invalid_pairs(rev, twice):
    # Always present the real image or a single specified change. No supplied label map.
    yield 'extra-op', REVERSE, tuple(rev)+RET, 9
    yield 'bad-pc', REVERSE, change(rev,27,8), 2
    yield 'dirty-image', REVERSE, change(rev,3,1), 2
    yield 'bad-end', REVERSE, change(rev,28,5), 2
    yield 'missing-label', change(REVERSE,35,-7), rev, 9
    yield 'unused-duplicate', (0,6,0,0)*2+REVERSE, rev, 9
    yield 'dirty-label', change(REVERSE,6,3), rev, 9
    yield 'dirty-operand', change(REVERSE,3,1), rev, 9
    yield 'trailing-label', REVERSE+(0,80,0,0), rev, 9
    yield 'dead-mismatch', END+(1,5,0,0)+END, RET+(0,5,1,0)+RET, 9
    yield 'dead-invalid', END+(2,5,16,0)+END, RET+(1,5,1,0)+RET, 9
    yield 'dead-missing', END+(4,1,2,44)+END, RET+(3,1,2,2)+RET, 9
    yield 'missing-op', END+END, RET, 9
    yield 'wrong-register', TWICE, change(twice,3*4+1,2), 9
    yield 'wrong-op', TWICE, change(twice,4*4,6), 9
    yield 'wrong-add-left', TWICE, change(twice,6*4+2,3), 9
    yield 'wrong-add-right', TWICE, change(twice,6*4+3,4), 9
    yield 'different-image', COUNT, rev, 9


def framing(packet):
    yield 'short', packet[:7]
    yield 'tail', packet+(0,)
    yield 'cut', packet[:-1]
    for key,i,value in (('version',0,2),('mode',1,6),('source-len',2,0),('image-len',3,513),
                         ('data-len',4,601),('fuel',5,-1),('output',6,513),('scratch',7,301),
                         ('wide',-1,HIGH+1),('huge-length',2,9223372036854775807)):
        yield key, change(packet,i,value)
    # Unaligned segment swap with the total extent unchanged.
    yield 'unaligned', change(change(packet,2,packet[2]-1),3,packet[3]+1)
