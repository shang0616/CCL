# S5 入口评审与定向修复实施表

2026-12-04。实际起点main=1c727eb，开始时工作区干净。语言仍为S0；不新增语言/本机操作、性能实验或参与者测验。

|任务|输入|实际输出与验收|证据|
|---|---|---|---|
|S5-01 评审S4|现有窗口/模型、S2函数样例与S4测试|真实CLI/GCC和隐藏Tk复现旧标记、另存为旧结果、编译器宿主故障差异和函数名遗漏|[baseline-01](../evidence/s5/baseline-01/results.json)、[无效测试说明](../evidence/s5/baseline-01/assessment.json)、[baseline-02](../evidence/s5/baseline-02/results.json)|
|S5-02 修复入口契约|确认的四类问题|新运行/另存为使旧结果与高亮失效；编译器故障结构化；拒绝显示函数身份，无fallback|[ADR0007 v2](../adr/0007-unified-execution-entry-v2.md)、tools/playground.py/playground_model.py|
|S5-03 定向验证|只读/修改/消费/拥有返回、Fault与Unicode程序；编译器错误响应；既有回归|14项新测试+18项既有回归及隐藏窗口通过；输出/code/span/trace/八项统计与清理事件适用时一致；响应失败保留原始详情|[修复后原始命令/输出/源版本](../evidence/s5/repaired-02/results.json)、[详情遗漏失败](../evidence/s5/response-failure-01/results.json)|
|S5-04 关联评审|旧894条ID/19819份已发布证据、原规范、D13|旧条文和证据保留；矩阵/目录/风险/核验更新；验证后快进推送；S6只提收敛计划|[历史清单](../evidence/s5/historical-evidence-manifest.json)、[交付报告](../reports/s5-entry-review.md)、[S6建议](s6-plan.md)|

没有修改Rust前端/Core IR/解释器、native lowerer/runtime、原始规范或示例。旧Rust测试按相同源码/二进制身份沿用，不宣称本轮重跑。eager默认、全部检查及D13 Recommended不变；完整本机、第二平台、易学性及认知/递归自改仍未验证。
