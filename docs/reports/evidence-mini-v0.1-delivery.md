# 证据推导与全量失效重算微型样机 v0.1

2026-12-04。以已验收main `40f8052074c15210c5978450549222bbef407f93101c235c1457dd57eaa67391`为起点；开始时远端/本地一致，工作区干净。本轮独立任务的工程与有限实验已通过，未修改语言核心、运行时、registry、native lowerer或S6入口。

## 工程交付与实际入口

[中文CCL程序](../../examples/evidence-mini/evidence.cclng)和[英文程序](../../examples/evidence-mini/evidence-en.cclng)各370行、21函数，使用已有Array<I64>、函数、循环、条件、借用/拥有规则、整数输入及输出。候选检查、搜索、状态更新和四状态判断实际发生在CCL程序内。Python生产宿主没有解释事件、检查证明或维护该世界状态；[viewer](../../tools/view_evidence_mini.py)只格式化CCL输出。

[简短使用说明与三份事件](../../examples/evidence-mini/README.md)。直接复用原S6固定构建入口，分别选择两条路径：

```powershell
python -X utf8 tools/run_program.py examples/evidence-mini/evidence.cclng --mode interpret --input examples/evidence-mini/demo.txt --steps 20000000 --json | python -X utf8 tools/view_evidence_mini.py
python -X utf8 tools/run_program.py examples/evidence-mini/evidence.cclng --mode native --input examples/evidence-mini/demo.txt --steps 20000000 --json | python -X utf8 tools/view_evidence_mini.py
```

也可在原窗口打开evidence.cclng、绑定demo.txt，显式解释/本机运行。窗口没有新认知界面，仍显示整数记录；小示例通过原默认预算，全部控制上限同时达到的用例需要上述显式步数预算。超预算是Fault，不会自动回答未知或切换路径。

示例6次查询依次为`未知、仅正支持、冲突、仅负支持、冲突、仅正支持`。撤销证据#1 v1后，原候选拒绝；重新加入v2后，旧v1候选仍拒绝。最后的当前正依据为`(0,v1),(1,v2)`。真实[格式化输出](../evidence/evidence-mini/final-01/view-real-output.stdout.log)包括：

```text
查询#2 R(0,2)：冲突（状态版本3）；正依据[(0, 1), (1, 1)]；负依据[(2, 1)]。
候选#1 拒绝：证据已撤销，失败引用序号2，状态版本4。
候选#2 拒绝：证据版本不匹配，失败引用序号2，状态版本5。
查询#5 R(0,2)：仅正支持（状态版本6）；正依据[(0, 1), (1, 2)]；负依据[]。
```

输出保留状态版本和实际使用的基础证据ID/版本，加入/撤销记录保留来源、符号和端点。当前槽只保留最新版本；历史版本信息在事件和更新输出日志内，可重放，不提供随机历史查询或跨运行持久记忆。

## 固定规则、选择与成本

[短设计v0.1](../cognition/evidence-mini-v0.1.md)先于实现记录操作码、字段、编号、输出、错误、预算和唯一关系语义。正支持为基础边或非空路径；显式负支持只作用同一命题；不默认反身、负传递、逆否或矛盾爆炸。上游冲突不取消一条确有基础的正路径，记录所用前提；来源不产生可信度。

CCL每次查询在当前有效基础正边上重新做有界BFS，输出一条真实路径；收集同命题所有有效显式负证据。每次成功加入/撤销推进状态版本，输出111全量失效记录。没有查询缓存或依赖定位算法，故准确名称是**全量失效／重算基线**。撤销后仍会找替代路径，不以失效一条路径代替判定整个命题无支持。

候选逐条检查基础证据存在/有效/版本/正号/连接，末尾检查终点；不能引用派生结果或候选自证。候选无效为正常拒绝；结构越界/缺字段/身份重复等为900协议错误并停止；运行时失败沿用Fault。协议错误是CCL应用记录，原CLI仍退出0，不能只看退出码判定完成。没有通过越界或除零制造诊断。

BFS、传递闭包、版本戳和事件重放是成熟方法，本轮不将其冒称CCL原创。选全量失效的理由是有限世界便于完整核对；依赖索引、增量更新或持久图会增加协议、生命周期与正确性成本，均未实现。扁平545项状态和6项计数避免新增记录类型，但字段索引与校验代码增加开发/维护负担，不能据此声称低学习成本已验证。

[独立评价器](../../experiments/evidence-mini/v1/reference.py)使用字典保存证据，**每次查询从当前基础边重新算非反身初始化的传递闭包**，与CCL的扁平数组/BFS实现分离，不导入或翻译CCL的检查/更新代码。它检查实际证明有效性而非要求某条固定路径；不同合法证明、重复真实基础边构成的有限路径均允许。独立指实现/职责分离，编写者仍是本轮同一工程Agent，不冒充独立人类团队或形式化证明。

## 冻结及真实验证

