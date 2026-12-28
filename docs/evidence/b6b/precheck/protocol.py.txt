"""B6b. A fixed loop gets the same count and complete input as both generated forms."""
from pathlib import Path
from time import perf_counter_ns
import json

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EX = ROOT/'examples/b6b'
VM = ROOT/'examples/b5/chain.cclng'
SPEC = json.loads((HERE/'contract.json').read_bytes())
OLD = ROOT/'experiments/b6/cases.json'
MA = ROOT/'examples/b6'
S0_ENV = ROOT/'docs/evidence/b5/public-01/environment.json'


def check(ok, *detail):
    if not ok:
        raise ValueError(*detail)


def batch_program():
    # Trusted adapter. Keep B5 lower (including both checks) and instruction dispatch exactly.
    text = VM.read_text('utf8')
    prefix = text[:text.index('fn execute(')]
    body = text[text.index('    var r = 0..16', text.index('fn execute(')):text.index('fn main(')]
    check('not valid(dst, 0, size) or not matches' in prefix, 'unrecognized lower')
    signature = ('fn run_checked(d: Array<I64>, img: Array<I64>, start: I64, offset: I64, '
                 'size: I64, fuel: I64, cap: I64, slots: I64, mut dst: Array<I64>) -> I64:\n')
    return (prefix + signature + body + (EX/'window.cclng').read_text('utf8')).encode()


def words(p):
    return list(map(int, p.read_bytes().split()))


def prototype(kind):
    old = json.loads(OLD.read_bytes())['prototypes'][kind]
    return old[:4] + old[8:12] + old[4:8] + old[12:]


def data_for(kind, n, window):
    if window == 'edges':
        return [(256,16,[]), (256,16,[-1,9]), (256,16,[9,-1]), (256,16,[-2**31,-1,7,7]),
                (256,1,[0]*n), (0,16,[2]*n), (256,1,[-1]), (256,2,[-2**31,-1]), (256,16,[1]*n)]
    if window == 'tight':
        return [(k,16,[-1 if kind=='A' else 1]*n) for k in (4*n+2,5*n+3,6*n+2)]
    count = SPEC['windows']['one' if window == 'rename' else window]
    return [(256,16,[(i*5+j*3)%11-5 for j in range(n+1)]) for i in range(count)]


def verify(group, route, src, budget):
    # A syntactic, scoped proof for the two protocols, never an expander.
    if (not src or len(src)%4 or len(src)>600 or
            any(type(k) is not int or not -2**31 <= k < 2**31 for k in src)):
        return 'invalid'
    if len(src)//4 > budget:
        return 'unknown'
    def rows(data):
        return list(zip(*[iter(data)]*4))
    model = rows(prototype(group[0]))
    target = rows(src)
    n = int(group[1])
    if target[0] != model[0] or target[-1] != model[-1]:
        return 'wrong'
    middle = target[1:-1]
    if route == 'F':
        if not middle or middle.pop(0) != (2,8,2,0):
            return 'wrong'
    used = set()
    if route in 'FH':
        if len(middle) < 3:
            return 'wrong'
        op, head, b, c = middle.pop(0)
        if (op,b,c) != (0,0,0) or middle.pop() != (4,2,8,head):
            return 'wrong'
        if route == 'H' and middle.pop() != (1,8,n,0):
            return 'wrong'
        used.add(head)
    block = model[1:-1]
    count = n if route == 'G' else 1
    if len(middle) != count*len(block):
        return 'wrong'
    for i in range(count):
        part = middle[i*len(block):(i+1)*len(block)]
        key = part[-2][1]
        if key in used:
            return 'wrong'
        used.add(key)
        for (op,a,b,c), actual in zip(block, part, strict=True):
            if actual != (op,key if op==0 else a,b,key if op==4 else c):
                return 'wrong'
    return 'pass'


def windows():
    for i, name in enumerate([*SPEC['windows'], 'edges', 'tight']):
        order = 'FGH' * 2
        for r in order[i%3:i%3+3]:
            yield r, name
    yield 'H','rename'


def scheduled():
    return [g+'/'+r+'/'+w for g in SPEC['groups']
            for r,w in [('G','build'),('H','build'),*windows()]]


def parse(out, records):
    at, results = 0, []
    for fuel, cap, _ in records:
        line = out[at:at+4]
        check(len(line)==4,'truncated')
        status, spent, staged, value = line
        check(status in (0,3,4,5,6) and value==0 and 0<=spent<=fuel and 0<=staged<=cap, line)
        end = at + 4 + (0 if status else staged)
        results.append(out[at:end])
        at = end
    check(at==len(out), 'length')
    return results


def dispatch(send, emit):
    # Synchronous calls only. Apply never takes a reference output or an expected trace.
    cache = {}
    for group in SPEC['groups']:
        kind,n = group[0],int(group[1])
        proto = prototype(kind)
        cache[group,'F'] = words(EX/(kind.lower()+'.ma'))
        for route, name in [('G','expand'),('H','loop')]:
            src = words(MA/(name+'.ma'))
            payload = [n]+proto
            out = send(group+'/'+route+'/build', [5,8,0,0,len(src),len(payload),0,65536,512,0]+src+payload)
            check(len(out)>4 and out[0]==out[3]==0 and len(out)==out[2]+4, 'build',group,route)
            cache[group,route] = out[4:]

        def consume(name, route, tag, text, window, limit=150, active=True):
            start = perf_counter_ns()
            status = ('revoked' if not active else 'stale' if tag != group
                      else verify(group,route,text,limit))
            emit(name, status, perf_counter_ns()-start)
            if status != 'pass':
                return None
            records = data_for(kind,n,window)
            packet = [len(text),n,len(records),int(window=='reload')]+text
            for fuel,cap,data in records:
                packet += [len(data)+1, fuel, cap, n, *data]
            return parse(send(name,packet),records)

        # All refusals go through the same dispatcher. Passing would try to launch
        # an unscheduled call, rejected by the independent name/sequence guard.
        flat = cache[group,'G']
        branches = [i+3 for i in range(0,len(flat),4) if flat[i]==4]
        for fault, where, other in [('last',0,-1),('first',-1,0)]:
            bad = flat.copy()
            bad[branches[where]] = flat[branches[other]]
            check(consume(group+'/'+fault, 'G', group, bad, 'one') is None, fault)
        for label, tag, body, cap, active in [
                ('budget',group,flat,len(flat)//4-1,True), ('malformed',group,flat[:-1],150,True),
                ('revoked',group,flat,150,False), ('epoch',group+'-old',flat,150,True)]:
            check(consume(group+'/'+label,'G',tag,body,'one',cap,active) is None,label)
        if kind == 'B':
            other = cache['A'+str(n),'H']
            check(consume(group+'/previous','H','A'+str(n),other,'one') is None,'stale')
            check(consume(group+'/relabel','H',group,other,'one') is None,'wrong prototype')
        if n == 4:
            check(consume(group+'/count','G',group,cache[kind+'2','G'],'one') is None,'old n')
        first = None
        for route, window in windows():
            src = cache[group,route]
            if window == 'rename':
                # Positive control, never used for timing or generation.
                src = src.copy()
                for i in range(0,len(src),4):
                    if src[i]==0 and src[i+1]!=-1:
                        src[i+1]=78
                    if src[i]==4 and src[i+3]!=-1:
                        src[i+3]=78
            name = group+'/'+route+'/'+window
            runs = consume(name,route,group,src,window)
            check(runs is not None,'legal rejection',name)
            if window=='one' and route=='H':
                first = runs
            if window=='rename':
                check(first==runs, 'rename')
