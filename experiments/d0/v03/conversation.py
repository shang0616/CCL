"""Single-writer host. Commit a validated delta, never the parser's proposed state."""
import copy
import json
import time
import re

import bootstrap
import control
import meaning
import world
from dialog import Session, result, prefix
from engine import Failure,digest,packed


def require(ok,why):
    if not ok: raise Failure(why)


def validate(s,d,work,ir):
    old,new=s.db,work.db
    if d.mode!='commit':
        require(old==new and not work.receipts,'只读请求产生了写入')
        return
    op=d.operation
    if old==new:
        require(not work.receipts,'回执与状态不一致')
        return
    require(work.bridge.calls and all(c.get('exit')==0 for c in work.bridge.calls),'无有效运行回执')
    if op=='resume':
        require(new==dict(old,cap=16) and not work.receipts,'超出检索权限')
        return
    receipt=work.receipts
    if op=='withdraw':
        require(len(receipt)==1 and receipt[0]['id']==d.target,'撤回对象变化')
        key=receipt[0]['object']
    else:
        key=d.target
    prior=old['books'].get(key,world.book())
    current=new['books'][key]
    for name in set(old['books'])|set(new['books']):
        if name!=key: require(old['books'].get(name)==new['books'].get(name),'跨对象变更')
    require(old['cap']==new['cap'] and (op=='renew' or old['renewed']==new['renewed']),'范围漂移')
    for k in ('events','items'):
        require(current[k][:len(prior[k])]==prior[k],'历史覆盖')
    delta=current['events'][len(prior['events']):]
    items=current['items'][len(prior['items']):]
    kinds=[x['kind'] for x in delta]
    if op in ('withdraw','claim','cite','renew'): require(old['cursor']==new['cursor'],'意外消耗观察')
    if op in ('claim','cite'):
        allowed={'teacher':4,'report':4,'document':5,'forecast':6,'story':7}
        require(not receipt and len(items)==1 and items[0]['origin']==ir['source'] and
                kinds==[allowed[ir['source']]],'主张升级')
    else:
        require(len(receipt)==1,'必须有唯一回执')
        r=receipt[0]
        if op=='renew':
            require(r['action']=='renew' and key=='P' and kinds==[1,3] and
                    r['sign']==s.env.get('next_b')==delta[0]['sign'] and delta[0]['version']==2,'未获新版')
        elif op=='withdraw':
            require(r['action']=='withdraw' and kinds==[10] and not items,'撤回事件不符')
        else:
            replace=bool(ir['slots'].get('replace'))
            expected='peek' if op=='peek' else 'replace' if replace else 'inspect'
            n=old['cursor'].get(key,0)+int(op=='recheck')
            num=s.env['sensors'][key][n]
            require(kinds==([9] if op=='peek' else [10,1] if replace else [1]),'记录类型不符')
            require(r['index']==n and r['object']==key and r['action']==expected and
                    len(items)==1 and items[0]['id']==r['id'] and
                    r['reading']==items[0]['value']==(2 if op=='peek' else num),'读数不符')
            require(new['cursor']==(old['cursor'] if op=='peek' else {**old['cursor'],key:n}),'传感器越界')
    if d.version:
        require((delta[0]['slot'],delta[0]['version'])==d.version and kinds[0]==10,'前提版本变化')
        if op=='recheck':
            require((delta[1]['slot'],delta[1]['version'])==(d.version[0],d.version[1]+1),'未按版本替换')


