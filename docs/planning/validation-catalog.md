# CCL 验证项与证据要求

修订 v0.14，2026-12-04。本文件是需求矩阵引用的验证目录，下面长期范围不因S0或局部实验而全部通过。当前独立经验/主动观察/证据样机及绑定输入/文件/健壮性/native/真实试点证据见末节；历史结果单列，每条需求按具体条款验收。

| 编号 | 验证范围 | 必须提供的证据 | 阶段 |
|---|---|---|---|
| V-GOV | 目标、约束、阶段及设计治理 | 原规范哈希、逐条来源、未完成清单、决策理由/替代/成本、阶段评审；目标更改必须有明确记录 | 全程 |
| V-INPUT | 有限宿主绑定整数输入 | 同内容双路径输出/code/span/trace/独立数据行/八项资源统计及释放事件；字节/元素/预算上限、重复读取和无部分数组；原始输入/日志 | 本次S0有限扩展；不是完整文件IO |
| V-EVIDENCE | 有限关系世界证据与更新实验 | 四状态、版本化基础依据、候选检查、真实/伪环、撤销/替代/冲突；正确全量重算独立参照；冻结后保留集、双路径/Fault/成本原始记录 | 独立应用实验；不是完整P6或持久记忆 |
| V-ACTIVE | 有限预算内主动观察与证据控制 | CCL选点、公开历史隔离、历史终止优先级、连续证据ID、900/Fault/未知区分、分别累计与峰值max、单次观察扣费、冻结产物、同预算/节点置换/独立评价 | 独立应用实验；固定策略不计学习，不提前验收P6/P7 |
| V-LEARN | 有限跨回合经验更新及策略选择 | 实际已选策略反馈、CCL奖励/更新、330范围/关系、四类失败、单写者/单pending/唯一提交/恢复、两次冻结、选择启动分母、初始/关闭更新检查与三状态三固定对照 | 独立应用实验；不等于完整持续学习/记忆/递归自改 |
| V-LEX | Unicode、语言包、词法 | UTF-8/非法字节、NFC 冲突、形似/混合字符、控制字符、换行/缩进/EOF 的输入与位置；版本固定 | P1/P2 |
| V-PARSE | 语法与恢复 | EBNF 正例/拒绝例/边界例；优先级与结合性树；错误后继续定位；随机输入不崩溃 | P1/P2 |
| V-LOCALE | 多语言等价及编辑工具 | 同一含义中英正负例的 TokenKind、绑定规范化 AST、IR、类型结果、输出和效果相同；原文位置正确；格式转换/重命名保留字符串与注释 | P1 小范围/P2 完整 |
| V-TYPE | 推导、数值、泛型、错误和效果 | 每条规则正负例；明确宽度/转换/溢出/除零/NaN/±0；泛型约束诊断；缺权限效果拒绝；禁止未初始化读取 | P1–P4 |
| V-MEM | 所有权、借用、资源释放及布局 | 移动后使用/别名/逃逸拒绝；分支循环合流；提前返回/Fault/取消释放；泄漏/越界检查；FFI 和设备资源边界 | P1 子集/P4–P5 |
| V-IR | IR、序列化及优化语义 | schema 往返；坏类型/支配/资源/效果/未知版本的拒绝语料；中英 canonical 等价；逐 pass 前后解释结果/效果一致 | P1/P3 |
| V-EXEC | 实际执行与诊断 | 可复现构建上的非平凡程序、已知预期、负例错误码/位置、栈信息、超时/内存/指令预算；真执行日志 | P1 起 |
| V-STD | 数据结构、文件/流及标准库 | 空/大数据、编码错误、流分块边界；批量结果与标量基线一致；真实分配/复制次数；行列视图访问及资源释放 | P1 小数组/P3–P5 |
| V-PAR | 并行/异步/同步 | 多核真机；1/2/N worker 结果；通道背压、锁和原子 litmus、race 检查；错误选择/取消/超时；严格归约与快速模式分开 | P4 |
| V-GPU | kernel/张量/设备插件 | 真机驱动/SDK；CPU 参考结果；异步事件与释放；不同规模、传输及端到端计时；不支持设备/特性错误 | P5 |
| V-ABI | C/C++、Python、产物和调试 | C 调入调出、布局/对齐、所有权、错误/异常边界；Python 数组交换和回收；可执行/静态/动态库真实加载；调试位置 | P3/P5 |
| V-BUILD | 工具链、依赖、包/模块、跨平台 | 锁文件、许可证、供应链记录；干净环境构建与版本；模块循环/重名规则；两个平台实跑和可重现产物，限制不伪装成通过 | P1 起 |
| V-PERF | 性能与自动选择成本 | 固定硬件/OS/编译器/优化、输入与哈希、正确性、至少 5 次预热和 20 次测量的起始协议；保存原始样本、中位数/IQR、失败与退化 | P1 框架/P3 起比较 |
| V-UX | 易学性、诊断与开发体验 | 中文/英文任务相同；新手参与、提示数/完成率/调试时间；问题反馈回流；无实际试验不能声称易学目标通过 | P0/P1 及后续 |
| V-COG | 认知类型、证据、知识质量 | 来源/方法/条件保留；伪证据、依赖来源、矛盾、错误晋升、过期的对抗用例；按领域校验；不能只测模型语言评分 | P6 |
| V-STATE | 持久状态、快慢循环、记忆 | 事务/幂等/重放、快照导出/恢复、schema 迁移、崩溃恢复；冲突不覆盖来源；检索不自动升级事实 | P6 |
| V-SELF | 调度与自主改进 | 固定预算、独立保留集、基线/消融、不同种子重复、跨任务迁移和旧能力退化；L0–L5 分开记录；失败结果可复现 | P7 研究 |
| V-SEC | 权限、隔离、供应链及恢复 | 文件/网络越权攻击、prompt 注入、耗尽预算、评价器/恢复根篡改、更新中断；OS 强制与语言检查各自实测 | P1 子集/P7 完整 |
| V-HW | 自举、局部可塑性、专用硬件 | 自举前后产物/功能对照；先软件 profiling，再比较功耗/成本/延迟/吞吐；无收益也保留结论 | P8 研究 |
| V-FILE | D13文件名/后缀与D02 locale/编辑器 | 有限生态冲突证据、输入种类、首行/项目/CLI优先级、Unicode路径、IR/schema分离、错误诊断、配置/锁及迁移；候选模型与真实集成分别记录 | P0检查/P1接入/P2完整工具 |
| V-ROB | 编译器结构及宿主栈边界 | 独立进程长左链/嵌套、语义独立入口、IR/配置坏输入、调用/执行预算；保留崩溃及修复前后输出；同时检查后续阶段和清理 | 本轮P1；持续 |
| V-NATIVE | 有限自动Core IR生成 | 真实源码经IR再自动lowering、生成C/产物哈希、严格差分/Fault/清理、能力拒绝及构建/内存成本；手工/有限/正式后端分开 | 原规范P3探针；本轮P2 |

