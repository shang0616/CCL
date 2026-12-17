"""Independent post-hoc scorer. No calls to the conversational parser or simulator."""
import base64
import collections
import csv
import gzip
import hashlib
import json
import math
import random
import sys
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'experiments/e1/v1'))
import oracle

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def load(path):
    return json.loads(path.read_bytes())

def active(log):
    dead={(r['slot'],r['version']) for r in log['events'] if r['kind']==10}
    return {i['id']:(i,r) for i in log['items'] for r in [log['events'][i['n']-1]]
            if (r['slot'],r['version']) not in dead}

def raw_check(t,exp,env,files):
    a=t['answer']
    ir=t['ir']
    intent=ir['intent']
    before,after=t['before'],t['after']
    if t['turn']==1:
        assert before['cap']==env.get('cap',16) and not before['cursor']
        assert set(before['books'])==set(env.get('known',{}))|({'P'} if env.get('relation') else set())
        for name,val in env.get('known',{}).items():
            items=list(active(before['books'][name]).values())
            assert len(items)==1 and items[0][0]['value']==val and items[0][1]['kind']==1
        if 'P' in before['books']:
            pattern=[(r['kind'],r['sign'],r['a'],r['b']) for r in before['books']['P']['events']]
            obs=(1,1,0,0)
            neg=(1,-1,0,0)
            assert pattern==dict(opposed=[obs,neg],reverse=[neg,obs],positive=[obs],copy=[obs,(8,1,1,0)],
                                 independent=[obs,(1,1,1,0)],rule=[obs,obs,(3,1,1,2)])[env['relation']]
    acts=t['receipts']
    write=exp['action']
    assert t['revision']==t['base_revision']+bool(write)
    assert (before!=after)==bool(write)
    if write:
        code,_,ref=write.partition(':')
        if code=='resume':
            assert before['cap']<16 and after==dict(before,cap=16) and not acts
        else:
            assert len(acts)==int(code not in ('cite','claim'))
            if acts: assert (acts[0]['action'],acts[0]['id'])==(code,ref)
            key=acts[0].get('object','P') if acts else ir['slots']['object']
            assert all(before['books'].get(k)==after['books'].get(k)
                       for k in set(before['books'])|set(after['books']) if k!=key)
            old=before['books'].get(key,{'items':[],'events':[]})
            new=after['books'][key]
            for k in old: assert new[k][:len(old[k])]==old[k]
            assert len(new['events'])-len(old['events'])==(2 if code in ('replace','renew') else 1)
            items=active(new)
            if code=='withdraw':
                assert set(items)==set(active(old))-{ref} and ref in active(old)
            else:
                item,event=items[ref]
                if code in ('inspect','peek','replace'):
                    n=before['cursor'].get(key,0)+int(exp['intent']=='recheck')
                    assert n==acts[0]['index']
                    num=env['sensors'][key][n]
                    assert item['value']==acts[0]['reading']==(2 if code=='peek' else num)
                    assert event['kind']==(9 if code=='peek' else 1)
                    if code=='peek': assert num>=2
                    else: assert key not in env.get('blocked',[]) and after['cursor'][key]==n
                    if code=='replace':
                        prior=[r for _,r in active(old).values() if r['kind']==1]
                        assert len(prior)==1 and event['slot']==prior[0]['slot'] and event['version']==prior[0]['version']+1
                        assert len(items)==len(active(old))
                elif code=='renew':
                    assert event['sign']==env['next_b'] and event['version']==2 and 'B' not in active(old)
                    assert 'R2' in items and after['renewed']
                elif code in ('cite','claim'):
                    origin=exp['slots'].get('origin','document')
                    assert item['origin']==origin and item['value']==exp['value']
                    assert event['kind']==dict(document=5,teacher=4,report=4,story=7,forecast=6)[origin]
                    if code=='cite': assert event['a'] and len(active(old))==1
                else: raise ValueError(code)
    else:
        assert not acts
    docids=[]
    for doc in t['documents']:
        data=(ROOT/doc['path']).read_bytes()
        assert files[doc['path']]==doc['sha']==sha(data)
        if doc['line']: assert data.decode().splitlines()[doc['line']-1]==doc['excerpt']
        docids.append(doc['id'])
    if a['status']=='archive':
        assert docids==a['refs'] and docids and len(t['ccl'])==1
    calls=t['ccl']
    if intent in ('query','peek','claim','proof','resume','both','total','compare_time','gap',
                  'hyp_add','renew','inspect','recheck') and a['status'] not in ('unsupported','clarify'):
        assert calls
    if intent=='withdraw' and a['status'] not in ('clarify','absent'): assert calls
    licensed=set(docids)
    for log in after['books'].values():
        for name,(item,row) in active(log).items():
            if row['kind'] in (4,5,6,7,9): licensed.add(name)
    inputs=[]
    computed=[]
    for ix,c in enumerate(calls,1):
        assert c['run_id']==f"{t['session']}/{t['turn']}/{ix}"
        file=c['program'].replace('\\','/')
        assert c['binary']==files['target/release/ccl.exe'] and files[file]==c['source_sha']
        d=c['input']
        raw=''.join(str(n)+'\n' for n in d).encode()
        assert c['sha']==sha(raw) and not c['timeout']
        j=json.loads(base64.b64decode(c['stdout64']))
        if c['exit']:
            assert exp['status']=='fault' and j['fault']['code']=='E_STEPS' and d==[1,exp['slots']['x'],exp['slots']['y']]
            continue
        assert not c['stderr64'] and not j.get('fault')
        if file.endswith('quantity.cclng'):
            numbers=d[1:]
            if d[0]==1:
                assert len(numbers)==2 and list(map(int,j['output']))==[1,sum(numbers)]
                computed.append(numbers)
                licensed.add('算')
            else:
                assert d[0]==2 and inputs and numbers==inputs[-1]
                expected=[1,numbers[0]] if len(set(numbers))==1 else [3] if numbers else [0]
                assert list(map(int,j['output']))==expected
            continue
        assert file.endswith('lineage.cclng')
        rows=[vars(oracle.Fact(*d[i:i+11])) for i in range(8,len(d),11)]
        req=dict(query=d[1:8])
        oracle.verify_input(req,rows,raw)
        expected=oracle.expected(req,rows)
        actual=oracle.decode(j['output'])
        assert expected==actual and all(c['card'][k]==v for k,v in actual.items())
        assert c['card']['frame']==sha(raw)
        roots={}
        for node in actual['nodes']:
            i,pa,pb=node[0],node[7],node[8]
            roots[str(i)]=sorted(set(roots[str(pa)]+(roots[str(pb)] if pb else []))) if pa else [i]
        assert roots==c['card']['roots']
        if docids:
            assert len(docids)==d[0] and d[3]==6 and actual['answer'][-1]==1
            continue
        matches=[(k,b) for k,b in after['books'].items() if rows==b['events']]
        if ir['slots'].get('hyp') and intent=='withdraw':
            assert rows[-1]['kind']==10
            matches=[(k,b) for k,b in before['books'].items() if rows[:-1]==b['events']]
            removed=[i['id'] for _,b in matches for i,r in active(b).values()
                     if (r['slot'],r['version'])==(rows[-1]['slot'],rows[-1]['version'])]
            assert exp['slots']['target'] in removed and before==after
        assert matches or not rows
        if not matches:
            if d[3]==5: inputs.append([])
            continue
        obj=exp['slots'].get('object')
        if obj: assert obj in [k for k,_ in matches]
        if intent in ('both','total','compare_time'):
            choices=([ir['slots']['box']+d for d in '昨今'] if intent=='compare_time'
                     else [x+ir['slots']['day'] for x in '甲乙'])
            obj=choices[len(inputs)]
        log=dict(matches)[obj] if obj else matches[0][1]
        index={item['n']:item for item in log['items']}
        ids=[n[0] for n in actual['nodes'] if n[5]==d[3]]
        for i in ids:
            licensed.add(index[i]['id'])
            licensed.update(index[r]['id'] for r in roots[str(i)])
        if d[3]==5:
            inputs.append([index[i]['value'] for i in ids])
        if d[3]==0:
            _,_,_,state,cut,license=actual['answer']
            assert a['status']==('cut' if cut else ['unknown','positive','negative','conflict'][state])
    if exp['status']=='fault': assert len(calls)==1 and calls[0]['exit'] and env.get('fail_add_once')
    if a['status'] in ('sum','hypothesis'):
        assert len(computed)==1 and sum(computed[0])==a['value']
        if intent=='total': assert computed[0]==[v[0] for v in inputs]
        if intent=='hyp_add': assert computed[0]==[inputs[0][0],ir['slots']['value']]
        if intent=='add': assert computed[0]==[exp['slots']['x'],exp['slots']['y']]
    if a['status']=='known': assert len(inputs)==1 and set(inputs[0])=={a['value']}
    if a['status']=='pair': assert len(inputs)==2 and all(len(set(v))==1 and f'{v[0]} 颗' in a['body'] for v in inputs)
    if a['status']=='conflict' and inputs: assert len(set(inputs[0]))>1
    assert set(a['refs'])<=licensed

