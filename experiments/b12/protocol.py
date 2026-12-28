"""One neutral input, four existing calls or a single new S0 call. Static bytes only."""
from copy import deepcopy
from pathlib import Path
import json

from experiments.b12.review import verify

HERE=Path(__file__).resolve().parent
CASES=json.loads((HERE/'cases.json').read_bytes())


def need(ok,*why):
    if not ok:
        raise ValueError(*why)


def field(seq):
    return [len(seq),*seq]


def names(records):
    return [v for name,data in records for v in (*field(name.encode('ascii')),*field(data))]


def reference(label,cells):
    frame=[*field(label.encode('ascii')),len(cells)]
    for x in cells:
        frame.extend([0,x] if type(x) is int else [1,*field(x.encode('ascii'))])
    return frame


def packet(decl):
    return names(decl[:2])+reference(*decl[2:])


def invalid(label):
    d=deepcopy(CASES['requests']['base'])
    if label=='duplicate':
        d[0][0]=d[1][0]
    elif label=='export-collision':
        d[2]=d[0][0]
    elif label=='foreign':
        d[3][1]='other'
    elif label=='bad-mode':
        d[0][1][0]=2
    elif label=='bad-step':
        d[1][1][2]=0
    elif label=='trailing':
        return packet(d)+[0]
    elif label=='cut':
        return packet(d)[:-1]
    elif label=='bad-literal':
        d[3][0]=2**32
    elif label=='no-reference':
        d[3]=[0,1]
    elif label=='two-references':
        d[3]=['alpha','beta']
    else:
        raise ValueError(label)
    return packet(d)


def unpack(out):
    n=out[0]
    need(0<n<=278 and n+1<len(out),'definition size')
    m=out[n+1]
    need(0<m<=176 and n+m+2==len(out),'reference size')
    return bytes(out[1:n+1]),bytes(out[n+2:])


def pair(call,label,decl,joint_first):
    def joint():
        # Only semantic inputs. No role, case identifier or computed layout in the frame.
        return unpack(call(label+'/joint','pair',packet(decl)))
    def segmented():
        leaves=[]
        for i,(name,program) in enumerate(decl[:2]):
            leaves.append((name,bytes(call(label+'/leaf'+str(i),'leaf',program))))
        a=call(label+'/define','coff',names(leaves))
        b=call(label+'/refer','ref',reference(*decl[2:]))
        return bytes(a),bytes(b)
    if joint_first:
        together,apart=joint(),segmented()
    else:
        apart,together=segmented(),joint()
    details=verify(decl,*together)
    need(details==verify(decl,*apart) and together==apart,label,'cross-path')
    return together,details


def hand(call):
    decl=[['xray',[0,1,1,0,0]],['yarn',[0,0,-1,1,0]],'lookup',[0,'yarn']]
    (a,b),result=pair(call,'pre',decl,True)
    need((len(a),len(b))==(132,126) and
         result==dict(target='yarn',slot=8,offset=16,sizes=[15,15]),'hand layout')
    # Check error paths after valid early work, before opening a main run.
    for i,frame in enumerate((packet(decl)[:-1],packet([*decl[:3],['lost']]))):
        need(call('bad'+str(i)+'/invalid','pair',frame)==[-1],'partial output')
    damaged=b[:60]+b'\x01'+b[61:]
    try:
        verify(decl,a,damaged)
    except ValueError:
        pass
    else:
        raise ValueError('unobserved adjacent literal')
    return dict(hand=result,planned=len(CASES['requests'])*5+len(CASES['invalid']))


def main_batch(call):
    pairs={}
    report={}
    for i,(label,decl) in enumerate(CASES['requests'].items()):
        pair_data,details=pair(call,label,decl,i%2==0)
        pairs[label]=pair_data
        report[label]=dict(**details,object_bytes=list(map(len,pair_data)),declaration_words=len(packet(decl)))
    for label in CASES['invalid']:
        need(call(label+'/invalid','pair',invalid(label))==[-1],label,'must reject as a unit')
    need(pairs['base']==pairs['again'] and pairs['wider']==pairs['othermode'],'same bytes')
    need(report['base']['offset']==16 and report['wider']['offset']==32,'entry movement')
    return pairs,report
