# 跨回合经验样机执行表 v0.1

只关联USR-20261203-37及既有G09/G11、CCL12-0759、CCL13-0871/0872、CCL14-0915/0920。原完整状态/阶段不变。实际完成以原始results为准，文档或目录不计能力。

|项|输入和验收|实现/验证|证据|
|---|---|---|---|
|LP-01 规则|v0.2加三澄清；不扩核心|启动稿v0.2.1、ADR0009；全部330范围先于身份/关系|docs/cognition/experience-learning-task-v0.2.1.md|
|LP-02 应用|SELECT/APPLY/VALIDATE由CCL计算；双语一致|双语学习程序、真实Core IR/C/GCC；旧观察程序原样复用|examples/experience-learning/；directed-04/learner、observer|
|LP-03 定向|非法输入、四类失败、单写者/单pending/提交/恢复/原预算|13宿主测试、71协议双路径、真实反馈/失败/重放、选择失败分母|docs/evidence/experience-learning/directed-04/results.json|
|LP-04 F0|定向后固定代码、表、预算/统计和真实产物|144基础训练任务，两链共享共288计划；生成不用结果标签|freeze-training-02/freeze-training.json；training-tables.json|
|LP-05 训练/F1|每链48有效唯一提交，未完成不替代|6链实际反馈更新；独立分离参照；完整冷恢复及提交链摘要|training-01/results.json；freeze-states-01/freeze-states.json|
|LP-06 保留|F1后首生成8新图、128实例/控制器、6控制器768回合|SELECT首尝试计启动；固定策略首观察尝试计启动；所选固定策略轨迹对照|evaluation-01/results.json；holdout-manifest.json；readonly-01/results.json|
|LP-07 交付|代码、例子、真实结果/成本及未完成范围；旧ID/证据保留|只读恢复CLI、报告、六份关联评审材料、文档核验和发布|tools/experience_state.py；docs/reports/experience-learning-v0.1-delivery.md|

路径未加前缀的证据位于docs/evidence/experience-learning/。F0-01在主训练前被新批次替代，旧源码和记录保留。正式训练和评价只使用最终F0/F1，不通过混批制造通过。无选择变化/无收益可结束，未完成如实报告；不自动新增后续研究任务。
