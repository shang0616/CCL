# 有限 Core IR 自动本机生成实验

实际路径：CCL源码经现有Rust编译器产生并验证Core IR，本目录lowerer自动生成C，GCC完成本机优化/代码生成。runtime.h为人工编写的CCL语义辅助函数；不是手写Core IR探针，也不是完整CCL本机后端。

Windows GNU已验证；先构建release，再用新的输出名称：

```powershell
.\tools\cargo.ps1 build --release --locked
python experiments/native-core/v1/emit_c.py examples/d13/statistics.cclng --output target/demo-native.c
gcc -std=c11 -O2 -fno-fast-math -ffp-contract=off -fexcess-precision=standard -I experiments/native-core/v1 target/demo-native.c -o target/demo-native.exe -lm
.\target\demo-native.exe
```

示例输出含5050/2550/100、步数/资源统计及内核时间字段。lowerer拒绝覆盖已有C文件；实验仅通过新鲜源码编译得到IR，不提供任意外部IR执行入口。

限单一Unit主函数、I64/F64/Bool/数组、CFG和len/get/set/sum/clone；输出仅I64/Bool/Unit，IR有规模上限。用户函数、文本/数组/F64显示、完整ABI/调试/GPU尚未实现，明确E_NATIVE_SUBSET。参考Rust文件是带`@N@`/`@TASK@`的构建模板，实际实例与真实编译命令在证据中，不直接当crate编译。

验证：`python tools/native_core_probe.py --compiler target/release/ccl.exe`；成本/独立C++和Rust参考：`python tools/native_core_benchmark.py`。两者为新批次生成目录，避免覆盖旧记录。严格I64/边界/顺序归约、严格F64边界及故障清理检查保留；计步/事件/元数据profile不同，结果分行，不给语言排名。

[决定与代价](../../../docs/adr/0004-native-core-experiment-v1.md)、[实测报告及限制](../../../docs/reports/s1-performance.md)。这条路径有额外Python/C/GCC工程成本；普通CCL解释执行不依赖Python或LLVM SDK。
