# S0 增量迭代阶段交付

日期：2026-12-04，America/Los_Angeles。本轮从最新main `6f95d04`继续，fetch后本地/远端一致且工作区干净；原49项测试先复跑通过，没有重做已有前端、Core IR或解释器。S1是证据批次名，语言仍是S0。

## P0 文件类型及 locale

实际修改：compiler/files.rs、main.rs、syntax.rs、diagnostic.rs、Cargo.toml/Cargo.lock、tests/files.rs，新增examples/d13的清单和中英.cclng；设计为[RFC0002 v2](../rfc/0002-file-types-and-locales-v2.md)、[D13 v2](../adr/0013-file-naming-v2.md)。

新源码识别`.cclng`，IR识别`.ccir`，源码和IR命令在内容解析之前分流；未知后缀不猜测。最近或显式ccl.toml提供最小版本化schema；文件指令优先项目，显式CLI与文件冲突诊断，无文件指令时CLI可覆盖项目。新源码无来源报缺locale；UTF-8/BOM/CRLF/Unicode路径保留原始字节位置。emit-ir支持明确输出路径并拒绝覆盖已有文件。旧.ccl识别为兼容种类，只有其无配置默认en；旧json/log IR需显式legacy入口，不能覆盖已知源码类型。原样例未批量改名。

采用成熟toml crate（固定0.9.8，parse/serde/std）而非手写TOML或生产CLI依赖Python；新增锁定依赖的版本/许可证及实际依赖图在验证批次。理由是正确处理标准配置和类型/未知字段，成本是传递依赖、构建及schema维护；不等于完整包/锁/模块管理。

真实结果：9项文件集成测试在两种构建通过；新中英统计均输出5050/2550/100，canonical IR一致；导出完整.ccir可check-ir，run .ccir及check-ir .cclng明确E_INPUT_KIND。[31条本轮命令与17条断言](../evidence/s1/verification.json)保留真实输出。

冲突检查新增已连接GitHub索引查询（排除本项目，cclng/ccir各0命中）及目录/选定插件/Windows只读快照；[范围及缺口](../audit/d13-extension-ecosystem-v2.md)记录GitLab/平台等未完成。**D13仍Recommended / Proposed，未Accepted，不声明全球唯一。**完整AST等价工具、Unicode项目冲突、真实编辑器/关联/其他平台、依赖锁、TOML语言包和缓存未完成。[逐门状态](../planning/d13-acceptance.json)

## P1 健壮性

实际修改：syntax.rs、semantic.rs、interpreter.rs、tests/robustness.rs及独立进程探针；规则见[RFC0003](../rfc/0003-s0-resource-depth-v1.md)。

原程序在1000/10000/30000项左结合加法和允许100000层调用预算时，发生4次Windows栈溢出（0xC00000FD）。[失败原始记录](../evidence/s1/robustness-before/results.json)保留。原因是Pratt解析递归限制不能约束左链AST，解释器预算又能设到宿主不可承受的深度。

现在构建复合表达式时迭代检查高度，语义入口再独立验证结构，解释器配置限制宿主调用深度；扁平CFG执行及固定schema IR检查单独审视。超限明确E_AST_DEPTH/E_LIMIT_CONFIG，没有重排checked整数或严格浮点表达式。两种构建各17例独立进程回归通过，覆盖check/run/emit-ir、嵌套、10000项数组、调用、坏源码/IR/深TOML、配额和执行预算，受控退出检查清理。

局限：表达式高度/调用深度暂为64；更长程序需拆变量/循环。完整arena AST、显式frame栈、恶意IR拥有权/复杂度预算尚待评估；有限案例通过不是所有宿主故障恢复证明，不承诺强杀或致命OOM后执行析构。

## P2 有限自动本机生成

实际文件：experiments/native-core/v1/emit_c.py、runtime.h、独立C++/Rust参考、native_core_probe/benchmark及测量工具。[ADR0004](../adr/0004-native-core-experiment-v1.md)记录选择C/GCC桥接、LLVM直接生成等备选和维护成本。

18项最终差分验证自动Core IR子集生成；7组×4路径=28项跨语言数值/错误检查通过。3任务×3规模×4路径共36配置，每项5次预热/20测量，得到720条原始测量；记录端到端/内核、工作集/payload、复制计数、编译时间和二进制大小。[真实性能报告](s1-performance.md)与所有有效/失败批次齐全，初次SIZE宏冲突的C++构建失败未删除。

