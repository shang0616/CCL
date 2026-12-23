"""Fixed public inputs. No image of the application or replacement in a B5 request."""
from dataclasses import dataclass, replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TABLE = ROOT/'examples/b2d/table.ma'
SEED = ROOT/'docs/evidence/b2d/public-01/table.words'
T = tuple(map(int,TABLE.read_bytes().split()))
IMAGE = tuple(map(int,SEED.read_bytes().split()))
END = (5,1,0,0)
I32_MIN = -2147483648


def change(seq,i,x):
    return seq[:i]+(x,)+seq[i+1:]


# Hand-specified two independent sources. +/-1 and +/-2 set or withdraw one root.
# R5,R6 are the active flags, R7 the event. Emit the live count after every event.
EVENTS = (
    1,3,1,0, 1,4,-1,0, 1,9,-2,0, 1,10,2,0, 1,14,91,0,
    0,801,0,0, 4,2,0,802, 5,1,0,0,
    0,802,0,0, 2,7,2,0, 4,7,9,899, 4,10,7,899,
    4,7,4,812, 4,7,1,811, 4,7,3,899, 4,7,10,821,
    1,6,1,0, 4,1,3,830,
    0,812,0,0, 1,6,0,0, 4,1,3,830,
    0,811,0,0, 1,5,0,0, 4,1,3,830,
    0,821,0,0, 1,5,1,0,
    0,830,0,0, 1,8,0,0, 3,8,5,0, 3,8,6,0, 6,8,0,0,
    3,2,3,0, 4,1,3,801, 0,899,0,0, 5,14,0,0)
LOG = (1,1,2,-1,-1,-2,2)
READ = (4,1,0,5, 5,1,0,0, 5,1,0,0, 0,5,0,0, 2,4,1,0, 6,4,0,0) + END
ALIAS = change(change(READ,3,3),13,3)
BAD_T = change(T,406,1)
BAD_IMAGE = change(IMAGE,335,1)
# The true assembler writes scratch address zero when it encounters a symbol.
# The new program must start with a fresh zero there, and cannot access its own source.
FRESH = (0,475,0,0, 7,2,1,0, 6,2,0,0, 2,3,1,0, 8,3,1,0, 7,2,1,0, 6,2,0,0)+END
MAX_PROGRAM = tuple(x for k in range(22) for x in (0,-100-k,0,0)) + (1,5,38,0)*124 + (
    1,2,599,0, 2,4,2,0, 6,4,0,0)+END
PAD_T = T[:-4]+(1,9,70,0)*31+(0,970,0,0)+T[-4:]


@dataclass(frozen=True)
class Job:
    route: int = 4
    source: tuple = EVENTS
    data: tuple = LOG
    producer: tuple = T
    seed: tuple = IMAGE
    replacement: tuple = ()
    build: int = 65536
    run: int = 1024
    cap: int = 16
    slots: int = 0
    rebuild: int = 65536

    def request(self):
        mode = self.route
        src = self.producer if mode!=5 else ()
        code = self.seed if mode in (2,3) else ()
        extra = (self.rebuild,len(self.replacement)) if mode in (3,4) else ()
        return ((mode,8,len(src),len(code),len(self.source),len(self.data),
                 self.build if mode!=5 else 0,self.run,self.cap,self.slots)+extra+
                src+code+self.replacement+self.source+self.data)


def cases():
    base = Job()
    read = Job(source=READ,data=(-43,98))
    # A fresh producer differs in both declaration order and symbol names.
    renamed = list(T)
    renamed[:12] = T[8:12]+T[:8]
    for j in range(0,len(T),4):
        if renamed[j] in (0,4):
            field = j+(1 if renamed[j]==0 else 3)
            renamed[field] = -7000-renamed[field]
    yield 'events',base
    yield 'one-root',replace(base,data=(1,1,-1,-1,-1,-2,2))
    yield 'withdraw-other',replace(base,data=(1,1,2,-2,-2,-1,1))
    yield 'empty',replace(base,data=())
    yield 'invalid-event',replace(base,data=(2,1,0))
    yield 'output-limit',replace(base,cap=2)
    yield 'app-limit',replace(read,run=3)
    yield 'app-zero',replace(base,run=0)
    yield 'fresh',replace(base,source=FRESH,slots=1,data=(162,))
    yield 'no-slot',replace(base,source=FRESH,data=(162,))
    yield 'data-boundary',replace(base,source=FRESH,slots=1,data=())
    yield 'read',read
    yield 'renamed',replace(base,replacement=tuple(renamed))
    yield 'replace-defect',replace(read,replacement=BAD_T)
    yield 'masked',replace(read,replacement=BAD_T,source=ALIAS)
    yield 'rebuild-defect',replace(read,producer=BAD_T,seed=BAD_IMAGE)
    yield 'seed-swap',replace(read,route=2,seed=BAD_IMAGE)
    yield 'seed-invalid',replace(read,route=2,seed=change(IMAGE,0,-1))
    yield 'build-partial',replace(base,build=550)
    yield 'rebuild-partial',replace(base,rebuild=4000)
    yield 'missing-name',replace(read,source=change(READ,3,500))
    yield 'bad-producer',replace(read,producer=change(T,7,8))
    yield 'bounds',replace(base,producer=PAD_T,replacement=PAD_T,source=MAX_PROGRAM,
                           data=tuple(i%17-7 for i in range(599))+(I32_MIN,),slots=300,cap=512)
    yield 'overflow',replace(base,source=(6,0,0,0, 1,2,2147483647,0, 3,2,2,0)+END)
    yield 'wrong-length',replace(read,replacement=(6,0,0,0)+END)
    yield 'empty-generator',replace(read,replacement=END)
    yield 'wrong-code',replace(read,replacement=(6,0,0,0)*4+END)
    yield 'wrong-source',replace(read,replacement=(1,2,4,0, 6,2,0,0)+(6,1,0,0)*3+END)
    yield 'restore',base


# Paired comparison grid. Other cases are stress probes, not speed comparisons.
GRID = ('events','one-root','invalid-event','fresh','read','output-limit')


def plan():
    for key,g in cases():
        modes = (4,2,3,5) if key in GRID else (g.route,)
        for route in modes:
            yield key+'/'+str(route),replace(g,route=route).request()
    req = Job().request()
    for key,bad in [('short',req[:8]),('short4',req[:10]),('tail',req+(0,)),('cut',req[:-1]),
                    ('seed-smuggle',change(req,3,4)),('negative',change(req,11,-4)),
                    ('huge',change(req,4,2**63-1)),('wide',change(req,len(req)-1,2**31)),
                    ('unpaid',change(req,10,65537)),('bad-tag',change(req,0,1))]:
        yield 'frame/'+key,bad
