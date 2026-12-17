"""Versioned adapter over the preserved D0 v0.3 host. No model or training."""
import copy
import re
import sys
from pathlib import Path

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'v03'))
from conversation import Conversation
from dialog import prefix,result
from engine import digest,packed
import world


class Product(Conversation):
    def prepare(self,text):
        # The only allowed short form is bound to a live, immediately preceding B invitation.
        offer=self.ctx.get('verify_offer')
        bound=offer==[self.turn,self.rev,'B'] and re.fullmatch(r'\s*(?:请)?核验[。！!]?\s*',text)
        resolved='请核验新版 B。' if bound else text
        c=super().prepare(resolved)
        c['utterance']=text
        c['resolution']='explicit_verify_previous_B' if bound else None
        if bound: c['spans']=[dict(role='request',start=0,end=len(text),raw=text)]
        if re.search(r'(?:模拟|历史)[#＃]',text):
            c.update(intent='deny',slots={},speech='branch_reference')
        if c['intent'] in ('proof','renew') and re.search(r'新版|换版',resolved) and 'B' in resolved.upper():
            if c['intent']=='renew' and re.search('核验|检查',text) and (not re.search(r'[吗呢?？]',text) or re.search('请|能|帮我|可以|麻烦',text)):
                c['version_role']='request'
            else:
                role='claim' if re.search('为[正负]|是[正负]',text) else (
                     'notice' if re.search('来了|到了|已到|换版|收到',text) else 'question')
                c.update(intent='proof',slots={'object':'P'},version_role=role,speech=role)
        self._issued=digest(packed(c))
        return c

    def past(self,c):
        obj=c['slots'].get('object')
        ref=c['slots'].get('target')
        if '撤' in c['text'] or not obj:
            return super().past(c)
        book=self.db['books'].get(obj,world.book())
        ids={r['id'] for r in world.active(book)}
        for i in reversed(book['items']):
            if i['origin'] not in ('sensor','partial') or ref and ref!=i['id']: continue
            key=i['id']
            rev=next((v for v,r in self.history if r['id']==key and r['action']!='withdraw'),0)
            status='目前已撤回或替换，仅供追溯。' if key not in ids else '仅说明当时的记录。'
            typ='局部观察' if i['origin']=='partial' else '完整清点'
            return result('history',f"{obj[0]}盒（{obj[1]}天）在版本 {rev} 的{typ}为 {i['value']} 颗。"+status,
                          [f'历史#{rev}/{key}'])
        return result('history','查不到匹配的观察记录，当时的读数未知。'+('' if ref else '要我清点吗？'))

    def apply(self,work,c,d):
        work.ctx.pop('verify_offer',None)
        a=super().apply(work,c,d)
        if d.mode=='read' and c['intent']=='history' and a['body'].endswith('要我清点吗？'):
            work.focus(c['slots']['object'])
        if d.mode=='read' and c.get('version_role') in ('notice','claim','question'):
            role=c['version_role']
            if role!='question':
                work.ctx['version_message']=dict(turn=self.turn+1,source='user',kind=role,text=c['utterance'])
            work.ctx['verify_offer']=[self.turn+1,self.rev,'B']
            intro={'notice':'收到新版通知。','claim':'这是你对新版的陈述。','question':''}[role]
            return result(a['status'],intro+'本轮未核验新版 B。'+a['body']+'需要核验新版 B 吗？',a['refs'],a['value'])
        if d.mode=='commit' and c['intent']=='renew' and work.receipts:
            r=work.receipts[0]
            return prefix(a,'模拟器交付 B2，前提为'+('正' if r['sign']==1 else '负')+'。')
        if d.mode=='simulate':
            label=f'模拟#{self.turn+1}/'
            return result(a['status'],'仅为模拟，未产生实际观察或主分支证据。'+a['body'],
                          [label+ref for ref in a['refs']],a['value'])
        return a

    def execute(self,text,c):
        # Reject altered inputs before resolving an ellipsis. The old authority still checks the ticket.
        if c.get('utterance')!=text: self._issued=None
        trace=super().execute(c['text'],c)
        trace.update(input=text,resolved_input=c['text'])
        if trace['decision']['mode']=='simulate' or trace['answer']['status']=='fault':
            for key in ('verify_offer','offered','choose_box','pending'):
                self.ctx.pop(key,None)
        trace['context_after']=copy.deepcopy(self.ctx)
        trace['evidence_scope']='hypothetical' if c['condition']=='hypothetical' else (
            'historical' if c['intent']=='history' else 'session')
        return trace
