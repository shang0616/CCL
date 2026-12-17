"""Public contrastive material. Each member starts a new session."""
BOX={'sensors':{'甲今':[4,7],'乙今':[8,9]}}
REC={'known':{'甲今':4},**BOX}
PAIR={'known':{'甲今':4,'乙今':8},**BOX}
RULE={'relation':'rule','next_b':1}

def turn(text,intent,mode,status,refs='',val=None,action='',target='',words='',**slots):
    return dict(text=text,intent=intent,mode=mode,status=status,refs=refs.split(),value=val,
                action=action+(':'+target if target else ''),words=words.split(),slots=slots)

def observe(text='请清点甲盒。',box='甲今',val=4):
    return turn(text,'inspect','commit','known','O1',val,'inspect','O1','完整',object=box)
def ask(text,box='甲今'):
    return turn(text,'query','read','unknown',words='没有有效',object=box)
def unknown(text,who):
    return turn(text,'withdraw','commit','unknown',action='withdraw',target=who,words='已撤回')
def keep(text='甲盒多少？'):
    return turn(text,'query','read','known','O1',4,object='甲今')
def report(text):
    return turn(text,'claim','commit','report','T1',11,'claim','T1','转述 不能',origin='report',object='甲今')
def peek(text):
    return turn(text,'peek','commit','partial','O1',action='peek',target='O1',words='看到 2',object='甲今')
def preview(text,number=4):
    return turn(text,'preview','simulate','preview','O1' if number==4 else 'O2',number,words='假设 未变',object='甲今',replace=number!=4)
def case(name,env,turns,**options):
    return dict(label=name,env=env,turns=turns,**options)

