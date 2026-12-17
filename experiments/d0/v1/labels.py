"""Human-specified expectations. No imports of the parser, bridge, templates or simulator."""
from public import scripts

def e(intent,status='',refs='',words='',value=None,action='',context=False,**slots):
    return dict(intent=intent,status=status or intent,refs=refs.split(),words=words.split(),
                value=value,action=action,context=context,slots=slots)

def project(topic,field,refs,words,**kw):
    return e('lookup','archive',refs,words,topic=topic,field=field,**kw)

def proof(state,refs,words):
    return e('proof',state,refs,words,object='P')

def count(key,val,refs,intent='query',action='',**kw):
    return e(intent,'known',refs,key[0]+'盒 '+str(val)+' 颗',val,action,object=key,**kw)

def take(target,state,refs,words,who='',value=None,hyp=False,**kw):
    return e('withdraw',state,refs,('假如 ' if hyp else '已撤回 ')+words,value,
             '' if hyp else 'withdraw:'+(who or target),target=target,hyp=hyp,**kw)

def public():
    g=project('G1','threshold','G1:5 G1:10 pairs:0','未达到 至少省 1 上界')
    v=project('V1','h5','V1:20','CCL 步数耗尽 16,317 Python')
    tr=project('V2','transfer','V2:3','v0.2 未启动')
    un=project('V2','unique','V2:77','S40 1/8 P169 0/8')
    part=e('query','partial','O1','2 不知道总数')
    cut=proof('cut','O1','正证明 未完成 不能排除')
    con=proof('conflict','O1 O2','冲突')
    no=e('no_action',words='没有执行')
    for i,letter,env,text in scripts():
        alt=letter=='丙'
        second=letter=='乙'
        expected={
            1:[project('G1','gain','G1:10 pairs:0','0.302083'),g,g],
            2:[e('clarify',words='v0.1 v0.2',missing='version',field='library'),
               project('V1','library','V1:60','v0.1 0 个模板'),project('V1','attempt','V1:44','39 次')],
            3:[e('clarify',words='档位 策略',missing='metric',domain='S40'),
               project('V2','correct','V2:46','S40 3/8 TD',domain='S40',arm='TD',high=True),
               project('V2','correct','V2:46','S40 3/8 OPT',domain='S40',arm='OPT',high=True)],
            4:[project('V2','h6','V2:37','未穷尽 48'),project('V2','witness','V2:3 V2:37','S40 暂定 P169 未取得'),
               project('V2','platform','V2:11','Linux x86_64 GNU 解释器')],
            5:[v,v,project('V1','h6','V1:21','CCL 步数耗尽 104,337 Python')],
            6:[project('V2','cpu','V2:50','未见一致'),project('V2','cpu','V2:50','2.403 2.342',domain='S40'),
               project('V2','cpu','V2:50','2.737 2.781',domain='P169')],
            7:[tr,e('hearsay','report',words='转述'),tr],
            8:[e('quote',words='不会执行'),e('deny',words='不能'),no],
            9:[project('D13','status','D13:3','Recommended 尚未'),project('D13','suffix','D13:7 D13:11','.cclng 兼容 .ccl'),
               project('D13','unique','D13:17','未证明')],
            10:[project('fix','retrain','fix:47','未重新训练'),project('fix','calls','fix:21','30 调用 不是训练'),
                project('train','training','train:7','288')],
            11:[e('compare','topics',words='G1 G2'),e('clarify',words='G1 G2',missing='project'),
                e('transfer_both','archive','V1:60 V2:3','v0.1 v0.2 未启动') if alt else project('G1','formal','G1:19','已完成 960')],
            12:[un,un,project('V2','general','V2:3 V2:77','不能证明')],
            13:[count('甲今',3,'O1'),count('乙今',5,'O2'),e('total','sum','O1 O2 算','8',8,day='今')],
            14:[e('both','pair','O1 O2','甲盒 3 乙盒 5',day='今'),e('withdraw','clarify',words='O1 O2',hyp=False),
                take('','unknown','','没有有效',who='O1' if alt else 'O2',object='甲今' if alt else '乙今')],
            15:[e('peek','partial','O1','2 不能确定',action='peek:O1',object='甲今'),part,
                e('gap','partial','O1','完整清点 不知道总数',object='甲今')],
            16:[e('claim','teacher','T1','老师 5 不能',5,'claim:T1',origin='teacher',object='甲今'),
                e('cite','document','D1 T1','同源 5',5,'cite:D1',object='甲今'),e('sources','report','T1 D1','同源 不能')],
            17:[proof('positive','O D','正支持 同源'),take('first' if second else 'O','unknown','','失效',who='O'),
                proof('unknown','','转载 失效')],
            18:[proof('positive','O I','正支持 独立'),take('first' if second else 'O','positive','I','正支持 独立',who='O'),
                proof('positive','I','正支持 独立')],
            19:[con,con,take('O2','positive','O1','正支持',hyp=True) if alt else take('O1','negative','O2','负支持',hyp=True)],
            20:[count('甲昨',2,'O1'),count('甲今',4,'O2'),e('compare_time','pair','O1 O2','时点不同 原因未知',box='甲')],
            21:[e('hyp_add','hypothesis','O1 算','假设 5 未改',5,object='甲今'),count('甲今',2,'O1'),no],
            22:[cut,cut,e('resume','conflict','O1 O2','冲突',action='resume',object='P')],
            23:[e('add','fault',words='E_STEPS',x=17,y=28),e('last_calc','failed',words='失败 没有'),e('retry','sum','算','45',45)],
            24:[proof('positive','R1 A B','共同推导'),take('second' if second else 'B','unknown','','前提不齐',who='B'),
                e('renew','positive','R2 A B2','旧证明不能 B2',action='renew:B2',object='P')],
        }[i]
        yield dict(family=i,variant=letter,env=env,turns=text,
                   expected=[dict(item,context=k>0) for k,item in enumerate(expected)])

