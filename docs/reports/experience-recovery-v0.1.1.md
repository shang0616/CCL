# 经验样机恢复检查修复 v0.1.1

2026-12-04。评审基线3a0e0a19，Windows GNU、单crate。本轮只补来源身份绑定和待结算恢复一致性；不重跑主训练或保留评价，不改变语言、CCL学习／观察程序、奖励、探索和统计口径。[ADR0010](../adr/0010-experience-recovery-bindings-v1.md)记录设计与边界。

2026-12-05关联校正：本报告保留e3f741a7f交付时的37项及原冻结结论，以下“当前源码”均指该版本。本次归属补丁另用新身份，见[v0.1.2报告](experience-recovery-v0.1.2.md)；只在本文校正final-02关联与缺失外层计时的说明。

## 两处缺口如何关闭

1. `tools/experience_state.py`从指定F0的learner identity、observer identity和F0文件SHA-256构造预期链身份，再交给Journal。源码清单逐文件检查维持严格；链身份通过后验证两套真实产物，再调用CCL。错误以新的rejection.json记录阶段和原因；不会以链自身identity.json自证来源。`apply_pending`也先检查执行器与链的learner身份一致。
2. 新prepare记录pending v2，保存任务和完整选择快照及摘要。单写者内执行APPLY前绑定真实父提交／状态摘要、任务来源、真实SELECT、观察round及terminal/launch receipt、反馈和规范APPLY字节；已有attempt的输入、记录摘要、学习器身份及可恢复成本必须一致；成本还要与原stdout及命令记录对应，时间须有限非负并覆盖实际进程时间。执行后、提交前再次检查来源；拒绝在事务之外追加记录，不覆盖原输入／反馈／成本，不生成新经验版本。原deadline、最多三次尝试、逐路径累计成本和唯一发布继续生效。

独立审计在`learning_audit.update_binding`中另按书面帧顺序构造应有APPLY，不调用生产preflight／编码器；明确绑定实际父提交、已核验SELECT、真实观察反馈、任务来源和所有attempt的原始记录。内部合法或重放字节相同不再代替来源一致。

## 实际验证与证据类型

[最终修复冻结](../evidence/experience-recovery/freeze-final-02/freeze.json)固定89项源码和旧的真实Rust前端／两个本机产物身份。CCL程序和产物未变，未重新编译；宿主修复和回归程序使用新源码身份。[最终批次](../evidence/experience-recovery/final-02/results.json)通过37项检查；原始运行输出见[invocation-final-02](../evidence/experience-recovery/invocation-final-02/regression.stdout.log)；归档保留stdout/stderr，未保存该次外层command/计时记录。

|检查|实际执行与边界|
|---|---|
|正确来源及同字节重放|真实CCL双路径；先注入更新分配Fault，再在候选发布前中断，第三次同父／同反馈唯一提交为v1，计数只增加一次|
|发布后冷恢复|真实CCL执行后在发布点中断，新Journal恢复v1；重复APPLY零执行，不重复提交|
|累计成本及次数|逐路径核对三次真实attempt的`--steps`恰为1M减去此前实际steps之和；pending原deadline未变；另三次真实候选尝试后第四次零执行拒绝|
|16个错误恢复|复制真实已捕获准备数据作受控篡改，先检查未篡改副本可绑定，再改父提交／状态摘要、任务摘要、选择、反馈、receipt、旧attempt输入／摘要／完整性等；每个错误在CCL执行前拒绝且无新版本。副本不是新观察或训练经历|
|内部合法但来源错误|外来合法父状态与“证明成功改成正常未知”的反馈包均可通过包内规则参照，但生产恢复和分离来源审计均拒绝；没有把它们交给CCL执行|
|7个独立CLI进程|正确修复F0恢复成功；链内学习器／观察器身份被改、F0文件不同、F0内学习器／观察器产物身份不同、旧F0搭配新源码，六种均先于CCL拒绝并留痕|
|13项既有宿主单元|本轮实际执行通过；使用其已标明的宿主夹具，含真实Windows进程锁测试，不计CCL执行或新语言功能|
|9项新增来源单元|本轮实际执行通过；明确使用测试替身验证快照／身份组装，不冒充真实CCL回合|

最终批次有48次由记录包装器直接转交真实解释器／本机程序的执行，另正确CLI有4次真实VALIDATE/SELECT执行；四次准备观察使用同一个早已见过的2节点直接边任务。16个篡改用例和六个拒绝CLI没有新增CCL执行。包装器只计数／记录，不替代CCL结果。每次真实命令、输入、原始输出、Fault、清理和剩余额度均保留。

到期用例是在受控副本中设置已过期deadline，不是等待210秒的耐久实验；成本未知用例保留原service内容但移到retained-service.json，使原位置缺失，验证不补零恢复。真实正向重放验证原deadline未被重设；没有为了穷尽1M步而增加长计算实验。复制的历史执行日志不重复计为新调用或新成本。