## 基准执行约定

5 次预热/20 次测量只是 P0 起始协议，需用稳定性试验决定是否增加或改用固定测量时长；不能选择最有利轮次。基准输入种子和预期值固定，测量实现必须防止死代码被优化删除。能效若无可信仪表标为未测，不从时间猜测功耗。

C++/Rust 采用相同算法、数据表示、精度与合理优化；另报各语言惯用优化版本，不偷偷使用不同工作量。Python 同时列纯解释实现及适用的成熟库。GPU 比较同一设备并计传输。编译、启动、稳态和端到端分开，线程数及笔记本电源/温度环境记录。

比较配置必须同时写明数值宽度/精度、溢出和边界检查、浮点收缩/重排、归约次序及错误行为。不同配置分组报告；不能拿关闭检查或放宽误差的实现证明严格语义版本领先。S0 只有 strict-s0-v1：checked I64、binary64严格基础算术、索引检查、输入顺序归约。手写 native 仅作正确性/工程成本探针，分配与跨调用清理的 native lowering 尚未验证。

## 覆盖如何落地

矩阵每一行有来源行号、阶段、拟定模块及 V 编号。正式实施时以需求 ID 命名或标记用例，记录 `test_id → requirement_id → commit/toolchain → result/log`。一个用例可覆盖多条需求，但每条已实现能力至少有一条实际执行证据；人工设计评审也注明参与者/时间/结论，不能填成自动测试。理论开放项允许阶段性实验失败，不以删除该项作为通过条件。

