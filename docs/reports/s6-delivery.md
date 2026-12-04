# S6：Cargo入口构建与固定产物身份

2026-12-04。开始前确认工作区干净，最新main为`9c81124ec96e38911662d60248423aa74e84e5d85027d32f3515c3227758cf24`。已完整阅读原规范并核对895条旧需求。当前仍为S0语言子集；本轮只实施已授权的S6入口构建计划。

## 实际行为与决定

根启动器、tools/playground.ps1及直接运行playground.py的正常入口，都转交同一构建协调器。每次使用现有cargo.ps1执行`build --locked --bin ccl --message-format=json-render-diagnostics --manifest-path ...`，由Cargo决定增量复用。构建非零退出即停止；不会因为target/debug/ccl.exe仍存在就继续启动窗口。根双击入口失败时保留控制台错误和日志路径。

Cargo成功事件必须唯一报告ccl可执行文件，构建前后输入清单必须一致。随后复制该产物至本次新建的target/entry-build批次，校验原产物及副本SHA-256。窗口启动时再核对来源和副本，解释执行及本机前端都固定使用该路径；已打开的窗口不会因另一次Cargo构建而静默换版本，旧构建记录与当前源码不符时拒绝新开窗口。

每批记录源文件摘要、Git提交和相关未提交状态、工具版本/路径、部分构建环境值的摘要、Cargo原始stdout/stderr及退出状态、产物/副本哈希。源码清单针对当前compiler/runtime/locales/.cargo及Cargo/锁/工具链/build.rs，入口脚本单独列出。Git提交号不能掩盖未提交内容，文件mtime也不是身份摘要。摘要只记录来源，不自行决定是否跳过Cargo。

[ADR0008](../adr/0008-entry-build-identity-v1.md)说明备选与成本：只检查存在/mtime不够；自己维护依赖缓存会重复Cargo工作；每次clean损失增量能力。选择Cargo加固定副本，增加调用、哈希、复制及按批次磁盘空间，不提前声称开销可忽略，也不做本轮性能实验。

## 真实验证与原始输出

```powershell
python tools/verify_s6.py --run-id my-new-verification
python tools/traceability.py
python tools/document_check.py
```

批次名须未使用，证据、工作区及生产入口批次重名均拒绝覆盖。实际执行最终批次为`final-05`：[完整结果](../evidence/s6/final-05/results.json)记录40项测试通过，无外部超时；另有真实PowerShell从另一工作目录打开隐藏窗口的贯通检查。首次开发贯通及final-01至final-05全部保留，没有覆盖旧结果。

|实际输入/操作|观测与验收|
|---|---|
|隔离Rust项目首次、相同输入再次构建、修改后构建|Cargo fresh依次false/true/false；前两次exe哈希相同，修改后不同；输出one→two；此前固定的副本仍输出one|
|已有成功exe后写入Rust语法错误|真实Cargo退出101；入口E_ENTRY_BUILD、阶段cargo_build；旧exe哈希保持，启动回调未调用，无成功binary字段|
|已有成功exe后制造清单/锁版本不一致|真实locked构建退出101；锁和旧exe保持，启动回调未调用|
|build.rs在构建中改变输入|Cargo虽退出0，前后摘要不同，E_ENTRY_SOURCE_CHANGED拒绝启动|
|副本改变、同批次再次请求|身份不匹配拒绝；重复批次拒绝且已有记录不变|
|Git已提交输入及未提交修改|提交号相同、dirty状态与源码摘要变化正确记录|
|Windows/Python空Git配置值|合成无害配置复现默认继承环境退出128、显式环境退出0；新增回归要求保留空值，Git身份读取正常|
|真实正常PowerShell入口→隐藏窗口|[构建记录](../evidence/s6/final-05/production-entry/receipt.json)、[launch](../evidence/s6/final-05/production-entry/launch.json)、[窗口校验](../evidence/s6/final-05/production-entry/window-ready.json)一致；副本实际完成函数/数组编辑、双路径运行及子集拒绝定位|
|既有32项入口回归|解释/本机输出、Fault code/span/trace、适用资源统计/清理与中文/Unicode定位继续通过；84个生成C字节等价测试保留|

