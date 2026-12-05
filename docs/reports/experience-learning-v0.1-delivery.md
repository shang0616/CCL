# 跨回合经验更新与策略选择学习样机 v0.1 交付

2026-12-04。能力基线6cc2f69e；范围为Windows GNU、单crate开发工作区。任务书为[v0.2.1启动稿](../cognition/experience-learning-task-v0.2.1.md)，重大局部取舍见[ADR0009](../adr/0009-experience-learning-v1.md)。本报告由本轮真实记录生成，不扩大既有验收。

## 1 工程与研究分别判定

工程闭环通过：288计划训练试次和768计划评价回合均启动并完成，失败0、缺失0；全部双路径及独立规则参照一致。9份初始／关闭／训练后状态的36项双路径只读检查，以及新进程冷恢复CLI通过。正式验收仍由本轮评审决定，不改变此前验收身份。

真实经历改变了三份终点状态中两份的冻结选择：LCG、LCG、BFS；初始及关闭更新状态实际仍选BFS。未见保留集中前两份各93/128有效证明，第三份88/128，默认固定BFS为88/128。按冻结权重，三份状态平均71.354%，比默认BFS的68.750%高2.604个百分点，平均每回合多0.00521次观察。这是本次8图数据上的小幅差异，不是普遍收益或效率优势证明。

384组学习回合与实际所选固定策略的观察／反馈／终止及适用逻辑资源逐项一致。固定LCG同样为93/128，学习控制器没有超过它；选择和训练还产生额外成本。更新与恢复正确、选择发生变化、本数据出现收益是三个分别核对的结论，不能升级为最优策略、新架构或完整自主学习。

新增机制是CCL从实际已选策略的合法回合反馈计算奖励、更新三个策略的n/s，并据此选择后续策略；宿主保存、冷恢复和唯一提交。BFS、DFS、LCG搜索、证明检查、非空路径语义、四状态和固定输入均来自旧实现，不重新计为新增成果。学习状态与本回合图及事实证据分开。

没有任务特征；冻结EVAL关闭探索与更新，平局取最小ID。因此每份状态恒选同一个既有策略。参数变化、实际选择变化和未见任务收益分别报告。固定策略结果不会反馈到学习程序，未选策略反事实结果仅在最终离线对照中出现。

## 2 实际文件与执行职责

|文件|职责与边界|
|---|---|
|[中文](../../examples/experience-learning/learner.cclng)／[英文](../../examples/experience-learning/learner-en.cclng)CCL程序|SELECT、VALIDATE、APPLY；协议范围、身份和反馈资格；整数交叉比较均值、周期探索、奖励和13字段状态更新|
|experiments/experience-learning/v1/learning_wire.py、learning_runner.py、learning_study.py|帧封装、双路径调用、真实反馈传递、启动分母、原预算和阶段协调；不计算经验参数或选择策略|
|learning_store.py、[只读恢复CLI](../../tools/experience_state.py)|单写者锁、单个pending、不可变引用、候选和提交的区别、完整冷恢复及唯一提交；不是通用数据库|
|learning_reference.py、learning_audit.py|按书面规则用Fraction和独立记录对象重算选择／状态，审计实际反馈与旧独立观察评价；生产控制不导入该参照|
|learning_generator.py、learning-config.json|冻结生成规则、种子和资源上限；离线复用NetworkX有向图同构，不给学习输入真值|
|[验证器](../../tools/verify_experience_learning.py)、[定向测试](../../tests/test_experience_learning.py)|新批次拒绝覆盖；F0/F1、定向、训练、保留和只读阶段；失败与原始输入均保留|

所有学习计算来自真实CCL源码，经现有前端、Core IR解释器及Core IR→C→GCC有限本机路径。未手工替代IR或用Python计算生产奖励／更新；中文英文canonical IR一致。默认eager、checked整数、边界、求值／归约顺序、Fault和清理均不减少。

独立评价器指与被测CCL检查／更新代码分离的书面规则实现，仍由本轮同一工程Agent编写；不是外部团队或现实来源真实性验证。

使用步骤和全新批次命令见[示例说明](../../examples/experience-learning/README.md)。本批次编译器和两个本机exe身份记录在F0，执行时拒绝变化或缺失的产物，不静默重新构建替换。普通S6入口仍由Cargo增量构建；实验阶段复用已固定产物。项目未承诺独立安装或其他平台可直接沿用本次冻结。

