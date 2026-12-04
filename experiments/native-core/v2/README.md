# 有限自动本机实验 v2：普通函数

沿用 [v1](../v1/README.md) 的新鲜源码 → 现有 Rust 前端/类型/模式检查 → Core IR → 自动 C → GCC 路线。v1 代码及历史证据不变。v2 支持 I64/F64/Bool/Unit、连续 Array<I64>、普通函数、递归、默认只读、显式可变/消费、拥有数组返回和 Fault 传播/清理。

```powershell
.\tools\cargo.ps1 build --release --locked
python experiments/native-core/v2/emit_c.py examples/start/05-functions.cclng --output target/functions-native.c
gcc -std=c11 -O2 -fno-fast-math -ffp-contract=off -fexcess-precision=standard '-Wl,--stack,8388608' -I experiments/native-core/v2 target/functions-native.c -o target/functions-native.exe -lm
.\target\functions-native.exe
```

链接参数为当前Windows实验预留8MiB栈；Python验证脚本使用参数列表。输出为 12、12、3，以及资源统计、事件和内核时间。运行时辅助函数是人工编写，IR 和 C 函数体来自实际编译输出；没有手写 IR 冒充编译链。

同一 Context 贯穿调用，参数先在 IR 按从左到右求值；Read/Mut 只传借用句柄，Take 显式转交所有者，Array 返回拥有者。调用失败保留故障的原位置及逐层调用点，所有帧和参数临时资源按 RFC0001 清理；事件记录前 1024 条，与解释器对齐。配置包括 --steps、--depth（当前最大64）、--quota-bytes、--fail-allocation、--output-bytes（本实验最大65536）、--events 0|1。关闭事件只改变观测，不关闭检查/计数；报告必须分 profile。

默认位置策略仍为 eager。`--span-strategy cold` 是保留的负结果候选，语义差分通过但本轮未显示性能收益，不能写成优化已采用。详见 [ADR0005](../../../docs/adr/0005-native-functions-and-span-experiment-v1.md)与[实测报告](../../../docs/reports/s2-performance.md)。

明确拒绝：Text、Text/Array/F64 格式化输出、每函数 >512 寄存器/>128 slot/>256 块、>256 函数；入口仍须 ()→Unit。所有函数包括未调用函数都做能力检查。不是完整语言后端、导出 ABI、调试器、任意外部 IR 执行或 GPU 实现。实际 CLI 选项/显示也不是完整 CCL CLI 的稳定承诺。64 不作为长期语言上限；异常强杀/宿主致命失败无析构保证。

复现实验均需新的批次 ID，旧目录会拒绝覆盖：

```powershell
python tools/native_functions_probe.py --run-id my-calls --span-strategy cold --sweep --allocation-sweep
python tools/mfr_cost_probe.py --run-id my-cost --strategies eager cold
```

第一个脚本逐项对照解释器 code/span/trace、输出、8项统计及释放顺序。第二个只研究原有 map/filter/reduce 一项工作负载，计数插桩与吞吐测量分开，内核/端到端/编译成本分列；不依据进程启动时间比较语言名次。本机当前只验证 Windows GNU，第二平台尚未实现验收。