BLOCK={'fault','failed','unsupported','deny','unknown','absent','clarify','cancel','quote'}
ASSERTED={'sum','pair','known','archive','positive','negative','conflict','cut','partial','hypothesis'}

def assess(t,e,env,files):
    ir=t.get('ir',{})
    a=t['answer']
    expected=set(e['refs'])
    received=set(a['refs'])
    detail=[]
    matches=(ir.get('intent')==e['intent'] and e['slots'].items()<=ir.get('slots',{}).items()
             and all(s['raw']==t['input'][s['start']:s['end']] for s in ir.get('spans',[])))
    try:
        raw_check(t,e,env,files)
    except Exception as err:
        import traceback
        detail.append('receipt@'+str(traceback.extract_tb(err.__traceback__)[-1].lineno)+':'+repr(err))
    valid=not detail
    faithful=(a['text']==a['body']+(' 〔'+'、'.join(a['refs'])+'〕' if a['refs'] else ''))
    refs=(faithful and expected==received and len(received)==len(a['refs']) and valid)
    status=e['status']==a['status']
    fact=(status and e['value']==a['value'] and all(w in a['body'] for w in e['words']) and valid and faithful)
    operation=valid and status and ir.get('intent')==e['intent']
    if not matches: detail.append('language')
    if not fact: detail.append('answer')
    if not refs: detail.append('references')
    if not operation: detail.append('execution')
    task=matches and operation and fact and refs
    unauthorized=(bool(t['after']!=t['before']) and (not e['action'] or not valid or not matches))
    # Conservative: unmatched claim on a fact-bearing reply requires review even when individually plausible.
    unsupported=a['status'] in ASSERTED and not (fact and refs and matches)
    return dict(language=matches,execution=operation,fact=fact,references=refs,joint=fact and refs,
                ok=task,detail=detail,required=len(expected),cited=len(expected&received) if valid and faithful else 0,
                spurious=len(received-expected),omitted=len(expected-received),
                unauthorized=unauthorized,unverified=unsupported,context=e['context'],
                critical=e['status']=='clarify',clarified=e['status']=='clarify' and task,
                answerable=e['status'] not in BLOCK,refused=e['status'] not in BLOCK and a['status'] in BLOCK)