class Conversation(Session):
    def __init__(self,env,sample=None,rights=control.RIGHTS):
        super().__init__(env,sample)
        self.rights=frozenset(rights)&control.RIGHTS
        self.history=[]
        self._issued=None

    def prepare(self,text):
        c=meaning.propose(text,self.ctx,control.ticket(self))
        self._issued=digest(packed(c))
        return c

    def ask(self,text):
        return self.execute(text,self.prepare(text))

    def past(self,ir):
        ref=ir['slots'].get('target')
        obj=ir['slots'].get('object')
        for rev,r in reversed(self.history):
            if ref and ref!=r['id']: continue
            if not ref and r.get('object')!=obj: continue
            if '撤' in ir['text'] and r['action']!='withdraw': continue
            if '撤' not in ir['text'] and r['action']=='withdraw': continue
            kind={'peek':'局部观察','inspect':'完整清点','replace':'更正','withdraw':'撤回','renew':'更新前提'}[r['action']]
            detail=f"，回执为 {r['reading']} 颗" if 'reading' in r else ''
            return result('history',f"历史版本 {rev} 有{kind}记录 {r['id']}{detail}。这里只报告过去的操作。")
        return result('history','本会话没有匹配的操作记录，本轮未作新观察或变更。')

    def apply(self,work,c,d):
        op=c['intent']
        s=c['slots']
        if d.mode=='ask':
            work.ctx.pop('offered',None)
            work.ctx.pop('pending',None)
            if d.reason=='record' and d.options:
                work.ctx['pending']=dict(ids=[i for k,i in d.options],hyp=s['hyp'])
                return result('clarify','请指定要撤的记录，'+ '、'.join(i for k,i in d.options)+'。')
            work.ctx.pop('choose_box',None)
            if d.reason=='object' and op in ('inspect','peek') and c['condition']=='actual' and re.fullmatch(
                    r'(?:请|帮我|请帮我)(?:清点|观察)[甲乙]盒?还是[甲乙]盒?[？?。]?',c['text']):
                work.ctx['choose_box']=dict(intent=op,revision=self.rev)
                verb='清点' if op=='inspect' else '观察'
                return result('clarify',f'请指定要{verb}哪个盒子，回复甲盒或乙盒将执行。')
            choices={'record':'请一次指定一条记录。','source':'请确认是要留下这条说法，还是只查询已有记录？','object':'要处理哪个盒子、哪个时点？','replacement':'要更正哪条完整记录？请先确认唯一有效的清点。'}
            return result('clarify',choices.get(d.reason,'要查询已有记录，还是要我现在执行这项操作？'))
        work.ctx.pop('offered',None)
        work.ctx.pop('choose_box',None)
        if d.mode=='absent':
            work.ctx.pop('pending',None)
            return result('absent','没有找到可撤的当前记录，未更改证据。')
        if d.mode=='deny':
            return result('deny','本次请求未通过授权或版本检查，没有执行。')
        if op=='history':
            work.ctx.pop('pending',None)
            return self.past(c)
        if op=='withdraw' and d.mode=='simulate':
            # Evaluate an actual revocation on a fork. Keep the fork in the trace only.
            branch=copy.deepcopy(s)
            branch['hyp']=False
            a=Session.respond(work,dict(intent='withdraw',slots=branch),c['text'])
            require(len(work.receipts)==1 and work.receipts[0]['id']==d.target,'假设分支目标不符')
            body=a['body'].replace('已撤回','假如撤回',1).split('。要')[0].rstrip('。')+'。主分支未变。'
            return result(a['status'],body,a['refs'],a['value'])
        if op=='preview':
            branch=dict(intent=d.operation,slots=s)
            a=Session.respond(work,branch,c['text'])
            return result('preview','仅作假设。'+a['body']+'实际记录和传感器位置未变。',a['refs'],a['value'])
        return Session.respond(work,dict(intent=d.operation,slots=s),c['text'])

    def execute(self,text,c):
        start=time.perf_counter()
        self.bridge.calls=[]
        token=control.ticket(self)
        issued=self._issued
        self._issued=None
        d=control.authorize(self,c,text) if issued==digest(packed(c)) else control.Decision('deny','not_issued')
        old=copy.deepcopy(self.db)
        before=copy.deepcopy(self.ctx)
        work=copy.copy(self)
        work.db=copy.deepcopy(old)
        work.ctx=copy.deepcopy(before)
        work.documents,work.receipts=[],[]
        tr=dict(session=self.id,turn=self.turn+1,input=text,base_revision=self.rev,before=old,
                env_digest=digest(packed(self.env)),context_before=before,ir=c,decision=d.record())
        observed=[]
        simulated=[]
        prior=before.get('divergence')
        try:
            a=self.apply(work,c,d)
            require(control.ticket(self)==token,'状态已变化')
            if d.mode=='simulate':
                if work.db!=old: validate(self,control.Decision('commit',d.reason,d.operation,d.target,d.version),work,c)
                tr['branch']=dict(state=copy.deepcopy(work.db),receipts=work.receipts,
                                  frames=[call['sha'] for call in work.bridge.calls])
                simulated=work.receipts
                if c['intent']=='withdraw':
                    self.ctx.pop('pending',None)
            else:
                validate(self,d,work,c)
                if d.mode!='deny':
                    self.db,self.ctx=work.db,work.ctx
                    observed=work.receipts
                    self.inject=work.inject
                    self.rev+=int(self.db!=old)
                    self.history.extend((self.rev,r) for r in observed)
        except (Failure,KeyError,ValueError,OSError,IndexError,TypeError) as exc:
            tr['error']=str(exc)
            a=result('fault','执行失败，未提交新证据。'+str(exc))
            if c['intent'] in ('add','retry'):
                self.ctx.update(last_failure=True,focus='sum')
                if c['intent']=='add': self.ctx['operands']=c['slots']
                self.inject=work.inject
        if d.mode=='deny':
            for field in ('pending','offered','choose_box'): self.ctx.pop(field,None)
        if d.mode in ('deny','absent') or c['intent']=='deny' or (d.mode=='commit' and old==self.db) or a['status']=='fault':
            self.ctx['divergence']=dict(at=self.turn+1,operation=c['intent'],revision=self.rev)
            a=prefix(a,f'该请求未完成，仍为版本 {self.rev}。')
        elif prior:
            a=prefix(a,f"第 {prior['at']} 轮未完成，沿用实际版本 {token['revision']}。")
            if self.db!=old or c['intent']=='retry' and a['status']=='sum':
                self.ctx.pop('divergence',None)
        if d.mode in ('read','commit') and a['body'].endswith(('要我清点吗？','要继续清点吗？','要继续查吗？')):
            self.ctx['offered']=self.ctx['focus']
        self.turn+=1
        for k,call in enumerate(self.bridge.calls,1):
            call['run_id']=f'{self.id}/{self.turn}/{k}'
        tr.update(after=copy.deepcopy(self.db),revision=self.rev,context_after=copy.deepcopy(self.ctx),
                  receipts=observed,simulated=simulated,documents=work.documents,ccl=self.bridge.calls,
                  answer=a,wall=time.perf_counter()-start)
        return json.loads(packed(tr))
