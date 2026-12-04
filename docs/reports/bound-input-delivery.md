# 宿主绑定外部整数统计 v1 交付

2026-12-04。起点为最新main `ceafe277b4acb0ed22c205d0506a95995a31b3870aa622e761f1d52875d0c56d`，开始时本地/远端一致、工作区干净。复用已确认S4–S6；本次是具体程序需求驱动的独立扩展，不重开原阶段，不自动增加下一阶段。

## 可运行程序及入口

[中文程序](../../examples/bound-input/statistics-zh.cclng)、[英文程序](../../examples/bound-input/statistics-en.cclng)、[示例数据/使用说明](../../examples/bound-input/README.md)。阈值在主程序第一条不可变绑定，目前为10；换数据文件即可重跑同一程序。

窗口从“启动CCL.cmd”打开，点“统计示例”“选择数据文件”，显式选择解释或本机运行。新增薄命令行入口也复用S6构建/身份固定和原模型：

```powershell
python -X utf8 tools/run_program.py examples/bound-input/statistics-zh.cclng --mode interpret --input examples/bound-input/numbers.txt
python -X utf8 tools/run_program.py examples/bound-input/statistics-zh.cclng --mode native --input examples/bound-input/numbers.txt
```

两路径实际结果相同，固定五行分别为数量、按输入顺序checked总和、最小、最大、严格大于阈值的数量：

```text
6
44
-5
20
2
```

只改绑定为other-numbers.txt，两路径均为`4、6、-3、12、1`。阈值相等不计入超过数量。CCL源程序用函数、只读参数、循环、条件和整数输出计算全部统计；Python不读数据、不解析整数、不计算统计。正常程序只有一次拥有数组分配，样例payload峰值48字节、显式深复制0、结束存活0；这是运行时资源计数，不是总进程内存或性能测量结论。

## 局部设计与实际修改

[RFC0004 v1](../rfc/0004-host-bound-integer-input-v1.md)在实现前记录输入绑定、语义/IR、快照、错误优先级、预算及两路径。新增registry身份`core.input.read_i64`，中文`读取整数输入()`、英文`read_ints()`，返回拥有Array<I64>。含新操作的IR标记`s0-bound-input-v1`；旧IR/普通程序仍为`s0-v1`，schema仍`ccl.core.s0.v1`。没有冻结新文件IO/类型/内存体系。

|实际文件|行为及理由|
|---|---|
|compiler/lib.rs、diagnostic.rs、ir.rs、semantic.rs、main.rs；locales/registry.json|运行时入口、独立数据位置、有限内建签名、注册版本及run --input；保留旧调用/借用/求值规则|
|runtime/bound_input.rs、interpreter.rs|有界快照、严格UTF-8/逐行I64验证与两遍解析，完整验证后才按现有配额分配/填充拥有数组；失败清理|
|experiments/native-core/v2/host_input.h、runtime.h、emit_c.py|同规则C运行时及编译器IR自动生成调用；Windows Unicode入口只用于含输入操作的程序；旧84项生成C字节不变|
|tools/playground.py、playground_model.py、run_program.py、entry_build.py|选文件/清除绑定、绑定变化使旧结果失效、独立数据位置展示；复用S6固定副本，来源清单加入新薄入口；不静默切换执行路径|
|examples/bound-input/、tests/bound_input.rs、tests/test_bound_input.py、tools/verify_bound_input.py|双语程序、两份数据、真实运行/边界/故障/窗口测试和拒绝覆盖的批次记录|
|SPEC/README、规划/风险/验证目录、需求生成器及document_check|独立需求USR-20261203-34与既有ID关联，旧验收改为绑定当时源码快照，本次结果绑定新源码；不改原始规范|

采用两小型运行时解析实现的成本是Rust/C一致性维护。替代方案：宿主预解析违背要求；完整String/Result/路径API超出程序需要；Rust/C ABI复用解析会增加链接和分发工程。本轮选有限实现，以共同语料和资源/Fault差分控制风险。新别名沿用原保留名称规则，同名用户函数会明确E_NAME，迁移需改名；旧符号意义不变。

输入限原始1,048,576字节、10,000项；支持一个开头BOM、LF/CRLF、正负号及两侧ASCII空格/Tab。内部空行、裸CR、小数、逗号、注释、非ASCII数字、非法UTF-8、I64越界均拒绝；空文件E_INPUT_EMPTY。先有界读取/字节上限，再字节计步、全UTF-8、逐行格式/范围/元素上限；完整有效后才分配数组，每填一项计步。有效的大字节输入仍可能需显式增加执行预算，验证字节上限正边界使用`--steps 2000000`，没有静默放宽默认预算。

首次读取后关闭文件、保留有界字节快照；同一运行重复解析同一快照，各自返回独立拥有数组。数组配额和分配注入沿用S0；原始缓冲区另有固定cap+1暂存上限，随后有效大小不超过cap，不算数组payload。可检测宿主分配失败有E_ALLOC路径；本轮注入验证针对数组分配器，不声称验证了所有宿主OOM或致命终止后的析构。

## 实际验证与原始输出

```powershell
python -X utf8 tools/verify_bound_input.py --run-id final-01
python -X utf8 tools/traceability.py
python -X utf8 tools/document_check.py
```

`final-01`已经存在，复现请换新批次名；证据/工作/入口批次均拒绝覆盖。[总结果](../evidence/bound-input/final-01/results.json)记录18条命令、9项汇总核对全部通过，包含预期退出1的数据错误。原始stdout/stderr、逐案输入、IR/C、源码快照、编译器摘要和实际命令均归档；可执行文件留在target。

