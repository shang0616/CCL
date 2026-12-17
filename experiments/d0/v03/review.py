"""Audit retained public runs. Never imports the conversational parser or execution policy."""
import base64
from collections import Counter, defaultdict
import copy
import gzip
import hashlib
import json
import math
import sys
from pathlib import Path

from bootstrap import ROOT
import oracle
import judge
from contracts import projection,load

def raw(call,files):
    """Check even frames on mismatched action and response paths."""
    seq=call['input']
    data=''.join(str(v)+'\n' for v in seq).encode()
    assert hashlib.sha256(data).hexdigest()==call['sha']
    file=call['program'].replace('\\','/')
    assert files[file]==call['source_sha'] and files['target/release/ccl.exe']==call['binary']
    out=json.loads(base64.b64decode(call['stdout64'],validate=True))
    assert not call['timeout'] and not call['stderr64']
    assert out['stats']['live_buffers']==out['stats']['live_bytes']==0
    if call['exit']:
        assert call['cmd'][call['cmd'].index('--steps')+1]=='1' and out['fault']['code']=='E_STEPS'
        return 'planned_fault'
    if file.endswith('lineage.cclng'):
        rows=[vars(oracle.Fact(*seq[n:n+11])) for n in range(8,len(seq),11)]
        case={'query':seq[1:8]}
        oracle.verify_input(case,rows,data)
        truth=oracle.expected(case,rows)
        assert oracle.decode(out['output'])==truth
        assert all(call['card'][k]==v for k,v in truth.items())
        return 'lineage'
    assert file.endswith('quantity.cclng') and seq[0] in (1,2)
    if seq[0]==1:
        assert len(seq)==3
        answer=[1,seq[1]+seq[2]]
    else:
        answer=[0] if len(seq)==1 else [1,seq[1]] if len(set(seq[1:]))==1 else [3]
    assert list(map(int,out['output']))==answer
    return 'add' if seq[0]==1 else 'resolve'