## 首个S0交付检查（历史）

| 验证项目 | 实际执行 | 证据 | 尚未覆盖 |
|---|---|---|---|
| V-LEX/PARSE/TYPE | 类型/词法/缩进/范围、NFC、显式转换拒绝、固定坏输入语料 | [tests/s0.rs](../../tests/s0.rs)及[测试日志](../evidence/s0/logs/test-debug.stdout.log) | 完整Unicode安全profile、错误恢复、多行及全部类型 |
| V-LOCALE | 9组正例中英canonical IR、输出及负例错误身份/位置 | [执行核验](../evidence/s0/verification.json) | 完整CST/格式转换/LSP及新语言包生态 |
| V-MEM/EXEC | 默认读、mut/take、分支/循环移动、重赋值、Fault/深度/步数/输出失败清理 | 同上、fail-allocation与quota日志 | 真实文件/锁/设备、共享并发、宿主致命OOM恢复 |
| V-IR | JSON往返、未知版本/op/类型/参数损坏、支配检查、真实导出 | export-ir/verify-ir日志，IR集成测试 | 独立完整拥有权证明、优化等价、外部IR执行 |
| V-PERF | 3任务×3规模×5预热+20测量；结果校验 | [benchmark.json](../evidence/s0/benchmark.json) | 仅CLI端到端、无原生语言排名、无温度/电源控制 |
| 有限native | 手写checked LLVM加法、C数组map/filter/reduce、严格F64、编译/链接/反汇编 | [native-probe.json](../evidence/s0/native-probe.json) | 不是CCL生成；不是全LLVM/MLIR/GPU工程 |
| V-UX/COG/STATE/SELF/HW | 无实际用户、认知、持续学习、自改及新硬件实验 | 矩阵保留未验证 | 不把可运行样例、普通heap或失败实验记录当成目标达成 |

原规范 P7 可以以明确失败结果结束一次工程实验；对应“自改带来可重复收益”的能力目标仍未验证。CSV 的 experiment_status 与 goal_validation_status 分开表达。

## 首次D13候选检查（历史）

`python tools/verify_file_policy.py`实际执行56项候选检查、3项实际输出/IR等价断言及19次S0 CLI观察；[policy-probe.json](../evidence/d13/policy-probe.json)将9项当前生产差距单独标记。候选规则通过不等于生产规则满足；不以源码在ccir后缀下能运行当兼容成功。语言/运行时Rust源码未改变，既有S0证据通过代码哈希复核沿用，本轮未声称重跑全套S0。

`python tools/audit_file_extensions.py`只读有限公共目录/选定插件清单和本机Windows关联，[快照](../evidence/d13/ecosystem-snapshot.json)保留无命中、已有冲突和401缺口。真实编辑器/Oniguruma/LSP、完整形似/跨文件系统、项目配置和锁生成尚未验收；所有范围门见[d13-acceptance.json](d13-acceptance.json)。保留D13为Recommended，globally_unique=null。

## 当前S0增量检查

|范围|真实结果|证据|未完成/限制|
|---|---|---|---|
|V-FILE|9项生产集成测试，31条当前命令/17断言；新中英样例、输出IR/互斥输入/Unicode脚本；Debug/Release都跑|[verification.json](../evidence/s1/verification.json)、[files.rs](../../tests/files.rs)|完整AST/多文件Unicode/编辑器/其他OS及锁/包管理未完成；D13未Accepted|
|V-ROB|旧4次栈溢出保留；两构建各17例独立进程通过，语义入口额外检验|[修复前](../evidence/s1/robustness-before/results.json)、[Debug](../evidence/s1/robustness-after-debug/results.json)、[Release](../evidence/s1/robustness-after-release/results.json)|表达式/调用暂有限额；不是所有恶意IR成本或宿主失败证明|
|S0与增量回归|原49 + 文件9 + 深度4 + 实际困难诊断3 = 65项，各构建通过；研究工具3项Python回归|verification内test日志；[研究工具测试](../../tests/test_study_criteria.py)|200固定坏输入仍非覆盖引导fuzzer；完整IR拥有权未实现|
|V-NATIVE/PERF|自动IR子集18差分、28跨路径数值/错误检查、36配置720测量；第一构建失败保留|[性能报告](../reports/s1-performance.md)、native/下各批次原始记录|不是完整后端；预算/观测profile不同，不合并排名，FP只有正确性检查|
|V-UX|1名真实中文初学者，27次运行8次诊断；T4误判纠正、T7未完成，有强帮助|[体验报告](../reports/s1-learnability.md)、[实际记录](../evidence/s1/learnability/results.json)|经过时间不等于纯操作时间；诊断/工具修复尚未真实复测；目标未验证|
|V-COG/STATE/SELF/HW|保留全部目标/阶段，本轮没有相应产品能力实现|矩阵D09/P6及后续阶段|语言开发中的Agent操作不是CCL自改机制实现|

