# S3：cold 减少了真实位置写入，但本次测量未显示加速

2026-12-04。main 基线 `f0cbb28ca706e7fb787eee8e62d3511ebc171d251130e3baeb05ca3980e99fb1`，开始时工作区干净；再次fetch确认与远端一致。语言仍为S0。本轮没有修改生产编译器、Core IR、native v2 emitter/runtime 或 eager 默认，也没有删减任何检查。

结论：cold减少了真实位置写入，但本次测量未显示加速；共同检查与句柄路径仍是主要wall-PC落点。wall-PC采样比例不等同于CPU周期占比，不能把几个百分点的差异唯一归因到分支预测、缓存或布局。eager保持默认，cold作为证据完整的未采纳候选保存。本项按当前范围收尾，不自动追加新的性能实验。

## 实际修改与证据入口

|修改|目的|实际输出|
|---|---|---|
|tools/span_analysis.py|不可覆盖批次；编译/汇编/采样/校准/聚合|[assembly-01](../evidence/s3/assembly-01/results.json)、[batch-01](../evidence/s3/batch-01/results.json)|
|tools/span_machine.py|读GNU反汇编、固定且核验的Span写入识别、迭代CFG与循环区域|[单次分析](../evidence/s3/analysis-final-single/results.json)、[批驱动分析](../evidence/s3/analysis-final-batch/results.json)、[低频校准](../evidence/s3/analysis-final-lowrate/results.json)|
|experiments/span-analysis/v1/sample_child.c|只启动/监督/采样自己的子进程，无目标插桩|[原单次采样](../evidence/s3/sampling-01/results.json)、[批采样](../evidence/s3/sampling-batch-01/results.json)、[10Hz校准](../evidence/s3/sampling-lowrate-01/results.json)|
|experiments/span-analysis/v1/batch_driver.c|人工测量驱动，重复调用同一生成对象64次|COFF指令区重命名前后字节相等；链接重定位另记，不是新CCL特性|
|tests/test_span_analysis.py、tools/verify_s3.py|ASLR/CFG/解析/仪器失败及Fault清理回归|[最终验证](../evidence/s3/verification/final-02/results.json)，24项Python实际执行|
|ADR0006、追踪/风险/目录/计划|方法、限制与全部旧ID/证据保留|[决定](../adr/0006-span-assembly-sampling-v1.md)、[实施及后续](../planning/s3-plan.md)、[文档核验](../audit/document-verification.json)|

各批次包含原始命令、stdout/stderr、源文件和生产记录器快照、结果/产物哈希。exe/object放target并保存构建方法与哈希，不把二进制作为源码提交。WPR失败日志与初步采样的不足均保留，没有挑选删除数据。

## 汇编定位

输入与S2的N=100000 map/filter/reduce源码字节相同。Rust GNU 1.100.1、GCC 14.2.0 MinGW、Windows x64/i7-13700HX；编译选项仍为`-std=c11 -O2 -fno-fast-math -ffp-contract=off -fexcess-precision=standard -Wl,--stack,8388608`。`-g`普通/DWARF两产物`.text`逐字节相等；完整GNU版本在assembly批次日志。64调用驱动另分配置，不与单次启动数据混合。

GCC把fn0内联进main。两策略的tick、put_ref、drop_ref、get_i64、clear_refs、allocate_ref、print_i64共7个公共辅助函数机器码完全相同。成功tick路径仍读取/比较步数、加一、写回，再返回；每个源程序运行仍为5,266,708步，输出、八项资源统计与清理一致。

|机器码静态范围|eager|cold|
|---|---:|---:|
|整个生成main bytes（含CLI/格式化）|11,904|11,376|
|整个main指令数|2,175|2,045|
|main内Span store静态站点|92|79|
|map循环区域指令数|177|161|
|map区域Span store站点|17|4|
|map区域条件分支站点|47|47|
|map区域tick调用站点|22|22|
|reduce区域指令数|101|94|
|reduce区域Span store站点|10|3|
|reduce区域条件分支站点|28|28|
|reduce区域tick调用站点|14|14|

站点数不是动态次数/耗时。区域来自真实指令CFG，并用GCC语义注释交叉核对：Context.span_start/end在栈偏移456/464，16-byte `movups`一次写入两字段。GCC还复用向量常量；eager的reduce循环区域没有RIP相对向量常量load，仍有10个Span store。这些是成熟GCC已做的打包/复用，不是CCL新优化。不能拿源级“两字段反复赋值”直接估计它的机器成本。

反过来，cold的真实store减少也没有消除每步的call/test/branch以及c.fault判断、句柄调用；map/reduce的上述关键站点数量不变。没有为得到更快结果合并tick、删除越界或溢出检查、改变顺序归约或错误时点。

## 无采样时间与仪器影响

单次进程组：5预热、40测量/配置，随机交错，输出与解释器差分。批驱动组：5预热、20测量/配置，每进程完整调用64次，先求该进程所有调用的内核均值，再跨进程求中位/IQR。内核仍包括payload分配、复制和清理；完整受监督子进程wall含启动、Context初始化和输出，不是正常CLI启动性能排行。