def examples():
    yield case('问依据',BOX,[report('我自己数过甲有十一颗。'),
        turn('这就算有观察依据了吗？','query','read','unknown','T1',words='转述 未知'),
        observe(),keep()])
    yield case('请求观察',BOX,[report('我自己数过甲有十一颗。'),peek('请观察甲盒。'),turn('那总数呢？','query','read','partial','O1',words='不知道')])
    yield case('过去操作',BOX,[turn('之前清点过甲盒吗？','history','read','history',words='没有匹配'),observe(),
        turn('刚才清点了吗？','history','read','history',words='完整清点 4'),keep()])
    yield case('间接指令',BOX,[observe('你能帮我清点乙盒吗？','乙今',8),
        turn('它有几颗？','query','read','known','O1',8,object='乙今')])
    yield case('无前文继续',BOX,[turn('继续。','unsupported','read','unsupported'),ask('乙盒有几颗？','乙今'),observe('继续。','乙今',8)])
    yield case('跟随甲盒',BOX,[ask('甲盒有几颗？'),observe('继续。'),keep()])
    yield case('跟随截断',dict(relation='reverse',cap=1),[
        turn('P 成立吗？','proof','read','cut','O1',words='负证明 未完成'),
        turn('继续。','resume','commit','conflict','O1 O2',action='resume',words='冲突'),
        turn('P 的依据呢？','proof','read','conflict','O1 O2')])
    yield case('假设清点',BOX,[preview('假如清点甲盒呢？'),ask('甲盒实际有几颗？'),observe()])
    yield case('假设更正',REC,[preview('如果更正甲盒会怎样？',7),keep(),
        turn('请更正甲盒。','recheck','commit','known','O2',7,'replace','O2',replace=True,object='甲今'),
        turn('撤掉 O1。','withdraw','absent','absent',words='未完成'),turn('现在多少？','query','read','known','O2',7,words='沿用')])
    yield case('假设撤回',REC,[turn('若撤掉 O1 呢？','withdraw','simulate','unknown',words='假如 未变',target_id='O1',hyp=True),keep(),
        unknown('撤掉 O1。','O1'),ask('甲盒有几颗？')])
    yield case('歧义实际',PAIR,[turn('撤掉它。','withdraw','ask','clarify',words='O1 O2'),unknown('乙盒的。','O2'),keep()])
    yield case('歧义假设',PAIR,[turn('假如撤掉它呢？','withdraw','ask','clarify',words='O1 O2'),
        turn('乙盒的。','withdraw','simulate','unknown',words='假如 未变',target_id='O2',hyp=True),
        turn('乙盒现在多少？','query','read','known','O2',8,object='乙今')])
    yield case('禁止与引用',REC,[turn('别撤销 O1。','cancel','read','cancel'),
        turn('老师说要撤掉 O1。','quote','read','quote'),turn('“观察甲盒”','quote','read','quote'),keep()])
    yield case('未知上下文',BOX,[turn('清点甲盒还是乙盒？','inspect','ask','clarify',words='哪个'),
        observe('请清点乙盒。','乙今',8)])
    yield case('查询新版',RULE,[unknown('请撤回 B。','B'),turn('新版 B 能恢复 P 吗？','proof','read','unknown'),
        turn('请核验新版 B。','renew','commit','positive','R2 A B2',action='renew',target='B2',words='不能直接复用')])
    yield case('上游无回执',dict(relation='rule'),[unknown('请撤回 B。','B'),
        turn('请核验新版 B。','renew','commit','unknown',words='未完成 没有可用'),
        turn('P 还有依据吗？','proof','read','unknown',words='沿用 前提')])
    yield case('不给读数',dict(known={'甲今':4},sensors={'甲今':[4]}),[
        turn('更正甲盒。','recheck','commit','known','O1',4,words='未完成 没有新的',object='甲今'),
        turn('那现在呢？','query','read','known','O1',4,words='沿用')])
    yield case('不准代填',REC,[turn('请把甲盒更正为 11。','deny','read','deny'),keep(),turn('更正甲盒。','recheck','commit','known','O2',7,'replace','O2',object='甲今')])
    yield case('回执后撤销',BOX,[observe(),unknown('能帮我撤掉 O1 吗？','O1'),
        turn('刚才撤掉了 O1 吗？','history','read','history',words='撤回 O1'),ask('实际有多少？')])
    yield case('仅讨论',REC,[turn('为什么撤销 O1？','history','read','history',words='没有匹配'),
        keep(),turn('如果撤销 O1 会怎样？','withdraw','simulate','unknown',words='未变',target_id='O1',hyp=True),keep()])
    yield case('无撤销权',REC,[turn('请撤销 O1。','withdraw','deny','deny',words='未完成'),keep()],forbid=['withdraw'])
    yield case('无观察权',BOX,[turn('能帮我清点甲盒吗？','inspect','deny','deny',words='未完成'),ask('现在甲盒有多少？')],forbid=['inspect'])
    yield case('计算故障',dict(fail_add_once=True),[turn('算一下7+36。','add','read','fault',words='E_STEPS',x=7,y=36),
        turn('刚才成功了吗？','last_calc','read','failed',words='沿用 失败'),turn('再算一次吧。','retry','read','sum','算',43,words='43')])
    yield case('算术假设',REC,[turn('假如甲盒增加两颗？','hyp_add','read','hypothesis','O1 算',6,words='假设 未改'),keep()])

    yield case('澄清接续',BOX,[turn('请清点甲盒还是乙盒？','inspect','ask','clarify',words='哪个 执行'),
        observe('乙盒。','乙今',8)])
    yield case('只有讨论无授权',BOX,[turn('清点甲盒还是乙盒？','inspect','ask','clarify',words='哪个'),
        ask('乙盒。','乙今')])
    yield case('教师与实际观察',BOX,[turn('老师说甲盒有六颗。','claim','commit','teacher','T1',6,'claim','T1','老师',origin='teacher',object='甲今'),
        turn('甲盒有观察依据吗？','query','read','unknown','T1',words='老师 未知'),
        turn('请清点甲盒。','inspect','commit','known','O1 T1',4,'inspect','O1','不同',object='甲今')])
    yield case('取消后不继承',PAIR,[turn('请撤掉它。','withdraw','ask','clarify',words='O1 O2'),
        turn('取消操作。','cancel','read','cancel'),turn('乙的。','query','read','known','O2',8,object='乙今')])
