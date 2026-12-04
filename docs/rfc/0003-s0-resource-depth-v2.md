# RFC 0003 S0 深度边界与验证路径 v2

状态：v1 的实现规则不变，补充验证范围纠正。关联 D02/D05/D07、ADR 0005、USR-20261203-22/26。原 [v1](0003-s0-resource-depth-v1.md)、失败输入和原始日志完整保留。

AST 结构高度、块与当前调用预算最大值仍为 64。它们是当前 S0 实现边界，不冻结为 CCL 长期上限。arena AST、显式语义工作栈或解释器 frame 栈将结合被拒绝程序的实际需求、内存/诊断/工程成本另作决定；不能重平衡 checked 整数或严格浮点表达式来规避限制。v2 本机内部 C 调用同样遵守当前 64 预算，Windows 实验链接预留 8 MiB 栈，有限案例不是所有宿主栈组合的证明。

S1 的 deep-ir 是 500 层数组，但 typed Program 在最外层/schema 字符串类型检查就拒绝，因此原记录只证明早期类型拒绝，没有覆盖 JSON 递归守卫。S2 不改写旧报告，而将路径分开：

|输入/入口|实际覆盖|必须观察|
|---|---|---|
|deep-ir / ccl check-ir|保留旧输入，早期类型拒绝|E_IR、退出 1、无超时；不是深解析证据|
|deep-ir-known-field / ccl check-ir|有效 Program→functions→blocks→instructions→Constant→Literal.Text 前缀，直到字符串叶子读到数组|E_IR，expected a string，column 219；证明字段路径触达，不宣称递归 500 层|
|deep-json-parser / ir-json-probe|单独的 serde_json::Value 通用解析器 harness 真的递归读取数组|recursion limit exceeded，column 128，E_IR、退出 1；不是 CCL typed loader 或 IR 验证|

固定 schema 没有递归类型，当前产品没有可表达任意 500 层结构的合法字段。没有为得到“深解析通过”而让产品额外分配通用 JSON 树或改成双重解析；那会增加内存/解析成本且不改善既有类型约束。成熟 JSON 库的真实递归路径以单独验证程序测试，产品字段、IR 验证与库守卫不互相代替证据。

`robustness_probe.py` 的 run-id 或显式输出目录必须不存在；创建后保留输入、TOML、记录器、stdout/stderr、退出码、外部 timed_out 和原始结果，不覆盖残留的未完成批次。默认每个子进程外部限时 12 秒。受控 Fault 会检查清理，外部 kill 只验证监督限时，不承诺进程终止后仍运行析构。外部限时机制用独立睡眠子进程自检，不伪装成 CCL Fault。

重跑请使用新名称：

```powershell
.\tools\cargo.ps1 build --locked --bins --examples
python tools/robustness_probe.py --phase after --binary target/debug/ccl.exe --run-id my-new-debug-batch
```

验证工具的改动不是 CCL 自主认知或自我修改能力。仍不接受任意外部 IR 直接执行。
