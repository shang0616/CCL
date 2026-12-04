# S2 收敛交付：语言仍为 S0

2026-12-04。起点本地 main、远端 main 与用户评审基线同为 `ac59ac5e090592571d43f515e4a548626fb1929b1306234f1285e4d582c7e645`，初始工作区干净。原始两份规范保持基线哈希；S0/D13/S1 共 1274 份历史证据字节保持，[清单](../evidence/s2/historical-evidence-manifest.json)及原 S1 测试源码快照用于独立核对，不拿旧测试证明新代码。

本轮修复不可覆盖批次与 deep-ir 覆盖描述；有限自动 C/GCC 路线支持普通用户函数；完成一个无收益的位置写入候选实验并保留原默认；新增正常使用的轻量入口。没有扩展核心调用语义，没有推进完整 LLVM、GPU、包管理或认知运行时。

## 各阶段实际文件、结果与边界

|阶段|修改与理由|实际验证及原始输出|未完成/问题|
|---|---|---|---|
|验证工具|`tools/robustness_probe.py` 新 run-id/显式目录、拒绝重名、输入和记录器保留；`experiments/validation/ir_json_probe.rs` 独立库验证器；`tests/test_robustness_recorder.py`|[当前总验证](../evidence/s2/verification/final-04/report.json)、[Debug19例](../evidence/s2/robustness/final-04-debug/results.json)、[Release19例](../evidence/s2/robustness/final-04-release/results.json)；同批次第二次运行退出2且哈希不变，外部超时自检保留输出|旧deep-ir只早期类型拒绝；新Text字段拒绝在219列、通用库守卫在128列，三者不混称；有限测试非普遍栈安全证明|
|本机普通函数|`experiments/native-core/v2/emit_c.py/runtime.h`、`tools/native_functions_probe.py`、`tests/test_native_subset.py`|[42程序+329步数边界+65分配/配额边界](../evidence/s2/native/functions-final-01/results.json)；eager已执行42例且当前生成字节相同；总验证另跑中英函数/故障/消费共6例及canonical等价|Text/Array/F64格式化输出、大函数/ABI/调试/外部IR执行拒绝或未实现；不是完整后端|
|一项性能|`tools/mfr_cost_probe.py/mfr_workload.py`、eager/cold位置策略；只选择MFR位置写入问题|[原基线](../evidence/s2/performance/eager-baseline-01/results.json)、[交错A/B](../evidence/s2/performance/span-ab-01/results.json)，全部有效样本/预热/编译/日志保留|cold无收益，默认eager不变；未分配各项耗时比例，无LLVM迁移依据；[完整数据/限制](s2-performance.md)|
|正常入门|`tools/playground.py/playground_model.py/playground.ps1`、`启动CCL.cmd`、`examples/start/`、`tests/test_playground.py`|6个渐进示例真实执行；按钮/工作线程/显示/错误高亮隐藏窗口检查；UTF8/BOM/CRLF/中文及非BMP偏移、项目locale转交、原文件不改写、消费修复不深复制|研究记录器独立保留，不记录成绩/耗时；当前参与者新增测试0，真实易学性未复测；未有独立安装包/编辑器/LSP|
|治理/关联材料|RFC0003v2、ADR0005、实施表、矩阵及文档核验；verify_s1冻结保护|保留884个旧ID/条文，追加用户本轮6条；原规范1460行、命名455行完整映射；[文档核验](../audit/document-verification.json)|D13 Recommended/Proposed，完整生态、第二平台、项目Unicode/形似冲突、语言包锁等仍待验收|

本机首批生成代码在入口向 `fail` 传入 Context 值而非指针，42项都止于 C 编译。该[失败批次](../evidence/s2/native/functions-eager-01/results.json)、生成代码、旧 lowerer/runtime 与 GCC 日志完整保留；修正后才开始对实际运行行为作结论。没有把编译失败称为42个语言行为错误，也没有删除失败来制造通过。

## 可复现入口