`tools/verify_s1.py`是S1历史记录器，现已冻结保护，当前使用tools/verify_s2.py；历史S0/D13工具拒绝覆盖已存证据。原S0源码从已验证Git对象另存快照，当前源码用新manifest对齐，不能拿旧测试哈希证明新代码。


## S2 收敛增量（语言仍 S0）

|范围|实际实现/测试|原始证据|未完成边界|
|---|---|---|---|
|V-ROB/IR|不可覆盖run-id/显式目录；Debug/Release各19例，Text字段219列、通用JSON库守卫128列单独标记；超时kill单独验证|[总验证](../evidence/s2/verification/final-04/report.json)、s2/robustness各批次|旧deep-ir不是递归解析证明；64当前实现边界非长期上限|
|V-NATIVE/MEM/EXEC|42程序、329步数边界、65配额/失败注入，输出/code/span/trace/八项统计/事件顺序一致；中英函数另6例|[函数差分](../evidence/s2/native/functions-final-01/results.json)、总验证|部分类型/格式化/大函数拒绝；不是正式后端或外部IR执行|
|V-PERF|一个MFR位置写入候选；2规模×2策略×2观测，5预热/20样本；插桩计数与未插桩内核分开，eager默认保留|[负结果](../reports/s2-performance.md)、baseline和A/B全日志|cold没有性能收益；未归因全部开销，无语言排名|
|V-UX|正常窗口与记录器分开；六步示例/错误定位，15项Python含旧3项研究器回归；隐藏窗口按钮/线程/高亮检查|总验证、[入门](../guides/getting-started-zh-v1.md)|新的人类测试0，学习目标仍未验证|
|V-GOV/FILE/BUILD|保留884旧ID及1274份历史证据，原规范哈希、D13推荐和未完成门；既有65项Rust测试各配置执行|矩阵、文档核验、总验证|第二平台、完整Unicode/生态仍待依赖，Agent开发不计CCL认知或自改|


## S3 单项位置策略分析（无产品代码变更）

|范围|实际证据|结论边界|
|---|---|---|
|V-PERF/NATIVE|普通/DWARF .text相等；COFF指令区重命名前后相等，7个辅助函数相同；真实GCC汇编/CFG/位置站点|native v2生产代码和eager默认不变，源级次数不当耗时|
|V-PERF|单次50Hz、64调用50Hz、10Hz与timer-only校准，原始退出/暂停/API失败/PC地址均保留|wall-IP不是ETW/PMU；50Hz反向加速也保留，采样不替代无采样基准|
|V-EXEC/MEM|24项Python含9项分析/监督回归；Fault code/span/trace/八项统计及清理，外部超时和重名拒绝|外部kill不是受控Fault，不承诺被终止后析构；旧Rust65项按哈希绑定沿用，未称重跑|
|V-GOV|890旧ID/9136旧证据与原规范保留，新增USR28；真实测量/未知因果分开|D13未Accepted、易学性无新真人复测，Agent分析不是CCL自改|

[报告与命令](../reports/s3-span-analysis.md)、[验证](../evidence/s3/verification/final-02/results.json)、[方法成本](../adr/0006-span-assembly-sampling-v1.md)。


## S4 S3收尾与统一入口

