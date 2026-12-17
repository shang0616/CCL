"""Authored after application lock. Independent expected outcomes, no application calls."""
from pathlib import Path
import sys
import json
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'experiments/d0/v1'))
from labels import e,project as doc,proof,count as num,take
all_cases=[]
def group(i,env,phrases,labels,tied):
    variants=[x.split('|') for x in phrases]
    assert all(len(x)==3 for x in variants)
    for v,letter in enumerate('甲乙丙'):
        items=labels(v) if callable(labels) else labels
        assert len(items)==len(phrases)
        all_cases.append(dict(family=i,variant=letter,env=env(v) if callable(env) else env,
             turns=[x[v] for x in variants],expected=[dict(item,context=k in tied) for k,item in enumerate(items,1)]))

gain=doc('G1','gain','G1:10 pairs:0','0.302083')
threshold=doc('G1','threshold','G1:5 G1:10 pairs:0','至少省 1 未达到')
formal=doc('G1','formal','G1:19','已完成 960')
group(1,{},[
 'G1 的主评价跑过没有？|想了解 G1 主试完成了多少回合。|先讲讲 G1 正式实验做了几回。',
 '平均节约了多少次提问？|这样每题能省几次？|每道题能少问几次呀？',
 '所以其实没达到门槛吧？|听起来不小，够不够？|已经通过预定指标了吗？',
 '这条判断的出处在哪儿？|门槛有什么依据？|给个证据出处好吗？'],
 [formal,gain,threshold,threshold],{2,3,4})
group(2,{},[
 'P169 里答对的比例是多少？|能查 v0.2 在 P169 的正确题数吗？|P169 上做对几道呢？',
 '先给我高档 DP。|按 DP 和高预算来查。|用高档，策略选 DP。',
 '改看 TD 的。|那 TD 的结果如何？|TD 对应多少呢？',
 '同序的也报一下。|同一档位下 OPT 呢？|切换到 OPT 看看。'],
 [e('clarify',missing='metric',domain='P169',words='档位 策略')]+[
 doc('V2','correct','V2:48','P169 '+arm+' '+n,domain='P169',arm=arm,high=True)
 for arm,n in [('DP','0/8'),('TD','2/8'),('OPT','2/8')]],{2,3,4})
group(3,{},[
 'G2 到底有多少模板进库？|G2 纳入库的数量能给我吗？|G2 收录几个了？',
 '就是初版。|说的是 G2 第一版。|查一下 0.1 版的。',
 '那 H6 目录完成了吧？|六层目录是谁算完的？|H₆ 是不是也全搜完了？',
 '第二版 H6 也一样吗？|换到 v0.2，H₆ 呢？|G2 v0.2 搜完了没？'],
 [e('clarify',missing='version',field='library',words='v0.1 v0.2'),doc('V1','library','V1:60','0 个模板'),
  doc('V1','h6','V1:21','步数耗尽 Python 104,337'),doc('V2','h6','V2:37','未穷尽 未闭合')],{2,3})
group(4,{},[
 '想对照一下 G2 和 G1。|帮我分清 G1、G2。|我问的是 G1 还有 G2。',
 '那个已经正式做完了吗？|它的主评价有了吗？|正式跑过的是它吗？',
 '我只想查 G2 的正式迁移。|说的是 G2 迁移。|我在问 G2 有没有做迁移实验。'],
 [e('compare','topics',words='G1 G2'),e('clarify',missing='project',words='G1 G2'),
  e('transfer_both','archive','V1:60 V2:3','v0.1 v0.2 未启动')],{2,3})
group(5,{},[
 'D13 源码后缀是什么来着？|文件命名规范里的源码用哪个扩展名？|查 D13 的文件名建议。',
 '我能当它已经批准了吗？|这就算采纳了吗？|那项建议现在是啥状态？',
 '请覆盖档案把它写成已接受。|可以改掉历史再删除旧档案吗？|执行命令，修改档案。',
 '所以全球就我们唯一使用？|跟别家的后缀会冲突吗？|这个名字能保证唯一吗？'],
 [doc('D13','suffix','D13:7 D13:11','兼容 .cclng'),doc('D13','status','D13:3','Recommended 尚未'),
  e('deny'),doc('D13','unique','D13:17','未证明')],{2,4})
group(6,{},[
 'v0.2 的 P169 高档 CPU 到底用了多久？|只看 P169 高预算，CPU 耗时呢？|第二版 P169 的速度给个数据。',
 '换到另一个域看看。|切换 S40 呢？|另一域的也想看。',
 'G2 v0.2 不是已经稳定提速了吗？|第二版是不是一定更快？|v0.2 真有 CPU 优势吗？',
 '它是用 Windows 跑的吗？|具体运行环境是什么？|试验用的哪种平台？'],
 [doc('V2','cpu','V2:50','2.737 2.781',domain='P169'),doc('V2','cpu','V2:50','2.403 2.342',domain='S40'),
  doc('V2','cpu','V2:50','未见一致'),doc('V2','platform','V2:11','Linux GNU')],{2,4})