8项构建/身份测试中，构建夹具使用真实Cargo和隔离Rust项目，空Git配置用例作身份读取回归。失败语法/锁/生成器输入及所有Cargo日志均归档；启动回调观察只用于证明失败后没有调用GUI，不把测试夹具当CCL语言能力。实际CCL贯通使用项目现有前端/IR/解释器及有限本机生成器。所有测试源码版本在批次inputs内保留，原始stdout/stderr、命令、IR/C、源码和适配结果由总结果关联。

final-03/04是实际失败批次，未删除或改为成功。final-03夹具Git初始化退出128但旧夹具漏存stderr，[当时说明](../evidence/s6/final-03/assessment.json)及独立复现诊断均保留；final-04补日志后观测到缺少GIT_CONFIG_VALUE_0。[独立无害探针](../evidence/s6/git-environment-cause-01/results.json)复现了当前Windows/Python环境中空值传递差异。修复为只恢复夹具所改的CARGO_TARGET_DIR、Git子进程显式传递环境字典，并保留完整错误上下文；新增空值回归，不剥离用户Git配置、不重试或跳过原检查。final-05才是当前源码的完整通过批次。

正常启动只等待窗口进程创建，launch记录中gui_ready=null表示尚未等待该观察；构造完成由window-ready.json单独证明。定向smoke会等待并记录真实GUI结果。保留的--smoke-test无receipt形式只用于既有组件测试，正常入口不使用它绕过构建。

## 修改及边界

实际代码修改为tools/entry_build.py、launch_playground.py、playground.ps1、playground.py和根启动器；复用原cargo.ps1，新增test_entry_build.py及verify_s6.py。Rust前端、Core IR、解释器、native lowerer/runtime、既有测试和示例不变。Rust旧65项/配置按未变源码身份沿用，未宣称本轮重跑。本轮实际调用Cargo构建命令，生产主项目由Cargo报告fresh复用；隔离项目首次与源码修改均实际编译，新副本完成了真实CCL运行。

全部[21843份已发布旧证据](../evidence/s6/historical-evidence-manifest.json)与[895条旧ID](../evidence/s6/prior-traceability-identity.json)身份保留，原规范SHA-256不变。矩阵新增USR-20261203-33，关联G-11/G-12、CCL-17-1085、D11/D12及V-BUILD/V-GOV；语言版本语义和完整可重复构建目标不因此关闭。

矩阵现有896条记录，[文档核验](../audit/document-verification.json)79项通过。隔离夹具显式设置各自Cargo目标目录，避免继承用户共享CARGO_TARGET_DIR；早期成功批次及其当时测试版本继续保留。

目前仅验证Windows x64、固定Rust GNU及当前单crate。来源记录不是完整SDK封闭构建或签名证明；依赖Cargo缓存的正确性，前后哈希/窗口校验不是工作区事务快照。未来引入本地依赖、复杂生成输入或新工具配置时须扩展来源覆盖。副本和本地记录不自动清理，重要测试证据已归档到docs；未实现独立分发和第二平台。

固定的是CCL前端/解释器exe；有限本机实验的Python lowerer、C运行时及GCC仍从工作区/环境读取，并非整套后端分发快照。

eager默认和全部检查不变，cold仍是未采纳候选；没有追加性能实验、长基准或参与者测验，不把Cargo日志中的耗时当性能结论。D13保持Recommended，完整生态/Unicode门继续保留；易学性无真人复测，认知/持续学习/递归自改仍是长期目标，构建记录不是认知状态或CCL自主改进能力。

S6按[执行表v2](../planning/s6-plan-v2.md)范围收尾。后续建议先在工程扩展有具体需求时评审来源清单覆盖及分发策略，不自动推进性能、LLVM/GPU、包管理或认知运行时工程。
