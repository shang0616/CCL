"""Trusted public fixtures. No subexpressions, placements or expected reads in candidate frames."""
from base64 import b64decode
import gzip
from hashlib import sha256
import json
from pathlib import Path

from experiments.b17.review import decode, oracle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EX = ROOT/'examples'
OLD = ROOT/'docs/evidence/b15/run'
C = json.loads((HERE/'cases.json').read_bytes())
TOOLS = [EX/'b14/check.cclng', EX/'b15/objects.cclng']
A = 'sym + 40 > len(b)'
B = 'word(b,sym+36) != len(b)-sym-36'


def need(ok,*why):
    if not ok:
        raise ValueError(why)


def once(s, before, after):
    need(s.count(before) == 1,'edit must be unique',before)
    return s.replace(before,after)


def inputs():
    src = TOOLS[0].read_bytes().split(b'fn main():')[0]+TOOLS[1].read_bytes()
    need(sha256(src).hexdigest() == json.loads((OLD/'environment.json').read_bytes())['driver_sha256'],
         'historical driver')
    s = src.decode('ascii')
    pair = A+' or '+B
    first = 'word(b,0) != 99940'
    second = 'word(b,4) != 0'
    renamed = once(s,'fn shell(','fn header(').replace('shell(', 'header(')
    renamed = once(renamed,'let sym = word(b,8)','let offset = word(b,8)')
    # Rename uses in the target function, including after the observed prefix.
    start,rest = renamed.split('fn header(')
    region,tail = rest.split('\n# Negative on mismatch.')
    renamed = start+'fn header('+region.replace('sym','offset')+'\n# Negative on mismatch.'+tail
    variants = dict(origin=s, reverse=once(s,pair,B+' or '+A), rename=renamed,
                    strict=once(s,A,A+'-1'),
                    shift=once(s,B,B.replace('36','32')),
                    binding=once(s,'let sym = word(b,8)','let sym = word(b,36)'),
                    order=once(s,first+' or '+second,second+' or '+first),
                    split=once(s,pair,A+':\n        return false\n    if '+B))
    need(variants.keys() == C['groups'].keys(),'case list')
    return {k:(v.encode(),'header' if k=='rename' else 'shell') for k,v in variants.items()}


def direct(source,name,trace):
    # Full original function. A separate instrumented control observes attempts and the boundary.
    s = source.split(b'fn main():')[0].decode('ascii')
    if trace:
        s = once(s,'fn word(','''fn observed(arr: Array<I64>, idx: I64) -> I64:
    print(idx)
    return arr[idx]

fn word(''')
        line = next(line for line in s.splitlines() if line.startswith('    return b[i] + 256'))
        replacement = line
        for idx in ('i','i+1','i+2','i+3'):
            replacement = once(replacement,'b['+idx+']','observed(b,'+idx+')')
        s = once(s,line,replacement)
        s = once(s,'    if ref:\n','    print(-3)\n    if ref:\n')
    return (s+f'''fn main():
    let bytes = read_ints()
    if {name}(bytes,false):
        print(1)
    else:
        print(0)
''').encode()


def pack(src,name):
    raw = bytes([len(name)])+name.encode()+src
    values = [len(raw),*(int.from_bytes(raw[i:i+4],'little') for i in range(0,len(raw),4))]
    check = bytes(w >> (8*j) & 255 for w in values[1:] for j in range(4))
    need(1 <= len(src) <= 32768 and len(values) <= 10000 and check == raw+bytes((-len(raw))%4),
         'transport')
    return values


def samples():
    rows = {}
    with gzip.open(OLD/'raw.jsonl.gz') as log:
        for r in map(json.loads,log):
            if r['name'] in ['original/'+k for k in C['records']+['twin']]:
                words = list(map(int,json.loads(b64decode(r['raw']['stdout']))['output']))
                need(len(words) == 2+words[0]+words[1+words[0]],'object boundary')
                rows[r['name'].split('/')[1]] = words[1:1+words[0]]
    for k,edits in C['mutations'].items():
        b = bytearray(rows['base'])
        for pos,v in zip(edits[::2],edits[1::2],strict=True):
            b[pos:pos+4] = v.to_bytes(4,'little')
        rows[k] = list(b)
    for k,n in C['truncate'].items():
        rows[k] = rows['base'][:n]
    return rows


def derive(call,k,pair):
    src,name = pair
    status,table = call('derive/'+k,'derive',pack(src,name))
    need(status == 'OK' and table == decode(src,name),'table',k,status,table)
    return table