```powershell
.\tools\cargo.ps1 build --locked --bins --examples
.\tools\cargo.ps1 build --release --locked --bins --examples
.\tools\ccl.ps1 check examples/d13/统计.cclng
.\tools\ccl.ps1 run examples/d13/统计.cclng
.\tools\ccl.ps1 run examples/d13/statistics.cclng
.\tools\ccl.ps1 emit-ir examples/start/05-functions.cclng --output target/my-new-functions.ccir
.\tools\ccl.ps1 check-ir target/my-new-functions.ccir
python tools/verify_s2.py --run-id my-new-verification
python tools/native_functions_probe.py --run-id my-new-calls --span-strategy cold --sweep --allocation-sweep
python tools/mfr_cost_probe.py --run-id my-new-cost --strategies eager cold
```

上述输出路径/批次名称必须为新名称。总验证各配置保留原 49+9+4+3=65 项 Rust 集成测试，Python 共15项，原始输出在各 command 的 stdout/stderr_log 指向文件。`check/run/emit-ir/check-ir` 实际执行，两个统计程序输出5050/2550/100，用户函数中英canonical、Fault/资源等对照已列入总验证。编译器仍固定 Rust GNU 1.100.1，GCC/MinGW 路线，不把 MSVC 或单项 Clang 探针当完整环境。

普通使用可以双击根目录 `启动CCL.cmd`，按“运行→数组→读取→重复读取→函数→修改”看例子；详见[中文入门](../guides/getting-started-zh-v1.md)。现有研究记录器和已冻结的参与者证据保留；没有要求当前参与者再做题，也没有把组件测试计为学习目标通过。

## 决定、成本与未完成范围

[ADR0005](../adr/0005-native-functions-and-span-experiment-v1.md)记录内部 C 函数、内联/显式frame/LLVM备选及成本；不改变 RFC0001 默认只读、显式可变/消费、左到右求值和跨调用 Fault。函数返回拥有数组，借用不逃逸；默认读取既不消费也不暗中深复制。资源配额、可检测分配失败与宿主致命终止仍区分，外部 kill 无析构承诺。

[RFC0003v2](../rfc/0003-s0-resource-depth-v2.md)解释64是当前S0结构/调用预算边界，而非长期语言上限；本轮未改 arena AST 或显式 frame 栈。深层库验证器只测成熟解析库，不增加产品双重解析或伪造任意递归IR字段。普通入口复用Tk/Text/子进程方式，成本是Python/Tk依赖、简易文本编辑与单文件流程，不等于完整IDE；保留研究器便于复核历史，正常使用无需成为试验。

D13 仍未Accepted；单文件文件/locale规则继续回归，完整冲突检索、第二平台与项目级Unicode依赖工作后续推进。原规范P1的双语/Core IR最低子集与原规范P3本机目标分栏，D09/P6持久认知状态仍未实现。低学习门槛、母语表达、高性能/并行、GPU、证据驱动认知、持续学习及连续递归自改全部保留；本轮开发Agent修改编译器不计CCL学习/自改能力。

## 下一阶段

[精简实施表](../planning/s2-plan.md)给出每项输入、预期、代码、实验和证据。后续先解释单一性能候选负结果，保持eager默认；按实际使用需求选择一个有限组合扩展；并行准备D13具体未完成门所需输入与第二平台条件，不同时铺开LLVM/GPU/包管理/认知工程。未来真实易学性复测自愿安排，不作为所有工程工作的前提，也不预先宣布数天掌握。


交付核验的 final-01 发现记录器把 serde 的已消费游标误按下一字符列号计算（预期220、实际219）；这不是编译器崩溃。修正为已消费前缀长度，保留原219列的独立观测及失败整批记录，不改写原数据；当前通过批次改用 final-02。[失败核验](../evidence/s2/verification/final-01/report.json)可复核所有命令与三处同一断言失败。


final-02 的61条命令/22项断言及当时14项Python已通过。收尾补充“配置文件错误不高亮源码”的修复和第15项Python测试，最终代码哈希及总验证另存final-03；两次旧批次不覆盖。配置错误会显示实际ccl.toml路径/位置，源码编辑框不作错误标记。


final-03 的功能总验证也已通过（61命令/22断言、15项Python）。随后新增需求22–27暴露旧S1矩阵协调器只处理16–21却无上界的问题；已限定其职责范围，S2协调器单独处理新ID，890条生成与来源核验通过。文档工具哈希变化另以final-04绑定；中间文档哈希拒绝记录保留于s2/governance/intermediate-01，没有改写此前测试结论。
