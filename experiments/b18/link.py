"""Static S0 assembly for a bounded prefix transfer. No runtime source rewriting."""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[2]
EX = ROOT/'examples'
B16 = EX/'b16/lower.cclng'
S = B16.read_bytes().decode('ascii')
LIB, REST = S.split('fn prefix(')
ORIGINAL, REST = REST.split('fn locate(')
ORIGINAL = 'fn prefix('+ORIGINAL
REST = 'fn locate('+REST
BUILD = REST.split('# 40 and 91')[0]+(EX/'b18/build.cclng').read_bytes().decode('ascii')
SINGLE = '''fn main():
    let frame = read_ints()
    let p = frame[0]
    let size = frame[1]
    var d = 0..size
    let n = len(frame)-size-2
    var key = 0..n
    var x = 0
    while x < size:
        set(mut d,x,frame[x+2])
        x = x+1
    x = 0
    while x < n:
        set(mut key,x,frame[size+2+x])
        x = x+1
    let ok = prefix(d,p,key)
    print(-20)
    if ok:
        print(1)
    else:
        print(0)
'''
ENTRY = '''    let packet = read_ints()
    if len(packet) < 2 or packet[0] < 4 or packet[0] > 130 or packet[0]+1 >= len(packet):
        print(-9)
        return
    let words = packet[0]
    var tape = 0..words
    var cursor = 0
    while cursor < words:
        set(mut tape,cursor,packet[1+cursor])
        cursor = cursor+1
    if tape[0] != 1 or 2+2*tape[1] != words:
        print(-9)
        return
    let remaining = len(packet)-words-1
    var FRAME = 0..remaining
    cursor = 0
    while cursor < remaining:
        set(mut FRAME,cursor,packet[1+words+cursor])
        cursor = cursor+1
'''
WATCH = '''fn observe(b: Array<I64>, idx: I64, first: Bool) -> I64:
    if first:
        print(idx)
    else:
        print(-100-idx)
    return b[idx]

'''


def need(ok,*why):
    if not ok:
        raise ValueError(why)


def once(s,a,b):
    need(s.count(a)==1,'nonunique edit',a)
    return s.replace(a,b)


def versions():
    f = ORIGINAL
    reverse = once(f,'var j = 0\n    while j < len(key):',
                   'var j = len(key)\n    while j > 0:\n        j = j-1')
    reverse = once(reverse,'        j = j+1\n','')
    reverse = re.sub(r'\bj\b','cursor',reverse)
    return dict(exact=f,reverse=reverse,skip=once(f,'var j = 0','var j = 1'),
                stride=once(f,'j = j+1','j = j+2'),
                swapped=once(f,'d[p+j] != key[j]','key[j] != d[p+j]'),
                strict=once(f,' > len(d)',' >= len(d)'),cosmetic=f,
                stalled=once(f,'j = j+1','j = j+0'))


def sources():
    raw = {k:(LIB+f+REST).encode() for k,f in versions().items()}
    raw['cosmetic'] = raw['exact']+b'\n# No changed predicate here.\n'
    need(raw['exact']==B16.read_bytes(),'original')
    return raw


def traced(f):
    f = once(f,' -> Bool:\n',' -> Bool:\n    print(-10)\n    print(p)\n    print(len(key))\n')
    f = re.sub(r'^( +)return (false|true)$',
               lambda m:m[1]+'print('+('-11' if m[2]=='true' else '-12')+')\n'+m[0],f,flags=re.M)
    f = re.sub(r'd\[(p\+\w+)\]',r'observe(d,\1,true)',f)
    return WATCH+re.sub(r'key\[(\w+)\]',r'observe(key,\1,false)',f)


def wired(body,observe=True):
    # Only wire a new read-only argument. No original matcher in any consumer.
    vm = (EX/'b18/machine.cclng').read_bytes().decode('ascii')
    if not observe:
        vm = re.sub(r'^ +print\((?!-9\)).*\n','',vm,flags=re.M)
    body = body.replace('prefix(','dispatch(tape,')
    for name in ('locate','lower','expr','build'):
        body = body.replace(name+'(',name+'(tape,')
        body = body.replace('fn '+name+'(tape,','fn '+name+'(tape: Array<I64>, ')
    var = 'frame' if 'let frame = read_ints()' in body else 'd'
    body = once(body,'    let '+var+' = read_ints()\n', ENTRY.replace('FRAME',var))
    code = LIB+vm+'\n'+body
    need('prefix(' not in code and 'fn dispatch(' in code,'retained predicate')
    return code


def programs():
    lower = once(REST,'    print(status)','    print(-20)\n    print(status)')
    compact = (EX/'b18/compact.cclng').read_bytes().decode('ascii')
    corpus = dict(seed=LIB+ORIGINAL+BUILD, rebuild=wired(BUILD), worker=wired(lower),
                  bare=wired(lower,False), plain=LIB+ORIGINAL+lower, fixed=LIB+compact+lower,
                  single=wired(SINGLE), observed_seed=LIB+traced(ORIGINAL)+BUILD)
    for k,f in versions().items():
        if k != 'stalled':
            corpus['direct_'+k] = LIB+traced(f)+lower
            corpus['single_'+k] = LIB+traced(f)+SINGLE
    return {k:v.encode('ascii') for k,v in corpus.items()}