开发批次也保留：[freeze-development-01](../evidence/experience-recovery/freeze-development-01/freeze.json)／[development-01](../evidence/experience-recovery/development-01/results.json)的33项通过属于其当时源码；之后补强缺成本记录的审计和链内身份用例，另冻结最终版本，未覆盖旧批次。单元原始输出见unit-development-01、unit-development-02；没有删除任何原主实验成功或失败记录。

## 命令与真实输出

```powershell
python -X utf8 -m unittest discover -s tests -p test_experience_learning.py -v
python -X utf8 -m unittest discover -s tests -p test_experience_recovery.py -v
python -X utf8 tools/verify_experience_recovery.py --phase freeze --run-id freeze-final-02
python -X utf8 tools/verify_experience_recovery.py --phase run --run-id final-02 --freeze docs/evidence/experience-recovery/freeze-final-02/freeze.json
```

实际摘要：`Ran 13 tests ... OK`、`Ran 9 tests ... OK`；最终恢复`passed:true, checks:37, actual_calls:48`，退出0。此前记述的外层命令wall16.194s没有可核对的归档来源，明确标为未归档，不作为可复核测量；results.json的wall_ms仍仅为批次内部耗时，不能替代外层计时（均非性能基准）。批次名均不可覆盖；复跑须换新名称并使用与之对应的新冻结。CLI独立恢复示例见[使用说明](../../examples/experience-learning/README.md)，新回归链仅v1，`training_complete:false`，不冒充S48。

## 原主实验哪些结论保留

原F0/F1、288训练、768评价、全部输入／输出／失败／冻结和统计权重仍为3a0e0a19版本证据。本轮未重新运行它们；评审已逐笔确认主数据来源一致，本轮不追溯扩大或改写原结论。原“真实经验改变2/3冻结选择、8图数据上平均证明率较默认BFS高2.604个百分点、与所选固定策略行为一致”等仅沿用原范围，不算修复后新结果或新的未见验证。

原F0清单与其inputs快照、3a0e0a19的Git源码对象逐项核对；修复后的当前源码另与新修复冻结核对。没有删除旧摘要检查，也没有让新源码冒充旧冻结产物。当前工具对旧F0明确拒绝；本轮不自动迁移旧pending或原主链。如需历史复现，使用原版本源码及原冻结关系。

原900条需求身份和完整状态／阶段保留，新增USR-20261203-38；关联CCL13-0871/0872、G11及资源约束。评审材料仍为[CSV](../traceability/requirements.csv)、[来源](../traceability/source-map.json)、[统计](../traceability/matrix-summary.json)、[验证目录](../planning/validation-catalog.md)、[风险](../planning/risks-and-research.md)和[文档核验](../audit/document-verification.json)。历史字节核对属于静态审计，不是主实验复跑。

任务对应：LR-01为F0/执行器身份及CLI拒绝；LR-02为pending、attempt和成本来源绑定；LR-03为独立审计、定向回归及归档交付。三项以本报告对应代码、原始结果和冻结路径核验，不新增长期目标编号。

S4–S6及五项范围、原规范、D13 Recommended、eager、旧Rust按未变源码身份沿用和全部长期目标不变。没有第二平台、参与者、性能优化、完整文件IO／数据库、神经训练或递归自改新增验收。宿主可一致重写所有文件的恶意伪造及任意掉电可靠性仍不在本修复证明范围；后续任务另行定义，本轮不追加研究。


补充复查记录：早期final-01的35项及其冻结完整保留。成本替身探针cost-proof-01在假时钟下证实，旧恢复曾将service.json中的135步改写值重建为0；探针拦截service，没有执行CCL。之后把旧成本与原始stdout/command记录校对纳入执行前检查，另冻为freeze-final-02，final-02的37项通过，包含两项成本篡改的零执行拒绝。探针一次导入路径错误也有设置失败记录，未改主数据。初次文档核验因ADR编号误填D决策列失败，review-01的输入及失败结果保留；修正后review-02通过，最终源码及字段另行完成末次关联核验。以上均不是重跑288/768或新未见结果。


最终关联核验：review-03实际输出`passed:true, checks:146, failures:[]`，退出0，静态核对含113395份历史证据、原900条完整状态/阶段、原86项来源的3a0e0a19/inputs身份和当前89项修复来源。该操作没有执行CCL。收尾时四个非冻结治理/说明文件恢复原LF换行，逐行一致，Python文件AST一致；其检查前字节与等价性记录保留于eol-review-01，未变更任何主判定或冻结源码。本轮开始日期2026-12-04，交付核对2026-12-05（America/Los_Angeles）。

发布前检查：新证据4044文件、27876796B（检查自身receipt另计），无漏纳、二进制、文件删除或编译器/运行时/既有观察程序变更；89项修复冻结源码均未变，暂存格式检查退出0。结果及原始格式检查输出见publication-review-01。提交身份以Git历史与远端核对为准，不在正文写自指哈希。