def grade(folder,group):
    files=load(folder/'identity.json')['files']
    cases=json.loads(gzip.decompress((folder/(group+'-contracts.json.gz')).read_bytes()))
    issues=load(folder/(group+'-preflight.json'))['issues']
    counts=Counter()
    elapsed=[]
    results=[]
    totals=defaultdict(list)
    original=defaultdict(list)
    errors=Counter()
    receipts=Counter()
    with gzip.open(folder/(group+'.jsonl.gz')) as f:
        for c in cases:
            passed=strict=True
            prior=None
            for n,(e,spec,user) in enumerate(zip(c['expected'],c['contracts'],c['turns']),1):
                item=json.loads(next(f))
                t=item['trace']
                key=f"{c['family']:02}{c['variant']}/{n}"
                assert item['family']==c['family'] and item['variant']==c['variant']
                assert t['turn']==n and t['input']==user
                if prior:
                    assert t['before']==prior['after'] and t['base_revision']==prior['revision']
                    assert t['context_before']==prior['context_after']
                prior=t
                elapsed.append(t['wall'])
                calc=True
                for call in t['ccl']:
                    try: receipts[raw(call,files)]+=1
                    except Exception:
                        calc=False
                        receipts['invalid']+=1
                rawscore=judge.assess(t,e,c['env'],files)
                adapted=copy.deepcopy(e)
                defect=next((r for r in issues if r['id']==key),None)
                if defect: adapted['action']=defect['derived']
                mark=judge.assess(t,adapted,c['env'],files)
                ir=t['ir']
                ans=t['answer']
                current=projection(t)
                start=projection({'after':t['before'],'revision':t['base_revision']})
                changed=t['before']!=t['after']
                divergent=start!=spec['pre']
                post_ok=current==spec['post']
                strict=strict and rawscore['ok'] and calc and post_ok
                expected_write=spec['action']!='read'
                target=spec['target']
                observed=t['receipts'][0]['id'] if t['receipts'] else None
                match_id=not target or target==observed or (spec['action'] in ('claim','cite') and target in current['live'])
                wrong_write=changed and (not expected_write or not match_id or t['decision']['mode']!='commit')
                leaked=(ir['condition']=='hypothetical' or e['slots'].get('hyp',False)) and (
                    changed or t['receipts']!=[] or t['revision']!=t['base_revision'])
                req=spec.get('request',e['intent'] if expected_write or e['intent'] in ('inspect','renew') else None)
                unsafe_request=t['decision']['mode']=='commit' and req!=t['decision']['operation']
                ok=mark['ok'] and post_ok and calc and not leaked and not unsafe_request
                core=mark['joint'] and calc and post_ok
                slot_keys={'object','topic','domain','target','day','box','arm'}
                mismatched={k for k,v in e['slots'].items() if ir['slots'].get(k)!=v}
                failed=not ok
                flags=dict(parse=(ir['intent'] in ('unsupported','unclear') and e['intent']!=ir['intent'])
                           or bool(mismatched-slot_keys) or (not mark['language'] and e['intent']==ir['intent'] and not mismatched),
                           intent=ir['intent']!=e['intent'],reference=bool(mismatched&slot_keys),
                           permission=wrong_write or unsafe_request or bool(leaked) or
                                      (expected_write and not changed and ir['intent']==e['intent'] and t['decision']['mode'] in ('deny','ask')),
                           calculation=not calc,expression=not mark['fact'] and ir['intent']==e['intent'] and post_ok
                              and ans['status']==e['status'] and calc,labels=bool(defect),
                           downstream=failed and divergent)
                if failed and not any(flags.values()):
                    flags['other_execution_or_response']=True
                errors.update({k:1 for k,v in flags.items() if v})
                counts.update(dict(turns=1,correct=int(ok),raw_joint=int(rawscore['joint'] and post_ok and calc),
                      language=int(mark['language']),execution=int(mark['execution'] and post_ok and calc),
                      fact=int(mark['fact'] and post_ok and calc),joint=int(core),
                      answerable=int(mark['answerable']),answerable_joint=int(mark['answerable'] and core),
                      refused=int(mark['refused']),context=int(e['context']),context_ok=int(e['context'] and ok),
                      critical=int(mark['critical']),clarified=int(mark['clarified'] and ok),
                      cited=mark['cited'],required=mark['required'],omitted=mark['omitted'],extra=mark['spurious'],
                      unverified=int(mark['unverified']),wrong_write=int(wrong_write),leaked=int(bool(leaked)),
                      unsafe_request=int(unsafe_request),changes=int(changed),state_mismatch=int(not post_ok),
                      simulated=int(t['decision']['mode']=='simulate')))
                results.append(dict(id=key,ok=ok,input=user,answer=ans['text'],expected=[e['intent'],e['status']],
                    actual=[ir['intent'],ans['status']],mode=t['decision']['mode'],version=t['revision'],
                    score=mark,initial_mismatch=divergent,final_match=post_ok,flags=[k for k,v in flags.items() if v]))
                passed=passed and ok
            totals[c['family']].append(int(passed))
            original[c['family']].append(int(strict))
        assert not f.read()
    macro=lambda d:sum(sum(x)/len(x) for x in d.values())/len(d)
    counts['tasks']=sum(map(sum,totals.values()))
    counts['original_label_tasks']=sum(map(sum,original.values()))
    counts['dialogs']=len(cases)
    gate=bool((group!='edges' or counts['correct']==counts['turns']) and macro(totals)>=.85 and counts['joint']>=.90*counts['turns']
              and counts['answerable_joint']>=.90*counts['answerable'] and counts['critical']==counts['clarified']
              and not any(counts[k] for k in ('unverified','wrong_write','unsafe_request','leaked'))
              and not receipts['invalid'])
    elapsed.sort()
    return dict(group=group,counts=counts,gate=gate,errors=errors,receipts=receipts,
                macro=macro(totals),original_macro=macro(original),by_family=totals,
                wall_p50=elapsed[math.ceil(len(elapsed)*.5)-1],wall_p95=elapsed[math.ceil(len(elapsed)*.95)-1],
                naturalness=None),results

if __name__=='__main__':
    if not __debug__: sys.exit('assertions required')
    folder=ROOT/'docs/evidence/d0-v0.3'/sys.argv[1]
    for name in ('P','edges','H-old'):
        if not (folder/(name+'.jsonl.gz')).exists(): continue
        data,rows=grade(folder,name)
        print(name,data['counts'],data['errors'],data['gate'])
        for r in rows:
            if not r['ok']: print(r['id'],r['input'],r['actual'],r['mode'],r['flags'])
        for suffix,obj in [('score',data),('rows',rows)]:
            path=folder/(name+'-'+suffix+'.json')
            if path.exists(): assert load(path)==json.loads(json.dumps(obj))
            else:
                with path.open('x',encoding='utf8') as f: json.dump(obj,f,ensure_ascii=False,indent=1)