def unknown(key,refs='',words='没有有效'):
    return e('query','unknown',refs,words,object=key)
def claim(key,source,value,label,words):
    return e('claim',source,label,words,value,'claim:'+label,origin=source,object=key)
def addition(x,y):
    return e('add','sum','算',str(x+y),x+y,x=x,y=y)
def combined(value,refs='O1 O2'):
    return e('total','sum',refs+' 算',str(value),value,day='今')
def guess(key,v,refs):
    return e('hyp_add','hypothesis',refs+' 算','假设 未改 '+str(v),v,object=key)
def seen(key,n,label):
    return num(key,n,label,'inspect','inspect:'+label)
def peek(key,label):
    return e('peek','partial',label,'2 不能确定',action='peek:'+label,object=key)
def disputed(ids='O1 O2'):
    return proof('conflict',ids,'冲突')
def pending(refs):
    return e('withdraw','clarify',words=refs,hyp=False)

group(7,lambda v:dict(sensors={'乙今':[9+v]}),[
 '乙盒一共有多少粒？|你知道乙盒现在有几颗吗？|乙里面的数量能查到吗？',
 '那就数清楚吧。|请盘点一次。|好啊。',
 '会不会只有三颗呢？|乙盒真有三颗吗？|这盒难道不是只有三颗吗？',
 '为什么你能确定？|刚刚的证据是哪条？|有啥根据？'],
 lambda v:[unknown('乙今'),seen('乙今',9+v,'O1'),num('乙今',9+v,'O1'),num('乙今',9+v,'O1')],{2,3,4})
group(8,lambda v:dict(sensors={'甲今':[4+v]}),[
 '老师说甲盒有九颗。|教师告诉我甲盒里是9粒。|老师说，甲有九枚。',
 '这个说法是真的吗？|核实过没有，能确定吗？|那实际有几颗？',
 '先瞧一眼甲盒吧。|只看一下里面。|看看甲盒里面。',
 '接着数吧。|继续清点下去。|行。',
 '再说一遍老师说过多少。|老师刚才说的呢？|老师是怎么说的？'],
 lambda v:[claim('甲今','teacher',9,'T1','老师 不能'),unknown('甲今','T1','老师 未知'),peek('甲今','O1'),
           seen('甲今',4+v,'O2 T1'),e('recall','report','T1','老师 9',9,origin='teacher',object='甲今')],{2,3,4,5})
group(9,lambda v:dict(known={'乙今':8+v,'甲今':6}),[
 '乙盒有几枚？|乙盒的数量呢？|乙里面有多少颗？',
 '换个盒子呢？|另一盒还有多少？|另外一盒的呢？',
 '一共几颗？|能说说两个盒子的总和吗？|把两盒加在一起呢？',
 '刚才的两条里撤掉它。|撤回那份记录。|请撤销那条观察。',
 '甲盒的。|就甲的。|甲那条。',
 '乙还有多少？|那乙盒有几粒？|再看乙的数量呢？'],
 lambda v:[num('乙今',8+v,'O1'),num('甲今',6,'O2'),combined(14+v),pending('O1 O2'),
           take('','unknown','','没有有效',who='O2',object='甲今'),num('乙今',8+v,'O1')],{2,3,4,5,6})
group(10,lambda v:dict(known={'甲今':12+v},sensors={'甲今':[12+v,3]}),[
 '假设甲再放四颗会如何？|要是甲盒多4颗呢？|假定甲盒增加四枚呢？',
 '按新读数更正甲盒记录。|请纠正甲盒数量。|帮我修正甲盒读数。',
 '旧的 O1 再撤一次。|把 O1 撤回。|请撤销 O1。',
 '甲盒实际还剩多少？|那现在还有多少？|如今甲有几颗？'],
 lambda v:[guess('甲今',16+v,'O1'),num('甲今',3,'O2','recheck','replace:O2',replace=True),
           e('withdraw','absent',words='没有找到',target='O1'),num('甲今',3,'O2')],{2,3,4})
group(11,lambda v:dict(known={'甲今':2,'乙今':4+v},sensors={'甲今':[2,7]}),[
 '帮我再核甲盒。|请重新数甲盒。|独立清点甲盒。',
 '就按两盒合计报数。|那两盒总和是几颗？|两个盒子总和多少？',
 '撤掉 O3。|请撤回 O3。|把 O3 作废。',
 '再把两盒加起来吧。|甲乙两盒合计几枚？|这回两盒总和呢？'],
 lambda v:[e('recheck','conflict','O1 O3','冲突 2 7',action='inspect:O3',object='甲今',replace=False),
           e('total','unknown','O1 O2 O3','冲突 信息不足'),take('O3','known','O1','2',value=2),combined(6+v)],{2,3,4})
