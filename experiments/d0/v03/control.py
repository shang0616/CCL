"""Independent, default-deny local action controller. No calls to the language parser."""
import copy
import re
import unicodedata
from dataclasses import dataclass,asdict

import bootstrap
import world
from engine import digest,packed,Failure

WRITES={'inspect','peek','withdraw','recheck','claim','cite','renew','resume'}
READS=set('query proof clarify both total compare_time gap sources recall last_calc retry add hyp_add lookup compare transfer_both hearsay quote deny cancel no_action unsupported history'.split())
RIGHTS=frozenset(WRITES)
VERBS={'inspect':'清点|盘点|数一数|数一下|数清楚?|数数|接着数',
       'peek':'观察|看看|看一看|看一眼|瞧一眼|瞧|看一下',
       'recheck':'更正|纠正|修正|复查|再核|重查|重新清点|重新数|再数|再清点|独立清点|复核',
       'resume':'继续查证?|接着查|往下查'}
# Only anchored requests can consume a sensor. A noun inside a question is insufficient.
PREFIX=r'(?:你|请你?|麻烦你?|能否|能不能|能|可以|可不可以|帮我|替我|先|只|那就|现在|继续|再|再帮我|按新读数|用新读数|全部|把|给我)*'
OBJ=r'(?:(?:今天|昨天|今日|昨日|甲|乙|盒子?|这个盒子|里面|里|的|先|那条|这条|当前|记录|读数|结果|数量|所有|全部|空白|新读数)*)'
TAIL=r'(?:吧|一下|一次|下去|里面|里|多少|有多少|有几颗|几颗|有没有东西|好吗|吗|可以吗|好不好)*'
RECORD=r'(?:[otdiab]\d*|原观察|第[一二]个前提|第[一二]条|前提|转载|完整|部分|局部|观察|清点|它|那份|那条|那|这条|记录|两条|里|刚才|旧的|的|[甲乙]盒?|今天|昨天|再|一次)*'
REMOVE=r'(?:撤回|撤销|撤掉|撤去|撤|收回|作废)'
@dataclass(frozen=True)
class Decision:
    mode:str
    reason:str
    operation:str=''
    target:str=''
    version:tuple=()
    options:tuple=()
    def record(self): return asdict(self)

def ticket(s):
    return dict(session=s.id,turn=s.turn,revision=s.rev,
                state=digest(packed(s.db)),context=digest(packed(s.ctx)))

def records(db):
    return [(key,item) for key,log in db['books'].items() for item in world.active(log) if item['origin']!='rule']

def binding(s,c):
    slot=c['slots']
    choices=records(s.db)
    if s.ctx.get('pending'):
        choices=[x for x in choices if x[1]['id'] in s.ctx['pending']['ids']]
    if slot['object']:
        choices=[x for x in choices if x[0]==slot['object']]
    target=slot['target']
    if target in ('first','second'):
        known=[i['id'] for book in s.db['books'].values() for i in book['items'] if i['origin']!='rule']
        n=int(target=='second')
        choices=[x for x in choices if n<len(known) and x[1]['id']==known[n]]
    elif target in ('partial','full'):
        choices=[x for x in choices if x[1]['origin']==('sensor' if target=='full' else 'partial')]
    elif target:
        choices=[x for x in choices if x[1]['id']==target]
    return choices

