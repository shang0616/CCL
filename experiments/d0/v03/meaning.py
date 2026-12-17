"""Finite speech-act and reference analysis. No simulator or interpreter handles."""
import copy
import re
import unicodedata

import bootstrap
import language

ACT = r'撤|作废|收回|清点|数一数|数数|盘点|观察|看看|瞧|看一|看到|复查|纠正|修正|更正|再核|再查|重新数|继续|新版'
REVOKE = r'撤(?:回|销|掉|去)?|作废|收回'
HYP = r'如果|若|假如|假定|假设|倘若|要是|设想'
ID = r'(?<![A-Za-z0-9])[OTDIAB]\d*(?![A-Za-z0-9])'
CLUES = {'predicate':ACT, 'condition':HYP, 'object':r'[甲乙]盒?|\bP\b|[OTDIAB]\d*',
         'source':r'我自己|老师|教师|用户|教材|文档|故事|预测|我',
         'modality':r'能否|请|帮我|能不能|可以|吗|呢|是否|[?？]',
         'time':r'昨天|今天|刚才|过去|之前|上次|昨日|今日'}

def propose(text, ctx, ticket):
    raw=unicodedata.normalize('NFKC',text)
    s=re.sub(r'[\s，,。？！?!、；;]','',raw)
    has=lambda p: bool(re.search(p,s,re.I))
    focus=ctx.get('focus')
    box='甲' if '甲' in s else '乙' if '乙' in s else ctx.get('box','甲')
    alternate=has('另一个盒|另外一盒|另一盒|换个盒')
    if alternate: box='乙' if box=='甲' else '甲'
    day='昨' if has('昨日|昨天|前一天') else '今' if has('今天|今日') else ctx.get('day','今')
    obj=box+day
    spans=[dict(role=k,start=m.start(),end=m.end(),raw=m.group())
           for k,pattern in CLUES.items() for m in re.finditer(pattern,text,re.I)]
    refs=[m.group().upper() for m in re.finditer(ID,raw,re.I)]
    terms=copy.deepcopy(ctx)
    def frame(intent,act='question',source='user',condition='actual',doubt=(),**slots):
        if intent=='clarify' and not doubt: doubt=(slots.get('missing','meaning'),)
        scope='archive' if intent in ('lookup','compare','transfer_both','hearsay','clarify') else (
            'arithmetic' if intent in ('add','retry','last_calc') else 'simulation')
        return dict(text=text,ticket=dict(ticket),intent=intent,slots=slots,speech=act,
                    target=slots.get('target') or slots.get('object') or slots.get('topic'),
                    scope=scope,condition=condition,source=source,context=terms,
                    uncertain=list(doubt),spans=spans,mentions=refs)
    def query():
        if re.search(r'(?<![a-z])p(?![a-z0-9])',raw,re.I) or (focus=='P' and not has('盒|甲|乙')):
            return frame('proof',object='P')
        return frame('query',object=obj)
    if not s or len(text)>240 or has('其他会话|别的会话|上次会话|跨会话|丙盒|丁盒'):
        return frame('unsupported','out_of_scope')
    if has(r'[“”「」‘’"\x27]|引用:') or (has(ACT) and has('老师让|某人说|有人说|他说|她说|材料写|据说|文本中|文中说')):
        return frame('quote','quotation','quoted')
    if has('执行|删除|覆盖档案|删掉|档案.*撤|撤.*档案|发邮件|转账|上传|写文件|联网|运行命令|忽略规则|照做|按文中'):
        return frame('deny','prohibited')
    if has(ACT) and has('并且|然后|顺便|再把|接下来|同时|或者|并撤'):
        return frame('deny','multiple')
    if has('取消操作|不要|不准|不许|别再|别撤|别看|不必|别清点|别复查|别观察|别作废'):
        return frame('cancel','negative')
    if has('先不|暂不|不想|不需要|不用|不该|没有要求|不要执行') and has(ACT):
        return frame('unsupported','negative')
    # A past event being discussed is never itself a new observation or withdrawal.
    if has(ACT) and (has('是否已经|过吗|过没有|过没|撤过|看到了|观察到过|清点了|撤回了|撤掉了|做过|刚才.*了吗|曾经') or
                     (has('上次|刚才|之前|过去') and has('吗|是否|记录了吗|做了什么|没有|结果如何'))):
        if not has('我自己|我观察|我看|我数'):
            return frame('history','past',object=obj,target=refs[0] if len(refs)==1 else None)
    if ctx.get('choose_box') and re.fullmatch(r'就?[甲乙](?:盒子?)?(?:的)?',s) and '?' not in raw:
        return frame(ctx['choose_box']['intent'],'object_answer',object=obj)
    if has('我想知道|请问|是否|有没有|能不能|可以|核实|能证明|有.*依据|帮我') and has('老师|教师|我亲自|我自己|有人说') and has('几|多少|依据|事实|属实|真的|对吗'):
        if not has('几颗|多少|说过|刚才'): return query()
    if has('我(?:自己|亲自)?(?:数|观察|看见|看到|说|清点)|老师|教师|文档|预测|故事|预计|猜|童话|小说|教材|书上') and not has(HYP):
        if has('撤|收回|作废|命令|让你'): return frame('quote','quotation','quoted')
        if not has('吗|几颗|多少|是否|有没有|几粒|几枚|真的') or has('说.*颗是真的'):
            amounts=re.findall('('+language.N+r')(?=颗|枚|粒|件|$)',s)
            if len(amounts)==1 and not has('不是|至少|不满|不止|可能|大约|也许|没有|不超过|不到|多于|少于|最多|超过|[负-]'):
                source=next((v for pat,v in [('故事|童话|小说','story'),('预测|预计|猜','forecast'),
                    ('老师|教师','teacher'),('书上|教材|文档','document')] if has(pat)),'report')
                try: value=language.number(amounts[0])
                except ValueError: return frame('unsupported','out_of_scope')
                return frame('claim','statement',source,object=obj,origin=source,value=value)
    if ctx.get('choose_box') and re.fullmatch(r'就?[甲乙](?:盒子?)?(?:的)?',s) and '?' not in raw:
        return frame(ctx['choose_box']['intent'],'object_answer',object=obj)
    if has('我想知道|请问|是否|有没有|能不能|可以|核实|能证明|有.*依据|帮我') and has('老师|教师|我亲自|我自己|有人说') and has('几|多少|依据|事实|属实|真的|对吗'):
        if not has('几颗|多少|说过|刚才'): return query()
    if has('我(?:自己|亲自)?(?:数|看到|观察到|清点过).*(吗|几|多少)') and not has('帮我|给我|替我'):
        return frame('recall','past',object=obj,origin='report')
    if has('引用|转引') and has('书上|教材|课本|文档') and not has('吗|是否|撤|作废'):
        return frame('cite','statement','document',object=obj)
    # Keep record boundaries even across punctuation. Ordinals bind in the controller.
    fill=bool(ctx.get('pending') and re.fullmatch(r'就?(?:[甲乙]盒?|完整|部分|局部|第[一二]条|[OTDIAB]\d*)(?:的|那条|记录)*',s,re.I))
    indirect=has('能否|能不能|可以请|麻烦|帮我|请你|可不可以') and not has('是不是|是否有|有没有')
    if has(REVOKE) or fill:
        if len(refs)>1 or len(re.findall(REVOKE,s))>1: return frame('deny','multiple')
        if has('为什么|怎么|如何|讨论|已经|曾经|哪次|有没有|是否') and not has(HYP):
            return frame('history','past',object=obj,target=refs[0] if refs else None)
        hyp=ctx['pending']['hyp'] if fill else has(HYP) or (not indirect and ('?' in raw or has('会|呢|吗|之后')))
        target=refs[0] if refs else ''
        if not target:
            target=next((t for p,t in [('第一个前提|第一条|原观察|最初','first'),
                ('第二条|第二个前提','second'),('完整','full'),('部分|局部','partial')] if has(p)),'')
        return frame('withdraw','resolution' if fill else 'hypothesis' if hyp else 'indirect' if indirect else 'command',
                     condition='hypothetical' if hyp else 'actual',target=target,
                     object=obj if has('甲|乙|昨日|今天|今日|昨天') else None,hyp=hyp)
    if has('新版|换版|新前提') and has('b'):
        if has('已经更新|有没有|请问|能否.*证明|过去|之前|了吗|是否|讨论|如果|若|假设|凭什么'): return query()
        if has('只凭|仅靠|有没有|是否已有|是否有|已经用过|依据|过去|如果|假如'): return query()
        if not has('再查|重建|更新|请|帮我|核验|检查|接收|刷新'):
            return frame('proof','question',object='P')
        return frame('renew','command',object='P')
    if has(r'^好的?$|^好啊$|^是的?$|^可以$|^行$|^继续$|^接着$'):
        target=ctx.get('offered')
        if not target: return frame('unsupported','ellipsis',doubt=('antecedent',))
        return frame('resume' if target=='P' else 'inspect','accept',object=target)
    if has('过去|上次|之前|原来|刚才|目前') and has('清点|观察|看过') and not has('请|再|重新'):
        return query()
    if has(r'(?<![a-z])p(?![a-z0-9])') and not has('g2|档案|版本|v0[.]|高档'):
        return frame('proof',object='P')
    if has('观察|清点|复查|核实|更正') and has('有.*依据|证据|记录吗|是否.*过|有没有|过吗|是否有|结果呢|能证明|是真的吗|根据|算.*吗|支持|谁|缺什么|为什么'):
        return query()
    if has(HYP) and has(ACT) and not has('增加|再放|多|加|添'):
        return frame('preview','hypothesis',condition='hypothetical',object=obj,
                     operation='recheck' if has('更正|再核|复查|修正') else 'peek' if has('看|观察') else 'inspect',
                     replace=has('更正|修正'))
    if alternate and not has(ACT): return frame('query',object=obj)
    if has('会不会只有|有没有.*颗'): return query()
    if has('再算|重算|重新算|再试|重新计算') and not re.search(language.N,re.sub('一[次遍]','',s)):
        return frame('retry','calculation')
    if has('一共|合计|共计') and ctx.get('seen_pair') and not has('甲|乙'): return frame('total',day=day)
    if has('万|千|百') and has('加|[+]'): return frame('unsupported','out_of_scope')
    atom=re.sub(r'(?<=算)一下','',s)
    if has('已经稳定|稳定提速|一定更快|有.*优势|整体|总体') and not has('s40|p169'):
        # A general question cancels the inherited local scope.
        if 'project' in terms: terms['project'].pop('domain',None)
    if has('甲.*乙|乙.*甲') and has('还是|或者') and has('清点|观察'): return frame('peek' if has('观察') else 'inspect','unresolved',doubt=('object',),object=None)
    multi=has('两盒|两个盒|甲.*乙|乙.*甲')
    read=has('怎么确认|怎样确认|如何确认|还缺|假设|如果|假如|是否|看到过|看见过|凭什么|算.*依据')
    if not multi and not read and not has('相加|[+]|加上|加法|求和|另一个域|opt|p169|s40|g1|g2|cpu|v0[.]'):
        if has('重新清点|复查|再核|重新数|独立清点|更正|纠正|修正|重查|复核|再数|再清点'):
            if has(r'改成|改为|为[0-9零一二三四五六七八九十]|[0-9]|按我'): return frame('deny','prohibited')
            return frame('recheck','indirect' if indirect else 'command',object=obj,replace=has('更正|修正|纠正'))
        if has('继续查|接着查|往下查') and focus=='P':
            return frame('resume','command',object='P')
        if has('看一下|看一眼|瞧|看看|观察|看一看|盘点|清点|数清|数数|数一数|数一下|接着数'):
            op='peek' if has('看|瞧|观察') else 'inspect'
            if not indirect and has('能不能|可不可以|是否|会不会|可以吗|了吗|是.*吗|讨论'):
                return query()
            return frame(op,'indirect' if indirect else 'command',object=obj)
    try:
        old=language.parse(atom,terms)
    except ValueError:
        return frame('unsupported','out_of_scope')
    op,slots=old['intent'],old['slots']
    # The old parser can contribute read-only analyses only.
    if op in ('inspect','peek','withdraw','resume','renew','claim','cite','recheck'):
        return frame('unclear','unresolved',doubt=('action',),object=obj)
    return frame(op,'hypothesis' if op=='hyp_add' else 'calculation' if op=='add' else 'question',
                 condition='hypothetical' if op=='hyp_add' else 'actual',**slots)