def compare(call,k,tag,pair,table,data):
    key = k+'/'+tag
    status,out = call('execute/'+key,'execute',table+data)
    plain,answer = call('plain/'+key,'plain_'+k,data)
    traced,trace = call('traced/'+key,'traced_'+k,data)
    need(plain == traced,'instrumentation changed fault',key)
    if plain == 'OK':
        need(answer in ([0],[1]) and answer == trace[-1:],'full result',key)
        trace = trace[:-1]
    else:
        need(not answer,'unexpected direct output')
    reached = -3 in trace
    observed = (('PASS',trace[:trace.index(-3)]) if reached else
                ('REJECT' if plain == 'OK' else plain,trace))
    expected = oracle(*pair,data)
    result,indices = expected
    need(observed == expected and (reached or answer != [1]),'direct trace',key,observed,expected)
    suffix = {'PASS':[-3],'REJECT':[-2],'E_BOUNDS':[]}[result]
    need(out == indices+suffix and status == ('OK' if suffix else result),'execution',key,status,out,expected)
    controls = {mode:list(oracle(*pair,data,mode)) for mode in ('eager','fixed')}
    return dict(prefix=result,attempts=indices,full=answer[0] if answer else plain,**controls)


def hand(call):
    tasks = inputs()
    twin = samples()['twin']
    short = [0,0]
    past = twin.copy()
    past[8:12] = (93).to_bytes(4,'little')
    seq = [j for i in (0,4,12,16,28,32,40,48,36,8) for j in range(i,i+4)]
    controls = [('origin','edge',twin,'PASS',seq+[128,129,130,131]),
                ('origin','past',past,'REJECT',seq),('origin','short',short,'REJECT',[]),
                ('reverse','past',past,'E_BOUNDS',seq+[129,130,131,132])]
    tables = {k:derive(call,k,tasks[k]) for k in ('origin','reverse')}
    results = {}
    for k,label,data,expected,indices in controls:
        r = compare(call,k,label,tasks[k],tables[k],data)
        need((r['prefix'],r['attempts']) == (expected,indices),'hand',k,label,r)
        results[k+'/'+label] = r
    return dict(hand=results,planned=sum(1+3*len(ids) for ids in C['groups'].values())
                +len(C['invalid'])+len(C['bad_tables']))


def invalid(src):
    s = src.decode('ascii')
    options = dict(missing=s, unknown=once(s,A,A.replace('sym','unused')),
                   rebind=once(s,'let sym = word(b,8)','let size = word(b,8)'),
                   return_true=once(s,B+':\n        return false',B+':\n        return true'),
                   unsupported=once(s,A,A.replace('+','*')),
                   no_boundary=once(s,'    if ref:\n','    if true:\n'))
    return {k:pack(v.encode(),'absent' if k=='missing' else 'shell') for k,v in options.items()}


def damaged(table):
    i = 2+2*table[1]
    extra = table.copy()
    extra[i] += 1
    extra.extend([0,3])
    unbound = table.copy()
    unbound[i+1:i+3] = [2,0]
    bad = table.copy()
    bad[2] = 2
    return dict(extra_operand=extra,unbound_slot=unbound,bad_word=bad,invalid_tail=table[:-2]+[11,0])


def main_batch(call):
    tasks = inputs()
    data = samples()
    tables,results,rejected = {},{},{}
    for k,ids in C['groups'].items():
        table = derive(call,k,tasks[k])
        tables[k] = table
        for tag in ids:
            results[k+'/'+tag] = compare(call,k,tag,tasks[k],table,data[tag])
    need(tables['origin'] == tables['rename'] == tables['split'] != tables['reverse'],'form')
    for src,frames,labels in [('derive',invalid(tasks['origin'][0]),C['invalid']),
                              ('execute',damaged(tables['origin']),C['bad_tables'])]:
        need(list(frames) == labels,'negative list')
        for label,frame in frames.items():
            # Even an early exit on a tiny input must not mask an invalid instruction suffix.
            status,out = call('reject/'+label,src,frame+([0] if src=='execute' else []))
            need(status == 'OK' and out == [-1],'bad control',label,status,out)
            rejected[label] = out
    need(results['origin/moved']['fixed'][0] != 'PASS'
         and results['origin/onepast']['eager'][0] == 'E_BOUNDS'
         and results['split/onepast']['eager'][0] == 'REJECT'
         and results['origin/tail']['prefix'] == 'PASS' and results['origin/tail']['full'] == 0
         and results['origin/base']['attempts'] != results['order/base']['attempts'],'discrimination')
    return dict(tables=tables,results=results,rejected=rejected)
