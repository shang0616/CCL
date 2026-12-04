# 宿主绑定整数统计 v1 独立实施表

以main ceafe27及S4–S6已确认范围为基线。[RFC0004](../rfc/0004-host-bound-integer-input-v1.md)先于实现记录局部输入规则；不自动增加工程阶段。原规范和D13接受状态不变。

|任务/关联需求|实际输入|预期结果|代码/验证及证据|
|---|---|---|---|
|BI-01，G-02/G-03/G-05，CCL-08-0528，USR34|同一含义的中文/英文统计程序|同一符号身份/类型/规范IR；只输出5个整数，统计在CCL循环中完成|registry、semantic/IR；tests/bound_input.rs；final-01 IR及源码|
|BI-02，G-05/G-07，CCL-08-0532/0540|绑定UTF-8逐行I64；重复读取|完整验证后交付拥有数组；同次快照稳定、两次数组独立，普通只读不消费、不深复制|runtime/bound_input.rs、C host_input.h；Rust及C运行时单元探针；74组对照|
|BI-03，G-07/G-11|格式/编码/范围/上限/求和/配额/分配/步数失败|代码、源码span/调用链、独立数据位置、8项资源统计及释放顺序一致，存活payload为0|tests/test_bound_input.py；final-01/runtime/pairs.json与逐案原始日志|
|BI-04，G-11/G-12|已有窗口及明确解释/本机入口|绑定变化使旧结果失效；错误定位源码；每次Cargo及固定exe实际贯通，无路径静默切换|playground、run_program、既有S6代码；final-01/window及production-entry|
|BI-05，V-GOV|原始规范、全部旧证据和896条旧ID|字节/身份保留，局部与完整目标分栏，不把Agent工作算认知自改|历史清单、矩阵、document-verification.json；交付报告|

实际状态和原始输出以[交付报告](../reports/bound-input-delivery.md)及[最终批次](../evidence/bound-input/final-01/results.json)为准。此前失败批次独立保留，不能用最终成功覆盖失败。

退出条件是本程序要求的两路径与错误/资源对照通过；不因本轮完成自动推进完整文件IO、String/Result/CSV、包管理、LLVM/GPU或认知运行时。下一项仍由具体程序需求选择。
