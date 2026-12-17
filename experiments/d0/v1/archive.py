"""Manual field index over fixed historical documents, no question strings."""
import re
from engine import ROOT, digest, Failure

SOURCES = {
    'G1': ('CCL-G1-reproduction/CCL-G1-final-report.md','c9cf85c6a37bcc2d7eaa2e7d6731e5881bfbdd28a9707cbbfff2f979bb0402da'),
    'pairs': ('CCL-G1-reproduction/CCL-G1-primary-pairs.csv','f0d5373b014426ef789e4b28d132b2f8eb6a06dc7737f0968ca08ff5d55479b2'),
    'V1': ('CCL-G2-public-reproduction/CCL-G2-public-gate-report.md','bab45d676e7f0ea3ec9558f397d03625a372b82a618203d0bd634252f450b58d'),
    'V2': ('CCL-G2-v0.2-public-reproduction/CCL-G2-v0.2-public-report.md','75e9237a926155269f7b319bf1cff7dd25e3eb9a7da895971ae85317353619a1'),
    'D13': ('docs/adr/0013-file-naming-v2.md','bd4c268de0ab6c5821c1710865d9da937ad6ce824a19e7e2d44342478c1c9981'),
    'fix': ('docs/reports/experience-recovery-v0.1.2.md','0a10bfe1098a9836f4e6fd8b521ea4014c3d32abc3176bbabb8977f4bfbadf64'),
    'train': ('docs/reports/experience-learning-v0.1-delivery.md','93a00ff789b042003c13d06967e67c248a9808e06919f94202e0f032fb67c309'),
}

def record(key, line):
    path,h = SOURCES[key]
    data=(ROOT/path).read_bytes()
    if digest(data)!=h:
        raise Failure('档案摘要不符')
    return dict(id=f'{key}:{line}',path=path,sha=h,line=line,
                excerpt=data.decode('utf8').splitlines()[line-1] if line else 'difference 列，96 对')

# Finite schema. Only the cited report scope is licensed, never current reality.
FIELDS = {
    'G1': {
        'gain': ('平均每题少问','约 0.302083 问',[10]),
        'threshold': ('实用门槛','未达到，要求平均至少省 1 问且区间上界小于零',[5,10]),
        'formal': ('主评价','已完成 960 回合',[19]),
    },
    'V1': {
        'library': ('按原压缩准则入库','0 个模板',[60]),
        'attempt': ('抽象尝试','39 次，得到 7 个参数模板',[44]),
        'h5': ('H₅ 目录','CCL 步数耗尽；16,317 种行为来自独立 Python 参照',[20]),
        'h6': ('H₆ 目录','CCL 步数耗尽；104,337 种行为来自独立 Python 参照',[21]),
        'transfer': ('正式迁移','未启动',[60]),
    },
    'V2': {
        'library': ('正式入库','未启动，不能把公开探针当成入库',[3]),
        'h6': ('H₆ 搜索','未穷尽，S40 还有 48 个分区未闭合',[37]),
        'witness': ('六原语候选','S40 的 TD 和同序 OPT 都找到了暂定解，P169 未取得该见证',[3,37]),
        'platform': ('执行平台','Linux x86_64 GNU 真实 CCL 解释器',[11]),
        'cpu': ('CPU 优势','未见一致提速，计费工作减少不等于实际更快',[50]),
        'transfer': ('正式迁移与盲测','未启动，没有通过记录',[3]),
        'unique': ('八点唯一','S40 为 1/8，P169 为 0/8',[77]),
        'general': ('外推范围','仅限两个公开域，不能证明现实规律',[3,77]),
    },
    'D13': {
        'status': ('命名建议','Recommended，尚未 Accepted',[3]),
        'suffix': ('源码扩展名','.cclng，兼容旧 .ccl',[7,11]),
        'unique': ('全球唯一性','未证明全球唯一',[17]),
    },
    'fix': {
        'retrain': ('v0.1.2 归属补丁','未重新训练，原结果沿用旧冻结身份',[47]),
        'calls': ('定向验证','30 次实际调用，不是训练',[21]),
    },
    'train': {'training': ('原主训练','288 次',[7])}
}
DISPLAY={'G1':'G1','V1':'G2 v0.1','V2':'G2 v0.2','D13':'D13','fix':'经验修复','train':'经验样机'}

def lookup(topic,field,domain,arm):
    if topic=='V2' and field=='correct':
        line={'S40':46,'P169':48}[domain]
        ref=record('V2',line)
        columns=ref['excerpt'].split('|')
        number=columns[{'TD':2,'OPT':3,'DP':4}[arm]].split('/')[1].strip()
        return f'{domain} 高档 {arm} 全域正确',number+'/8',[ref]
    if topic=='V2' and field=='cpu' and domain:
        ref=record('V2',50)
        td,opt=re.search(domain+r' (\d+\.\d+) vs (\d+\.\d+)',ref['excerpt']).groups()
        return domain+' 高档 CPU',f'TD {td} 秒，同序 OPT {opt} 秒',[ref]
    if field not in FIELDS.get(topic,{}):
        return None
    name,value,lines=FIELDS[topic][field]
    refs=[record(topic,n) for n in lines]
    if field in ('gain','threshold'):
        refs.append(record('pairs',0))
    return name,value,refs

