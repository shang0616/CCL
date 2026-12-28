"""B16. Only trusted, predeclared local examples are used as direct controls."""
from base64 import b64decode
from hashlib import sha256
from pathlib import Path
import gzip
import json

from experiments.b16.review import decode, oracle

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
C = json.loads((HERE/'cases.json').read_bytes())
EX = ROOT/'examples'
OLD = ROOT/'docs/evidence/b15/run'
TOOLS = {k: EX/v for k,v in C['files'].items()}


def need(test, *why):
    if not test:
        raise ValueError(why)


def function(name, a, b, expr):
    # Distractor: a longer name with the same prefix and a comment containing a fake header.
    return (f'#!ccl locale=en\n# fn {name}(\nfn {name}z(x: I64) -> I64:\n    return x\n\n'
            f'fn {name}({a}: Array<I64>, {b}: I64) -> I64:\n    return {expr}\n').encode()


def inputs():
    files = {k:p.read_bytes() for k,p in TOOLS.items()}
    files['driver'] = files['nested'].split(b'fn main():')[0]+files['driver']
    need(sha256(files['driver']).hexdigest() ==
         json.loads((OLD/'environment.json').read_bytes())['driver_sha256'], 'B15 identity')
    tasks = {k:(s,'word',C['originals']) for k,s in files.items()}
    for k,(name,a,b,expr,ids) in C['variants'].items():
        tasks[k] = function(name,a,b,expr), name, ids
    return tasks


def harness(src, name):
    return src.split(b'fn main():')[0]+f"""
fn main():
    let d = read_ints()
    let size = len(d)-1
    var data = 0..size
    var j = 0
    while j < size:
        set(mut data,j,d[j+1])
        j = j+1
    print({name}(data,d[0]))
""".encode()


def data():
    frames = dict(C['data'])
    refs = {k:frame for k,frame in frames.items() if isinstance(frame[0],str)}
    with gzip.open(OLD/'raw.jsonl.gz') as f:
        for line in f:
            r = json.loads(line)
            for k, (ref, at) in refs.items():
                if r['name'] == 'original/'+ref:
                    out = list(map(int,json.loads(b64decode(r['raw']['stdout']))['output']))
                    frames[k] = [at,*out[1:1+out[0]]]
    need(all(type(d[0]) is int for d in frames.values()), 'missing data')
    return frames


def template(index, xs):
    if not all(0 <= x < 256 for x in xs):
        return ['OUTSIDE',0]
    if index < 0 or index+4 > len(xs):
        return ['E_BOUNDS',0]
    return ['OK',int.from_bytes(bytes(xs[index:index+4]),'little')]


def extract(call, k, src, name):
    status,table = call('lower/'+k,'lower',[len(name),*name.encode(),*src])
    need(status == 'OK' and table == decode(src,name), 'lowering',k,status,table)
    return table


def compare(call, k, src, name, table, label, frame):
    key = k+'/'+label
    fault,trace = call('apply/'+key,'apply',table+frame)
    direct,words = call('direct/'+key,k,frame)
    expected,value,step = oracle(src,name,frame[0],frame[1:])
    tail = [value] if expected == 'OK' else []
    need(fault == direct == expected and trace == list(range(1,step+1))+tail and words == tail,
         'calculation',key,fault,trace,direct,words,expected,value,step)
    return dict(status=fault,value=tail,attempts=step,template=template(frame[0],frame[1:]))


def hand(call):
    # 2^31 exceeds signed I32. 256 * 2^55 overflows I64 before (flat)
    # or after (nested) the first missing load at offset 2.
    tasks = inputs()
    results = {}
    for k,code,ordinal in [('flat','E_OVERFLOW',8),('nested','E_BOUNDS',12)]:
        src,name,_ = tasks[k]
        table = extract(call,k,src,name)
        for label,frame,answer in [('width',[0,0,0,0,128],('OK',[2147483648],23)),
                                   ('order',[0,1,2**55],(code,[],ordinal))]:
            row = compare(call,k,src,name,table,label,frame)
            need((row['status'],row['value'],row['attempts']) == answer, 'hand',k,label,row)
            results[k+'/'+label] = row
    planned = sum(1+2*len(ids) for _,_,ids in tasks.values()) + len(C['reject']) + len(C['bad_tables'])
    return dict(hand=results,planned=planned)


def main_batch(call):
    tasks = inputs()
    frames = data()
    tables,results,refused = {},{},{}
    for k,(src,name,ids) in tasks.items():
        table = extract(call,k,src,name)
        tables[k] = table
        for label in ids:
            results[k+'/'+label] = compare(call,k,src,name,table,label,frames[label])
    need(tables['flat'] != tables['nested'] == tables['driver'] == tables['rename'], 'structure')
    need(results['minus/mix']['value'] != results['nested/mix']['value'], 'template not distinguished')
    for k,(expected,body) in C['reject'].items():
        src = function('word','b','i',body)
        if body == 'absent':
            src = src.replace(b'fn word(b:',b'fn another(b:')
        if body == 'duplicate':
            src = tasks['nested'][0]*2
        if body == 'bad_type':
            src = tasks['nested'][0].replace(b'fn word(b: Array<I64>',b'fn word(b: Array<F64>')
        if body == '33terms':
            src = function('word','b','i','+'.join(['1']*33))
        status,words = call('reject/'+k,'lower',[4,*b'word',*src])
        need((status,words) == ('OK',[expected]),'rejection',k,status,words)
        refused[k] = words
    for j,frame in enumerate(C['bad_tables']):
        key = 'table'+str(j)
        status,words = call('reject/'+key,'apply',frame)
        need((status,words) == ('OK',[-1]),'invalid table',key,status,words)
        refused[key] = words
    return dict(tables=tables,results=results,rejected=refused)