局限：单一Unit主函数，有限类型/操作和输出，没有本机用户调用、完整ABI/调试/优化或GPU；生产CLI仍以解释器为执行入口。CCL逐IR指令预算/资源事件与参考算法计数成本不同，按profile分报，不宣传语言排名。严格F64只有正确性验证，未做浮点吞吐基准。手写runtime辅助函数不伪装成自研GCC/LLVM成果；这也不是完整CCL本机后端。

## P3 实际初学者体验

实际文件：研究用记录器/窗口、冻结v1研究代码、逐次输入及匿名记录、diagnostic_guidance.rs、test_study_criteria.py。[体验报告](s1-learnability.md)逐题列出时间/错误/帮助。

1名中文初学者实际运行27次，8次诊断，各题经过时间合计790.235秒；得到5题结果（多题有直接帮助），函数拆分和消费修复未完成，反馈“有点烧脑”。最初命令行流程无法理解，改为一次一步的窗口引导。

研究工具原来只查输出，使函数题误判；按原任务复核后纠正为未完成，原记录保留，并新增3项工具回归防止重复误判。针对真实困难增加可执行修复建议和缩进空格数，3项语言诊断回归通过。改进尚未由真实用户复测；不宣称独立掌握、数天掌握或低学习门槛目标已实现，也不再给本轮参与者增加任务。

## 复现与实际输出索引

已执行命令：

```powershell
python tools/verify_s1.py --run-id final-01
python tools/native_core_probe.py --run-id differential-02 --compiler target/release/ccl.exe
python tools/native_core_benchmark.py --run-id benchmark-03
python tools/audit_file_extensions.py --client-date 2026-12-04 --output docs/evidence/s1/d13-ecosystem-current-v2.json
```

主核验真实输出摘要：`passed: true, commands: 31, assertions: 17`；Rust Debug/Release各65项（原49+文件9+深度4+诊断3），Python研究工具3项。完整stdout/stderr及输入/二进制哈希保存在[final-01](../evidence/s1/verification/final-01/report.json)。native最终差分18例及benchmark均passed，原始数据见对应报告。复现须用新run-id/输出文件，避免覆盖原批次。

测试在提交前执行，执行时HEAD字段记录父提交；测试对象由工作区source-manifest和二进制哈希确定，不能把HEAD字段当成旧源码已通过新检查的证据。研究文本/文件及日志换行表示的归档问题另有[哈希对照](../evidence/s1/hash-representation.json)和[日志说明](../evidence/s1/logging-representation.json)，原记录保留，测量结果未改写。

基础运行：`tools/cargo.ps1 build --locked`，随后`tools/ccl.ps1 run examples/d13/统计.cclng`，输出5050、2550、100；`emit-ir ... --output NEW.ccir`导出完整IR，`check-ir NEW.ccir`检查。canonical投影只用于等价调试，不能当完整Program重载。GNU路线已真实构建/链接/运行，其他OS、全新机器和MSVC不计已验证。

## 追踪与后续

矩阵现884项，原704及此前878个ID/条文身份保留，新增本轮6项指令；spec_phase/subset_phase/full_phase、实现/实验/目标验证继续分开。[requirements.csv](../traceability/requirements.csv)、[source-map.json](../traceability/source-map.json)、[matrix-summary.json](../traceability/matrix-summary.json)、[验证目录](../planning/validation-catalog.md)、[风险](../planning/risks-and-research.md)、[文档核验](../audit/document-verification.json)全部关联。

原S0/D13证据及两份原始规范保持字节身份；旧S0测试源码从已验证Git对象另存历史快照，当前代码用新manifest关联，不能用旧测试证明新代码。原规范P4并行/数据、P5 GPU、D09/P6持续认知与证据/数学逻辑/状态/学习/探索/巩固、P7缺陷发现/自改及递归改进方法、P8架构/硬件目标均未删除、降低或提前关闭。当前Agent开发行为不等于CCL自主改进机制；候选未来仍不能改写独立验证/恢复底座。

下一批按[可执行计划](../planning/s1-plan.md)先补D13余项和分步教学，再评估显式栈/IR验证和native调用/清理，不立即扩大为完整LLVM/MLIR/GPU工程。重大核心语义取舍仍提交具体理由、备选、成本和影响；常规步骤沿已有授权自主推进。