|配置/未采样|eager内核中位 ms|IQR ms|cold内核中位 ms|IQR ms|
|---|---:|---:|---:|---:|
|单次进程|7.64125|0.38920|7.95315|0.49698|
|64调用批驱动，50Hz实验的对照|7.27498|0.24668|7.50399|0.14609|
|64调用批驱动，10Hz校准的对照|7.03069|0.42450|7.31820|0.40721|

这些批次的cold中位数仍高约3%–4%，不同批次绝对值不合并。单次未采样配对bootstrap的cold/eager中位比值约1.0395，95%描述性区间0.9978–1.0644；低频批对照约1.0369，区间1.0194–1.0652。没有热/功耗控制、只有一台机器，bootstrap也不是微架构因果证明。

50Hz批采样出现观测者效应：eager的采样/未采样配对比约0.9708，95%区间0.9588–0.9843，不能称“负开销”或“无扰动”。没有抹去它，而是补10Hz和timer-only组：

|10Hz批配置|eager内核中位 ms|cold内核中位 ms|
|---|---:|---:|
|不唤醒/不取PC|7.03069|7.31820|
|唤醒、暂停/取PC/恢复|7.10056|7.23164|
|同样唤醒/查询模块，不暂停线程|7.10933|7.29395|

10Hz的取PC/timer-only配对中位比eager为1.0032（95%区间0.9873–1.0403），cold为0.9902（0.9744–1.0069）。每个测量进程记录的暂停总时间中位约260/221微秒；含额外定位样本的暂停/wall中位约0.051%/0.044%。这说明暂停量受控，但定时唤醒/调度/频率等观测者影响仍不能当零，也不能以采样组替代未采样性能结论。

## PC观测与丢失边界

|批驱动50Hz，地址已定位的生成程序内样本|eager|cold|
|---|---:|---:|
|tick函数|254|295|
|tick调用或紧接的test/条件跳转|237|144|
|c.fault判断及紧接跳转|136|145|
|put_ref/drop_ref|147|195|
|checked get|43|51|
|Span store指令|17|2|
|生成入口其他指令|122|157|

表内合计956/989，外部模块另84/91；10Hz补充结果也以检查/句柄观测点为主。它们是wall-PC落点，不是精确cycle分摊，更不是某条store在乱序CPU上全部成本的百分比。原单次采样外部/启动占大多数，正是增加批驱动的原因。

取上下文失败不隐去：单次50Hz共60/69次，早期记录器只有计数，不能追溯伪造errno；批50Hz为3/6次，批10Hz为0/1次。新记录器保存失败阶段、Win32错误及线程退出状态，观察到SuspendThread错误5；部分仍为STILL_ACTIVE，因此不一概声称已证明是退出竞态。历史记录中采样循环未报告恢复失败或外部超时；首次启动的ResumeThread返回值当时未检查，属于已记录的验证缺口，后续定向修复不追溯称为旧批次已有。循环内每次成功暂停均调用恢复。超时强杀的fixture只验证外部监督，不承诺被终止进程的析构。

## 测试、保留范围与后续

24项Python通过，含原15项和9项新分析/监督回归：Windows源码/真实指令解析、ASLR定位、5001节点迭代CFG、Span布局拒绝、目录越界拒绝、日志拒绝覆盖、外部超时、采样/批驱动中的E_STEPS位置及有序清理、timer-only不暂停。单次批2180个受监督运行；64调用50Hz批140进程/8960次完整调用；10Hz批210进程/13440次调用，均逐调用核对解释器输出和适用统计。

原Rust产品及既有测试文件逐字节匹配S2，编译器Debug/Release镜像哈希也相同，因此沿用S2各65项Rust结果，未把它们写成本轮重跑。原始规范哈希、890个旧需求ID、9136份旧证据保持；新USR28单独追踪。D13继续Recommended，易学性无新真人复测，开发Agent工作不计CCL认知/自改。

当前结论仅限于真实store减少、未显示加速及wall-PC落点；不以这些观察宣称已完成CPU周期归因。未决原因保留。后续只有在具体性能需求和可用测量条件明确时，才另行安排有范围、有退出条件的研究。本轮不自动追加PMU、布局敏感性或新的计步优化实验。

复现使用新批次名，旧目录会拒绝覆盖；Windows GCC/objdump/objcopy/addr2line及已构建release前端为前提：

```powershell
python tools/span_analysis.py prepare --run-id my-assembly
python tools/span_analysis.py batch --run-id my-batch --build-id my-assembly --repeats 64
python tools/span_analysis.py sample --run-id my-samples --build-id my-batch --measure-trials 20 --profile-trials 30 --interval-us 100000 --calibrate-timer
python tools/span_analysis.py analyze --run-id my-analysis --build-id my-batch --sample-id my-samples
```

`verify_s3.py`是本次已存证据/样本的关联验收器，直接读取文中批次；新参数实验先单独存证，不能覆盖原批。方法/备选/成本/官方API依据见ADR0006。


收尾修订：根据后续评审收紧标题与结论；原报告字节保留为[历史副本](../evidence/s4/prior-review-source/docs/reports/s3-span-analysis.md.txt)，原始测量批次完全不变。采样器首次ResumeThread返回值的守卫修复仅运行[3项启动回归](../evidence/s4/startup-fix-01/results.json)，未重跑长基准。