|范围|实际验证|证据与限制|
|---|---|---|
|V-ROB/GOV|首次ResumeThread正常、API错误5注入、异常挂起计数2，3项定向通过|[启动修复](../evidence/s4/startup-fix-01/results.json)；没有长基准重跑，历史记录不追溯补造|
|V-NATIVE/EXEC/MEM|同一编辑框实际解释/本机构建运行、编辑生效、跨调用Fault位置/清理、具体拒绝且无fallback；84个C产物字节一致|[10项集成+原6窗口+2拒绝及GUI](../evidence/s4/integration-01/results.json)、[关联核验](../evidence/s4/verification/final-01/results.json)|
|V-UX/FILE|执行方式明确显示，前端/子集/配置/工具错误分开，复用旧05/06示例|无参与者新测验，无真人复测；D13仍Recommended，未接受完整生态/Unicode/第二平台|
|V-PERF/GOV|S3收紧为wall-PC落点描述，cold未采纳，未决原因保留|不当CPU周期占比/唯一因果，无自动PMU/布局/计步任务；全部891旧ID及19584旧证据保留|


## S5 对S4入口的评审与修复

|范围|实际验证|证据与限制|
|---|---|---|
|V-EXEC/NATIVE/MEM|只读/修改/消费/拥有返回、求值顺序、跨调用Fault；输出、code/span/trace、八项统计及清理事件一致|[修复后32项测试及隐藏窗口](../evidence/s5/repaired-02/results.json)，14项新评审+18项既有回归；不是完整本机验收|
|V-UX/LOCALE|本机拒绝→解释成功及Fault→工具错误清旧标记；另存为使旧结果失效；函数身份显示；中英前端错误及源码/Tk定位；错误响应保留退出状态/原始详情|修改前失败、详情遗漏失败及源版本保留，[评审报告](../reports/s5-entry-review.md)区分产品缺陷与无效Text注解测试；无真人测验/复测|
|V-GOV/BUILD|保留894旧ID及19819份已发布证据；Rust/示例/native lowerer/runtime和依赖身份未变；当前编译器按既有哈希绑定|旧Rust结果沿用，未宣称重跑；S6仅建议入口构建版本一致性，当前代码无版本保障新增能力|
|V-PERF/FILE|eager默认、全部检查、cold未采纳及D13 Recommended不变|没有性能实验、长基准或第二平台/完整Unicode验收；工程修复不关闭长期目标|


## S6 入口构建版本一致性

|范围|实际验证|证据与限制|
|---|---|---|
|V-BUILD/GOV|真实Cargo首次/增量/修改；旧产物存在时编译/锁失败均拒绝启动；构建中输入变化、Git dirty、重名及副本校验|[8项隔离构建+32项入口回归](../evidence/s6/final-05/results.json)，失败输入/日志均保留；不是自研缓存或完整可重复构建证明|
|V-EXEC/NATIVE|真实正常PowerShell从外部目录完成Cargo→副本→隐藏窗口；现有函数/数组编辑、解释/本机/拒绝/定位|[构建记录](../evidence/s6/final-05/production-entry/receipt.json)、[窗口验证](../evidence/s6/final-05/production-entry/window-ready.json)；普通进程创建与构造成功分开|
|V-GOV/UX/FILE|原895条ID及21843份已发布证据、原规范、eager和D13推荐保持；无真人或性能实验|[交付](../reports/s6-delivery.md)、[执行表](s6-plan-v2.md)；新增依赖输入覆盖/独立安装/第二平台和长期目标仍未验收|


## 独立宿主绑定整数输入

[最终批次](../evidence/bound-input/final-01/results.json)实际执行Rust76项×debug/release（65既有+11新增），Python54项（40既有入口/构建+14输入/窗口），另有74组输入/步数边界对照、84项旧C生成字节不变及固定exe的命令行/隐藏窗口贯通。V-INPUT覆盖可手算正负/重复/阈值边界、BOM/CRLF/Unicode空格路径、I64边界、空/非法UTF-8/格式/范围、输入字节/元素上限、配额/分配注入、顺序求和溢出、重复读取及Fault清理。

数据文件行号与源码span/调用链分别核对；窗口只标源码调用。Rust/C两次读取快照稳定的运行时单元探针单列，其中C驱动为手写单元测试，不把它称为完整编译链。生产统计程序的C来自编译器Core IR自动生成。旧S4–S6证据绑定当时源码快照，历史结论不改写；当前源码用本轮实际测试绑定。全部失败及夹具命名冲突诊断保留。没有新人测验、性能实验或目标升级，D13仍Recommended。


## 独立证据推导与全量失效重算微型样机