```powershell
python -X utf8 tools/verify_evidence_mini.py --phase directed --run-id my-directed
python -X utf8 tools/verify_evidence_mini.py --phase freeze --run-id my-freeze --directed-report docs/evidence/evidence-mini/my-directed/results.json
python -X utf8 tools/verify_evidence_mini.py --phase final --run-id my-final --freeze docs/evidence/evidence-mini/my-freeze/freeze.json
python -X utf8 tools/traceability.py
python -X utf8 tools/document_check.py
```

批次名须未使用，重名拒绝覆盖。实际采用directed-04 → freeze-01 → final-01：[冻结文件](../evidence/evidence-mini/freeze-01/freeze.json)固定12份规则/评价/生成/测试/程序来源，SHA-256 `51333502caa2d57ad6c8bf4ac77634295587d90d77275c4d73d3de388d231cbd`。冻结时尚未生成保留集；随后首次生成32个未用于调试的用例，种子3424526374，输入、生成器及冻结摘要逐一保存在[保留集清单](../evidence/evidence-mini/final-01/holdout-manifest.json)。实体/证据编号、关系组合、更正端点、查询时点及两种撤销顺序变化。种子公开、同一Agent开发，不声称密码学盲测。

[最终结果](../evidence/evidence-mini/final-01/results.json)134组真实解释/本机对照全部通过：60定向、32保留、30资源配置、4输入Fault、8成本样本（含2预热）。源码/IR/自动生成C、每个输入、命令、stdout/stderr、判断记录、源码/二进制身份及原始资源数据均保留。

|核对项|实际结果|
|---|---|
|评价器与展示测试|12项通过，包含全答未知不能通过、伪造接受、旧状态版本、当前版本配陈旧依据、不同合法证明与截断输出拒绝|
|定向世界|60例；人工预期覆盖直接/多步、缺前提、同命题负支持、冲突、解除、撤销、替代、独立重复、更正/旧版本、空/不存在/断链/错终点、自证/真实环|
|控制与协议边界|全部上限同时达到：16实体、64槽、128事件、32查询、16条候选路径；另有缺字段、未知操作、重复ID、范围、错更新版本等40个专用协议错误场景|
|保留世界|32例，335查询；未用于调试，冻结后程序/判定来源未改动；全部与独立重算一致|
|Fault/清理|31个预期Fault：18分配注入、2配额、5步数、1输出、1调用深度、4输入格式/空/UTF-8/I64；code/span/trace、独立输入位置、8项资源统计和释放顺序一致，结束存活payload为0|
|原入口|正常薄CLI两模式及隐藏窗口使用S6固定副本，完成新程序；窗口另验证数据行2与源码读取调用分离。隐藏窗口由工程驱动创建，不冒充重做整套S6正常启动验收或参与者试验|
|前端/本机|中英规范Core IR相同、check-ir成功；自动CCL Core IR→C→GCC，21函数最大242寄存器，处于既有有限子集；没有手工IR或新后端|

### 查询与证明指标

主对照是正确的当前依据全量闭包重算实现。语义指标只计60定向合法前缀及32保留世界的应答；协议首次出错后按规则停止，后续不算应答。资源故障专项单列，不将其转成未知；也没有剔除意外失败来抬高正确率。

|指标|定向|保留|合计|
|---|---:|---:|---:|
|查询状态正确|168/168|335/335|503/503|
|有支持查询正确完成（状态1/2/3且依据有效）|91/91|236/236|327/327|
|未知处理正确|77/77|99/99|176/176|
|冲突处理正确|38/38|45/45|83/83|
|无效候选正常拒绝|142|78|220|
|其中陈旧引用正常拒绝|5|64|69|
|无效或陈旧证明被接受|0|0|0|
|陈旧结论/依据冒充当前|0|0|0|

另有88个有效候选接受；不是将全部候选拒绝制造零误接受。没有以弱化“关闭检查/关闭失效”的版本作为主要对手，也没有做架构领先宣传。

### 实际成本与测量范围

环境：Windows 11 10.0.26300、i7-13700HX（16核/24线程）、物理内存16,886,378,496字节、Python3.12.10、MinGW-W64 GCC14.2.0。Rust/compiler/runtime/registry/原入口和native helpers与40f8052源身份一致，固定CCL exe摘要仍为`6063982ed5ddd615fbee493f1785a541a7523bc660ae5c3c04372dfa1c8d869f`。旧76项Rust×两配置按未变身份沿用，本轮没有重跑它们或不相关的大规模实验。

GCC保持原strict选项和全部检查，eager默认。本轮该程序emit-ir实测109.4032ms，GCC3501.1852ms，exe252,449字节；这是一次构建观测。正常S6薄CLI单次真实端到端观测：解释3044.7932ms、本机6372.8385ms，包含Cargo/哈希/复制，后者还含前端/C/GCC/运行；不将其当稳定性能比较。

|工作负载|执行步数|数组payload峰值|拥有数组分配|
|---|---:|---:|---:|
|15事件示例|73,306|5,760B|18|
|各上限同时达到|2,394,848|19,160B|99|
|16边环+查询，无候选|76,631|6,008B|5|
|同一世界+一条16引用候选|81,169|6,304B|6|