def parse(s,ctx):
    """Resolve domain, metric and version separately; defer ambiguous slots."""
    has=lambda pattern: bool(re.search(pattern,s))
    topics=[]
    if has('g1'): topics.append('G1')
    if has('g2'): topics.append('G2')
    if len(topics)>1:
        return 'compare',{}
    prev=ctx.get('topic')
    topic=topics[0] if topics else prev
    if has('v?0[.]1(?![.])|第一版|头一版|初版') and has('s40|p169|第二版'): return 'unsupported',{}
    if has('v?0[.]1(?![.])') and has('v?0[.]2'): return 'unsupported',{}
    if has('d13|命名规范|命名建议|文件命名'): topic='D13'
    elif has('补丁|归属修复|v?0[.]1[.]2|修复版'): topic='fix'
    elif has('第二版|新版g2|v?0[.]2|s40|p169|八点|8点'): topic='V2'
    elif has('头一版|第一版|初版|v?0[.]1'): topic='V1'
    elif topic=='G2' and prev in ('V1','V2') and not topics: topic=prev
    if not topic or (not topics and has('甲|乙|颗|盒|故事|老师|预测|清点|算[零一二三四五六七八九十0-9]|天气|明天|(?<![a-z])p(?![a-z0-9])')): return None
    if has('有人|听说|据说|告诉我|声称|据传|坊间') and not has('是真的吗|属实吗'):
        return 'hearsay',{}
    same=topic==prev or prev in ('G2','both')
    domain=ctx.get('domain') if same else None
    arm=ctx.get('arm') if same else None
    field=None
    if has('s40'): domain='S40'
    elif has('p169'): domain='P169'
    elif has('另一个域|另一域|另一个环境') and domain:
        domain='P169' if domain=='S40' else 'S40'
    if has('opt|同序'): arm='OPT'
    elif has('td'): arm='TD'
    elif has('dp'): arm='DP'
    if has('低档|低预算|两万|20000') and topic=='V2':
        return 'unsupported',{}
    if has('迁移|盲测|转移到'): field='transfer'
    elif has('申明|证据|依据|出处|来源|引文|凭什么|哪份|哪里查') and same and ctx.get('field'):
        field=ctx['field']
    elif topic=='G1' and has('省|少问|节约|节省'): field='gain'
    elif topic=='G1' and has('达标|门槛|过了|通过|达到|够不够'): field='threshold'
    elif has('入库|收进|收录|进库|存进|纳入库'): field='library'
    elif has('正式|主试|主评价|主实验|跑过'): field='formal'
    elif has('尝试|试过|模板|试了|试验次数'): field='attempt'
    elif has('六原语|六个原语|六节点|6个原语|六步候选|见证'): field='witness'
    elif has('h5|五层|第五档|16317|16,317'): field='h5'
    elif has('h6|第六档|六层|104337|104,337|穷尽|全搜|搜完'): field='h6'
    elif has('平台|系统上|运行环境|哪里跑|在哪跑|linux|windows'): field='platform'
    elif has('八点|8点|八次观察|辨出|可辨识|唯一') and topic!='D13': field='unique'
    elif has('现实|推广|外推|普遍'): field='general'
    elif has('更快|提速|cpu|加速|省时间|耗时|速度'): field='cpu'
    elif has('正确|答对|对几|做对|命中'): field='correct'
    elif topic=='D13' and has('全球|别家|唯一|冲突|别的'): field='unique'
    elif topic=='D13' and has('源码|扩展名|后缀|文件名'): field='suffix'
    elif topic=='D13' and has('接受|冻结|采纳|通过|状态|批准|定了|确定'): field='status'
    elif topic in ('fix','train') and has('30|三十|调用'): topic,field='fix','calls'
    elif topic in ('fix','train') and has('原训练|原来|原主|训练次数|训练多少|训练几|最初'): topic,field='train','training'
    elif topic=='fix' and has('训练|重训|重新学'): field='retrain'
    if field is None and same and has('版|0[.]|g[12]|s40|p169|高档|高预算|同序|td|opt|dp|两个域|另一|分别|说说|再说'):
        field=ctx.get('field')
    if not field: return None
    if topic=='both' and not topics:
        return 'clarify',dict(missing='project',field=field)
    if topic=='G2' and field=='transfer' and prev=='both':
        return 'transfer_both',{}
    if topic=='G2':
        return 'clarify',dict(missing='version',topic='G2',field=field)
    if topic=='V2' and field=='correct':
        high=has('高档|高预算|八万|80000') or (same and ctx.get('high',False))
        if not (domain and arm and high):
            return 'clarify',dict(missing='metric',topic=topic,field=field,domain=domain,arm=arm,high=high)
    return 'lookup',dict(topic=topic,field=field,domain=domain,arm=arm,high=field=='correct')
