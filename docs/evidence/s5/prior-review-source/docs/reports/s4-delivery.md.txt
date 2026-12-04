# S4：S3两项小修与已有能力的统一入口

2026-12-04。最新main确认是`8f273497c6048b4ca6884233315c09f4023a07836483d50bfbdc70a92448eb7b`，开始时工作区干净；原规范和原始命名规范不变。本轮先修两项S3问题，再复用S2能力完成统一入口，没有重新实现普通函数、窗口、IR或解释器。

## S3按当前范围收尾

[标题与结论已收紧](s3-span-analysis.md)：cold减少了真实位置写入，但本次测量未显示加速；共同检查与句柄路径仍是主要wall-PC落点。采样比例不是CPU周期占比，不宣称分支预测、缓存或布局是唯一原因。eager仍默认，cold是证据完整的未采纳候选。原报告/计划/决定字节另存于s4/prior-review-source，全部旧测量批次保持原样。

采样器首次`ResumeThread`此前没有检查返回值。修复后立即保留API错误，只有上次挂起计数为1才进入执行；API失败与异常计数单独标记`failure_stage=initial_resume`，记录原始Win32错误、先前计数、目标PID及Terminate/Wait/退出状态。采样循环的恢复失败也在后续调用覆盖错误前保存错误码和阶段。返回值依据见[Microsoft API说明](https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-resumethread)。

只对这项修复实际运行3项定向测试：正常启动、编译期开关注入错误5、注入先前计数2。注入失败不算真实环境观察；记录实际验证的阶段与清理结果。测试证明初始失败不会被报告为运行预算超时，未启动目标没有输出，子进程被停止。[原始命令、源版本及日志](../evidence/s4/startup-fix-01/results.json)。没有重跑长基准、采样或新性能实验，不用此次修复追溯宣称历史代码已具备该守卫。

## 同一窗口完成两条明确执行路径

双击根目录`启动CCL.cmd`，左侧选择已有“5 函数”或“6 修改”。同一编辑框分别点“解释运行”和“本机运行（实验）”，结果显示实际执行方式；“定位错误”用于前端错误、本机子集拒绝和受控Fault。

|已有程序/操作|两条路径的实际结果|
|---|---|
|05-functions，数组[2,4,6]，函数读取两次再查长度|12、12、3；无隐式深复制|
|同一编辑框改为[3,4,7]，不保存原文件|14、14、3；原示例字节不改写|
|06-change，先求和，经可变函数改首项，再读取|12、20、3|
|已有跨调用fault程序|相同E_DIV_ZERO、原span/trace与释放统计；窗口定位原源码|
|直接输出整个数组或函数含文本值|E_NATIVE_SUBSET，具体限制、函数及可用行列；未调用GCC或解释器fallback|
|缺少GCC|E_NATIVE_TOOLCHAIN，未执行程序，不错误高亮源码|
|项目locale/BOM/CRLF/中文文件名与坏manifest|沿用既有规则；代码错误定位源码，配置错误指明实际ccl.toml|

实现路径是已有CLI导出新鲜Core IR→已有native v2 lowerer→现有严格GCC选项→运行。没有增加自然语言猜测或外部IR执行入口。窗口明确两条按钮，能力不足时使用者可自行选择解释执行，程序不会替其静默切换。[设计、备选与成本](../adr/0007-unified-execution-entry-v1.md)。

本机支持范围保持S2子集：I64/F64计算、Bool/Unit、Array<I64>、普通函数、默认只读/显式可变及消费/拥有返回与原数组操作；Text值以及Text/Array/F64直接显示仍拒绝。当前函数/寄存器/块和64调用预算边界也不变。GCC与Python/Tk仍是有限入口依赖，完整本机ABI/调试、第二平台、编辑器/LSP和独立安装包没有完成。

生成器只增加可定位的拒绝元数据并导出原有严格GCC选项；84个既有eager/cold生成C文件与历史产物逐字节相同。[逐项哈希](../evidence/s4/verification/final-01/codegen-identity.json)。Rust前端、Core IR、解释器和native runtime.h没有改动，没有改变借用、消费、求值或Fault规则。

## 实际修改、测试及证据

关键文件是`sample_child.c`、`tools/playground.py/playground_model.py`、`native-core/v2/emit_c.py`、两项新测试、S3报告/计划收尾，以及S4设计/追踪/验证材料。原有05/06及历史.ccl示例未改写。

- 采样器修复：3项定向测试，未运行任何长性能批次。
- 入口：10项新集成、原6项窗口和2项本机拒绝测试，均实际通过；隐藏Tk窗口验证两个按钮、工作线程、编辑生效和错误高亮，无真人复测。
- [12项关联核验](../evidence/s4/verification/final-01/results.json)：旧证据哈希、未改Rust及运行时源码、eager默认、84个生成C等价，以及真实显示诊断/输出文件。
- 初次整合暴露本机Fault只有code/span/trace、缺少窗口说明文字的适配错误；[失败记录](../evidence/s4/integration-failure-01/results.json)和当时模型保留，补显示文字后通过，原Fault身份/位置/统计不改。

[完整集成输出](../evidence/s4/integration-01/results.json)包含实际执行命令与stdout/stderr；[演示诊断](../evidence/s4/verification/final-01/results.json)关联已有函数、本机不支持及跨调用Fault的实际源码、IR/C、GCC/运行日志与显示文字。普通使用临时产物运行后清理，只有显式验证目录记录这些证据，不写参与者成绩或耗时。

验证产生的8个可执行文件留在本地，不纳入源码提交或评审包；[文件大小与SHA-256](../evidence/s4/generated-binaries.json)单独留档，生成源码、IR/C及原始日志完整保留。

原Rust源码及既有Rust测试字节不变，故沿用哈希绑定的S2各65项结果，未说本轮重跑。性能方面无新测量；S3原始数据及未决因果继续保留，不新增PMU、布局敏感性或计步优化实验。

## 未完成与后续边界

需求矩阵保留全部891个旧ID并添加本轮29–31，保留19584份旧证据。原规范、D13 Recommended、持久认知/持续学习/递归自改及其既定阶段不变。当前参与者无需新测验，工程集成不计易学性验证或CCL自主学习/自改能力。

S3已按当前范围收尾；后续研究须先明确具体性能需求、可用测量条件、范围和退出条件。入口的后续改进也从具体使用问题出发，不自动铺开新后端工程。[本轮精简实施表](../planning/s4-plan.md)列出输入、验收和证据。