[设计v0.1](../cognition/evidence-mini-v0.1.md)先记录明确关系/协议/错误规则；[冻结](../evidence/evidence-mini/freeze-01/freeze.json)后首次生成32保留输入。最终134组实际双路径对照含60定向、32保留、30资源、4输入Fault和8成本样本；另12项独立评价器/展示测试、原固定入口/隐藏窗口/双语规范IR检查。原始输入、IR/C、运行输出与来源见[最终结果](../evidence/evidence-mini/final-01/results.json)。

503查询与每查询全量闭包重算参照一致，327有支持查询正确完成，176未知/83冲突均按给定证据规则处理；220无效候选（含69陈旧引用）正常拒绝，另88有效候选接受。全答未知、旧状态版本或当前状态配旧依据都有评价器负例。31预期Fault单列，不计为未知；code/span/trace/输入位置/八项统计及释放顺序一致，存活payload为0。

当前完整目标/原阶段状态不变；P6持久状态仍未实现。本轮是现有CCL用户程序实验，不是新增认知内建/类型/IR。旧Rust/运行时/原入口源字节与40f8052一致，76项×两配置按旧实测身份沿用，未重跑不相关大实验。成本配对只给逻辑计步、数组和实际时间原值，分清Rust CLI、预构建exe、内部输入/执行与完整S6入口；不证明额外优势、现实零幻觉、易学性或自主学习。

## 独立预算内主动观察与证据核验控制闭环

[启动稿v0.3.1](../cognition/active-observation-task-v0.3.1.md)合并三项澄清，[设计v0.1](../cognition/active-observation-design-v0.1.md)先定应用规则；[定向](../evidence/active-observation/directed-01/results.json)含17项宿主测试、56协议双路径、66完整回合及10项受控Fault。900/15验证历史终止优先级、未来不能补证过去；900/16验证跨反馈连续ID；逐路径累计/峰值max及双跑只扣一次观察由夹具和真实独立账本审计覆盖。真实Fault的code/span/trace、八项统计与清理顺序一致；错误环境和遗漏边审计另列，不冒充未知或CCL鉴真。

[68来源及实际产物冻结](../evidence/active-observation/freeze-01/freeze.json)后首次生成8基础世界、16任务、32世界—目标—预算单元，256逻辑回合。每路径各1500次实际执行，共1244次逻辑观察；113有效证明、143未知（预算63/前沿80），无据肯定及主批次协议/环境/运行失败均0；预算N的72真实可达回合全部证明。节点置换/随机重复/两路径不增加世界数。独立评价每步重算公开闭包、核对策略和证据，另审计隐藏图完整性、置换映射与分别资源求和/max。完整结果见[保留批次](../evidence/active-observation/final-01/results.json)、[同预算对照](../evidence/active-observation/final-01/strategy-comparison.json)和[测量原值汇总](../evidence/active-observation/final-01/measurement-summary.json)。

DFS和LCG在本分布均未超过BFS，不扩大调参；正常S6命令行4次调用/构建、双路径示例与单步显式入口见[真实贯通](../evidence/active-observation/normal-entry-01/results.json)。旧Rust测试按未变源/二进制身份沿用，未计本轮重跑；原BFS/检查/四状态复用不重计。工程完成不升级为学习/持久记忆/增量失效/架构优势或长期目标，D13 Recommended及全部旧状态保留。[报告](../reports/active-observation-v0.1-delivery.md)分开工程与研究结论。

## 独立跨回合经验更新与既有策略选择

[任务书v0.2.1](../cognition/experience-learning-task-v0.2.1.md)先合并330范围／关系、F0/F1及SELECT启动分母；[最终定向](../evidence/experience-learning/directed-04/results.json)实际13项宿主测试、71组协议双路径、双语canonical IR/check-ir、真实观察与更新失败、同字节重放／唯一提交、发布前后恢复、六项资源Fault及SELECT失败零观察。开发失败、夹具错误、Fault审计适配失败和被替代F0均原样保留。

[F0-02](../evidence/experience-learning/freeze-training-02/freeze-training.json)固定86项来源／规则／预算、144个基础训练任务及实际产物；[训练](../evidence/experience-learning/training-01/results.json)3重复×启用／关闭×48=288全部启动、完成且唯一提交。[F1](../evidence/experience-learning/freeze-states-01/freeze-states.json)固定六份S48及完整提交链后才首次生成8个保留基础图。CCL计算选择、反馈检查、奖励和更新；宿主只协调／保存／恢复／提交；分离规则评价器不参与生产选择。