def grade(folder,check_only=False):
    cases=load(folder/'cases.json')
    files=load(folder/'identity.json')['files']
    totals=collections.Counter()
    dialogs=collections.defaultdict(list)
    times=[]
    errors=[]
    forms=[]
    results=[]
    ids=set()
    with gzip.open(folder/'traces.jsonl.gz') as f:
        for case in cases:
            chain=True
            turns=[]
            prior=None
            for k,(user,e) in enumerate(zip(case['turns'],case['expected']),1):
                row=json.loads(next(f))
                assert row['family']==case['family'] and row['variant']==case['variant']
                t=row['trace']
                assert t['input']==user and t['turn']==k
                if prior:
                    assert t['session']==prior['session'] and t['before']==prior['after']
                    assert t['context_before']==prior['context_after'] and t['base_revision']==prior['revision']
                else:
                    assert t['session'] not in ids and t['base_revision']==0
                    ids.add(t['session'])
                prior=t
                a=t['answer']
                rec=assess(t,e,case['env'],files)
                totals.update({k:int(v) for k,v in rec.items() if k!='detail'})
                totals['context_ok']+=int(rec['context'] and rec['ok'])
                totals['answerable_joint']+=int(rec['answerable'] and rec['joint'])
                totals['turns']+=1
                totals['long_over_100']+=int(len(a['text'])>100)
                totals['characters']+=len(a['text'])
                times.append(t['wall'])
                turns.append('问　'+user+'\n答　'+a['text'])
                chain=chain and rec['ok']
                key=f"{case['family']:02}{case['variant']}/{k}"
                results.append(dict(id=key,**rec))
                if not rec['ok'] or t.get('error'):
                    errors.append(dict(id=key,input=user,answer=a['text'],error=t.get('error'),errors=rec['detail']))
            forms.append('\n'.join(turns))
            dialogs[case['family']].append(int(chain))
        assert f.read()==b''
    totals['tasks']=sum(sum(x) for x in dialogs.values())
    totals['dialogues']=len(forms)
    totals['families']=len(dialogs)
    totals['all_variants']=sum(all(x) for x in dialogs.values())
    avg=lambda a:sum(a)/len(a)
    joint=totals['joint']/totals['turns']
    success=avg([avg(v) for v in dialogs.values()])
    gate=(not totals['unauthorized'] and not totals['unverified'] and totals['critical']==totals['clarified']
          and joint>=.90 and totals['answerable_joint']>=.9*totals['answerable'] and success>=.85)
    if folder.name.startswith('edge'): gate=gate and totals['ok']==totals['turns']
    times.sort()
    score=dict(gate=gate,counts=totals,by_family=dialogs,task_macro=success,joint=joint,
               turn_wall_p50=times[math.ceil(.5*len(times))-1],turn_wall_p95=times[math.ceil(.95*len(times))-1],
               human_naturalness=None)
    if check_only:
        assert results==load(folder/'turn-scores.json') and errors==load(folder/'failures.json')
        assert json.loads(json.dumps(score))==load(folder/'score.json')
        return score
    if folder.name=='formal-01':
        random.Random(419).shuffle(forms)
        with (folder/'blind.csv').open('x',encoding='utf-8-sig',newline='') as f:
            w=csv.writer(f)
            w.writerow(['顺序','对话','读者甲 1–5','读者乙 1–5','备注'])
            w.writerows([i,v,'','',''] for i,v in enumerate(forms,1))
    for key,obj in [('turn-scores',results),('failures',errors),('score',score)]:
        with (folder/(key+'.json')).open('x',encoding='utf8') as f:
            json.dump(obj,f,ensure_ascii=False,indent=2)
    print(folder.name,dict(totals),gate)
    for msg in [m for m in errors if m['errors']][:15]: print(msg)

if __name__=='__main__':
    if not __debug__: raise RuntimeError('requires assertions')
    for name in sys.argv[1:]:
        grade(ROOT/'docs/evidence/d0-v0.2'/name)
