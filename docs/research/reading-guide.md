# CCL 第二代研究阅读指南

一次任务先看[当前清单](../planning/current.md)，按[规范](../../SPEC.md)确定约束，再按下表加载所需片段。方向、方案、现象和认知能力分开判断。历史材料内的“下一步”不进入当前队列。

|要解决的问题|先读|需要复核时再读|
|---|---|---|
|目标、规范何时取代旧要求|[需求矩阵](../traceability/requirements.md)|[切换决定](../adr/0015-machine-native.md)与[旧版目录](../history/README.md)|
|能否换一种程序表示|[五条架构路线](machine-native.md#真正不同的执行假说)|[同一干预的对照](machine-native.md#同一次局部干预怎样检验五条路线)与 [M0 勘误](../evidence/m0/review.json)|
|哪些依赖可撤、哪一步失败|[自举复审](bootstrap.md)|查下方批号，依次看原判、合同、原始回执、核验方法|
|改动后哪些结论还能用|[最小预检](../planning/m0.md#先检验同值换源后还能沿用什么)|[同根异证](fidelity.md#同一根集合下的不同修订)、[反馈语义](interactive-feedback.md)、[版本与时序决定](../adr/0017-interactive-feedback.md)、[信息保真决定](../adr/0018-information-fidelity.md)|
|谁提供知识、谁掌握了知识|[分项判据](knowledge.md#分项举证不设单一成长分数)|[机器参考](../reference/catalog.json)、[条目合同](../adr/0016-knowledge.md)、[历史反例](knowledge.md#旧成果能支撑哪些步骤)|
|原代码如何运行、还能否复现|[实现审计](../audit/generation-2.md)|[第一代归档](../history/README.md)、[仅本机的资料](../history/local-assets.md)|

### 按编号取一段

`python -B -X utf8 tools/traceability.py --lookup B27` 返回文件、起止行、批次合同与证据位置。也可查 N13、M0、Q1、I1 或 B28。行号从 1 开始，含末行。B25–B27 共用一份预算和索引。查到同一索引不能重复计成绩。有专题反例时，`counterexample` 另列对应片段。查询只读上次生成的来源映射，修改后按[检查说明](../../README.md#本地检索与检查)复核。

### 一条技术判断在哪里维护

规范定目标，ADR 留取舍，计划列能推翻候选的条件，主题研究保留跨案例结论。实验方法、失败与复现命令按主题留在过程记录，原始数据保持原路径。完成一轮后只替换当前清单里的决定和下一问。若旧结论仍适用，补证据链接即可。重要反例改变判断时，另记新解释及适用版本，原判保留。