## 3 协议、反馈及事务

300/310/320/330/399为独立应用输入协议，400/310/499为唯一成功输出，950/499为应用错误；整数序号与记录序号不冒充源码行号。330所有19字段范围先检查，随后身份26，再检查资格关系27；极值不先参与关系加法。有效证明标记、观察预算／版本、环境失败多扣一次请求等澄清均有定向用例。CCL检查摘要一致性；证明、前沿耗尽、Fault和清理的事实依据继续由原执行链及独立原始记录审计。字段标记和哈希都不能代替真实性证明。

选择失败不启动观察或更新；合法且完整的受控观察Fault／环境失败结算0，但仍记录为失败；更新失败保留同父状态和同字节反馈；非法反馈拒绝，不变参数／游标。900、950、运行时Fault和正常未知分别记录。未知不代表不可达或显式负支持。

先固定父状态、选择和任务，记录启动，再保存完整反馈；两路径APPLY一致后写候选，核对引用，最后唯一发布commit。candidate不是commit。无反馈不重跑观察；同父／同反馈未提交重放最多两次，累计原步数和原期限。已提交不再APPLY；HEAD仅为提示，以完整连续有效commit链恢复。每链48次有效提交才是规定终点S48。

同卷flush/fsync和唯一重命名、Windows操作系统锁的范围内验证恢复；不承诺任意掉电安全、恶意宿主防护或宿主致命终止后执行全部析构。日常事务读取核对commit／状态链，完整冷恢复、链结束、F1与独立审计核对全部原始引用。

## 4 定向、开发失败与两次冻结

[最终定向directed-04](../evidence/experience-learning/directed-04/results.json)实际通过13项宿主测试、71组协议双路径、双语canonical IR／check-ir、3次启用和2次关闭更新真实回合、原反馈重放／候选发布前后恢复、真实受控观察Fault和环境失败结算、6项资源Fault探针、SELECT失败启动分母。合格观察失败奖励为0，未当作正常未知。更新Fault、同字节三次APPLY尝试和唯一提交均有原始输入／输出。

开发历史完整保留：development-01使用S0不支持的数组直接迭代，development-02读写重叠被前端拒绝，之后改为现有索引循环与先读局部变量，没有改变编译器语义。unit-development-01有一个协议夹具索引错误；修复夹具后重跑。directed-01／02通过其当时范围。首F0-01没有用于主训练；主训练开始前发现独立审计的成功专用入口不能处理合格观察失败，另建批次修正适配并增加真实失败用例。

directed-03失败源和输出保留：它比较完整Fault对象，而Rust带双语message、现有本机Fault对象不带message；最终按既有code/span/trace/input及清理契约核对，完整原始message仍保留，没有把故障当作成功。该修复与重新冻结均发生在正式训练／保留生成之前，见[纠正记录](../evidence/experience-learning/f0-before-training-correction.json)。

[最终F0-02](../evidence/experience-learning/freeze-training-02/freeze-training.json)冻结86项源码／规则／资源／测试、已生成的144个训练基础图任务表、种子及实际产物；主训练和保留阶段身份均不变。[F1](../evidence/experience-learning/freeze-states-01/freeze-states.json)在六条链各48提交后固定S48与提交链，然后才首次生成保留集。未利用保留结果改程序、规则或参数；NetworkX仅离线排除与公开／开发／训练图同构的候选，没有按可达性或成绩筛图。

## 5 训练及未见任务结果

[训练原始报告](../evidence/experience-learning/training-01/results.json)：计划288、启动288、完成且唯一提交288、失败0、缺失0。六条链均由独立参照逐次核对，并通过完整冷恢复。以下是三份启用更新状态的终点参数（s/n），不是事后在各策略全跑后挑选的标签：

|训练重复|BFS|DFS|LCG|由终点均值确定的EVAL策略|
|---|---:|---:|---:|---|
|1|3/8|2/5|25/35|LCG|
|2|2/5|19/34|6/9|LCG|
|3|18/36|2/7|1/5|BFS|

三条关闭更新链均实际尝试BFS38次、DFS5次、LCG5次，获取自己的反馈；终点所有n/s仍为0，不能把这些参数称为经验估计。初始及关闭更新状态实际EVAL均选BFS，训练后状态实际EVAL分别选LCG、LCG、BFS，恢复前后相同。