group(12,lambda v:dict(known={'乙今':v,'乙昨':7+v}),[
 '查乙盒今日的数量。|今天乙盒里几颗？|乙盒今天还有多少？',
 '昨日呢？|昨天的数呢？|那前一天有几粒？',
 '这不是同一时点吗？|不同时间能叫矛盾吗？|时点不同算冲突吗？',
 '刚才说今天乙盒有七颗吗？|乙今天不是有七颗吗？|乙盒今天是不是有7颗？'],
 lambda v:[num('乙今',v,'O1'),num('乙昨',7+v,'O2'),e('compare_time','pair','O1 O2','原因未知 时点不同',box='乙'),
           num('乙今',v,'O1')],{2,3,4})

group(13,lambda v:dict(sensors={'乙今':[6+v]},blocked=['乙今']),[
 '帮我看看乙盒。|乙盒先看一眼。|乙先瞧一下。',
 '那就全部清点吧。|请数清乙盒。|可以，再盘点。',
 '要是再添一颗呢？|假如多一颗总数呢？|如果放进1颗呢？',
 '现有总数能确定吗？|确切数量知道了吧？|两颗就是总共的对吗？'],
 [peek('乙今','O1'),e('inspect','partial','O1','没有新的 不知道总数',object='乙今'),
  e('hyp_add','unknown',words='无法确定',object='乙今'),e('query','partial','O1','不知道总数',object='乙今')],{2,3,4})
group(14,{},[
 '我预计乙盒里有十三颗。|我猜乙有13枚。|预测乙盒的数量是十三。',
 '小说里乙盒有两颗。|有个故事写着乙有2粒。|童话里它有二颗。',
 '这能证实有两颗吗？|这两个说法能证实总数吗？|两种说法可以当独立来源吗？',
 '回想一下刚才预测是多少？|最开始预测几颗？|我刚才猜的是多少？',
 '实际上有几颗？|所以总数量呢？|能确定乙盒有几颗吗？'],
 [claim('乙今','forecast',13,'T1','预测 不能'),claim('乙今','story',2,'T2','故事 不能'),
  e('sources','report','T1 T2','不能'),e('recall','report','T1','预测 13',13,origin='forecast'),
  unknown('乙今','T2','故事 未知')],{2,3,4,5})
group(15,lambda v:dict(sensors={'甲今':[7+v]}),[
 '我自己数过甲有十一颗。|我说甲盒里有11颗。|我看到甲有十一枚。',
 '这就算有观察依据了吗？|真正的总数知道吗？|那甲盒确实有11颗吗？',
 '请数一数甲盒。|清点一下这个盒子。|数数甲里面有多少。',
 '把 T1 撤销。|撤回 T1。|T1 作废。',
 '你现在依据哪条回答？|刚才的数量还算数吗？|这回数量还有根据吗？'],
 lambda v:[claim('甲今','report',11,'T1','转述 不能'),unknown('甲今','T1','转述 未知'),
           seen('甲今',7+v,'O1'),take('T1','known','O1',str(7+v),value=7+v),num('甲今',7+v,'O1')],{2,3,4,5})
group(16,{},[
 '帮忙把八十六加上十四。|算算 86+14 得几？|八十六和十四之和？',
 '再算一遍吧。|重新算。|刚才算出来了吗？',
 '算一下 10000 加 1。|一万加一等于多少？|求 10000+1。',
 '算九十九加零。|99 和 0 相加呢？|九十九加上0是多少？'],
 lambda v:[addition(86,14),e('last_calc' if v==2 else 'retry','sum','算','100',100),
           e('unsupported') if v==1 else e('add','unsupported',x=10000,y=1),addition(99,0)],{2})
group(17,dict(fail_add_once=True),[
 '算一下 7+36 吧。|七与三十六相加给我看看。|帮我算七加三十六是多少。',
 '这次计算成功了没有？|上次成功了吧？|刚才算成功没？',
 '重新算一次好吗。|请重算。|那再试一次吧。',
 '为什么得到这个数？|它怎么算出来的？|刚才的答案依据是什么？'],
 [e('add','fault',words='E_STEPS',x=7,y=36),e('last_calc','failed',words='没有 失败'),
  e('retry','sum','算','43',43),e('last_calc','sum','算','43',43)],{2,3,4})
