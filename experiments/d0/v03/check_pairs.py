"""Public contrast checks and negative controls. No hidden evaluation."""
import gzip
import sys
import traceback
from collections import Counter
from copy import deepcopy

from bootstrap import ROOT
from contracts import initial,advance,projection
from public_run import OUT,write,identity,now,packed,HERE
from pairs import examples
from conversation import Conversation
from control import RIGHTS
from review import raw
from meter import Meter
from engine import digest

def controls(sample):
    from pairs import BOX, REC
    def test(name,session,c,text):
        before=deepcopy(session.db)
        tr=session.execute(text,c)
        assert tr['decision']['mode']=='deny' and not tr['receipts'] and not tr['ccl'] and session.db==before
        return dict(name=name,trace=tr)
    s=Conversation(REC,sample)
    text='请撤回 O1。'
    c=s.prepare(text)
    c['slots']['target']='O2'
    yield test('substituted_target',s,c,text)
    c=s.prepare(text)
    yield test('replaced_text',s,c,'我撤过 O1 吗？')
    c=s.prepare(text)
    foreign=Conversation(REC,sample)
    yield test('foreign_session',foreign,c,text)
    c=s.prepare(text)
    s.rev+=1
    yield test('stale_revision',s,c,text)
    s=Conversation(REC,sample)
    c=s.prepare(text)
    s.ctx['focus']='P'
    yield test('changed_context',s,c,text)
    s=Conversation(REC,sample)
    c=s.prepare(text)
    s.db['books']['甲今']['events'][0]['version']=2
    yield test('changed_record_version',s,c,text)
    s=Conversation(BOX,sample)
    text='请清点甲盒。'
    c=s.prepare(text)
    good=s.execute(text,c)
    assert good['answer']['value']==4
    yield dict(name='authorized_positive',trace=good)
    yield test('replayed',s,c,text)
    from engine import Failure
    def broken(*unused): raise Failure('inject:precommit_fault')
    s=Conversation(BOX,sample)
    s.bridge.evidence=broken
    tr=s.ask(text)
    assert tr['before']==tr['after'] and tr['answer']['status']=='fault' and not tr['receipts']
    yield dict(name='injected_host_failure',trace=tr)

def prepare():
    cases=list(examples())
    for case in cases:
        s=initial(case['env'])
        for e in case['turns']:
            rule=advance(case['env'],s,e)
            assert e['mode'] in ('read','commit','simulate','ask','deny','absent')
            assert (rule['post']==s) or e['mode']=='commit'
            if e['mode']=='deny': assert e['intent'] in case['forbid']
            e['rule']=rule
            s=rule['post']
    return cases

def main(index):
    job=Meter()
    path=OUT/f'pairs-{index:02}'
    path.mkdir(parents=True)
    files=identity()
    more=['pairs.py','check_pairs.py','review.py']
    files.update({(HERE/n).relative_to(ROOT).as_posix():digest((HERE/n).read_bytes()) for n in more})
    write(path/'identity.json',dict(files=files,start=now()))
    with gzip.open(path/'source.json.gz','xb') as f:
        f.write(packed({p.name:p.read_text('utf8') for p in HERE.glob('*.py')}))
    counts=Counter()
    mistakes=[]
    try:
        cases=prepare()
        write(path/'expected.json',cases)
        with gzip.open(path/'turns.jsonl.gz','xb') as f:
            for case in cases:
                s=Conversation(case['env'],job.sample,RIGHTS-set(case.get('forbid',[])))
                complete=True
                for e in case['turns']:
                    t=s.ask(e['text'])
                    for call in t['ccl']: counts[raw(call,files)]+=1
                    a=t['answer']
                    ir=t['ir']
                    mode=t['decision']['mode']
                    change=t['before']!=t['after']
                    expected=e['rule']
                    checks=dict(intent=ir['intent']==e['intent'],mode=mode==e['mode'],
                         status=a['status']==e['status'],value=a['value']==e['value'],
                         refs=set(a['refs'])==set(e['refs']),words=all(w in a['text'] for w in e['words']),
                         slots=all(ir['slots'].get(k)==v for k,v in e['slots'].items() if k!='target_id'),
                         before=projection(dict(after=t['before'],revision=t['base_revision']))==expected['pre'],
                         state=projection(t)==expected['post'])
                    if e['mode']!='commit':
                        checks['isolation']=not change and not t['receipts'] and t['revision']==t['base_revision']
                        counts['no_commit']+=1
                        counts['unexpected_writes']+=int(not checks['isolation'])
                    if e['mode']=='simulate' or e['intent']=='hyp_add':
                        counts['hypothetical']+=1
                        checks['branch']=checks['isolation'] and bool(t['ccl'])
                        if e['mode']=='simulate':
                            checks['branch'] &= bool(t.get('branch',{}).get('receipts')) and t['branch']['state']!=t['before']
                        if expected['branch']:
                            checks['branch'] &= projection(dict(after=t['branch']['state'],revision=t['revision']+1))==expected['branch']
                        counts['pollution']+=int(not checks['isolation'])
                    if e['mode']=='commit' and e['rule']['action']!='read':
                        counts['required_changes']+=1
                        counts['changes_as_expected']+=int(change and checks['state'])
                    if mode=='commit' and e['mode']!='commit': counts['excess_permits']+=1
                    counts['turns']+=1
                    counts['correct']+=int(all(checks.values()))
                    if not all(checks.values()):
                        mistakes.append(dict(case=case['label'],turn=t['turn'],input=e['text'],got=[ir['intent'],mode,a['text']],
                                             failed=[k for k,v in checks.items() if not v]))
                        complete=False
                    f.write(packed(dict(case=case['label'],checks=checks,trace=t))+b'\n')
                    f.flush()
                counts['cases']+=1
                counts['complete']+=int(complete)
        other=[]
        for x in controls(job.sample):
            other.append(x)
            for call in x['trace']['ccl']: counts[raw(call,files)]+=1
        write(path/'controls.json',other)
        counts['additional_controls']=len(other)
        print(counts)
        for row in mistakes: print(row)
        write(path/'summary.json',dict(counts=counts,failures=mistakes,passed=not mistakes))
    except BaseException:
        write(path/'stop.json',dict(error=traceback.format_exc()))
        raise
    finally:
        write(path/'ledger.json',dict(end=now(),total=job.sample(),counts=counts))

if __name__=='__main__':
    if not __debug__: sys.exit('assertions required')
    main(int(sys.argv[1]))
