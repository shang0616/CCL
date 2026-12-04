# S6 执行表 v2：入口构建版本一致性

2026-12-04，基线main=9c81124。用户已授权执行[原S6建议](s6-plan.md)；本文件记录本轮实际实施范围，不改变S0语义。原提案字节另存于s6/prior-review-source。

|任务|输入|实际实现与验收|证据|
|---|---|---|---|
|S6-01 每次Cargo构建|根启动器/PowerShell/直接Python正常入口、现有GNU工具链|每次调用现有cargo.ps1进行locked构建，Cargo决定增量；非零退出停止，不使用旧exe兜底|[真实Cargo用例与日志](../evidence/s6/final-05/results.json)，编译/锁失败均退出101且启动回调未调用|
|S6-02 源码/产物身份|单crate源码、清单/锁、工具链/配置、入口脚本|前后SHA-256清单、Git提交/未提交状态、工具/环境摘要和Cargo原始输出；本次报告的产物复制并校验；窗口固定该副本|[生产构建记录](../evidence/s6/final-05/production-entry/receipt.json)、[窗口校验](../evidence/s6/final-05/production-entry/window-ready.json)|
|S6-03 定向回归|隔离小型Rust项目及既有CCL函数/数组程序|首次→fresh增量→修改后新版本、旧产物失败、复制身份、构建中输入变化、批次拒绝覆盖和Git dirty；真实PowerShell从外部目录贯通隐藏窗口；原双路径/拒绝/定位继续通过|[40项相关测试](../evidence/s6/final-05/results.json)，8项构建+既有32项，另有真实入口smoke|

决定、替代和成本见[ADR0008](../adr/0008-entry-build-identity-v1.md)。记录不替代Cargo缓存，不能把fresh标志当性能结论。独立exe副本固定窗口版本，成本是每次Cargo/哈希/复制和磁盘保留；没有性能实验。

S6只完成当前Windows GNU单crate的工程闭环。完整可重复构建/离线分发、签名、第二平台、本地依赖和复杂生成输入覆盖仍待相应需求，不把此表当完整构建生态验收。eager默认、D13 Recommended、全部长期目标不变；没有新增参与者测验或易学性证据。到本轮范围结束，不自动扩展后端或性能工程。
