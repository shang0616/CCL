"""Post hoc diagnostic on the existing streams, not another opportunity to tune.

Keep every original call and add the two missing cells of the 2x2 intervention.
Judge absence of a Fault, equality of actual use and identity of supports separately.
Use the first opening prefix with a Fault when it should have held. Ask the same
controller to isolate (a) Fault, (b) silent use after capacity-only repair and
(c) Fault while the reference holds. All subsets keep the two seed events.
No score on new sources. 76 mixed uses + 4*5 subset executions + 9 ask calls.
Stop on mismatch, illegal subsets, source drift or exhaustion of the original cap.
"""
import argparse
from base64 import b64decode
from collections import Counter
import json
from pathlib import Path
import re

from bench import ROOT, ENV, batch, read, write, need, digest
from series import widths
from review import sets


def cells(base):
    for stage in ('open','resume'):
        for k,stream in read(base/stage/'result.json').items():
            for event in stream['receipts']:
                n = event['ticket'][1]
                yield (stage+'/'+k+'/'+str(n),stream['rows'][:n],stream['tracks'][3][n-1],
                       stream['tracks'][2][n-1],event['shadow'],event['actual'])


def compare(base,call):
    target = None
    matrix = {}
    for key,rows,old,fresh,shadow,actual in cells(base):
        tests = [shadow]
        for label,state,size in [('capacity',old[4],fresh[3]),('evidence',fresh[4],old[3])]:
            tests.append(call(key+'/'+label,'use',[state,size,*widths(rows)]))
        tests.append(actual)
        matrix[key]=tests
        if target is None and key.startswith('open/') and shadow==['E_BOUNDS'] and actual==['0']:
            target = key,rows
    need(target and len(target[1])==4,'no legal two-edit cut')
    key,rows = target
    observations = {}
    for mask in range(4):
        trial = rows[:2]+[r for j,r in enumerate(rows[2:]) if (mask>>j)&1]
        path = f'branch/{mask}/'
        old,fresh = [list(map(int,call(path+str(m),'watch',[m,*sum(trial,[])])))[-5:] for m in (3,2)]
        outcomes = []
        for i,(state,width) in enumerate(((old[4],old[3]),(old[4],fresh[3]),(fresh[4],fresh[3]))):
            outcomes.append(call(path+'use/'+str(i),'use',[state,width,*widths(trial)]))
        fault = outcomes[0]==['E_BOUNDS']
        held = outcomes[2]==['0']
        observations[mask]=[int(fault),int(held and outcomes[1] not in (['0'],['E_BOUNDS'])),int(fault and held)]
    paths = []
    for question in range(3):
        feedback = []
        for j in range(3):
            command,mask = map(int,call(f'ask/{question}/{j}','ask',[0,2,*feedback]))
            need(command==int(j<2) and mask in observations,question,j)
            if command:
                feedback.append(observations[mask][question])
        paths.append([feedback,mask])
    return dict(key=key,cells=matrix,observations=observations,paths=paths)


def verify(base):
    # Reconstruct every outcome from recorded bytes, antijoin live sets and the
    # consumer's closed-form semantics. No rerun of the participant or interpreter.
    raw = {}
    for line in (base/'contrast/raw.jsonl').read_bytes().splitlines():
        rec = json.loads(line)
        doc = json.loads(b64decode(rec['out'],validate=True))
        need(not rec['err'] and rec['key'] not in raw,rec['key'])
        if doc['fault']:
            need(rec['code']==1 and doc['fault']['code']=='E_BOUNDS' and rec['tool']=='use',rec['key'])
            out = ['E_BOUNDS']
        else:
            need(rec['code']==0,rec['key'])
            out = doc['output']
        raw[rec['key']]=(rec['tool'],rec['frame'],out)
    def check_use(key,state,size,values):
        tool,frame,out = raw.pop(key)
        want = ['0'] if state!=1 else (['E_BOUNDS'] if size<max(values) else [str(sum(range(2,len(values)+2)))])
        need((tool,frame,out)==('use',[state,size,*values],want),key)
        return out
    result = read(base/'contrast/result.json')
    counts = {s:[Counter() for _ in range(4)] for s in ('open','resume')}
    for key,rows,old,new,shadow,actual in cells(base):
        ref,values = sets(rows)
        need(ref==new,key)
        a = check_use(key+'/capacity',old[4],ref[3],values)
        b = check_use(key+'/evidence',ref[4],old[3],values)
        need(result['cells'][key]==[shadow,a,b,actual],key)
        for policy,out in enumerate([shadow,a,b,actual]):
            c = counts[key.split('/')[0]][policy]
            cap = new if policy&1 else old
            ev = new if policy&2 else old
            c.update(uses=1,fault=int(out==['E_BOUNDS']),wrong_use=int(out!=actual),
                     silent_release=int(actual==['0'] and out not in (['0'],['E_BOUNDS'])),
                     wrong_binding=int([cap[0],ev[1],ev[2]]!=new[:3]))
    need(result['key']=='open/c/4' and len(result['cells'])==38,'question source')
    # For this prefix, bit 0 introduces an opposing observation, bit 1 adds demand 10.
    for mask in range(4):
        prefix = 'branch/'+str(mask)+'/'
        rows = [[0,5,1,3,0,0,0,0],[1,12,1,1,1,1,9,0]]
        if mask&1:
            rows.append([1,2,1,-1,1,5,5,0])
        if mask&2:
            rows.append([0,1,1,10,0,0,0,0])
        ref,values = sets(rows)
        for m,expected in ((2,ref),(3,[1,2,0,3,1])):
            tool,frame,out = raw.pop(prefix+str(m))
            need(tool=='watch' and frame==[m,*sum(rows,[])] and list(map(int,out[-5:]))==expected,mask,m)
        for i,(state,cap) in enumerate(((1,3),(1,max(values)),(ref[4],max(values)))):
            check_use(prefix+'use/'+str(i),state,cap,values)
        need(result['observations'][str(mask)]==[mask>>1,mask&1,int(mask==3)],mask)
    for question,(bits,final) in enumerate((([1,0],2),([0,1],1),([0,0],3))):
        need(result['paths'][question]==[bits,final],question)
        for j,want in enumerate(([1,2],[1,1-bits[0]],[0,final])):
            tool,frame,out = raw.pop(f'ask/{question}/{j}')
            need(tool=='ask' and frame==[0,2,*bits[:j]] and list(map(int,out))==want,question,j)
    need(not raw,'unaccounted')
    return counts


if __name__=='__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--exe',type=Path,default=Path(ENV['s0']))
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument('--record',action='store_true')
    g.add_argument('--trial')
    args = p.parse_args()
    need(args.record or re.fullmatch('[a-zA-Z0-9_-]{1,40}',args.trial),'trial')
    base = ROOT/'docs/evidence/reuse' if args.record else ROOT/'target'/('reuse-'+args.trial)
    with batch(base,'contrast',args.exe.resolve()) as (folder,call):
        past = [json.loads(x) for x in (base/'usage.jsonl').read_bytes().splitlines()]
        need(past[-1]['stage']=='audit' and past[-1]['passed'],'audit')
        for p,h in past[-1]['sources'].items():
            need(digest(ROOT/p)==h,p)
        write(folder/'result.json',compare(base,call))
    with batch(base,'contrast-audit',args.exe.resolve()) as (folder,_):
        write(folder/'result.json',verify(base))
