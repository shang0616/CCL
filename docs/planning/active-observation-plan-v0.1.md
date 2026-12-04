# 预算内主动求证 v0.1 执行与验收表

基线 29ed5a4，启动稿 v0.3.1。该表只关联独立应用任务 USR-20261203-36 与既有 G-09/G-11、CCL-12-0751/0760/0770/0824/0832、CCL-14-0915/0920/0921；不改变其原规范阶段、完整状态或长期目标。

|项|输入及预期|实现/实验|证据位置|
|---|---|---|---|
|AP-01 固定规则|完整 v0.3 加三项澄清；只扩展应用协议|启动稿 v0.3.1、设计 v0.1；校验优先级、错误位置、连续 ID、逐路径求和/取最大；理由/替代/成本|docs/cognition/active-observation-task-v0.3.1.md；active-observation-design-v0.1.md；原任务字节快照及 reused-functions.json|
|AP-02 CCL 决策闭环|公开头/合法反馈；CCL 选择前沿、优先提交非空路径，必要时未知|双语 23 函数，复用 4 个证据辅助函数；环境/宿主不选点；真实 IR→C→GCC，eager|examples/active-observation/；experiments/active-observation/v1/；development-01/02 的前端及首个真实回合|
|AP-03 定向与失败|非法历史/ID/预算、16 节点环/64 边、失败后不观察、清理正确|17 宿主测试；56 协议双路径；66 定向回合；预定义 Fault 注入；错误环境、遗漏边独立审计|docs/evidence/active-observation/directed-01/results.json；对应 public-input/step/expectation/raw logs|
|AP-04 冻结|定向通过的规则、程序、评价器、生成器、预算与实际产物|68 项来源摘要；S6 固定前端、程序副本和本机 exe 摘要；最终阶段拒绝产物缺失/变化，不重编译替代|docs/evidence/active-observation/freeze-01/freeze.json；inputs/；directed-01/artifacts.json|
|AP-05 保留与对照|8 基础世界、2 目标、2 预算、2 置换，BFS/DFS/两 LCG 种子|256 逻辑回合、配对执行路径；每次观察只扣一次；独立闭包/策略/证据/资源审计；同预算分层等权对照|docs/evidence/active-observation/final-01/holdout-manifest.json；results.json；strategy-comparison.json；rounds/|
|AP-06 交付治理|真实正常入口、可运行例子、指标原值、旧身份保留|新命令行入口复用 S6；旧 Rust 按未变身份沿用；文档核验、898 旧 ID 和 32117 旧证据核验|examples/active-observation/README.md；docs/reports/active-observation-v0.1-delivery.md；normal-entry-01/；docs/audit/document-verification.json|

主要工程退出条件是所有预定义/保留回合符合固定规则、两路径一致、无无据肯定、足额可达目标全部完成、错误不冒充未知、记账/清理/信息边界正确、原始证据完整。BFS 是强基线，无策略优势仍可结束；不自动调参、扩图、增加训练或新阶段。正式完成状态以交付报告及实际 results.json 为准，不凭本表目录计完成。

资源和冻结顺序见设计。累计资源按路径分别求和，数组峰值按每次峰值取 max；所有额外失败都在原批次保留。固定前端不等于完整后端快照，进程创建不等于窗口初始化；本轮不新增窗口初始化验收、Rust 功能测试、参与者测验或性能排名。
