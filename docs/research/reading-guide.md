# CCL 第二代研究阅读指南

一次任务先看[当前清单](../planning/current.md)，按[规范](../../SPEC.md)确定约束，再按下表加载所需片段。方向、方案、现象和认知能力分开判断。历史材料内的“下一步”不进入当前队列。

|要解决的问题|先读|需要复核时再读|
|---|---|---|
|目标、规范何时取代旧要求|[需求矩阵](../traceability/requirements.md)|[切换决定](../adr/0015-machine-native.md)与[旧版目录](../history/README.md)|
|能否换一种程序表示|[五条架构路线](machine-native.md#真正不同的执行假说)|[同一干预的对照](machine-native.md#同一次局部干预怎样检验五条路线)与 [M0 勘误](../evidence/m0/review.json)|
|初知最少需要哪些先验，如何比较认知架构|[初始能力与竞争假说](knowledge.md#最少需要给初知什么) · [路线](../planning/m0.md#投入如何调整)|[先验来源账](knowledge.md#最小可成长基础的来源账)|
|无标签配对与直觉是否可靠|[背景干预](knowledge.md#配对究竟学到了什么) · [E 的取舍](machine-native.md#连续感知先检验什么)|[交叉意见](../evidence/prism/review.json) · [账本](../evidence/prism/index.json) · [复算](../../tools/prism_audit.py)|
|如何学选测量方法，两个任务怎样共享和撤回结果|[Duet](knowledge.md#同一份回执能支持几个目标) · [操作](../../duet/使用说明.txt)|[证据](../evidence/duet/index.json) · [离线复核](../../tools/duet_audit.py)|
|缺口何时触发新计算，重启后怎样核对回执|[Fetch](bootstrap.md#由计算缺口触发下一次取证) · [操作](../../fetch/使用说明.txt)|[证据](../evidence/fetch/index.json) · [离线核对](../../tools/fetch_audit.py)|
|持续输入、条件分支和撤回是否需要每步重算|[Pivot](bootstrap.md#原生常驻执行与按需重算) · [操作](../../pivot/使用说明.txt)|[证据](../evidence/pivot/index.json) · [离线核对](../../tools/pivot_audit.py)|
|怎样从变动的证据复核每一步并限制答复内容|[Ground](bootstrap.md#核对完整历史并只交付结论) · [操作](../../ground/使用说明.txt)|[证据](../evidence/ground/index.json) · [独立算法复核](../../tools/ground_audit.py)|
|哪些状态可以交付，少看会遗漏什么|[Shutter](bootstrap.md#由-ccl-决定可交付的观察) · [操作](../../shutter/使用说明.txt)|[证据](../evidence/shutter/index.json) · [离线核查](../../tools/shutter_audit.py)|
|整件重建、有限验译与主动选择区分性输入|[PairStep](fidelity.md#更新正确能否保证观察正确) · [操作](../../pairstep/使用说明.txt)|[证据](../evidence/pairstep/index.json) · [离线核查](../../tools/pairstep_audit.py)|
|谁决定待办，怎样识别一致错报|[Custody](bootstrap.md#只读准入与源程序复算) · [操作](../../custody/使用说明.txt)|[证据](../evidence/custody/index.json) · [离线核查](../../tools/custody_audit.py)|
|批内编译、复用、错件与回执|[BatchLink](bootstrap.md#由-ccl-生成并复核一批试改) · [操作](../../batchlink/使用说明.txt)|[证据](../evidence/batchlink/index.json) · [离线核查](../../tools/batchlink_audit.py)|
|改名、产物相同与后续修改|[Rebind](fidelity.md#同一产物能否支持同一次修改) · [操作](../../rebind/使用说明.txt)|[证据](../evidence/rebind/index.json) · [离线核查](../../tools/rebind_audit.py)|
|晚到材料、同根转载、摘要漏检|[Crosscheck](fidelity.md#晚到材料能否改变旧判断) · [操作](../../crosscheck/使用说明.txt)|[证据](../evidence/crosscheck/index.json) · [离线核查](../../tools/crosscheck_audit.py)|
|历史压缩、撤回模拟、晚到回执|[Footprint](fidelity.md#哪些历史足以复查) · [操作](../../footprint/使用说明.txt)|[证据](../evidence/footprint/index.json) · [离线核查](../../tools/footprint_audit.py)|
|首个差异、主动核对、历史记录粒度|[FirstCut](bootstrap.md#按差异选择下一次检查) · [操作](../../firstcut/使用说明.txt)|[原始回执与费用](../evidence/firstcut/index.json) · [重建与反例](../../tools/firstcut_audit.py)|
|有限复查、共同错误、跨任务复用|[Triage](bootstrap.md#按实际依赖选择复查) · [操作](../../triage/使用说明.txt)|[构建](../evidence/triage/v03/result.json) · [证据](../evidence/triage/v04/result.json) · [核查](../../tools/triage_audit.py)|
|局部变更、编译范围与共同错误|[Splice](bootstrap.md#父代与局部变更) · [运行](../../splice/使用说明.txt)|[父代干预](../evidence/splice/v06/result.json) · [独立副本复查](../evidence/splice/v07/result.json) · [核查](../../tools/splice_audit.py)|
|无回执、编译许可、源与产物身份|[Latch](bootstrap.md#无回执时核准编译输入) · [运行](../../latch/使用说明.txt)|[断流](../evidence/latch/v04/result.json) · [共同错误](../evidence/latch/v02/result.json) · [核查](../../tools/latch_audit.py)|
|旧证明替换、重新取证、恢复编译输入|[ProofPath](bootstrap.md#旧证明与新许可) · [运行](../../proofpath/使用说明.txt)|[总账](../evidence/proofpath/index.json) · [无回执](../evidence/proofpath/v10/result.json) · [独立核查](../../tools/proofpath_audit.py)|
|未结任务、局部撤证、同值异证|[Weave](bootstrap.md#未结任务与实际依据) · [运行](../../weave/使用说明.txt)|[调度对照](../evidence/weave/v01/result.json) · [两条路径](../evidence/weave/v05/result.json) · [独立重建](../../tools/weave_audit.py)|
|自动交接、独立许可与分支恢复|[Stride](bootstrap.md#固定管道与独立许可) · [运行](../../stride/使用说明.txt)|[中断与换账](../evidence/stride/v05/result.json) · [单项干预](../evidence/stride/v07/result.json) · [离线核查](../../tools/stride_audit.py)|
|未结观察、重复计费、同号异值|[Tally](bootstrap.md#中断后的请求与余额) · [运行](../../tally/使用说明.txt)|[误核准](../evidence/tally/v03/result.json) · [修订](../evidence/tally/v05/result.json) · [冷恢复](../evidence/tally/v06/result.json)|
|连续任务、回执错接与中断|[Pulse](bootstrap.md#连续任务与按需取证) · [操作](../../pulse/使用说明.txt)|[逐步对照](../evidence/pulse/v02/result.json) · [请求与回执](../evidence/pulse/v05/result.json) · [分块构建与恢复](../evidence/pulse/v06/result.json)|
|单次构建下一代、核对及跨代接续|[Station](bootstrap.md#由-ccl-组装并核对下一代) · [实际操作](../../station/使用说明.txt)|[人工换代和错配](../evidence/station/v03/result.json) · [权限与反例](../evidence/station/v04/result.json) · [冷启动](../evidence/station/v05/result.json)|
|独立重建、新程序与中文记忆|[缩减引导](bootstrap.md#缩减首个镜像)与[运行说明](../../root/使用说明.txt)|[初始镜像](../evidence/root/index.json) · [工具与接续](../evidence/suite/index.json) · [中文流](../evidence/turn/index.json) · [直接落盘](../evidence/direct/index.json)|
|多模块编译、只读复编与两域恢复|[Bind](bootstrap.md#多模块编译与两域恢复) · [运行与许可](../../bindkit/使用说明.txt)|[越权反例](../evidence/bindkit/v03/result.json) · [恢复与接续](../evidence/bindkit/v05/result.json) · [冷启动](../evidence/bindkit/v06/result.json)|
|编译器改动如何换代|[旧编译器构建新版](bootstrap.md#旧编译器能否构建改过的编译器) · [换代操作](../../root/换代.txt)|[新旧错配与 47 项对照](../evidence/root/v02/result.json) · [实际改动](../../root/reuse.cclng)|
|恢复时能查出什么|[静态快照比对](bootstrap.md#恢复时能否沿用一整套结果) · [四行结果](../../witness/使用说明.txt)|[28 对记录](../evidence/witness/v03/result.json)中的 `truncated`、`extra`、`bothold` · [试验失败](../evidence/witness/index.json)|
|兼容入口和早期反例|[直接构建与接续](bootstrap.md#从单个镜像直接构建和接续)与[默认入口](bootstrap.md#直接运行与接续)|[会话账本](../evidence/cell/index.json) · [原生实测](../evidence/forge/index.json) · [无 Rust 重建](../evidence/seed/index.json) · [跨版本接续](../evidence/seed/resume02.json)|
|改动后哪些结论还能用|[最小预检](../planning/m0.md#先检验同值换源后还能沿用什么)|[同根异证](fidelity.md#同一根集合下的不同修订)、[反馈语义](interactive-feedback.md)、[版本与时序决定](../adr/0017-interactive-feedback.md)、[信息保真决定](../adr/0018-information-fidelity.md)|
|谁提供知识、谁掌握了知识|[分项判据](knowledge.md#分项举证不设单一成长分数)|[机器参考](../reference/catalog.json)、[条目合同](../adr/0016-knowledge.md)、[历史反例](knowledge.md#旧成果能支撑哪些步骤)|
|原代码如何运行、还能否复现|[实现审计](../audit/generation-2.md)|[第一代归档](../history/README.md)、[仅本机的资料](../history/local-assets.md)|

### 按编号取一段

在 PowerShell 中用 `(Get-Content docs/traceability/source-map.json -Raw -Encoding UTF8 | ConvertFrom-Json).locations.N13` 查文件、起止行、批次合同与证据位置。也可把 N13 换成 B27、M0、Q1、I1 或 B28。行号从 1 开始，含末行。B25–B27 共用一份预算和索引，不能重复计成绩。`counterexample` 另列反例。在 N13 下查 `bootstrap_root` 看两代重建与换代，查 `standalone_core` 看文件编译和接续，查 `recovery_observer` 看恢复比对，查 `seed_core` 看 C++ 兼容入口。查询只读上次生成的映射，修改后按[检查说明](../../README.md#本地检索与检查)复核。

### 一条技术判断在哪里维护

规范定目标，ADR 留取舍，计划列能推翻候选的条件，主题研究保留跨案例结论。实验方法、失败与复现命令按主题留在过程记录，原始数据保持原路径。完成一轮后只替换当前清单里的决定和下一问。若旧结论仍适用，补证据链接即可。重要反例改变判断时，另记新解释及适用版本，原判保留。
