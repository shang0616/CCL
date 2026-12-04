# ADR 0006 cold 位置策略的汇编与采样分析 v1

2026-12-04。状态：单项测量方法，不改变语言语义、生产 emitter/runtime 或 eager 默认。关联 D05/D06/D07/D11/D12、G-04、USR-20261203-28；原规范 P3 的有限性能研究，S3 只是工程批次名。

选择先分析既有 GCC 产物。相同源码经当前编译器产生 Core IR，现有 v2 lowerer 分别生成 eager/cold C；同一严格 `-O2` 配置生成普通 exe、带 DWARF exe、GCC verbose assembly 与优化树。普通/DWARF exe 的 `.text` 哈希必须一致，不能拿改变了指令的调试构建当原程序。GNU工具的优化与分析成果不作为 CCL 创新。

WPR/xperf 已安装，但本次 `wpr -start CPU.light` 返回 `0xc5585011`，当前权限不能启用采样策略。没有提升权限、修改策略或取消他人采集。记录器初始/最终都未在记录，失败原始日志保留。WPR CPU profile 的用途参见 [Microsoft 官方资料](https://learn.microsoft.com/en-us/windows-hardware/test/wpt/wpr-command-line-options)。

备选为等待可用的特权 ETW/PMU、GDB停机采样、插桩每条IR或非特权外部线程采样。等待会阻塞可独立进行的汇编工作；调试器/逐指令插桩有明显扰动，且会改变本次要研究的代码。选择只采本次新建子进程主线程的随机低频 PC：定时器触发后 Suspend/GetContext/立即Resume，不修改被测程序。API 要求线程先暂停，见 [GetThreadContext](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getthreadcontext)；[高分辨率定时器](https://learn.microsoft.com/en-us/windows/win32/api/synchapi/nf-synchapi-createwaitabletimerexw)用于本工具的等待，不调用timeBeginPeriod或手工改系统配置。

这不是硬件或 ETW CPU 采样：可能观察到被调度出CPU/等待中的线程，不能把PC分布当退休指令数、精确停顿原因或各项cycle比例。保留原始IP、ASLR基址、指令、近似DWARF位置、暂停时长、API失败及外部超时。未取得的样本不补造、不归入有效地址分布；失败原因无法证明时记录未知。

单进程启动淹没短内核后，增加人工测量驱动：把既有生成对象的 main 用 GNU [objcopy 符号重命名](https://sourceware.org/binutils/docs/binutils/objcopy.html)为 ccl_profile_entry，再从独立驱动调用64次。重命名前后所有 COFF `.text*` 指令区哈希必须相等，原对象重新链接还必须复现普通产物的 `.text`；链接重定位不同，不声称整个新exe字节相同。每次调用仍创建独立 Context、完整预算/错误/清理并输出原始结果；宿主重复不是CCL语法、手写IR或后端优化。

成本与控制：暂停及查询有扰动，50Hz实测甚至出现反向加速，不能声称零开销。保留全部结果，补10Hz以及仅定时唤醒/查询模块而不暂停的校准组；两种驱动和频率分开报告。性能结论优先使用无采样组，PC只作热点辅助证据。随机交错、预热、IQR与配对bootstrap保留，但不能补偿未控制的温度/功耗和单机条件。

退出条件：源/IR/产物版本可追溯，指令同一性成立；每个实际CCL调用对照解释器输出/故障位置与清理统计；验证采样器重名拒绝、外部超时、Fault传播及timer-only无暂停。允许得出有范围的共同成本定位，不将未唯一归因的几个百分点写成确定的分支/缓存结论。本轮不实现新的性能优化，不扩大LLVM/GPU，原长期目标与D13状态不变。