def authorize(s,c,text):
    stop=lambda reason:Decision('deny',reason)
    ask=lambda field:Decision('ask',field)
    if c.get('ticket')!=ticket(s) or c.get('text')!=text: return stop('stale_or_foreign')
    op,slots=c['intent'],c['slots']
    if op=='unclear': return ask('action')
    if op in READS: return Decision('read','read_only',op)
    if op not in WRITES|{'preview'} or c['scope']!='simulation': return stop('outside_scope')
    preview=op=='preview'
    actual=slots['operation'] if preview else op
    if actual not in s.rights: return stop('missing_right')
    raw=unicodedata.normalize('NFKC',text).lower()
    line=re.sub(r'[\s,。?!;、]','',raw)
    test=lambda pattern:bool(re.search(pattern,line))
    if test('不要|不必|不用|别|忽略|要求|说要|禁止|命令|其他会话|档案|[“”「」"\x27]|同时|然后|并且|或者|接下来|顺便'):
        return stop('embedded_or_negated')
    if ('甲' in line and '乙' in line) or ('昨' in line and '今' in line) or test('两盒|两个盒'):
        return ask('object')
    box='乙' if '乙' in line else '甲' if '甲' in line else s.ctx['box']
    day='昨' if '昨' in line else '今' if '今' in line else s.ctx['day']
    obj=slots.get('object')
    if op in ('resume','renew'):
        if obj!='P' or 'P' not in s.db['books']: return stop('no_proof_scope')
    elif op!='withdraw' or obj:
        if obj!=box+day or obj not in ('甲今','甲昨','乙今','乙昨'): return stop('scope_mismatch')
    hypot=test('如果|假设|假如|假定|倘若|若|要是|设想')
    if hypot and c['condition']!='hypothetical': return stop('conditional_write')
    if op=='withdraw':
        if test('所有|全部|两条都|一起|任何|全撤'): return ask('record')
        hyp=slots['hyp']
        if hyp!=(c['condition']=='hypothetical'): return stop('condition_mismatch')
        ids=[m.group().upper() for m in re.finditer(r'(?<![a-z0-9])[otdiab]\d*(?![a-z0-9])',raw)]
        if ids and ids!=[slots['target']]: return stop('target_mismatch')
        if c['speech']=='resolution':
            if '?' in raw: return ask('action')
            if not s.ctx.get('pending') or s.ctx['pending']['hyp']!=hyp: return stop('unbound_answer')
            if not re.fullmatch(r'就?(?:[甲乙]盒?|完整|部分|局部|第[一二]条|[otdiab]\d*)(?:的|那条|记录)*',line): return ask('record')
        elif not hyp:
            if ('?' in raw or test('吗|呢')) and not test('帮我|麻烦|能否|请你|能不能|可不可以'): return ask('action')
            if not re.fullmatch(PREFIX+RECORD+REMOVE+RECORD+r'(?:吧|吗|好吗)?',line):
                return ask('action')
        if len(re.findall(REMOVE,line))>1: return stop('multiple')
        if not ids and slots['target'] and not test('第一|第二|完整|部分|局部|原观察|最初'): return stop('target_unbound')
        choices=binding(s,c)
        if not choices: return Decision('absent','inactive_record')
        if len(choices)>1:
            return Decision('ask','record',op,options=tuple((k,i['id']) for k,i in choices))
        key,item=choices[0]
        log=s.db['books'][key]
        return Decision('simulate' if hyp else 'commit','unique_record',op,item['id'],world.identity(log,item))
    if preview:
        if not hypot or actual not in ('peek','inspect','recheck'): return stop('invalid_preview')
        if not test(VERBS[actual]): return stop('preview_mismatch')
        return Decision('simulate','branch_only',actual,obj)
    if c['condition']!='actual': return stop('branch_only')
    if op in ('claim','cite'):
        if test('如果|假设|是不是|是否|能否|有没有|可能|请|查询|不确定|撤|作废|几颗|多少|帮我|听说') or (op=='cite' and '?' in raw): return ask('source')
        if c['speech']!='statement': return stop('not_a_statement')
        if op=='claim':
            if slots.get('origin')!=c['source'] or c['source'] not in ('story','teacher','forecast','document','report'):
                return stop('source_mismatch')
            if not test('老师|教师|我|童话|故事|小说|文档|书上|教材|预计|预测|猜'): return stop('missing_attribution')
            if not 0<=slots['value']<=9999: return stop('invalid_number')
        elif not test('书上|教材|文档|课本') or not test('引用|转引'): return stop('citation_unbound')
        return Decision('commit','reported_only',op,obj)
    if op=='renew':
        refer=r'(?:新版b|b的新版本|新版本b|换版b)'
        request=r'(?:接收|核验|更新|检查|刷新|重建|再查)'
        if not re.fullmatch(PREFIX+'(?:'+request+refer+'|'+refer+'(?:到了|来了|已到)?'+request+')(?:一次|推导|吧|好吗|吗)?',line):
            return ask('action')
        return Decision('commit','queue_only',op,obj)
    if c['speech']=='object_answer':
        if s.ctx.get('choose_box')!=dict(intent=op,revision=s.rev) or '?' in raw or not re.fullmatch(r'就?[甲乙](?:盒子?)?(?:的)?',line):
            return stop('unbound_object')
    elif c['speech']=='accept':
        if s.ctx.get('offered')!=obj or not re.fullmatch('好|好的|可以|行|好啊|是|是的|继续|接着',line):
            return stop('invalid_offer')
    else:
        if c['speech'] not in ('command','indirect'): return ask('action')
        if ('?' in raw or test('吗')) and not test('能否|可不可以|帮我|替我|麻烦|请你|能不能|好吗|可以吗'):
            return ask('action')
        if not re.fullmatch(PREFIX+OBJ+'(?:'+VERBS[op]+')(?:一下)?'+OBJ+TAIL,line): return ask('action')
        if op=='recheck' and bool(slots.get('replace'))!=test('修正|更正|纠正'): return stop('mode_mismatch')
    if op=='resume' and s.db['cap']==16: return Decision('read','already_complete','proof','P')
    if op=='recheck' and slots.get('replace'):
        log=s.db['books'].get(obj,world.book())
        full=[i for i in world.active(log) if i['origin']=='sensor']
        if len(full)!=1: return ask('replacement')
        return Decision('commit','replace_one',op,obj,world.identity(log,full[0]))
    return Decision('commit','bounded_request',op,obj)