[保留评价](../evidence/experience-learning/evaluation-01/results.json)768计划、启动及完成，失败／缺失0；545有效证明、223正常未知（预算55／前沿168），无据肯定0。三状态实测LCG/LCG/BFS，2/3相对初始选择变化；384组与所选固定策略观察轨迹及适用逻辑统计一致。固定BFS/DFS/LCG为88/90/93个证明／128；训练后93/93/88，三状态等权平均比BFS高2.604个百分点，仅本8图上的描述性差异，不超过所选固定LCG或证明普遍收益。

[只读36检查](../evidence/experience-learning/readonly-01/results.json)覆盖9份初始／关闭／训练状态，不冒充新增完整评价；[新进程冷恢复](../evidence/experience-learning/cold-restore-01/results.json)真实双路径VALIDATE/SELECT后版本48、LCG、零观察／更新。主数据完成后的[只读汇总](../evidence/experience-learning/measurement-summary.json)逐条核对128置换与768个目标／预算／种子／纯状态输入，不新增回合或改判定标准。两路径累计／峰值max分开，原始失败成本和测量缺项保留，不做语言排名。

旧899项条文身份／完整状态和阶段、51230份历史证据、原规范、eager、D13及S4–S6范围均保留；旧Rust每配置76项按未变源沿用，未重跑。此次有限偏好状态不关闭完整P6持久认知、持续学习、P7/P8递归自改或硬件目标；没有第二平台／外部盲审／参与者验收。[交付报告](../reports/experience-learning-v0.1-delivery.md)分别报告工程、选择变化和有限收益，并列出成本与未完成范围。


## 跨回合经验样机局部恢复修复 v0.1.1

评审基线3a0e0a19。新[ADR0010](../adr/0010-experience-recovery-bindings-v1.md)及[修复冻结](../evidence/experience-recovery/freeze-final-02/freeze.json)保留89项当前来源与真实产物身份；原F0/F1、288训练及768评价仍属原版本，不重新执行或迁移。[最终回归](../evidence/experience-recovery/final-02/results.json)37检查通过，48次真实CCL执行及正确CLI另4次执行；发布前后恢复只提交一次、原deadline与逐路径剩余步数不重置，第四次尝试被拒绝。

16个对真实记录副本的受控篡改在CCL执行前拒绝，包括内部合法的外来父状态和错误反馈，分离来源审计也拒绝。7个真实CLI进程覆盖正确恢复、链内学习器/观察器身份、错误F0及F0产物身份和旧F0/新源码混用；六拒绝均零CCL执行。原13宿主测试和新增9来源替身单元均实跑；替身、复制日志、受控过期/缺成本与真实执行明确分列，不计新观察或新未见评价。

原86项主实验来源与3a0e0a19 Git对象及原inputs逐字节核对，当前修复源码另与新冻结核对，不放宽旧摘要检查。原900条完整状态/阶段与113395份历史证据保留；新增USR-20261203-38。本次不是完整数据库/掉电安全/第二平台/新学习或收益验收，无新参与者，D13及长期目标不变。详细命令、输出与未完成边界见[修复报告](../reports/experience-recovery-v0.1.1.md)。

## 实际观察归属恢复补丁 v0.1.2

LR-04沿用USR-20261203-38及LR-01–03，设计见[ADR0011](../adr/0011-experience-observation-attribution-v1.md)。实际观察策略必须对应SELECT，回合必须对应父状态的R/U/下一q；投影和APPLY前均拒绝错配。独立绑定另行检查，assess最终要求settlement_facts通过。新[冻结](../evidence/experience-attribution/freeze-final-01/freeze.json)与[17项定向结果](../evidence/experience-attribution/final-01/results.json)对应91项当前源码；14相关单元实际通过。30次真实CCL执行分为24次夹具准备和6次正常重放；受控反馈、副本、真实观察及零APPLY拒绝分列，[补丁报告](../reports/experience-recovery-v0.1.2.md)包含命令和原始输出。原37项及288/768不重跑，按原版本冻结/inputs/Git核对；旧证据和901项身份、完整阶段不升级。
