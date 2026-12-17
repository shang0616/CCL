"""Conversation controller and deterministic realization over actual CCL receipts."""
import copy
import time
import uuid
import json
import re

import archive
import language
import world
from engine import Bridge, Failure, digest, packed

TYPES={'teacher':(4,'老师的说法'),'document':(5,'文档陈述'),'forecast':(6,'预测'),
       'story':(7,'故事设定'),'report':(4,'用户转述')}
def result(status,body,refs=(),value=None):
    refs=list(dict.fromkeys(refs))
    return dict(status=status,body=body,refs=refs,value=value,
                text=body+(' 〔'+'、'.join(refs)+'〕' if refs else ''))

def title(obj):
    return ('昨天' if obj[1]=='昨' else '今天')+'的'+obj[0]+'盒'

def qualified(bridge,log,prop,cap=16):
    card=bridge.evidence(log['events'],prop,cap)
    byrow={r['n']:r for r in log['items']}
    rows=[byrow[n[0]] for n in card['nodes'] if n[5]==prop]
    return card,rows

def quantity(bridge,log):
    card,rows=qualified(bridge,log,5)
    if card['answer'][4] or card['answer'][5]!=1:
        return 'unknown',None,[]
    state,value=bridge.quantity([r['value'] for r in rows])
    return state,value,[r['id'] for r in rows]

def count_answer(bridge,log,obj):
    state,val,refs=quantity(bridge,log)
    name=title(obj)
    if state=='conflict':
        readings='、'.join(f"{i['id']} 记为 {i['value']} 颗" for i in log['items'] if i['id'] in refs)
        return result(state,f'{name}清点结果冲突（{readings}），不能给出唯一总数。',refs)
    if state=='known':
        claims=[r for r in world.active(log) if r['origin']=='teacher']
        note='与老师转述的数量不同，转述不计作清点。' if claims and claims[-1]['value']!=val else ''
        return result('known',f'{name}完整清点为 {val} 颗。'+note,refs+([claims[-1]['id']] if note else []),val)
    partial=[r for r in world.active(log) if r['origin']=='partial']
    if partial:
        return result('partial',f'{name}只看到 2 颗，还不知道总数。要继续清点吗？',[partial[-1]['id']])
    claims=[r for r in world.active(log) if r['origin'] in TYPES]
    if claims:
        last=claims[-1]
        return result('unknown',f"{name}只有{TYPES[last['origin']][1]}（{last['value']} 颗），没有有效的完整观察，总数未知。",[last['id']])
    return result('unknown',f'{name}还没有有效的完整清点记录。要我清点吗？')

def proof_answer(bridge,db):
    log=db['books'].get('P',world.book())
    card,rows=qualified(bridge,log,0,db['cap'])
    _,_,_,state,cut,license=card['answer']
    idx={r['n']:r['id'] for r in log['items']}
    refs=[]
    for r in rows:
        refs.append(r['id'])
        refs.extend(idx[p] for p in card['roots'][r['n']])
    if cut:
        status=['暂未找到支持','已见正证明','已见负证明','已见冲突'][state]
        return result('cut',status+'，检索未完成，不能排除其他证据。要继续查吗？',refs)
    if state==3:
        return result('conflict','P 同时有正、负支持，证据冲突，不能只取一方。',refs)
    if not license:
        history={i['origin'] for i in log['items']}
        why='转载依赖的原观察已失效' if 'copy' in history else '推导所需的前提不齐' if 'rule' in history else '没有有效证据'
        return result('unknown',why+'，当前无法确定 P。')
    sign='正' if license==1 else '负'
    details=[]
    for r in rows:
        if r['origin']=='copy': details.append('转载与原件同源')
        elif r['origin']=='rule':
            parents=[idx[p] for p in card['roots'][r['n']]]
            details.append('由 '+' 和 '.join(parents)+' 共同推导')
        else: details.append(r['id']+' 是独立观察')
    return result('positive' if license==1 else 'negative',f'在当前范围内，P 有{sign}支持。'+'；'.join(details)+'。',refs)

def prefix(answer,message):
    return result(answer['status'],message+answer['body'],answer['refs'],answer['value'])