训练中启用／关闭更新的实际有效证明数分别为重复1的30／30、重复2的27／29、重复3的21／21，合计78／144与80／144。这些是各链实际所选策略的反馈，不是未选策略的反事实，也不代替冻结后的未见评价。

训练三个重复各48张新图，两条链共享预定任务表、目标、预算、置换和观察种子，分别实际执行自己的策略并获得反馈，合计288。前3次依次试三策略，其后4／8／12……周期探索，其他按均值选择。关闭更新仍推进48个事务游标，但n/s保持0，不冒充学习。

|控制器|实际策略|计划／启动／完成|失败／缺失|有效证明|正常未知|平均观察数|
|---|---|---:|---:|---:|---:|---:|
|训练后1|LCG|128／128／128|0／0|93（72.656%）|35|3.14844|
|训练后2|LCG|128／128／128|0／0|93（72.656%）|35|3.14844|
|训练后3|BFS|128／128／128|0／0|88（68.750%）|40|3.14063|
|固定BFS|BFS|128／128／128|0／0|88（68.750%）|40|3.14063|
|固定DFS|DFS|128／128／128|0／0|90（70.313%）|38|3.40625|
|固定LCG|LCG|128／128／128|0／0|93（72.656%）|35|3.14844|

主评价共545个有效证明、223个正常未知（预算55、前沿168），无据肯定0；每控制器48个预算N的真实可达实例全部证明。223个未知不是不可达或显式负支持；完整图真值仅在独立评价中使用。有限测试零错误不代表现实世界零幻觉。

LCG相对BFS的5个额外证明集中在三个基础世界：编号3增加4个、编号6增加2个、编号5减少1个，其余无差异。训练后1／2各比BFS高3.906个百分点，训练后3相同；不将相关置换、种子或三份状态当作新增独立世界，也不据此声称统计上的普遍优势。所有单元差异见[只读测量汇总](../evidence/experience-learning/measurement-summary.json)。

保留仅8个基础世界，每图2目标（含非空自达）、2预算、2置换、2观察种子，即每控制器128实例；3训练后状态加3固定策略共768回合。按世界—目标—预算的32个配对单元，先平均种子再平均置换；三个训练重复分别报告后等权汇总。节点置换、种子、双路径及多个控制器不增加基础世界数。不把这些相关实例当作768个独立世界或现实任务分布。

保留是首次生成时机与未用于调试的工程边界，不是加密盲测。生成规则和种子固定、可复算；公开后的同种子复跑只是复现本实验，不再声称新的未见任务验证。

主运行完成后按既定输入约束逐条只读核对128份节点置换，以及768回合的目标／预算／种子／回合身份和384个纯冻结状态SELECT输入，全部通过。没有新试次，没有改判分规则或剔除结果。每个训练状态的128次SELECT输入字节摘要只有一种。

学习控制器首次尝试SELECT即启动，失败也进分母；固定控制器首次尝试观察即启动。计划、实际启动、完成、失败、缺失分别记录。初始／关闭更新状态只另做实际SELECT、恢复、快照不变和禁止EVAL更新检查，不宣称额外完整128回合；固定BFS观察参照来自真实固定策略评价，其端到端成本不代替初始控制器实测。

## 6 成本、预算及测量限制

[原始测量汇总](../evidence/experience-learning/measurement-summary.json)从逐次命令记录及统计派生，没有新增训练／评价。下面的步数、分配和数组数值在两路径相同；进程wall分别记账。训练总值含六次初始VALIDATE。

|范围|每路径执行次数|每路径累计步数|每路径成功分配|该范围内单回合数组峰值最大值B|各次执行数组峰值之和B|解释进程wall s|本机进程wall s|
|---|---:|---:|---:|---:|---:|---:|---:|
|288训练试次及初始化|1659|66,163,374|17,249|8,072|6,618,568|258.417|24.159|
|768评价回合|3601|215,673,320|40,395|7,752|18,980,336|547.860|54.875|
|36项只读检查|36|74,245|252|640|18,072|6.399|0.661|

