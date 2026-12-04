# CCL S0 首个真实运行闭环交付

日期：2026-12-03。对应 [RFC 0001](../rfc/0001-first-subset-v1.md)、[ADR 0001](../adr/0001-accepted-direction-v1.md)和[当前实施表](../planning/p0-p1-plan.md)。用户已接受总体方向并授权验证后推送；本报告区分实际实现、手工实验及长期目标。

## 已完成的运行能力

Rust 共享前端读取中英语言包，经 AST、名称/类型/参数模式及移动状态检查，生成类型化寄存器/slot CFG Core IR。参照解释器执行 IR；CLI 提供 check、run、emit-ir、check-ir。

支持函数分解、基础标量、局部绑定/赋值、if/else/while/for-range、一维 I64 数组、只读/可变/消费用户参数、新数组返回、受检查的整数和索引及顺序求和。普通只读调用不消费或复制 payload，显式 clone 才复制元素。

| 真实输入 | 检查/执行结果 | 关联证据 |
|---|---|---|
| statistics.ccl 中英 | check成功；5050、2550、100；范围1..101 | logs/check-*-statistics、run-*-statistics |
| reuse.ccl 中英 | 6、12、3；一个数组分配，显式复制元素数0 | verification.json的samples |
| mutation/new-data 中英 | 原地修改[2,3,4]；返回[2,4,6]且原[1,2,3]保留 | logs/run-*-mutation、new-data |
| pipeline.ccl 中英 | 映射[1,3,5,7]，筛选后和12；原数据保留 | logs/run-*-pipeline |
| ranges.ccl 中英 | 空/逆序/负数/I64上界通过；1..100另测4950/2450 | logs/run-*-ranges及集成测试 |
| borrow-error.ccl | E_BORROW指向嵌套读取；repair.ccl输出[3,2,3] | human/reject/repair日志 |
| alias-error.ccl | E_ALIAS_AMBIGUOUS，定位process/处理并列map/filter候选 | human/reject alias日志 |
| fault.ccl | E_DIV_ZERO及两层调用位置；live_buffers/live_bytes归零 | fault日志 |
| fail-allocation 1/2、quota 7、steps 5 | 分别E_ALLOC/E_QUOTA/E_STEPS；受控清理归零 | injection日志 |
| emit-ir/check-ir | 完整JSON导出可核验；9组中英canonical IR相等 | export-ir、verify-ir、canonical日志 |

证据简称均位于 [S0日志目录的总索引](../evidence/s0/verification.json)。[完整英文IR导出](../evidence/s0/logs/export-ir-en.stdout.log)和[中文IR导出](../evidence/s0/logs/export-ir-zh-CN.stdout.log)保留各自原文位置；canonical 比较忽略显示拼写/位置，不忽略字符串或可观察数据。

## 构建与实际测试

Rust 1.100.1，host x86_64-pc-windows-gnu，MinGW GCC 14.2.0 链接。serde/serde_json 和 Unicode 依赖固定版本及 Cargo.lock；[依赖许可证元数据](../evidence/s0/dependencies.json)不等于漏洞扫描。MSVC、其他平台和全新机器离线构建没有宣称通过。

实际执行 Debug/Release 各49项集成测试，0失败、0忽略。覆盖正负程序、数值边界、默认读/可变/消费、移动后重赋值、分支循环可用性、Fault调用链、失败注入、资源顺序、坏IR和200条固定坏输入。步数0至109的构建/clone中断检查不泄漏拥有数组。完整核验脚本记录90条命令和58条断言通过。

[调试测试日志](../evidence/s0/logs/test-debug.stdout.log)、[发布测试日志](../evidence/s0/logs/test-release.stdout.log)、[PowerShell入口验证](../evidence/s0/logs/powershell-bootstrap.log)均已保存。命令复现见 [README](../../README.md)。

## 有限本机探针与成本数据