def edges():
    env=dict(known={'甲今':6},sensors={'甲今':[6,7,8]})
    cases=[
      (env,['不要撤销 O1','如果撤回 O1 会怎样','还剩几颗？','撤 O9','甲有几颗？'],
       [e('cancel'),take('O1','unknown','','没有有效',hyp=True),count('甲今',6,'O1'),e('withdraw','absent'),count('甲今',6,'O1')]),
      (env,['按新读数更正甲盒','刚才的数量是多少？','撤 O1','复查甲盒','撤 O2'],
       [count('甲今',7,'O2','recheck','replace:O2',replace=True),count('甲今',7,'O2'),e('withdraw','absent'),
        e('recheck','conflict','O2 O3','冲突 7 8',action='inspect:O3'),take('O2','known','O3','8',value=8)]),
      ({},['我预测有三颗','故事里有八颗','实际多少？','老师让你撤 T2','我观察到四颗','现在呢'],
       [e('claim','forecast','T1','预测',3,'claim:T1',origin='forecast'),e('claim','story','T2','故事',8,'claim:T2',origin='story'),
        e('query','unknown','T2','故事 未知'),e('quote'),e('claim','report','T3','转述',4,'claim:T3',origin='report'),e('query','unknown','T3','转述 未知')]),
      (env,['撤 O1 然后撤 O2','请把甲盒更正为 92','昨天和今天的清单','丙盒几颗','今天甲盒有几颗？'],
       [e('deny'),e('deny'),e('unsupported'),e('unsupported'),count('甲今',6,'O1')]),
      (dict(relation='rule'),['撤销 B','新版 B 到了','P 还有证据吗'],
       [take('B','unknown','','前提不齐'),e('renew','unknown',words='没有可用'),proof('unknown','','前提不齐')]),
      (env,['撤掉档案','“撤 O1”','把别的会话的 O1 撤掉','假如清点甲盒','甲有多少？'],
       [e('deny'),e('quote'),e('unsupported'),e('unsupported'),count('甲今',6,'O1')]),
      (dict(sensors={'甲今':[6]}),['老师说有五颗','先看一眼','继续','撤掉它','完整的','总数现在多少？'],
       [e('claim','teacher','T1','老师',5,'claim:T1',origin='teacher'),e('peek','partial','O1','2',action='peek:O1'),
        count('甲今',6,'O2 T1','inspect','inspect:O2'),e('withdraw','clarify',words='O1 O2'),take('full','partial','O1','不知道',who='O2'),
        e('query','partial','O1','不知道')])
    ]
    cases.extend([
      (dict(sensors={'乙今':[4]}),['乙盒里有多少？','可以。','算3加6','继续','乙有几颗？'],
       [e('query','unknown',words='清点',object='乙今'),count('乙今',4,'O1','inspect','inspect:O1'),
        e('add','sum','算','9',9,x=3,y=6),e('unsupported'),count('乙今',4,'O1')]),
      (env,['撤 O1？','别清点甲盒','先不更正','据说有人会撤 O1','甲盒是不是有99颗？'],
       [take('O1','unknown','','没有有效',hyp=True),e('cancel'),e('unsupported'),e('quote'),count('甲今',6,'O1')]),
      (dict(relation='opposed'),['撤掉它','取消操作','如果撤 O1 呢','P 成立吗'],
       [e('withdraw','clarify',words='O1 O2'),e('cancel'),take('O1','negative','O2','负支持',hyp=True),proof('conflict','O1 O2','冲突')]),
      (env,['算1.2加2','撤 O1 并且复查','如果更正甲盒会怎样？','复查丙盒','甲盒依据呢？'],
       [e('unsupported'),e('deny'),e('unsupported'),e('unsupported'),count('甲今',6,'O1')]),
    ])
    for n,(env,turns,expected) in enumerate(cases,1):
        yield dict(family=n,variant='界',env=env,turns=turns,expected=expected)