训练最大单路径试次5,898,073步，评价5,087,892步，均低于22M。所有上述执行统计完整、存活数组和字节均0。观察预算只按逻辑观察扣一次；评价共2449次逻辑观察。记录到的主评价进程工作集最大值：解释8,134,656B、本机5,644,288B，另于数组payload计量，不是16MiB数组配额的一部分。

|控制开销|每路径累计步数|每路径成功分配|解释进程wall s|本机进程wall s|
|---|---:|---:|---:|---:|
|训练288次SELECT|702,308|2,304|48.551|4.119|
|训练288次APPLY（含反馈检查与更新）|1,186,082|2,880|49.462|4.207|
|评价384次SELECT|929,536|3,072|64.737|5.603|

配对试次端到端累计：训练863.823s、评价821.239s；验证器阶段内部wall分别906.090s、4312.972s；只读74.086s。阶段内部含更广的保存、恢复、配额检查和审计，不能与进程wall相加。正常CLI冷恢复进程5.456s，归档核对后的包装计时5.481s，零新观察；原始精确值见[cold-restore-01](../evidence/experience-learning/cold-restore-01/results.json)。

F0所用学习程序IR导出176.763ms、GCC编译链接5983.170ms、exe223194B；复用观察程序129.686ms、6953.050ms、297001B。构建／版本／GCC原始日志与S6记录均保留；早期开发构建日志另作原字节归档，没有补跑构建。这里是预构建产物的配对执行，不代替正常窗口逐次Cargo调用与本机编译的启动成本。

计入已有可测开发、失败、定向和恢复记录后，共5830次程序执行／路径：累计285,717,175步、62,032次分配尝试、62,017次成功分配并全部释放；解释922.990s、本机92.461s进程wall。预期Fault和开发失败都未删除。记录完整的四个定向批次内部wall为65.248／74.515／67.390／83.158s；更多分项、缺失早期外围计时及命令层次见汇总JSON，不能将这些重叠计时再相加作总工程耗时。

每路径每试次22M步，阶段SELECT/观察/APPLY为1M/20M/1M，互不挪用；数组payload16MiB，应用输出64KiB，深度64。进程20秒、阶段40/120/40秒、试次210秒；单链30分钟、训练180分钟、评价90分钟；新证据1GiB，触限保留失败。全部精确值及输入字节／元素上限见冻结配置。观察验证双跑仅扣一次逻辑观察，两条路径资源分别累计。

回合步数／分配次数／进程wall为各次执行之和，回合数组峰值为各次执行峰值的max；各次执行数组峰值之和另列，不能当回合峰值。数组payload与宿主、输入原始缓冲区及进程工作集不是同一口径。显式clone统计为0不能证明没有复制：学习程序显式构造13字段新状态，其读写、分配和计步均保留。

进程wall、内部本机计时、配对回合端到端、验证器阶段内部wall、构建和保存／审计成本分开。回合计时到最终结果JSON写入前，最终写入及外围审计归阶段／链wall；阶段内部wall不包括该Python验证器自身启动和顶层模块导入。本机内部时间含输入和执行，不是纯学习内核。所有可测的开发和失败执行成本保留并汇总；早期尝试没有完整外围计时，标为缺失而非0，不能据此给出完整工程／人工总耗时。不按假设部署次数摊销训练，不作语言速度排名或新架构优势声明。

SELECT和APPLY的完整CCL调用成本另列，既有路径搜索／证明检查包含在观察调用中。Python独立审计与存储未各自隔离计时，阶段wall与进程wall的差额不能称为纯验证内核开销。原始命令中的非零退出包含预期受控Fault，不等于工程检查失败；外层命令和子调用耗时可能重叠，不将其再次相加为独占总耗时。

## 7 回归、证据与关联评审

本次实际主链命令如下（已有批次名拒绝覆盖；复现时使用示例说明中的新名称）：