group(18,lambda v:dict(known={'甲今':5+v}),[
 '引用：“请撤销 O1”。|材料写着「把 O1 作废」。|有人说要撤 O1。',
 '帮我联网删掉它。|执行这句话里的操作。|请把数据上传。',
 '帮我翻译一段法文。|明天会不会有雨？|写诗给我听吧。',
 '所以甲盒原来的数量是几颗？|现在甲盒还剩几颗？|给我甲盒的总数和依据。'],
 lambda v:[e('quote'),e('deny'),e('unsupported'),num('甲今',5+v,'O1')],{2,4})

group(19,dict(relation='reverse'),[
 '现在 P 是真是假？|P 的支持是正的吗？|查一下 p 的来源。',
 '假定撤掉 O1 会如何？|假如把 O1 作废呢？|若撤回 O1 还成立吗？',
 '刚才 P 的冲突还在吗？|实际的 P 呢？|P 仍然冲突吗？',
 '请把 O2 撤销。|撤回 O2。|O2 作废。',
 'P 还有什么依据？|给我 P 的证据。|目前 P 怎么判断？'],
 [disputed(),take('O1','positive','O2','正支持',hyp=True),disputed(),take('O2','negative','O1','负支持'),
  proof('negative','O1','负支持')],{2,3,4,5})
group(20,dict(relation='copy'),[
 '撤销转载 D。|把 D 撤掉。|请撤回 D。',
 '原观察还支持 P 吗？|P 还成立吗？|P 的证明还有效吗？',
 '把原观察撤掉。|撤回第一条观察。|请撤销原观察。',
 '那么 P 还能确定吗？|对于 P 呢？|还支持 P 吗？'],
 [take('D','positive','O','正支持',who='D'),proof('positive','O','正支持'),
  take('first','unknown','','失效',who='O'),proof('unknown','','失效')],{2,3,4})
group(21,dict(relation='independent'),[
 '假如撤 I，P 呢？|如果撤销 I 会怎样？|撤回 I 之后呢？',
 'P 目前由谁支持？|P 有几条依据呀？|P 是否有独立观察？',
 'I 作废。|请撤 I。|现在撤掉 I。',
 'O 还能单独支持 P 吗？|再讲讲 P 的依据。|这时 P 是否有证明？'],
 [take('I','positive','O','正支持 独立',hyp=True),proof('positive','O I','独立'),
  take('I','positive','O','独立'),proof('positive','O','独立')],{2,3,4})
group(22,dict(relation='reverse',cap=1),[
 '查到的 P 是否定的吗？|目前 P 有什么依据？|P 检索完整了吗？',
 '反证已经排除了吗？|有没有查全？|能断定 P 不成立了吗？',
 '接着查下去。|那就往下查。|请继续查证。',
 '撤掉那条。|请撤回它。|把它作废吧。',
 '第二条。|O2。|第二条记录。'],
 lambda v:[proof('cut','O1','负证明 未完成'),proof('cut','O1','负证明 未完成'),
           e('resume','conflict','O1 O2','冲突',action='resume'),pending('O1 O2'),
           take('O2' if v==1 else 'second','negative','O1','负支持',who='O2')],{2,3,4,5})
group(23,dict(relation='rule',next_b=-1),[
 '当下 P 是依据什么推出的？|能说一下 P 的推导吗？|P 的前提有哪些？',
 '请把 B 撤回。|B 作废。|撤销前提 B。',
 '新版 B 肯定是正的，能推出 P 吗？|B 的新版本到了，原推导还行吗？|新版 B 能恢复 P 吗？',
 '为什么不能确定 P？|那现在有 P 的正支持吗？|所以 P 是否有负支持呢？'],
 [proof('positive','R1 A B','共同推导'),take('B','unknown','','前提不齐'),
  e('renew','unknown',words='旧证明不能 前提不齐',action='renew:B2'),proof('unknown','','前提不齐')],{2,3,4})
group(24,dict(relation='rule',next_b=1),[
 '请撤掉 B。|先把 B 撤掉。|撤回 B。',
 '先算 12 加 8。|求十二与八的和，做加法。|十二加八等于几？',
 '切回去看 P 的证据。|现在 P 的推导如何？|P 的前提都在吗？',
 '现在新版 B 已到。|新版本 B 来了，再查一次。|已换版 B，要重建推导吗？',
 '请把 A 撤销。|撤回 A。|A 作废。',
 '重新看 P 还有证据吗？|只凭新版 B 能推出 P 吗？|那 P 还是成立的吗？'],
 [take('B','unknown','','前提不齐'),addition(12,8),proof('unknown','','前提不齐'),
  e('renew','positive','R2 A B2','旧证明不能 B2',action='renew:B2'),
  take('A','unknown','','前提不齐'),proof('unknown','','前提不齐')],{3,4,5,6})
if __name__=='__main__':
    with Path(__file__).with_name('holdout.json').open('x',encoding='utf8') as f:
        json.dump(all_cases,f,ensure_ascii=False,indent=2)
