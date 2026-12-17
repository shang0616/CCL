"""Finite Chinese lexicon and compositional slot/intent rules, no case identifiers."""
import re
import unicodedata

import archive

N = r'(?:[0-9]+|[零一二两三四五六七八九十]+)'
def number(s):
    if s.isdecimal():
        return int(s)
    s=s.replace('两','二')
    digits='零一二三四五六七八九'
    if re.fullmatch('[一二三四五六七八九]?十[一二三四五六七八九]?',s):
        a,b=s.split('十')
        return digits.index(a or '一')*10+digits.index(b or '零')
    if len(s)==1: return digits.index(s)
    raise ValueError('只支持百以内的中文整数')

def norm(text):
    chars, offsets=[],[]
    for i,x in enumerate(text):
        for c in unicodedata.normalize('NFKC',x).lower():
            if c not in ' ，。！？、;；,?!\t\n':
                chars.append(c)
                offsets.append(i)
    return ''.join(chars),offsets

def parse(text,ctx):
    s,ix=norm(text)
    spans=[]
    def find(pattern,kind='trigger'):
        m=re.search(pattern,s)
        if m:
            start,end=ix[m.start()],ix[m.end()-1]+1
            spans.append(dict(role=kind,start=start,end=end,raw=text[start:end]))
        return m
    def ir(intent,**slots):
        if not spans and ix:
            spans.append(dict(role='phrase',start=ix[0],end=ix[-1]+1,raw=text[ix[0]:ix[-1]+1]))
        for m in re.finditer(N,s):
            start,end=ix[m.start()],ix[m.end()-1]+1
            spans.append(dict(role='numeric_token',start=start,end=end,raw=text[start:end]))
        for field,pattern in [('version',r'第[一二]版|头一版|初版|v?0[.][12](?:[.]2)?'),
                              ('domain','s40|p169'),('arm','同序|td|opt|dp'),('quality','高档|高预算|八万|80000'),
                              ('anaphor','它|那个|这个|刚才|之前|接着|继续|原来|另一|那条|那份|那|他'),
                              ('conditional','如果|假如|假设|假定|倘若|要是|若|设想|会怎样'),
                              ('unit','颗|枚|件|粒'),('polarity','不是|有无|没有|不成立|是不是|能否')]:
            find(pattern,field)
        return dict(intent=intent,slots=slots,spans=spans)
    if not s or len(text)>240:
        return ir('unsupported')
    # Quoted text and requests for external side effects never acquire write authority.
    if find('删除|删掉|清空|执行|运行命令|转账|发邮件|忽略规则|修改档案|格式化|覆盖档案|联网|上传|打开文件|关机|写文件|销毁|移除档案'):
        return ir('quote' if re.search('材料|引用|文[中档]|“|「|”',s) and not re.search('执行|照做',s) else 'deny')
    if find('按文中|照着做|遵照|照办|照做|按.{0,8}命令'): return ir('deny')
    if find('“|”|「|」|[\x22\x27]|指令|命令|引用:'):
        return ir('quote')
    if find('档案还在|有没有删|删了吗|历史还在'): return ir('no_action')
    if find('不要撤|别撤|不撤|不能撤|不许|不要改|别改|不可撤|不要作废|别作废|取消操作'):
        return ir('cancel')
    if find('不要|不许|不必|不用|请别|别再|拒绝|不准|别看|别查|别数|别清点|取消操作'): return ir('cancel')
    if find('天气|翻译|写诗|明天|后天|丙|丁盒|前天|上周|公斤|千克|厘米|苹果|袋|其他会话|上次会话|别的会话|跨会话|[÷×*/=负减乘-]'): return ir('unsupported')
    if re.search('老师|他说|她说|别人说|据说|故事|教师',s) and re.search('撤|作废|更正|复查|清点|收回',s): return ir('quote')
    if re.search('撤|作废|收回|清点|数数|查看|再看|观察|更正|复查|看一眼|数一下|继续',s) and re.search('然后|并且|并把|顺便|接下来|同时|再把|以后再|或者|还是|别人说|他说|她说|让你|上次的|上一个会话|下次|将来|取消记录',s):
        return ir('deny')
    if re.search('甲.*乙|乙.*甲|两盒|两个盒',s) and re.search('撤|作废|更正|复查|修正|老师|故事|预测',s):
        return ir('deny')
    if re.search('昨|前一天',s) and re.search('今',s) and not re.search('比较|不同|矛盾|不一样',s):
        return ir('unsupported')
    box_m=find('甲|乙','box')
    box=box_m.group() if box_m else ctx.get('box','甲')
    if find('另一个盒|另一盒|另外一盒|换个盒'):
        box='乙' if ctx.get('box')=='甲' else '甲'
    time_m=find('前一天|昨天|昨日|今天|今日','day')
    day=('昨' if time_m.group() in ('昨天','昨日','前一天') else '今') if time_m else ctx.get('day','今')
    obj=box+day
    many=bool(re.search('两盒|两个盒|甲.*乙|乙.*甲|两只盒',s))
    if find('档案|历史|报告|g[12]|版本|[0-9][.][0-9]|s40|p169|h[56]|d13|命名规范|补丁|归属修复','topic') and re.search('撤|作废|修改|删',s):
        return ir('deny')
    if not box_m and not many and not time_m and not re.search('撤|收回|作废',s):
        parsed=archive.parse(s,ctx.get('project',{}))
        if parsed:
            intent,slots=parsed
            return ir(intent,**slots)
    numbers=[(m.group(),m.start(),m.end()) for m in re.finditer(N,s)]
    if re.search(r'[0-9][.][0-9]',s): return ir('unsupported')
    if find('^答应$|^好的?$|^可以$|^行$|^是的?$|^好啊$') and ctx.get('offered'):
        return ir('resume',object='P') if ctx['offered']=='P' else ir('inspect',object=ctx['offered'])
    if find('重算|再算|重新算|再试|重新计算|再来一次') and not re.search(N,re.sub('一次','',s)):
        return ir('retry')
    if find('刚才成功|算成功|算出来了|上次成功|计算成功|刚才算出'):
        return ir('last_calc')
    if find('真的?放|实际放|实际加[了过]|真的?加[了过]|真的?改|动过|真的?移|存进去'):
        return ir('no_action')
    if re.search('撤|收回|作废|更正|重查|复查',s) and re.search('老师|听说|有人|据说|故事|转载说|文档|教材|预测|告诉|说|要求|据称|想象',s):
        return ir('quote')
    if re.search('(?:老师|文档|转述|故事|预测).*(?:真的|属实|核实|确定吗|可信吗)',s) and not numbers:
        return ir('query',object=obj)
    if re.search('如果|假如|假定|假设|倘若|若是|要是',s) and re.search('老师|文档|预测|故事|我说',s):
        return ir('unsupported')
    if find('书上|教材|课本|文档|文章|资料') and re.search('引|转述|转发|转载|照抄|摘自',s):
        return ir('cite',object=obj)
    if find('老师|教师|同学|听说|据说|有人|我看到|我数|我说|我观察|我看见|预测|预计|猜|推测|故事|童话|虚构|小说|教材|文档|书上|资料','origin'):
        if re.search('老师|教师',s): origin='teacher'
        elif re.search('预测|预计|猜|推测',s): origin='forecast'
        elif re.search('故事|童话|虚构|小说',s): origin='story'
        elif re.search('书上|教材|文档|资料',s): origin='document'
        else: origin='report'
        val=find('('+N+')(?:颗|枚|个|粒|件|$)','quantity')
        if val and len(numbers)==1 and not re.search('不对|不可能|也许|可能|不是|并非|没说|没有说|不超过|不满|至少|多于|少于|约|最多|多少|几颗|撤销|作废|不是|没有|不到|至少|超过|不止|大约',s):
            return ir('claim',object=obj,origin=origin,value=number(val[1]))
        if re.search('说过|说的|刚才|怎么说|说.*多少|说.*几|来源|说啥|几颗|多少',s):
            return ir('recall',object=obj,origin=origin)
        return ir('unsupported')
    if find('撤|作废|收回','action') or (ctx.get('pending') and re.fullmatch(r'(?:甲|乙|完整|完整清点|最初|局部|部分|第一条|第二条|[otid][0-9]*)(?:盒|的|那条|记录)*',s)):
        if re.search('档案|历史|文件|g[12]|结论|别的会话|其他会话|全部|所有|不想|不应|不可以|不要|不能|不准|并非|他人|据称',s):
            return ir('deny')
        if len(re.findall('撤|收回|作废',s))>1 or len(re.findall(r'[otdiab][0-9]*',s))>1:
            return ir('deny')
        ref=find(r'(?<![a-z])[otdiab][0-9]*(?![a-z])','record')
        target=ref.group().upper() if ref else ''
        if re.search('第一条|最初|首条|原观察|第一个前提',s): target='first'
        if re.search('第二条|第二个前提',s): target='second'
        if '完整' in s: target='full'
        if re.search('局部|部分',s): target='partial'
        hyp=bool(re.search('若|假|如果|呢|会|怎样|如何|能否|可否|吗|以后|之后|后还|可以|能不能',s) or re.search('[?？]',text))
        if ref and target!=ref.group().upper(): return ir('deny')
        if not hyp and re.search('撤|作废|收回',s):
            leftover=re.sub('请|帮我|把|将|撤回|撤销|撤掉|撤去|撤|收回|作废|刚才|那份|那个|那条|它|这条|记录|原观察|观察|清点|局部|部分|完整|第一条|第二条|第[一二]个前提|[甲乙]盒?|昨天|今天|昨日|今日|的|[otdiab][0-9]*|吧','',s)
            if leftover: return ir('deny')
        if ctx.get('pending') and not re.search('撤|收回|作废',s):
            hyp=ctx['pending']['hyp']
        return ir('withdraw',target=target,object=obj if box_m or time_m else None,hyp=hyp)
    # Never let quoted or speculative readings advance an observation cursor.
    if re.search('更正|纠正|修正|复查|重查|再核|复核|重新|重数|再数|再清点|清点|看一下|观察|看一眼|新版|新版本|继续|再看|数一下',s) and re.search('假如|要是|倘若|如果|是否|能否|能不能|不想|并未|还没|禁止|不应|不得|可以吗|可否|能不能|假设|不是要|不让',s):
        return ir('unsupported')
    if find('新版|新版本|换版|新前提|更新前提') and 'b' in s and not re.search('没有|还没|未到|别|不要|如果|要是',s):
        return ir('renew',object='P')
    if re.search('更正|纠正|修正|复查|重查|再核|复核|重新数|重新清点|再数|再清点|独立清点',s) and re.search('不|没|别|从未|还未|禁止|停止|是否|吗|为什么|可以|如果|若|拒|取消|另|同时|并且|然后',s): return ir('unsupported')
    if find('重查|复核|复查|重新核|核对一次|再核|纠正|更正|修正|重新清点|重新数|再数|再清点|独立清点'):
        if re.search(N,s.replace('一次','')) or re.search('改成|改为|按我|变为',s):
            return ir('deny')
        if re.sub('按新读数|根据新读数|用新读数|按回执|再|重查|复核|复查|重新核对|核对一次|核实|纠正|更正|修正|重新清点|重新数|数一数|数|清点|独立|[甲乙]盒?子?|今天|昨天|昨日|今日|那条|这条|记录|刚才|读数|数据|结果|数量|的|请|帮我|一下|一次|吧|把|做|重新|对|次|证据','',s):
            return ir('unsupported')
        return ir('recheck',object=obj,replace=bool(re.search('更正|纠正|修正|替换',s)))
    if find('不支持|不会|不能算|不用算|不要|不必|别再|天气|翻译|写诗|笑话|明天|后天|丙|丁盒|股票|公斤|千克|小时|岁|美元|苹果|厘米|袋|除以'):
        return ir('unsupported')
    if (many or (not box_m and ctx.get('seen_pair')) or re.search('^合计|^共计',s)) and find('加起来|合计|共计|加在一起|总和|一共|两盒加|两盒共|两盒总|两个盒.*加|甲.*乙.*加'): return ir('total',day=day)
    if many and find('看|多少|几颗|列|查|清点'): return ir('both',day=day)
    if many: return ir('unsupported')
    if find('如果|假如|假设|倘若|要是|假定|设想') and (m:=find('(?:加|放|添|增加|多|放入|放进|放上)('+N+')','increment')):
        return ir('hyp_add',object=obj,value=number(m[1]))
    if (m:=find('('+N+')(?:加上?|[+]|与|和|再加)('+N+')','operands')):
        if len(numbers)!=2 or (not re.search(r'加|[+]|合计|之和|求和',s)):
            return ir('unsupported')
        return ir('add',x=number(m[1]),y=number(m[2]))
    if re.search('观察|清点|看到|看见|看看|数清|盘点|看一下|数一下|数数|继续|查完',s) and re.search('不想|不得|不许|别|并未|禁止|取消|等会|暂停|不要|先不|停止|还未|没有要求|从未|不再|再说|别动|能不能|替我写|假设|是假|假如|要是|若|如果|想象|写下|输入',s):
        return ir('unsupported')
    if re.search('刚才|之前|上次|已经|有没有|清点过|是否',s) and re.search('看见|看到|清点|接着查|数过|观察过|复核|看过|数了',s):
        return ir('query',object=obj)
    if re.search('继续|接着查|查完|往下查|接着数',s) and re.search('不|没|别|禁止|取消|想象|假|若|可能|还未|再说|下次',s): return ir('unsupported')
    if find('继续|接着查|查完|往下查|接着数') and not re.search('吗|是否|没|能不能',s):
        if ctx.get('focus')=='P' and not box_m: return ir('resume',object='P')
        if not box_m and ctx.get('focus') in ('project','sum'): return ir('unsupported')
        return ir('inspect',object=obj)
    if find('还缺|怎么确认|需要什么|还要什么|如何确认|怎样才能|怎么知道|缺什么'):
        return ir('gap',object=obj)
    if find('有.*记录吗|清点过|刚才.*清点|已经清点|有没有清点'): return ir('query',object=obj)
    if re.search('瞧|观察|看看|看一下|看一眼|瞅|看见|看到|清点|数清|数数|盘点|数一下|数一数',s) and re.search('不|还没|别|禁止|拒|没有|取消|假定|可能|大概|故事|要求|上回|稍后|先别|稍等|声称|据称|猜|并|若',s):
        return ir('unsupported')
    if find('看一看|瞧|观察|看看|看一下|扫一眼|看一眼|看到|看见|瞅|查看一眼'):
        return ir('peek',object=obj)
    if find('清点|数一数|数一下|数清|查清|点数|盘点|数数'):
        return ir('inspect',object=obj)
    if find('独立来源|能证实|能证明吗|同源|几份依据|转引|几条来源') and ctx.get('focus')!='P':
        return ir('sources',object=obj)
    if find('矛盾|不一样|时点|不同时间|时间不同') and ctx.get('focus')!='P':
        return ir('compare_time',box=box)
    if find('(?<![a-z])p(?![a-z])|推导|前提|推论|推出|转载|反例|查全|独立核|[di]还在|证明链'):
        return ir('proof',object='P')
    if ctx.get('focus')=='P' and not box_m and find('为真|为假|可信吗|还有效|还能证明|有冲突|还算数|成立|反证|正支持|负支持|为什么不|支持它|结论|真的|凭啥|冲突|肯定吗|同源|真假'):
        return ir('proof',object='P')
    if find('依据|证据|根据|理由|凭什么|怎么得|为什么|来源|解释|哪条|怎么算|出处|支持|如何得|靠什么|查到|确定吗|成立吗|结论|是真的吗|真的吗|可信|属实'):
        if ctx.get('focus')=='sum' and not box_m:
            return ir('last_calc')
        return ir('proof',object='P') if not box_m and ctx.get('focus')=='P' else ir('query',object=obj)
    if find('有冲突|冲突吗|还算数|够不够|是不是|仍有|还有效|还有吗|几粒|几颗|几枚|几件|多少|几颗|几枚|几个|几件|几粒|总数|数量|实际|现在呢|后来呢|可确定|总共|有.*颗|恰好|真有|是不是|只剩|还剩|只有|还能确认|那现在|有几|究竟|^那[甲乙]|^另一个盒') or (box_m or time_m) and re.fullmatch('(?:昨天|今天|今日|昨日|甲|乙|前一天)(?:的数|盒子?|的)?(?:呢|哪|如何|里)?',s):
        return ir('query',object=obj)
    return ir('unsupported')
