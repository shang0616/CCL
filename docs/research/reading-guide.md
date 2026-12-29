# CCL 第二代研究阅读指南

一次任务先看[当前清单](../planning/current.md)，按[规范](../../SPEC.md)确定约束，再按下表加载所需片段。方向、方案、现象和认知能力分开判断。历史材料内的“下一步”不进入当前队列。

|要解决的问题|先读|需要复核时再读|
|---|---|---|
|目标、规范何时取代旧要求|[需求矩阵](../traceability/requirements.md)|[切换决定](../adr/0015-machine-native.md)与[旧版目录](../history/README.md)|
|能否换一种程序表示|[五条架构路线](machine-native.md#真正不同的执行假说)|[同一干预的对照](machine-native.md#同一次局部干预怎样检验五条路线)与 [M0 勘误](../evidence/m0/review.json)|
|独立重建、新程序与中文记忆|[缩减引导](bootstrap.md#缩减首个镜像)与[运行说明](../../root/使用说明.txt)|[初始镜像](../evidence/root/index.json) · [工具与接续](../evidence/suite/index.json) · [中文流](../evidence/turn/index.json) · [直接落盘](../evidence/direct/index.json)|
|兼容入口和早期反例|[直接构建与接续](bootstrap.md#从单个镜像直接构建和接续)与[默认入口](bootstrap.md#直接运行与接续)|[会话账本](../evidence/cell/index.json) · [原生实测](../evidence/forge/index.json) · [无 Rust 重建](../evidence/seed/index.json) · [跨版本接续](../evidence/seed/resume02.json)|
|改动后哪些结论还能用|[最小预检](../planning/m0.md#先检验同值换源后还能沿用什么)|[同根异证](fidelity.md#同一根集合下的不同修订)、[反馈语义](interactive-feedback.md)、[版本与时序决定](../adr/0017-interactive-feedback.md)、[信息保真决定](../adr/0018-information-fidelity.md)|
|谁提供知识、谁掌握了知识|[分项判据](knowledge.md#分项举证不设单一成长分数)|[机器参考](../reference/catalog.json)、[条目合同](../adr/0016-knowledge.md)、[历史反例](knowledge.md#旧成果能支撑哪些步骤)|
|原代码如何运行、还能否复现|[实现审计](../audit/generation-2.md)|[第一代归档](../history/README.md)、[仅本机的资料](../history/local-assets.md)|

### 按编号取一段

在 PowerShell 中用 `(Get-Content docs/traceability/source-map.json -Raw -Encoding UTF8 | ConvertFrom-Json).locations.N13` 查文件、起止行、批次合同与证据位置。也可把 N13 换成 B27、M0、Q1、I1 或 B28。行号从 1 开始，含末行。B25–B27 共用一份预算和索引，不能重复计成绩。`counterexample` 另列反例。`runtime_probe` 和 `live_core` 分别指向队列原判与后续核心验证。查询只读上次生成的映射，修改后按[检查说明](../../README.md#本地检索与检查)复核。

### 一条技术判断在哪里维护

规范定目标，ADR 留取舍，计划列能推翻候选的条件，主题研究保留跨案例结论。实验方法、失败与复现命令按主题留在过程记录，原始数据保持原路径。完成一轮后只替换当前清单里的决定和下一问。若旧结论仍适用，补证据链接即可。重要反例改变判断时，另记新解释及适用版本，原判保留。