|核对项|真实结果/证据|
|---|---|
|Rust debug、release|各76项通过（65既有+11新增），两个配置均实际重跑，非沿用旧未变声明；raw rust-test-*.stdout/stderr.log|
|Python运行时/窗口及旧入口/构建|54项通过：14输入/窗口+8构建+13评审+1响应+6窗口+10本机入口+2拒绝；不是54项语言新功能|
|输入/预算两路径|[74组](../evidence/bound-input/final-01/runtime/pairs.json)，比较输出、退出、Fault code/span/trace、独立input.file/line、8项资源统计及释放顺序；全部受控、无外部超时，存活payload为0|
|输入语料|正负/重复/等于和超过阈值、单项、I64 MIN/MAX、BOM/CRLF/中文空格路径；空/BOM空/格式/UTF-8/越界/无绑定/缺文件/目录；字节与元素的正边界/超限|
|故障与清理|求和前缀MAX+1-1仍E_OVERFLOW，不重排；配额和第1/第2数组分配注入；短读取程序逐步预算边界；跨调用输入Fault释放既有拥有数组|
|重复读取|Rust/C运行时各自验证外部改变后仍读本次快照，新执行重读；生产程序重复读取数组可独立修改，无显式深复制。C快照驱动明确是手写运行时单元探针，非手工IR或完整后端|
|旧本机边界|[84项生成C字节](../evidence/bound-input/final-01/codegen-identity.json)与历史一致，eager仍默认；本机不支持仍具体拒绝，无静默解释回退|
|固定入口|命令行两模式及[实际PowerShell→窗口](../evidence/bound-input/final-01/production-entry/input-final-01/bound-input-smoke.json)均用同一摘要的固定CCL exe；receipt/launch/window-ready分别记录构建、进程和初始化|
|检查/导出/IR核验|check得到2函数、schema ccl.core.s0.v1；emit-ir明确输出statistics.ccir，check-ir成功；IR不含输入路径|

数据错误的真实CLI输出摘录（[原始stderr](../evidence/bound-input/final-01/human-cli-input-diagnostic.stderr.log)）：

```text
statistics-zh.cclng:25:12: error[E_INPUT_LINE]
  令 数据 = 读取整数输入()
  data file / 数据文件: .../invalid-data.txt; data line / 数据行: 2
resources: live_buffers=0, live_bytes=0, explicit_copy_elements=0
```

窗口另用第9数据行错误验证源码第25行定位；数据行不会变成编辑器行号。求和溢出保留CCL加法span和调用链，不伪造数据行。

开发失败批次development-03/04与verification-01/02均保留：CRLF误构造、证据目录命名碰撞、可选build.rs清单错误、Rust夹具时间戳碰撞及产物归档检查各有assessment和当时源码/日志。verification-02的54项Python和74组对照通过，但Rust debug失败且后续测试源码身份改变，不能算最终成功。[独占创建复现](../evidence/bound-input/rust-fixture-diagnosis-03/assessment.json)在40次定向重放中3次明确AlreadyExists；改为pid+原子序号+时间戳并保留独占创建后，final-01两配置完整通过。诊断-01的串行命令被Cargo拒绝，未冒称执行过串行测试。旧本地exe保留但不发布，源码/IR/输入/日志及摘要随证据保存。没有删除失败测试或降低判定标准。

矩阵生成897条；[文档核验89项通过](../evidence/bound-input/governance-02/document-check.stdout.log)，[完整关联核验](../audit/document-verification.json)保留逐项状态。governance-01因新增历史CSV比较漏写中间目录而退出，原脚本和失败日志保留；只修正路径并重跑文档核验，未重跑无关产品或性能实验。六份关联评审材料为requirements.csv、source-map.json、matrix-summary.json、validation-catalog.md、risks-and-research.md和document-verification.json。

## 需求、历史与范围

原始规范两份SHA保持不变。全部[26000份此前已发布证据](../evidence/bound-input/historical-evidence-manifest.json)及[896条旧需求身份](../evidence/bound-input/prior-traceability-identity.json)保留；矩阵新增USR-20261203-34成为897条。关联G-02/03/05/07/11、CCL-08-0528/0532/0540，完整原规范阶段与完整达成阶段保持。CCL-08-0540仅增加“绑定一个普通文件”部分实现，不关闭完整文件/目录API。精简输入/预期/测试/证据见[实施表](../planning/bound-input-plan-v1.md)。

S4–S6已完成状态和五项边界继续有效：

1. 固定的是CCL前端/解释器exe，Python lowerer、C运行时和GCC来自工作区/环境，未形成完整后端快照。
2. 窗口进程创建与窗口完成初始化分别记录；本次smoke实际等待初始化和运行。
3. S6当时Rust未变、40项是入口/构建测试的历史结论保留；本次Rust已变并实际重跑76项×两配置，不能追溯改写S6。
4. 每次Cargo、哈希、复制和按批次保存有成本，本轮不做未经测量的性能结论。
5. 全部成功、失败、原始日志和旧需求身份保留；D13及长期目标不因本轮改变。

仅验证当前Windows GNU单crate工作区。完整String/Result/CSV、通用文件系统/目录、模块、GPU、新后端和本机文本输出仍未实现；第二平台/完整生态/项目Unicode及D13接受门继续保留。读取快照不保证外部写入期间事务一致性。未追加性能基准/PMU/布局/计步优化实验，无语言性能排名；未追加参与者任务/测验，易学性仍未验证。本轮Agent的工程工作不是CCL认知、持续学习或递归自改能力。

本程序要求的有限输入/统计闭环已完成。下一项仍由具体程序的实际需求确定，复用已有实现；不自动铺开完整文件IO、包管理、LLVM/GPU或认知运行时工程。
