"""New static declarations, controlled substitutions and independent expectations."""
import json
from pathlib import Path

from experiments.b12.protocol import field, need, packet, unpack
from experiments.b12.review import verify as check_original
from experiments.b15.review import verify

CASES = json.loads(Path(__file__).with_name('cases.json').read_bytes())
BOUND = 1 << 31


def frame(d, a, b, x, y):
    return [x, y, *field(packet(d)), *field(a), *field(b)]


def replacement(blob, at, data):
    need(0 <= at <= len(blob)-len(data) and blob[at:at+len(data)] != data, 'ineffective change')
    return blob[:at]+data+blob[at+len(data):]


def generate(call, name, d):
    a,b = unpack(call(name, 'pair', packet(d)))
    check_original(d,a,b)
    return a,b


def direct(call, name, d, x, y):
    target, = [c for c in d[3] if isinstance(c,str)]
    p = dict(d[:2])[target][1:]
    value, = call(name,'direct',[*field(p),x,y])
    return value


def check(call, name, d, a, b, x, y):
    output = call(name,'objects',frame(d,a,b,x,y))
    expected = verify(d,a,b,x,y)
    need(output == expected, 'independent disagreement',name,output,expected)
    return output


def hand(call):
    d = [['spar',[1,0,-1,0,0]],['kite',[1,1,1,0,0]],'sail',[34,'kite']]
    a,b = generate(call,'pre/original',d)
    value = direct(call,'pre/source',d,BOUND-1,1)
    normal = check(call,'pre/normal',d,a,b,-1,1)
    overflow = check(call,'pre/overflow',d,a,b,BOUND-1,1)
    wrong = replacement(a,60+16+10,bytes(4))
    low = check(call,'pre/low',d,wrong,b,BOUND-1,1)
    need(normal == [1,8,1,16,1,1,1,1,0,-1,-1,0,0] and value == BOUND+1
         and overflow == [1,8,1,16,1,1,1,1,1,2,9,1,value]
         and low == [1,8,1,16,2,1,1,0,1,2,9,-BOUND,0], 'low-tag witness')
    need(check(call,'pre/short',d,a[:45],b,1,2) == [3], 'invalid shell')
    need(check(call,'pre/absent',d,a,b'',1,2) == [0], 'missing')
    full = frame(d,a,b,1,2)
    for i, invalid in enumerate((full[:-1],[BOUND,*full[1:]],frame(d,a,[256],1,2),
                                 frame([d[0],d[0],*d[2:]],a,b,1,2))):
        need(call(f'pre/invalid{i}','objects',invalid) == [-1], 'invalid frame',i)
    return dict(normal=normal,overflow=overflow,low=low,
                planned=3*len(CASES['requests'])+1+sum(map(len,CASES['controls'].values())))


def word(data, offset):
    return int.from_bytes(data[offset:offset+4],'little')


def reverse_symbols(blob, reference):
    pos = word(blob,8)
    blob = replacement(blob,pos,blob[pos+18:pos+36]+blob[pos:pos+18])
    if reference:
        idx = word(blob,44)+4
        blob = replacement(blob,idx,bytes([1-blob[idx]]))
    return blob