候选检查计数0→16，搜索槽计数均976；增加4,538个逻辑执行步，包含更长输入、协议范围校验、临时数组、检查和输出。峰值增296B对应额外37个输入整数；候选临时264B数组与查询scratch生命周期不同，不能把峰值差全部称为检查器内存。payload不含原输入cap+1字节快照、元数据或整个进程内存；资源工作集原值另在各运行记录内。显式clone计数0不代表所有元素写入/候选编码都“零复制”。

以下每组1次预热+3次实测，原始值均保留；数值为中位数[min,max]。两组顺序执行、样本少，不能隔离纯验证器时间：

|测量|无候选|加16引用候选|
|---|---|---|
|固定Rust CLI进程wall（含前端/输入/执行/JSON，ms）|149.9679 [139.5381,161.1164]|132.3045 [131.6005,141.2766]|
|已构建本机exe进程wall（含启动/输入/执行/JSON，ms）|14.3422 [12.0957,36.9464]|10.3099 [8.6766,49.6147]|
|本机内部运行计时（含输入/执行/输出缓冲，ms）|2.0406 [1.6099,2.2217]|1.4537 [1.3057,1.8099]|

原运行时字段名kernel_ns沿用历史，但这里包含IO/解析，并非纯计算内核。原results.json概括性measurement_scope中的“front-end”只适用于解释CLI；本机wall命令直接执行预构建exe。[测量标签澄清](../evidence/evidence-mini/final-01/measurement-scope-clarification.json)逐项说明，保留原字段、样本和判定不改写。记录的时间出现“增加工作却更短”，不能据此说检查免费、候选让程序加速，或已经确定某个硬件原因。可归因的时间开销和额外效率优势仍未验证；没有因此自动追加长基准、PMU、LLVM/GPU或优化工程。

## 工程完成与研究结论

工程：书面语义、定向及保留集、有效依据、两个执行路径、受控错误/清理和来源记录通过。它说明这些有限规则与更新机制可以由已有CCL表达和执行，保持结论和当前有效依据一致。

研究：没有观察或证明新架构、额外效率/可靠性/开发成本优势。BFS/闭包/版本戳不是本项目新发明；同一Agent实现的两套程序和有限随机用例也不是形式化正确性证明。基础“证据”由事件给定，不验证现实世界来源是否真实；候选来自输入，不是新模型生成或主动探索。零错误仅限这些输入和上限，不能外推现实世界零幻觉、持续学习或AGI。

状态只在单次运行中，采用全量失效/重算；未实现持久数据库、增量依赖更新、完整认知类型/运行时、自然语言事实判断、自主学习/探索/记忆巩固或递归自改。没有新增泛型/模块/String/网络/GPU/训练，也没有追加新人题目。Agent编写和修正程序不是CCL自己完成学习或自改。

## 修改、历史与退出

实际新增：docs/cognition协议、双语程序及三份事件、reference/cases/harness、评价/展示测试、verify/view工具、实施表和本报告；更新规范索引/README、验证与风险目录、需求生成器、文档检查及六份关联评审材料。编译器、输入运行时、所有权规则、native runtime/lowerer、S6实现均未改。

开发早期用应用函数名process（已注册别名）和局部名length（已注册别名）被原前端E_NAME拒绝；[development-01](../evidence/evidence-mini/development-01/check.stdout.log)与[development-02](../evidence/evidence-mini/development-02/check.stdout.log)保留当时源码和失败输出。修正应用名称，没有更改编译器绕过规则。directed-01至04、评价器开发日志、冻结及最终批次全部保留，未把旧批次冒充最终源码已测。成本标签澄清也单列，不重写原始数据。

全部[29,220份此前已发布证据](../evidence/evidence-mini/historical-evidence-manifest.json)、[897条需求身份](../evidence/evidence-mini/prior-traceability-identity.json)、两份原始规范及既有完整目标状态保留。新需求USR-20261203-35与D09/G-09/G-11及CCL-12相关旧ID关联；既有完整状态仍不升级，仅记录本次用户程序实验的子集证据。矩阵共898条，原规范阶段/完整阶段和持久状态未实现边界保留。精简输入/预期/代码/证据见[实施表](../planning/evidence-mini-plan-v0.1.md)。

[文档核验99项通过](../evidence/evidence-mini/governance-01/document-check.stdout.log)，逐项结果见[document-verification.json](../audit/document-verification.json)。requirements.csv、source-map.json、matrix-summary.json、validation-catalog.md、risks-and-research.md及document-verification.json六份关联材料均已更新；旧目标的完整状态/规范阶段/完整阶段逐条与基线比较一致。

S4–S6和40f8052验收不重开；五项范围说明继续有效：固定CCL exe而非完整Python/C/GCC后端快照；进程创建与初始化分别记录；旧Rust测试按来源身份而非新跑计数；Cargo/哈希/复制/批次保存有工程成本；成功/失败及旧需求身份完整保存。D13保持Recommended，认知/持续学习/递归自改和其他长期目标状态不变。

本轮按独立有限任务退出。后续如有具体需求，可分别定义增量失效定位、更多规则或持久重放的独立实验及退出条件；当前不自动启动这些工作。