[native-probe.json](../evidence/s0/native-probe.json)记录手写LLVM checked add和C数组驱动实际编译、链接、运行通过：连续I64数组、map/filter/reduce=12、溢出/边界/除零不发布结果、顺序F64、不隐式FMA、±0/Inf/NaN边界。保留对象/可执行尺寸、手写源哈希、[C驱动汇编](../evidence/s0/native-driver.s)及[IR对象反汇编](../evidence/s0/logs/native-ir-disassembly.stdout.log)。

这不是 CCL 自动 native lowering；不包含 CCL 函数/资源清理的 native 实现。没有引入完整 LLVM/MLIR/GPU 开发工程。Rust编译器内置的LLVM版本也不表示CCL项目已接入LLVM后端。

[benchmark.json](../evidence/s0/benchmark.json)记录3任务×3规模，每项5次预热/20次测量，共225次正确性检查、180条原始测量。测的是CLI端到端，包含启动、读取、解析/检查、IR验证、解释执行和输出；不混称纯执行时间。固定strict-s0-v1，checked I64、索引检查、输入次序归约。硬件、工具、优化及未控制的电源/温度条件已注明。

没有跨语言性能排名，没有声称达到或超过C++、Rust、Mojo。不同数值或安全检查配置今后必须单独报告；本轮没有为了制造领先去掉检查或降低精度。

## 未完成能力与已知限制

- 实际用户参与数0；普通样例可运行只属于工程证据，易学性和“数天掌握”尚未验证。
- 数组只含I64，没有Array<F64>、通用泛型、Slice/View、完整动态String、记录/枚举、模块/包管理或Result错误恢复。
- 参数借用不逃逸，没有两阶段借用；部分合法复杂程序保守拒绝。完整Unicode形似安全、CST、格式化、LSP及多语言编辑未实现。
- IR结构/类型/支配可检查，但不是独立完整拥有权证明；不支持外部IR执行和优化语义验证。
- payload配额不是总进程RSS；可检测分配失败有清理证据，宿主致命OOM/终止无全部析构保证。没有OS安全沙盒。
- 自动native生成、C ABI/Python互操作、线程/async/SIMD、GPU、持久认知状态、持续学习及连续递归自改仍未实现。
- 仅Windows GNU工具组合实跑；原始临时探针清理的自动审批拒绝保留在初始审计记录，不把它当作新实现问题。

## 差异化 增补和技术归属

[新增规范第25章](../spec/25-differentiation-v1.md)分别说明Mojo、Rust、C++、Python的技术借鉴、CCL重设部分、重点研究目标和待验证优势。默认只读/可变/转移参数是技术借鉴，不能冒称原创；CCL要研究的是人类和AI共同理解、使用、研究和持续改进的计算体系，尚未证明独有学术创新或认知优势。

原v0.1文件保持原哈希。完整需求矩阵保留704个旧ID，增加用户修订及第25章追踪，区分规范阶段、S0阶段、完整阶段及责任；D09/P6持久状态不被普通数组heap误计。研究实验完成和目标验证分开，失败不关闭长期目标。

## 后续工作依据

下一步先做小范围使用性试点、改进诊断和IR独立安全验证，再逐一明确新类型/错误/模块规则并实现。第二平台、自动native、并行/GPU及认知/自改按相应阶段推进；不重复请求已有总体授权，只有重大核心语义或授权范围改变时提交具体影响方案。

本轮工作记录是实际命令/测试/原始测量，不虚构人时或研究结论。远端关联及快进发布信息分别记录于 git-preparation.json 和发布后的 git-publication.json；不会覆盖原仓库历史。

## 已验证的代码发布

经验证代码已快进推送至 [CCL 仓库](https://github.com/shang0616/CCL)，代码提交 `5ecb9580847032365e2f77eaf5c002775acc1d2df6f8228458c75ef3dfe9e6b7`。原始提交仍为祖先，已核对推送提交中的 Rust/类型IR/测试/依赖文件与实际测试的原始字节哈希一致。后续评审记录提交只更新发布和追踪材料，不改变已测 Rust 代码。发布记录见 [git-publication.json](../evidence/s0/git-publication.json)。