def specimen(name, tag, originals, rebuilt):
    # Origins are held outside the candidate. A derivative has no original invocation.
    a,b = originals[name]
    origins = ['original/'+name]*2
    sa,rel = word(a,8),word(b,44)
    if tag in ('clean','normal_zero'):
        pass
    elif tag == 'repeat':
        a,b = rebuilt[name]
        origins = ['rebuild/'+name]*2
    elif tag == 'other_mode':
        other = 'twin' if name == 'base' else 'base'
        a,b = originals[other]
        origins = ['original/'+other]*2
    elif tag == 'old_pair':
        a,b = originals['base']
        origins = ['original/base']*2
    elif tag == 'old_reference':
        b = originals['base'][1]
        origins[1] = 'original/base'
    elif tag == 'missing':
        a = b''
    elif tag == 'truncated':
        b = b[:-1]
    elif tag == 'low_tag':
        a = replacement(a,86,bytes(4))
    elif tag == 'same_size':
        a = replacement(a,78,b'\x29')
    elif tag == 'other_changed':
        a = replacement(a,62,b'\x01')
    elif tag in ('other_bad','target_unknown'):
        a = replacement(a,60,b'\x00')
    elif tag in ('literal','high_word','addend'):
        b = replacement(b,{'literal':60,'high_word':64,'addend':68}[tag],b'\x01')
    elif tag == 'alias':
        # Both label values now zero.
        s = sa if word(a,sa+8) else sa+18
        a = replacement(a,s+8,bytes(4))
    elif tag == 'wrong_slot':
        b = replacement(b,rel,bytes(4))
    elif tag == 'bad_index':
        b = replacement(b,rel+4,b'\x02')
    elif tag == 'wrong_label':
        b = replacement(b,word(b,8)+18*word(b,rel+4),b'z')
    elif tag in ('other_padding','target_padding'):
        a = replacement(a,91 if tag == 'other_padding' else 107,b'\x00')
    elif tag == 'reverse_symbols':
        a,b = reverse_symbols(a,False),reverse_symbols(b,True)
    elif tag == 'alternate':
        start = 60 if name == 'first' else 76
        need(a[start:start+2] in (b'\x89\xc8',b'\x89\xd0'),'seed')
        a = replacement(a,start,bytes([139,192+(a[start+1]-192)//8]))
    elif tag == 'wrong_suffix':
        b = replacement(b,len(b)-2,b'z')
    elif tag == 'long_overlap':
        a = replacement(a,sa+18+4,a[sa+4:sa+8])
    elif tag == 'swap_operands':
        a = replacement(a,62,bytes.fromhex('0501010000 7008 83c00d 7009'))
    elif tag == 'reverse_exits':
        a = replacement(a,66,b'\x10')
        a = replacement(a,73,b'\x03')
        a = replacement(a,77,a[83:89]+a[77:83])
    elif tag == 'wrong_tag':
        a = replacement(a,84,b'\x01')
    elif tag == 'break_jump':
        a = replacement(a,66,b'\x0b')
    else:
        raise ValueError(tag)
    for i, blob in enumerate((a,b)):
        if blob != originals[name][i] and origins[i] == 'original/'+name:
            origins[i] = None
    return a,b,origins


def main_batch(call):
    originals,rebuilt,values = {},{},{}
    for name,case in CASES['requests'].items():
        d = case['decl']
        originals[name] = generate(call,'original/'+name,d)
        values[name] = direct(call,'direct/'+name,d,*case['xy'])
        rebuilt[name] = generate(call,'rebuild/'+name,d)
        need(originals[name] == rebuilt[name], 'rebuild drift',name)
    need(originals['base'] == originals['twin'] and originals['base'][1] == originals['moved'][1],
         'expected identical bytes')
    zero = direct(call,'direct/normal_zero',CASES['requests']['base']['decl'],-1,1)
    report = {}
    for name,tags in CASES['controls'].items():
        case = CASES['requests'][name]
        for tag in tags:
            key = name+'/'+tag
            xy = [-1,1] if tag == 'normal_zero' else case['xy']
            expected = zero if tag == 'normal_zero' else values[name]
            a,b,origins = specimen(name,tag,originals,rebuilt)
            answer = check(call,'inspect/'+key,case['decl'],a,b,*xy)
            bound = answer[0] == 1
            local = bound and answer[4] == 1
            whole = bound and answer[7] == 1
            same = (a,b) == rebuilt[name]
            exact = same and origins == ['original/'+name]*2
            if local:
                need(answer[-1] == expected, 'valid target vs direct',key)
            if same:
                need(whole,'lost original',key)
            report[key] = dict(reply=answer,direct=expected,local=local,whole=whole,
                               byte_match=same,origins=origins,original_pair=exact)
    need(report['base/clean']['reply'][3] == 16 and report['moved/clean']['reply'][3] == 32
         and report['base/low_tag']['reply'][8:] == [1,2,9,-BOUND,0]
         and report['base/normal_zero']['reply'][8:] == [0,-1,-1,0,0], 'lost separation')
    return report
