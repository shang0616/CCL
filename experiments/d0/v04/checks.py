"""Public examples under the new product contract. No hidden items or legacy score edits."""
BOX={'sensors':{'甲今':[3,4],'乙今':[8]}}
REC={'known':{'甲今':3},**BOX}
RULE={'relation':'rule','next_b':1}

def expect(text,mode,revision,status,words='',refs='',change='',role='',calls=None):
    return dict(text=text,mode=mode,revision=revision,status=status,words=words.split(),
                refs=refs.split(),change=change,role=role,calls=calls)

def public():
    e=expect
    discard=e('撤掉 B。','commit',1,'unknown','已撤回 前提',change='withdraw/B')
    notice=e('新版 B 来了，旧证明呢？','read',1,'unknown','通知 未核验 前提',role='notice')
    verified=e('请核验新版 B。','commit',2,'positive','交付 正 不能直接复用','R2 A B2','renew/B2','request')
    query=e('甲盒实际是多少？','read',0,'known','3','O1')
    def case(title,env,*labels,forbid=()):
        return dict(title=title,env=env,turns=labels,forbid=forbid)

    yield case('未见过与明确同意',BOX,
        e('看到了几颗？','read',0,'history','未知 要我清点',calls=0),
        e('好。','commit',1,'known','3','O1','inspect/O1'),
        e('刚才清点了吗？','read',1,'history','3 版本','历史#1/O1',calls=0))
    yield case('历史不等于当前',BOX,
        e('能帮我清点乙盒吗？','commit',1,'known','8','O1','inspect/O1'),
        e('撤 O1。','commit',2,'unknown','已撤回',change='withdraw/O1'),
        e('刚才清点了乙盒吗？','read',2,'history','8 已撤回','历史#1/O1',calls=0),
        e('乙现在有几颗？','read',2,'unknown','没有有效'))
    yield case('个人经历不是回执',BOX,
        e('我自己数过甲有十一颗。','commit',1,'report','11 转述','T1','report/T1'),
        e('这就算有观察依据了吗？','read',1,'unknown','未知','T1'),
        e('之前观察过甲盒吗？','read',1,'history','未知',calls=0),
        e('请清点甲盒。','commit',2,'known','3','O1','inspect/O1'))
    yield case('通知后核验',RULE,discard,notice,verified,
        e('P 的依据呢？','read',2,'positive','推导','R2 A B2'))
    yield case('主张与负回执',dict(relation='rule',next_b=-1),discard,
        e('新版 B 是正的。','read',1,'unknown','陈述 未核验',role='claim'),
        e('请核验。','commit',2,'unknown','交付 负 前提','', 'renew/B2','request'),
        e('P 现在成立吗？','read',2,'unknown','前提'))
    yield case('没有新版可交付',dict(relation='rule'),discard,notice,
        e('请核验。','commit',1,'unknown','未完成 没有可用',role='request'),
        e('那 P 呢？','read',1,'unknown','沿用实际版本 前提'))
    yield case('泛泛肯定不足以核验',RULE,discard,notice,
        e('好。','read',1,'unsupported',calls=0),
        e('请核验。','read',1,'unsupported',calls=0),verified)
    yield case('含糊问句与明确间接请求',RULE,discard,
        e('核验新版 B 吗？','read',1,'unknown','未核验',role='question'),
        e('能帮我核验新版 B 吗？','commit',2,'positive','交付 正','R2 A B2','renew/B2','request'))
    yield case('没有权限',RULE,discard,notice,
        e('请核验新版 B。','deny',1,'deny','未完成','',role='request',calls=0),
        e('P 的依据？','read',1,'unknown','沿用实际版本'),forbid=['renew'])
    yield case('预览不产生观察',BOX,
        e('假如清点甲盒','simulate',0,'preview','模拟 未产生 3','模拟#1/O1'),
        e('看到了几颗？','read',0,'history','未知',calls=0),
        e('请清点甲盒。','commit',1,'known','3','O1','inspect/O1'))
    yield case('预览引用不授予撤销权',REC,
        e('如果更正甲盒会怎样？','simulate',0,'preview','模拟 未产生 4','模拟#1/O2'),
        query,e('请更正甲盒。','commit',1,'known','4','O2','replace/O2'),
        e('撤销模拟#1/O2。','read',1,'deny','未完成',calls=0),
        e('甲盒实际是多少？','read',1,'known','4 沿用实际版本','O2'))
    yield case('模拟撤回不改变主状态',REC,
        e('如果撤 O1 呢？','simulate',0,'unknown','模拟 未产生 假如'),query,
        e('撤掉 O1。','commit',1,'unknown','已撤回',change='withdraw/O1'))
    yield case('整条推导分支隔离',RULE,
        e('若撤销 B 呢？','simulate',0,'unknown','模拟 前提'),
        e('P 的依据呢？','read',0,'positive','推导','R1 A B'),discard,notice,verified)
    yield case('模拟打断上一轮清点邀请',BOX,
        e('看到了几颗？','read',0,'history','未知 要我清点',calls=0),
        e('假如清点甲盒','simulate',0,'preview','模拟 3','模拟#2/O1'),
        e('好。','read',0,'unsupported',calls=0))
    yield case('尝试失败后按旧状态答',dict(known={'甲今':3},sensors={'甲今':[3]}),
        e('更正甲盒。','commit',0,'known','未完成 没有新的','O1'),
        e('甲盒实际是多少？','read',0,'known','沿用实际版本 3','O1'),
        e('看到了几颗？','read',0,'history','3','历史#0/O1',calls=0))
    yield case('真实步骤故障和重试',dict(fail_add_once=True),
        e('算一下7+36。','read',0,'fault','未完成 E_STEPS',calls=1),
        e('刚才成功了吗？','read',0,'failed','沿用实际版本 失败',calls=0),
        e('再算一次吧。','read',0,'sum','43','算',calls=1))