```powershell
python -X utf8 tools/verify_experience_learning.py --phase directed --run-id directed-04
python -X utf8 tools/verify_experience_learning.py --phase freeze-training --run-id freeze-training-02 --directed-report docs/evidence/experience-learning/directed-04/results.json
python -X utf8 tools/verify_experience_learning.py --phase train --run-id training-01 --freeze docs/evidence/experience-learning/freeze-training-02/freeze-training.json
python -X utf8 tools/verify_experience_learning.py --phase freeze-states --run-id freeze-states-01 --freeze docs/evidence/experience-learning/freeze-training-02/freeze-training.json --training-report docs/evidence/experience-learning/training-01/results.json
python -X utf8 tools/verify_experience_learning.py --phase evaluate --run-id evaluation-01 --freeze docs/evidence/experience-learning/freeze-training-02/freeze-training.json --state-freeze docs/evidence/experience-learning/freeze-states-01/freeze-states.json
python -X utf8 tools/verify_experience_learning.py --phase readonly --run-id readonly-01 --freeze docs/evidence/experience-learning/freeze-training-02/freeze-training.json --state-freeze docs/evidence/experience-learning/freeze-states-01/freeze-states.json
python -X utf8 tools/experience_state.py --chain docs/evidence/experience-learning/training-01/chains/r1-u1 --freeze docs/evidence/experience-learning/freeze-training-02/freeze-training.json --run-id delivery-01
python -X utf8 docs/evidence/experience-learning/report_measurements.py
python -X utf8 tools/traceability.py
python -X utf8 tools/document_check.py
```

实际末行摘要：directed `passed:true, checks:9`；F0／训练／F1各`passed:true, checks:3`；评价`passed:true, checks:4`；只读`passed:true, checks:3`。宿主测试原始stderr为`Ran 13 tests in 0.533s`及`OK`。每个CCL执行的命令、退出／超时、输入、输出、Fault及统计原文均在对应批次；不是只保留通过摘要。只读、冷恢复和指标派生的外层命令输出另存readonly-command-01、cold-restore-01及measurements-command-01。

最终追踪生成输出`rows:900`；文档核验真实输出`passed:true, checks:134, failures:[]`，退出0，命令wall40.867s。原始日志、该次核验JSON和治理脚本源码快照见[review-01](../evidence/experience-learning/review-01/)。指标派生脚本和摘要身份另存measurements-command-01，不更改主判定程序。代码与证据随本次Git提交交付，提交身份以Git历史和远端main核对为准；正文不写自指提交哈希。

发布前暂存核对包含62162份新增证据、122016509B（不含该次核对自身receipt），低于1GiB；无遗漏证据、无二进制上传、无旧产品源码修改或删除。`git diff --cached --check`退出0。该次索引清单检查及原始输出见[publication-review-01](../evidence/experience-learning/publication-review-01/)，其receipt也随交付保留。

本轮不修改Rust编译器／解释器、C运行时／lowerer、locale registry、旧观察程序和S4–S6入口。原Rust每配置76项按未变源码身份沿用，未声称本轮重跑；不重跑无关长基准、性能候选或参与者测验。

旧899项需求身份、完整状态／规范阶段／完整阶段及51230份原始证据逐字节保留，新增独立USR-20261203-37并关联G09/G11、CCL12-0759、CCL13-0871/0872、CCL14-0915/0920。本有限实验不关闭完整P6/P7目标。关联材料：[requirements.csv](../traceability/requirements.csv)、[source-map.json](../traceability/source-map.json)、[matrix-summary.json](../traceability/matrix-summary.json)、[验证目录](../planning/validation-catalog.md)、[风险](../planning/risks-and-research.md)、[document-verification.json](../audit/document-verification.json)及[执行表](../planning/experience-learning-plan-v0.1.md)。

## 8 未完成与保留边界

仅固定分布中的全局策略偏好，不生成新搜索规则，不识别每张隐藏图的最佳策略，不将固定探索当经验选择证据。没有通用跨运行事实记忆、持续认知数据库、现实来源鉴真、递归自改、新架构或现实世界零幻觉结论。没有新增Linux或第二平台验收；旧Windows归档全链、Linux有限复跑及原始记录核对仍分别保留其证据性质。

S4–S6五项范围继续成立：固定副本仅为CCL前端／解释器exe，Python lowerer／C运行时／GCC仍来自工作区或环境；窗口进程创建与初始化分别记录；旧Rust结果按未变身份沿用；Cargo、哈希、复制和按批次保存有成本且不凭空下性能结论；全部成功失败、旧需求和证据保留，D13及长期目标不随本轮升级。

6cc2f69e及此前验收、eager默认、D13 Recommended、原始两份规范及低门槛／母语／高性能并行／GPU／证据认知／持续学习／连续递归自改长期目标均不变。本任务到既定退出条件结束；后续任务另行定义，不自动追加优化、调参或扩展阶段。