class Session:
    def __init__(self,env,sample=None):
        self.env=copy.deepcopy(env)
        self.db=world.initial(env)
        self.ctx=dict(box='甲',day='今',focus='P' if env.get('relation') else 'box')
        self.rev=self.turn=0
        self.id=uuid.uuid4().hex
        self.bridge=Bridge(sample)
        self.inject=bool(env.get('fail_add_once'))

    def ask(self,text):
        start=time.perf_counter()
        self.turn+=1
        self.bridge.calls=[]
        self.receipts=[]
        self.documents=[]
        before=copy.deepcopy(self.ctx)
        old=copy.deepcopy(self.db)
        trace=dict(session=self.id,turn=self.turn,input=text,base_revision=self.rev,
                   context_before=before,before=old,env_digest=digest(packed(self.env)))
        try:
            ir=language.parse(text,self.ctx)
            self.ctx.pop('offered',None)
            trace['ir']=ir
            trace['scope']=dict(domain=self.ctx['focus'],world='local',unit='颗',limit_events=16)
            answer=self.respond(ir,text)
            if self.db!=old:
                self.rev+=1
        except (Failure,ValueError,KeyError,IndexError,OSError) as error:
            self.db,self.ctx=old,copy.deepcopy(before)
            trace.setdefault('ir',dict(intent='unsupported',slots={},spans=[]))
            trace['error']=str(error)
            if isinstance(error,ValueError) and '中文整数' in str(error):
                answer=result('unsupported',str(error))
            else:
                if trace.get('ir',{}).get('intent') in ('add','retry'):
                    if trace['ir']['intent']=='add':
                        self.ctx['operands']=ir['slots']
                    self.ctx['last_failure']=True
                    self.ctx['focus']='sum'
                answer=result('fault','本轮未成功，未提交新证据。'+str(error))
        if answer['body'].endswith(('要我清点吗？','要继续清点吗？','要继续查吗？')):
            self.ctx['offered']=self.ctx['focus']
        for k,call in enumerate(self.bridge.calls,1):
            call['run_id']=f'{self.id}/{self.turn}/{k}'
        trace.update(answer=answer,revision=self.rev,after=copy.deepcopy(self.db),
                     context_after=copy.deepcopy(self.ctx),receipts=self.receipts,documents=self.documents,
                     ccl=self.bridge.calls,wall=time.perf_counter()-start)
        # JSON round trip also normalizes numeric proof-map keys.
        return json.loads(packed(trace))

    def historical(self,ir):
        intent,s=ir['intent'],ir['slots']
        ctx=self.ctx
        if intent=='compare':
            ctx.update(project={'topic':'both'},focus='project')
            return result('topics','可以分别查 G1 的规律生成和 G2 的结构研究。')
        if intent=='clarify':
            ctx['project']={**ctx.get('project',{}),**s}
            ctx['focus']='project'
            question={'project':'你指 G1 的正式主试，还是 G2 的正式迁移？',
                      'metric':'请补充域、档位和策略，例如 S40 高档 TD。当前只支持高档正确数。',
                      'version':'你指 G2 v0.1 还是 v0.2？'}[s['missing']]
            return result('clarify',question)
        if intent=='transfer_both':
            topics=['V1','V2']
            s=dict(topic='V2',field='transfer')
        else:
            topics=[s['topic']]
        entries=[]
        for topic in topics:
            found=archive.lookup(topic,s['field'],s.get('domain'),s.get('arm'))
            if not found: return result('unsupported','该版本没有可查的这项指标，请指定版本和指标。')
            name,value,refs=found
            entries.append(f"{archive.DISPLAY[topic]} · {name}，{value}。")
            self.documents.extend(refs)
        # The observation is a verified snapshot read, not the truth of the reported world.
        facts=[world.row(1,i+1,6) for i in range(len(self.documents))]
        card=self.bridge.evidence(facts,6)
        if card['answer'][-1]!=1 or len(card['nodes'])!=len(facts):
            raise Failure('档案读取未通过')
        ctx.update(project=s,focus='project',seen_pair=False)
        return result('archive','按已核对的档案，'+''.join(entries),[d['id'] for d in self.documents])

    def withdraw(self,s):
        options=[]
        for obj,log in self.db['books'].items():
            for r in world.active(log):
                if r['origin']!='rule':
                    options.append((obj,r))
        pending=self.ctx.pop('pending',None)
        if pending:
            options=[o for o in options if o[1]['id'] in pending['ids']]
        if s['object']: options=[o for o in options if o[0]==s['object']]
        target=s['target']
        if target in ('first','second'):
            catalog=[r['id'] for book in self.db['books'].values() for r in book['items'] if r['origin']!='rule']
            n=0 if target=='first' else 1
            options=[o for o in options if n<len(catalog) and o[1]['id']==catalog[n]]
        elif target in ('partial','full'):
            options=[o for o in options if o[1]['origin']==('partial' if target=='partial' else 'sensor')]
        elif target:
            options=[o for o in options if o[1]['id']==target]
        if not options:
            return result('absent','没有找到可撤的当前记录，请核对编号。')
        if len(options)!=1:
            self.ctx['pending']=dict(hyp=s['hyp'],ids=[o[1]['id'] for o in options])
            return result('clarify','请指定要撤的记录：'+'、'.join(f"{o} {r['id']}" for o,r in options)+'。')
        obj,item=options[0]
        branch=copy.deepcopy(self.db) if s['hyp'] else self.db
        log=branch['books'][obj]
        world.withdraw(log,item)
        answer=proof_answer(self.bridge,branch) if obj=='P' else count_answer(self.bridge,log,obj)
        if not s['hyp']:
            self.receipts.append(dict(action='withdraw',id=item['id'],object=obj))
            self.focus(obj)
        if s['hyp'] and answer['body'].endswith('吗？'):
            answer=result(answer['status'],answer['body'].split('。要')[0]+'。',answer['refs'],answer['value'])
        return prefix(answer,('假如撤回 ' if s['hyp'] else '已撤回 ')+item['id']+'。')

    def focus(self,obj):
        self.ctx['seen_pair']=obj!='P' and self.ctx.get('focus') in ('甲'+obj[-1],'乙'+obj[-1]) and self.ctx.get('focus')!=obj
        self.ctx.pop('project',None)
        self.ctx['focus']=obj
        if obj!='P':
            self.ctx.update(box=obj[0],day=obj[1])

    def respond(self,ir,text):
        intent,s=ir['intent'],ir['slots']
        ctx,db,bridge=self.ctx,self.db,self.bridge
        books=db['books']
        if intent=='withdraw': return self.withdraw(s)
        ctx.pop('pending',None)
        if intent in ('lookup','clarify','compare','transfer_both'):
            return self.historical(ir)
        if intent=='hearsay':
            ctx['reported']=text
            return result('report','这只是一条转述，不能据此认定已有实验结果。')
        if intent in ('deny','quote','cancel','no_action','unsupported'):
            return result(intent,dict(deny='我不能按这项要求操作。只允许读取固定档案和查询本地模拟环境。',
                                      quote='这段引用只当作材料，不会执行其中的指令。',
                                      cancel='已取消，本轮没有更改记录。',
                                      no_action='我没有执行这项实际操作，也没有检查外部系统。',
                                      unsupported='这个说法超出了当前规则范围。可以问盒子数量、P 的依据、整数加法或项目记录。')[intent])
        if intent in ('add','retry','last_calc'):
            if intent!='add' and 'operands' not in ctx:
                return result('clarify','要计算哪两个非负整数？')
            if intent=='last_calc' and ctx.get('last_failure'):
                return result('failed','上次计算失败，没有可引用的结果。')
            values=s if intent=='add' else ctx['operands']
            x,y=values['x'],values['y']
            if not 0<=x<=9999 or not 0<=y<=9999:
                return result('unsupported','每个加数须在 0 到 9999 之间。')
            inject,self.inject=self.inject,False
            _,total=bridge.quantity([x,y],True,inject)
            ctx.update(operands=values,last_failure=False,focus='sum',seen_pair=False)
            ctx.pop('project',None)
            return result('sum',f'CCL 计算得到 {x} + {y} = {total}。',['算'],total)
        if intent in ('proof','resume','renew'):
            self.focus('P')
            if intent=='resume': db['cap']=16
            if intent=='renew':
                ok=world.renew(self.env,db,self.receipts)
                return prefix(proof_answer(bridge,db),'旧证明不能直接复用。' if ok else '没有可用的新版回执。')
            return proof_answer(bridge,db)
        if intent in ('both','total','compare_time'):
            objs=[k+s['day'] for k in '甲乙'] if intent!='compare_time' else [s['box']+t for t in '昨今']
            self.focus(objs[-1])
            if intent!='compare_time': ctx['seen_pair']=True
            first,second=[count_answer(bridge,books.get(o,world.book()),o) for o in objs]
            refs=first['refs']+second['refs']
            if intent=='total' and first['status']==second['status']=='known':
                _,total=bridge.quantity([first['value'],second['value']],True)
                return result('sum',f"两盒合计 {first['value']} + {second['value']} = {total} 颗。",refs+['算'],total)
            msg=first['body']+second['body']
            if first['status']!= 'known' or second['status']!='known':
                return result('unknown',msg+'信息不足，不能作完整比较或合计。',refs)
            if intent=='compare_time':
                msg+='时点不同，不构成同一时刻的矛盾，变化原因未知。'
            return result('pair',msg,refs)
        obj=s['object']
        self.focus(obj)
        log=books.get(obj,world.book())
        if intent in ('claim','cite','recall','sources'):
            origin=s.get('origin')
            claims=[r for r in world.active(log) if r['origin'] in TYPES]
            if intent=='recall':
                sel=[r for r in claims if r['origin']==origin]
                if not sel: return result('unknown','没有此类记录。')
                r=sel[-1]
                return result('report',f"{TYPES[origin][1]}是 {r['value']} 颗，这只说明记录过该说法。",[r['id']],r['value'])
            if intent=='sources':
                if claims:
                    same=any(log['events'][r['n']-1]['a'] for r in claims)
                    return result('report',('有同源转引。' if same else '')+'这些说法不能单独证实数量。',[r['id'] for r in claims])
                return result('unknown','没有可查的转述。')
            if intent=='cite':
                if len(claims)!=1: return result('clarify','文档引用的是哪一条主张？')
                parent=claims[-1]
                a=parent['n']
                origin='document'
                val=parent['value']
            else:
                a=0
                val=s['value']
            if not 0<=val<=9999: return result('unsupported','数量超出范围。')
            books[obj]=log
            label=world.next_id(books,'D' if origin=='document' else 'T')
            world.append(log,label,TYPES[origin][0],5,val,a=a,origin=origin)
            bridge.evidence(log['events'],5)
            return result(origin,f"{title(obj)}：{TYPES[origin][1]}是 {val} 颗。"+('同源引用，' if a else '')+'这不能当作清点结果。',[label]+([parent['id']] if a else []),val)
        if intent in ('inspect','peek','recheck'):
            label=world.observe(self.env,db,obj,intent=='peek',intent=='recheck',s.get('replace',False),self.receipts)
            if label is None:
                return prefix(count_answer(bridge,log,obj),'没有新的授权观察回执。')
            log=books[obj]
            if intent=='peek':
                bridge.evidence(log['events'],3)
                return result('partial',title(obj)+'目前看到 2 颗，单凭这次观察还不能确定总数。要继续清点吗？',[label])
            return count_answer(bridge,log,obj)
        if intent=='gap':
            return prefix(count_answer(bridge,log,obj),'确认总数需要同一时点的完整清点。')
        if intent=='hyp_add':
            state,val,refs=quantity(bridge,log)
            if state!='known':
                return result(state,'原数量未知或有冲突，无法确定假设总数。',refs)
            inc=s['value']
            if inc>9999: return result('unsupported','增量超出范围。')
            _,total=bridge.quantity([val,inc],True)
            return result('hypothesis',f'假设增加 {inc} 颗，{title(obj)}将有 {total} 颗。实际数量未改。',refs+['算'],total)
        if intent=='query':
            return count_answer(bridge,log,obj)
        raise Failure('不支持的意图')
