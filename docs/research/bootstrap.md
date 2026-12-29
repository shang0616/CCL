# 完整自举、可信边界与跨层控制

[长期目标 N13–N15](../../SPEC.md#n13-完整自举与自主实现) · [按运行职责撤依赖](#哪些依赖需要优先撤去) · [当前清单](../planning/current.md)

**阶段结论**　[缩减引导](#缩减首个镜像)已将构建、编译、任务、中文指认和约定重放交给 CCL。给定种子后可撤去外部语言工具。仍须信任初始程序和源，控制整套产物的发布与恢复。[旧工程入口](#哪些依赖需要优先撤去)保留 C++ 对照。

### 缩减首个镜像

[源包](../evidence/root/b01/CCL-Root-1.zip) · [用法](../../root/使用说明.txt) · [合同](../../experiments/root/contract.json) · [账本](../evidence/root/index.json)。**范围与下文 Suite 相同。** 将只处理文件的[小编译器](../../root/base.cclng)和[恢复完整构建器的程序](../../root/lift.cclng)分开。前者重新编译自身并与给定副本逐字节比较，仅可发布 `mirror.exe` 与 `lift.exe`。后者仅可发布 `start.exe`。每次启动由调用者决定。各阶段共用整数、向量、检查及文件发布机制。[较小的发射器](../../root/emit.cclng)拒绝标准流操作，之后恢复的完整编译器仍支持标准流。

**效果。** [实际净重建](../evidence/root/v01/result.json)从 32 份源与资料和唯一可执行输入开始。初始程序从 75,264 缩至 54,272 字节，减少 27.9%。仅用新镜像和源在另一空目录重建，47 份文件逐项一致，原 11 项工具未变。另由人改写[构建顺序](../evidence/root/v01/changed.cclng)，只有这份源及 `start.exe`、`build.exe` 改变。同一份损坏的登记模块使两个版本均以 2 退出，正常次序先产生 9 项，反序先产生 2 项。部分产物一律隔离。自描述变动、占用镜像和两种非法流操作均未发布错误的下一阶段。没有启动自主修改。

**信任。** [首次生产](../evidence/root/b01/result.json)分别由旧 C++ S0 解释器和 Forge 编译的本机程序执行 CCL 发射代码。[S0 输出](../evidence/root/b01/execution.json)与另一路逐字节相符后才运行。前两批共 24 次调用、2.884 秒。冷启动只需 Windows x64 和包内输入。源切片、文件槽和角色由人给定。可执行输入较小，但共同的发射代码仍可能有错。未证明种子最小、源码本身无误或整套发布原子性。

### 旧编译器能否构建改过的编译器

[换代源包](../evidence/root/v02/CCL-Renew-1.zip) · [分步操作](../../root/换代.txt) · [事前约定](../../experiments/root/renew.json) · [逐项回执](../evidence/root/v02/result.json)。直接把改过的源交给旧镜像会在自检处停止。维护目录保留旧源和旧镜像，另由[专用 CCL 入口](../../root/renew.cclng)把修改后的源编译到新文件。外部核验侧再用此前由 CCL 重建的 Forge 走字节流路径，全文件对齐后只把新镜像交给空白的新版本目录。用户可保留全部旧件。换代实测 10 次调用、0.834 秒，未调用 C++ 解释器或外部编译工具。

变更由开发者写入[新编译器](../../root/reuse.cclng)。两次发射共用缓冲区和工作区，按旧区域分配指令少申请 `(69000 + 540000 + 2) × 8 = 4,872,016` 字节。这个数是分配量推算，未测得相同的驻留内存降幅。新旧程序各 54,272 字节，字节不同。交叉错配旧源与新程序、新源与旧程序均以 2 拒绝且没有发布。新版本自检、重建与再核对成功，47 项里只有入口源和两份编译器镜像改变，其余 13 个程序相同。没有把新编译器预装在源包，也未安装到默认入口。原始批次及修订均可通过 `python -B -X utf8 tools/traceability.py` 离线核对。

### 恢复时能否沿用一整套结果

只有已独立保留可信快照时才能比较。[离线观察包](../evidence/witness/v03/CCL-Witness-1.zip)使用 Root 的小编译器，在**另一个**目录由 [CCL 发射器](../../witness/emit.cclng)生成 8,704 字节的[比对程序](../../witness/main.cclng)。按[操作说明](../../witness/使用说明.txt)提供静止的 `r` 和 `t`，只比较 15 个程序、`p/000` 和 64 个登记槽。不执行任一侧程序，不依赖宿主哈希推断相等。入口把文件写请求导向退出 9，保留原生端口的导入表。负对照实测拒写，未证明对任意原生程序的隔离。正常进程退出后仍要读取四行结果，只有首行 0 表示列举范围内一致。没有替用户决定切换。

**[28 对实测](../evidence/witness/v03/result.json)。** 两代产物一致，逐项改变 15 个程序均能定位。先前留下 9 项和 2 项的两个目录分别缺 `keep.exe` 和 `view.exe`。批次含无参考程序、标志损坏、断号、短行和分叉。参考保留六条登记、另一边只剩两条时，返回截短，差异从第三条开始。反过来只报多出待验后缀。**两边一起退到两条时仍报告相同**。不推断语义正确、历史最新，未覆盖 `w` 队列、源码、额外文件和比对之后的变化。

**[成本与失败](../evidence/witness/index.json)。** [首批](../evidence/witness/v01/result.json)错误地把空输入交给要求非空的整数绑定。[次批](../evidence/witness/v02/result.json)外部计量按 `start.exe` 文件名把比较误计为构建而提前停止。末批把同字节文件独立放入仅含它自身的目录计量。三批 55 次调用、4.307 秒，临时目录合计 48,468,045 字节。保留[合同](../../experiments/witness/contract.json)和[外部测量脚本](../../experiments/witness/check.ps1)。剩余预算不足以追加全批，复核读原始记录。单独使用比对程序不需要这些脚本。

### 独立试验包的重建边界

[单种子源包](../evidence/suite/b02/CCL-Suite-1.zip) · [操作方法](../../suite/使用说明.txt) · [合同](../../experiments/suite/contract.json) · [原始账本](../evidence/suite/index.json)。适用范围为 Windows x64、可信私有 NTFS 目录、分行字节流及可容纳编译器本身的有限语言。旧版完整前端、终端显示、JSON 档案和真实外部操作均不在这一范围。

**工具链。** 29 个输入中只有 `start.exe` 可执行。给定这 75,264 字节后，[构建器](../../suite/build.cclng)用 CCL 组合 64,743 字节的自身描述，完成语义检查、指令生成、导入绑定、落盘和逐字节复核。[换代](../evidence/suite/v02/result.json)在新目录得到相同的 11 个程序，包括构建器、两个编译入口和八个应用或工具。Direct 七个既有目标与 Turn 的内存会话原样重现。构建器在新镜像中重定位两处文件槽边界，旧指令形式必须各匹配一次。该办法依赖当前发射器，不能作为未来指令选择的限制。文件名、顺序、可写范围和调用许可仍为人工规定。

**新程序。** [文件编译器](../../suite/target.cclng)单独读取 `program.cclng`，只新建并复读 `program.exe`。[新样例](../../suite/sample.cclng)与标准流版编译结果相同，六组输入按另一种分段算法核对，包括并列最长段和整数端点。无权使用文件原语、源码缺名或占用输出时拒绝。[仅留下编译器和编译器源码](../evidence/suite/v03/result.json)也能生成 Forge，继而重建自己、队列、连接器和布局检查器。工具运行不调用命令解释器或外部编译工具。仍信任初始二进制及来源、Windows 装载和文件语义。整批构建不原子，失败产物一律不用。

**中文指认。** [流后端](../../turn/stream.cclng)从 UTF-8 管道逐行读取，Windows 提供字节收发与[随机数](https://learn.microsoft.com/en-us/windows/win32/api/bcrypt/nf-bcrypt-bcryptgenrandom)。[CCL 会话](../../turn/desk.cclng)核对编码、范围、有效依据及解释，只有逐字确认本次预览才修改内存副本。确认码不鉴别人身身份。规则和六种解释由人提供，未验证自主习得。[Turn 原始构建](../evidence/turn/t02/result.json)与[脱离外部调度的重建](../evidence/turn/t03/result.json)得到相同的 27,136 字节程序。六项状态与旧数字内核对照。保留截断、超长、错误编码、跨会话复用和旧码拒绝。[Turn 账本](../evidence/turn/index.json)的 379 次输入含重复回归。

**明确登记才保存。** [持久入口](../../suite/profile.cclng)按[格式](../../experiments/suite/profile.json)重放事件。实测六条命令保存六个 184 字节文件，展开为八行。最后一次更正同时撤回两个旧根、建立新根。重启回到访客，原文、临时问题和确认均未恢复。相同目标对访客按第 8 行预览 `X|XY`，对小林按第 5 行预览 `X|YX`。过期进程在另一进程写入后拒绝继续，重算校验和的非法撤回与错误更正长度均被拒绝。第 64 行后拒绝登记，已有依据仍可读。**只复制最初两条到新目录会重现更正前判断。** 进程内旧前缀可比较，进程间没有独立留存就不能辨别合法截短。不得据此自动更新真实记忆。

**反例和成本。** [初次交叉生成](../evidence/suite/b01/result.json)因与原解析函数重名被拒，[改名后](../evidence/suite/b02/result.json)通过。[首次验证](../evidence/suite/v01/result.json)的注错器误读刻意留空的槽，修正后另批验证。五段计量共 3.442 秒，55 次普通调用及 13 个交互进程，含 9 次构建或复核入口，均保留 PATH 为空的实际子进程记录。数字只描述本次机器和材料。存储、重放和轮询仍有成本。外部 PowerShell 测试及 Python 治理不进入运行包。验证程序、编译器和手工协议可能共享盲点，无独立人员背书。

**单独核验起始镜像。** [外部对照](../../experiments/suite/origin.json)不运行原生工具链，独立切分源码并由旧 S0 直接解释 CCL 发射代码。[首批](../evidence/suite/v04/result.json)因 PowerShell 变量大小写别名把比较缓冲区转成字符串而失败。[修复后](../evidence/suite/v05/result.json)核对全部 75,264 字节，前后两份原始输出均与包内镜像一致。共增加两次外部调用、2.735 秒。单字节改动仅作数据比对。共同源错误仍可能穿过两条路径。

**复现入口。** 解压到新目录即可直接重建。技术复核可用 PowerShell 7 在新批次执行 `./experiments/suite/cold.ps1 -Run v06`。它从存档恢复启动件并逐项检查。首次跨接的来源另见 [Direct](#从单个镜像直接构建和接续) 与 [Turn 合同](../../experiments/turn/contract.json)。

## 按问题回查 B1–B27

每行链接到原始技术记录，内含合同、回执和失败。按单批查行号用 `python -B -X utf8 tools/traceability.py --lookup B17`。不同批次的“通过”只适用于各自的声明域。以下为对旧证据的复审，没有重跑。

|记录|实际增加的能力|仍由外部提供的条件及取舍|
|---|---|---|
|[B1–B3 引导与执行](../history/b01-03.md)|B1 用五条候选指令检查包括自身在内的程序。B2 重建 344 词的 MA 汇编器。B2d–f 做有界解释与临时表。B3 支持共享只读镜像和分层诊断。|MA 是人工设计的小语言。B2 的隔离重建可不用 Rust、Python 和 GCC，但仍带预编译解释器、脚本与系统库。B3 的故障位置依赖特定布局，另见[等差输入和成本泄漏](../history/fidelity.md#b3-只读复核)。保留小种子参照。|
|[B4–B5 逐份验译与交付](../history/b04-05.md)|取指前对照源、操作数与跳转，进程内消费同一份通过检查的产物。|正确翻译错误算法、源和产物一起替换都可能通过。保留独立来源与许可检查。|
|[B6–B7 生成是否必要](../history/b06-07.md)|B6 暴露错接与合法换名误拒，83/84 中断。B6b 在最长复用窗才收回生成步数。B7 保留核验器未完成分类的反例。|手给循环与独立直接验译仍有优势。停止把展开、同长度或核验器由自己生成当作进步。|
|[B8–B12 对象构造](../history/b08-12.md)|B8 编码受检整数叶，B9 封装静态对象，B10 由实物核对跨对象引用，B11 在单节生成侧撤去 GNU as，B12 一次生成一对对象。|ABI、格式、范围和来源清单人工给定。B9 空输入、B11 宿主状态中断均保留。没有完成链接、装载和本机执行，保留字节样本作后端回归。|
|[B13–B15 修订和逆查](../history/b13-15.md)|B13 可在一次调用中复用未变对象。B14 从字节核对运算与故障出口。B15 撤去宿主切片，38 项中局部符合 22、整组符合 16。|全算仍是基线。局部步数下降未证明墙钟优势。相同返回可掩盖故障顺序和邻接破坏，保留整组核对。|
|[B16–B19 从真实源码提取](../history/b16-19.md)|B16 提取受检算术，B17 扩到前段短路与动态寻址，B18 生成物参与下一次提取，B19 按调用要求选表。|B16 两次中断、B17 条件分组丢失、B19 中断和续行保留。有限清单也能选表。停止扩充专用匹配器。|
|[B20–B24 交接与逆向验证](../history/b20-24.md)|B20 由调用链定传参，B21 输出完整受限消费者，B22 撤去阶段间转运，B23 从定义生成表，B24 逆查循环翻译并区分未核完。|B20 首次扫描失败。B23 只看获准项少 26.17% 步，计迟拒后合计多 7.31%。B24 改执行片段后局部核对仍可通过。保留早拒与外层整件核准。|
|[B25–B27 跨程序使用](../history/b25-27.md)|B25 同一生成器与另一 CCL 检查器覆盖多参数读取。B26 核对同值异读取与首错。B27 将产物接入 B14 和 E1。|B25 原批 23 次后中断，4 项另补。只覆盖人工限定的语法、布局与新合成输入。历史 E1 未重测。保留核验和原函数，停止把逐次读表作为默认执行路径。|

自汇编、验证一次转换、受控替换和初知独立改进程序是四个问题。现有链可以给未来主体提供修改点、首错、版本绑定和回退对照。目标、原语、正确语义、候选空间和大部分测试由人给定。没有证据说明主体会自行找出哪个工具值得改、提出新算法或验证自己的学习规则。见[能力判据](knowledge.md#分项举证不设单一成长分数)。

## B27 多出的工作在哪里

从[原始进程回执](../evidence/b25/integration/raw.jsonl.gz)独立读取十对 original 与 silent 的 stdout.stats，按同输入相减。调用次数来自相应带记录版本，[逐项账](../evidence/b25/integration/results.json)及[复核报告](../evidence/b25/review/report.json)可交叉核对。另一 AI 代理从基点原帧单独复算，未运行新实验。以下量度限 Windows x86_64 GNU S0。

|任务|直调步数|静默替换步数|增加步数|每次新增的三个 I64 数组，字节|
|---|---:|---:|---:|---|
|B14 四组|6,778|15,798|5 × 1,804|392 表 + 8 实参 + 512 栈|
|E1 六组|17,547|282,032|313 × 845|184 表 + 16 实参 + 512 栈|
|合计|24,325|297,830|273,505|累计增加 227,416 字节|

- **测得**　10 组总步数变为 12.24 倍，E1 占增量 96.70%。B14 短输入跳过读取，额外步数为零。S0 数组分配从 41 次增至 995 次，累计载荷从 7,024 增至 234,440 字节。各次均释放，单次执行最大同时存活载荷由 824 增至 1,536 字节。累计量不能当成峰值或进程内存。连接四份程序另用 2,328,522 步。累计进程时间 1.385 与 1.376 秒含启动，无法判速度改善。
- **可解释的部分**　[连接器](../../examples/b25/link.cclng)把表和实参作为数组字面量嵌在调用内。[执行片段](../../examples/b25/reader.cclng)每次构造 64 槽栈，并在已有解释器中逐项取码、分派、读写栈和检查下标。按 [S0 计步](../../runtime/interpreter.rs)，数组指令及逐元素填充对应 954 + 227,416 ÷ 8 = 29,381 步，占新增步数约 10.74%。这是源码推算，未含求实参和构造常量。其余 244,124 步没有逐项归因。不能把 12.24 倍解释成分配耗时、动态分派耗时或 CCL 固有代价。
- **若成本成为阻碍**　同一语义与输入，依次比较原函数、现有解释、仅复用只读表、再复用隔离栈、从同表生成直线计算。按次核对取数、首错、配额拒绝和跨调用污染。计编译与复用盈亏点。若只需在修改时核验，运行时保留原函数。没有实际热负载，先不造新后端。

## 哪些依赖需要优先撤去

先确定复现的是哪一条路径。原生包和兼容入口共享部分计算语义，初始依赖与档案格式各自独立。

|操作|需要什么|不能据此推断什么|
|---|---|---|
|[Root 重建](#缩减首个镜像)与 [Renew 换代](#旧编译器能否构建改过的编译器)|Windows x64、可信初始镜像、指定源码、私有 NTFS 目录及调用者分步启动|没有验证零二进制起点或完整兼容前端。|
|[Witness 比对](#恢复时能否沿用一整套结果)|可信比对器、独立留存的参考和静止的待查副本|相同不代表最新。它不校验 `w` 任务，不切换版本。|
|初始镜像的[来源复核](../evidence/suite/v05/result.json)|历史 S0 解释器执行 CCL 发射代码，外部工具核对原始字节|此项独立核验另计成本，原生包日常重建无需重跑。|
|[兼容入口](../../tools/core.ps1)从仓库构建|Windows PowerShell、MinGW-w64 g++、GNU 链接器，专项检查另用 PowerShell 7|舍去 Python 与 Rust 后仍有 C++ 引导职责。|
|[完整仓库检查](../../README.md#本地检索与检查)|Python、Git 和完整历史|治理通过不等于语言、智能或自举目标全部验收。|

### 兼容入口的职责

[旧组织器](../../experiments/reuse/series.py)用 Python 组织实验，[前一版](../../examples/chuzhi/main.rs)将调度移入 CCL，依赖 Rust 构建。仓库根两个启动命令从 14 份输入构建，同一个程序按文件名选择 CCL 或初知。下表只描述这条兼容路径。

|职责|已验证边界|尚未撤除的依赖|
|---|---|---|
|计算与调度|[队列](../../examples/relay/main.cclng)选择试验和续跑。[晚到回执](../../examples/chuzhi/live.cclng)处理代次、撤回、冲突与重放。[指认](../../examples/chuzhi/desk.cclng)复用 [sensebook](../../examples/sensebook/main.cclng)计算范围、更正与替换。|[宿主](../../seed/session.hpp)组合已知源码片段，解析有限中文，负责身份、显示与逐次确认。没有证明自主语言习得。|
|状态与效果|[快照绑定](../../seed/run.hpp)保留 1 MiB、10,000 项限制。CCL 计算新状态，拒绝不发布。|Windows 文件、协作锁与随机数。写同目录临时文件，核对旧版后替换。校验只防意外损坏，不能证明真实性、最新性或断电持久性。|
|控制流布局|[CCL 两遍布局](../../seed/layout.cclng)将块长和符号出口转为绝对指令地址。第一遍直接按基本块解释布局器，第二遍用所得指令带重建布局。同一来源 31 块、186 个指令位置，两代出口相同，再实际装配其他程序。|[解释器](../../seed/run.hpp)按块边界独立核对每个目标，交换两条分支必须拒绝。首遍和后续共用前端与操作语义，可能有共同错误。|
|引导与重建|Windows x64 可单独运行，两个入口仅加载系统组件。|[C++20 引导](../../seed/build.ps1)仍提供语法、类型、IR、资源管理与虚拟机。构建用 PowerShell、MinGW-w64 和 GNU 链接器。布局两代相符只验证该组件。下述原生路径不替换这两个默认入口。|

### 直接运行与接续

[合同与字段](../../experiments/live/contract.json) · [兼容入口索引](../evidence/seed/index.json) · [跨版本接续](../evidence/seed/resume02.json) · [认知判断](knowledge.md#晚到的观察改变什么)。在根目录执行 `tools/core.ps1 -Check` 后使用新目录。

```powershell
$app = '.\target\seed\chuzhi.exe'
$d = (New-Item -ItemType Directory "target/session-$([guid]::NewGuid())").FullName
& $app --relay examples/relay/start.ints --state "$d/queue.ints"
1..3 | ForEach-Object { & $app --relay - --state "$d/queue.ints" }
'0 1 9 1 1 4 1 2 3 4 5 17' | & $app --live --state "$d/events.json"
'1 2 9 1 1 1 2 3 4 5 17' | & $app --live --observe --state "$d/events.json"
```

队列倒数第二行 1 表示完成。实时模式每行一个请求，首数为预期修订号，响应首数为当前修订号。操作 0 查询，1 新任务，2 原始回执，3 撤回，4 恢复。后面三种须单独给进程 `--observe` 权限，仅限可信本地模拟输入。不同模式用不同文件。回执末三项为状态、值和有效来源掩码，例中从 `0 -1 0` 变为 `2 17 1`。保留至多 320 条任务事件或 256 条约定，不自动丢弃历史。进程失败时先查实际状态，不能假定投递失败等于未提交。

**重建与反例**　按[合同](../../experiments/seed/contract.json)和[布局检查](../../experiments/seed/control.json)，用 PowerShell 7 执行 `./experiments/seed/clean.ps1 -Out "target/clean-$([guid]::NewGuid())"`。仅复制 14 份构建输入和 5 份启动与测试文件，解压到两个空目录。[同机两次构建](../evidence/seed/clean04.json)各通过 41 次隔离调用，每个入口 1,836,544 字节。损坏布局器后拒绝沿用旧产物。本地复用核对源码、驱动、参数和两份输出，不能覆盖所有系统头文件或证明编译器可信。相同工具和源码重建的可重复性不能外推到其他环境。

**兼容范围**　[15 次隔离调用](../evidence/seed/proof03.json)与[原版](../evidence/live/proof01.json)对照，除一次性确认码外标准输出一致，队列四段与原记录一致。另用旧版档案副本实际恢复、查询和续写。[外部差分](../evidence/seed/diff05.json)用旧程序作对照，121 份规范化 IR 一致，22 份诊断码一致，含 16 份未单独指定语言。28 次运行对照中 22 次成功、2 次除零、4 次静态拒绝。保留旧版 85 项回归原判，不能把对照数当成新版本完整验收。Windows 字符分类、清单语法子集、浮点格式、诊断细节未证普遍等价。外来 IR 仅检查，不执行。

**排除项**　[首次对照](../evidence/seed/diff01.json)误放参数，双方全报 E_CLI，已排除。[首次净构建](../evidence/seed/clean01.log)误将 GCC 搜索前缀置空，[第二次](../evidence/seed/clean02.log)命令行继承了不兼容的 PowerShell 模块路径。分别改为移除该环境变量和隔离系统模块路径。[边界回归](../evidence/seed/check03.json)发现原对照禁用了项目发现，漏掉越过仓库边界读取清单的问题。已改为在最近的仓库根停止，显式指定仍可跨越。[路径核查失败](../evidence/seed/entry02.json)来自测试器误删转义字符，保留原输出并改为只剔除真实回车。全部旧批次与[入口副本](../history/README.md#入口复现)保留。

### 早期原生入口复现

仅在复核 Forge 和 Cell 时使用。先从可信完整检出恢复[早期编译器](../../forge/使用说明.txt)，再在单独目录运行[会话示例](../../cell/使用说明.txt)。Windows 命令脚本在此负责重定向与调用。新试验优先使用 [Root](../../README.md#首次运行建议用-root-1)。

```powershell
$d = (New-Item -ItemType Directory -Path "target/native-$([guid]::NewGuid())").FullName
pwsh -NoProfile -File .\forge\recover.ps1 -Out "$d\forge.exe"
if ($LASTEXITCODE -eq 0) { .\forge\rebuild.cmd "$d\forge.exe" "$d\out" }
if ($LASTEXITCODE -eq 0) { .\cell\build.cmd "$d\forge.exe" "$d\ready" }
```

### 原生子集如何重建自身

[实验合同](../../experiments/forge/contract.json) · [账本](../evidence/forge/index.json) · [运行示例](../../forge/使用说明.txt)。限定 Windows x64、本地可信源码、重定向输入输出。此处的自举限于可容纳编译器自身的整数、布尔和向量子集。未冻结第二代表示。

- **第一份镜像。** [适配器](../../forge/prime.ps1)把源码每七字节打成一项，经默认 C++ 解释器运行 [CCL 编译器](../../forge/compiler.cclng)。CCL 完成词法、作用域、类型、借用子集检查、指令选择、区域分配、跳转回填、导入绑定和镜像生成。人工提供语法、分配策略和目标编码，初知未自主学会编程。[第四次](../evidence/forge/p04/prime.json)用 8,581,189 个解释步生成 38,400 字节。可从[原始输出](../evidence/forge/p04/execution.json)按固定摘要取回镜像。取回已知字节不能代替从源头重建。
- **从给定镜像开始。** [重建入口](../../forge/rebuild.cmd)用 Windows 命令解释器启动进程、拼接数据流和重定向，用系统 fc 比对字节。CCL [组合源码](../../forge/join.cclng)并编译两代自身及应用。构建和运行不调用 C++、Rust、Python、GCC、LLVM 或外部链接器。仍需可信镜像、Windows 装载与系统调用。实现依据为微软的 [PE 格式](https://learn.microsoft.com/en-us/windows/win32/debug/pe-format)、[x64 调用约定](https://learn.microsoft.com/en-us/cpp/build/x64-calling-convention?view=msvc-170)、[输入](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-readfile)和[输出](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-writefile)接口。内部栈约定自定。
- **排除机械复制。** [首批验证](../evidence/forge/v01/result.json)直接发起 80 次调用，含 20 次预期非零退出、9 次 C++ 参照。人工[改变小整数编码](../evidence/forge/v01/variant.cclng)后，下一代变为 35,840 字节并再次稳定。新旧两版编译队列所得镜像不同，四次接续与历史输出逐字节相同。换回原源码后两代恢复原镜像。只支持该干预，未验证自主改写或普遍等价。
- **实际接续。** [批处理](../../forge/batch.cclng)按[协议](../../experiments/forge/batch.json)重放已提交的合法转换。一次处理 12 个请求与 12 次进程接续的答案和末状态相同。两根同值为 17，撤第一根后仍为 17，来源掩码由 3 变成 2。两根冲突时保留未知。重算校验和仍拒绝从未发生观察的撤回。view 允许新任务及读取，observe 可录入模拟观察及撤回恢复。许可由调用方选择，旧展示区无权提交。文件真实性、最新性、并发和原子持久化未交给此路径。
- **检查器能漏掉什么。** [CCL 复核](../../forge/inspect.cclng)按[限定布局](../../experiments/forge/layout.json)解析本批镜像，检查节、导入和直接跳转边界。首个检查器与编译器共用引导。增设检查器后八个既有输出哈希不变，九个镜像的指令、直接转移和导入调用计数与外部 objdump 分别相符。十处独立损坏均拒绝，但**改动燃料常量仍通过**。修改样本只作数据读取。布局检查不验证操作数含义、栈平衡、权限真实性或语义等价，也不能隔离恶意源码。
- **失败和成本。** [首次](../evidence/forge/p01/execution.json)因标识处理触发守卫，[第二次](../evidence/forge/p02/load.json)镜像无法加载，改为相邻虚拟节并回填地址。[第三次](../evidence/forge/r02/alias.json)漏拒嵌套借用，延长实参借用后第四版拒绝。[带布局检查的净构建](../evidence/forge/a01/result.json)成功后，外部计数误把 Windows 盘符当指令。修正行识别后[复核原九个文件](../evidence/forge/a02/result.json)，没有重建挑样。各记录区间合计 8.518 秒，不含全部手动检查。首批直接子进程 CPU 合计 1.125 秒，未含孙进程。退出后未取得工作集峰值。未作性能排名。
- **使用限制。** 函数先声明后用，支持自递归，数组不逃逸，调用返回时回收区域。首行 `#bytes` 选择原始字节流，否则逐行十进制 I64。运行输入最多 128 KiB，整型至多 10,000 项，输出最多 1 MiB，堆区域 24 MiB，深度 64，调用与循环共用一亿次预算。检查器只收至多 128 KiB 镜像。计算失败不输出部分结果。写出期间的系统失败可能留下不完整文件，非零退出一律弃用。退出 1–9 依次为输入、除零或守卫、溢出、越界、深度、分配、输出、燃料、系统 I/O。完整诊断、浮点、Unicode 入口、任意对象链接及旧档案发布仍不在本合同内。

**复现**　[默认入口](#直接运行与接续)准备好后，在根目录用 PowerShell 7 和新目录执行。第一行可独立重做首个镜像，打包另从已存回执恢复。最后两行是外部核验，最后一行另用 GNU objdump。ZIP 时间戳可能不同，核对解包文件和输出镜像。

```powershell
$d = (New-Item -ItemType Directory "target/probe-$([guid]::NewGuid())").FullName
.\forge\prime.ps1 -Seed target/seed/ccl.exe -Out "$d\zero"
.\experiments\forge\package.ps1 -Out "$d\kit"
.\experiments\forge\verify.ps1 -Bundle "$d\kit.zip" -Reference target/seed/ccl.exe -Out "$d\trial"
.\experiments\forge\review.ps1 -Bundle "$d\kit.zip" -Out "$d\review"
```

**条件接续。** [CCL 前版检查](../../forge/handoff.cclng)按[合同](../../experiments/forge/handoff.json)比较两段完整历史。在[22 次独立进程输入](../evidence/forge/h01/result.json)中，写前丢响应仍给出同一提议，模拟写后重试识别直接后继，同修订号异历史、同值异根及撤销后的旧请求均不追加。三份损坏输入无输出。此处手工指定哪份档案为当前版本，未做磁盘写入。对照入口用打包脚本的 `-Handoff` 选项，按[接续示例](../../forge/接续.txt)运行。另计构建及测例 696 毫秒。

### 谁决定发布与恢复

[Cell 合同](../../experiments/cell/contract.json) · [入口与限制](../../cell/使用说明.txt) · [证据索引](../evidence/cell/index.json)。仅适用于可信操作者、本机 Windows x64、NTFS 专用新目录和协作写入。每个目录至多 240 个事件。每次保存整份前缀、重放旧状态并保留过程文件，空间随代数可能二次增长。此处没有一般文件原语。

1. [版本选择](../../cell/directory.cclng)拒绝重复、断档和非法名称。[复原](../../cell/head.cclng)在拼接客户端输入前单独复核头与序号，移除历史展示。旧回执不能授予许可。
2. 上述前版检查给出提议。[第二份 CCL 程序](../../cell/gate.cclng)另查旧前缀、角色、请求与新记录是否逐项相符。它与提议方共用编译器和人工协议。它不证明展示区的答案真实。外部所有者选 view 或 observe，未授权时不增加观察。
3. [Windows 适配器](../../cell/step.cmd)负责进程、目录和文件效果。只把核准的临时目录在同一父目录内[重命名](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/ren)为下一个未使用的版本名，核对落盘结果后才回复。失去回复先查实际头。查询只能说明读到的版本，目录扫描期间可能发生新提交。

**实际后果。** [首次失败](../evidence/cell/t01/result.json)来自相邻命令进程选择了同名暂存目录，改为只使用创建成功的新目录，至多尝试 32 次。[第二次](../evidence/cell/t02/result.json)共 26 次外部调用，包含失败、过程控制与反例。[逐次文件](../evidence/cell/t02/frames.json)保留发布前被终止的提议、竞争落选的提议和获选的实际前缀。两个进程在改名前同时等待。测试器只在改名前后插入等待点，先后放行，先发布者在回执前被终止。另一方没有覆盖胜者。重新读取后重试返回 9，不重复写入。撤销一个同值来源后仍保留另一根的 17。故意给复核器越权、错请求和错前缀，均未放行。

**仍然失败的辨别。** 截取合法前缀 v0–v1 到另一目录，读到的结果与从未产生 v2–v4 时相同。校验和、版本连续与重放都不能证明这是最新历史。试验未验证断电持久性、恶意篡改防护或独立人员评审。手工给定协议和故障调度，不能据此宣称初知习得恢复策略。

**复现。** 以 PowerShell 7 组织外部打包和测试。包内可直接执行，或从给定镜像用 CCL 与 Windows 系统工具重建。[再次冷构建](../evidence/cell/b03/build.json)与[实测包](../evidence/cell/b02/build.json)的 37 个成员逐一相同。五个计量区间共 3.214 秒，含首次失败，无全进程 CPU 或内存峰值结论。构建不需要外部编译器，默认入口未变。

```powershell
$p = (New-Item -ItemType Directory "target/cell-$([guid]::NewGuid())").FullName
.\experiments\forge\package.ps1 -Handoff -Out "$p\base"
.\experiments\cell\build.ps1 -Bundle "$p\base.zip" -Out "$p\built"
.\experiments\cell\verify.ps1 -Build "$p\built" -Out "$p\test"
```

### 从单个镜像直接构建和接续

[源包](../evidence/direct/v01/CCL-Direct-1.zip) · [操作与故障处置](../../native/使用说明.txt) · [合同](../../experiments/direct/contract.json) · [文件及回执格式](../../experiments/direct/abi.json) · [账本](../evidence/direct/index.json)。范围为可信本地 Windows x64、独占试验目录及按约定竞争追加的客户端。一个来源不明的程序即使能重建自己也不可信。

- **撤去了什么。** [第一次交叉生成](../evidence/direct/b01/result.json)用已有的 CCL 编译器和连接器生成 62,464 字节的起始镜像。[冷启动](../evidence/direct/v01/result.json)解压后只有这一个可执行文件。[构建器](../../native/make.cclng)读取 15 份模块，自行组合、编译、绑定 Windows 导入、写出八个 PE 并按字节重读。它先要求自身与给定镜像相同。再从新一代于另一目录构建，八项均相同。五个普通目标与 Forge A02 逐字节一致。[另一次冷启动](../evidence/direct/v06/result.json)所得编译器和连接器又能[重走交叉生成](../evidence/direct/b02/result.json)，还原同一镜像。子进程 PATH 为空。重建、调度与文件发布不调用命令解释器、外部编译器、汇编器、链接器或比较工具。外部测试器负责启动、造故障和取证。
- **代价和限制。** [文件机制](../../native/port.cclng)在特定目标中生成读、查存在、仅新建三种调用。文件名、角色、生成顺序和程序语义是人工先验。普通程序没有文件原语。保留 Windows 装载器、KERNEL32、处理器和可信副本，种子谱系仍可回溯到 C++。改变编译器后须另行引导。单次构建按文件发布，批次失败不能使用剩余产物。未验证通用库、任意源码、旧版完整前端或独立人员审查。
- **会话。** [追加器](../../native/session.cclng)重放所有事件，复用提议与另一套转换检查。每行固定 56 字节。用 [CreateFileA](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilea) 排他新建临时文件，[刷新](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-flushfilebuffers)并关闭后用 [MoveFileExA](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-movefileexa) 同目录移到未占用版本，重读后才输出。实测竞争一方新增，另一方见到过期。没有证明两者同时到达改名点。占用临时名时未写，主动断开输出时退出 9 但已落盘，重试返回 9 表示该直接后继已提交。进程退出码和回执状态是两个通道。
- **证据资格。** 使用独立前缀逐事件比较，退回和同代分叉均禁止写入。无独立前缀只能给出所读内容，无法证明全局最新。四次真实追加与前版一致，撤第一根后仍有第二根支持 17。另造 239 行合法前缀，第 240 行实际写入，再追加失败，重读相同。历史报文与查验仍随记录增长。未验证断电、恶意篡改、跨机器竞争或自主习得。
- **复核也会失败。** [第一版](../evidence/direct/v02/result.json)与[第二版](../evidence/direct/v03/result.json)检查器漏接寄存器恢复指令，[第三版](../evidence/direct/v04/result.json)外部导出器 API 错误。[修复后](../evidence/direct/v05/result.json)由新生成的工具编译[另写的文件布局检查](../../experiments/direct/review.cclng)，复用 Forge 的基本解码。与外部 objdump 比对三个镜像的 30,273 个指令位置和 4,043 条直接转移。15 次变异中导入、名称、槽位和跳转损坏共 12 次拒绝，改燃料常量三次仍通过。变异镜像只作数据。布局一致不证明语义等价。八段计量共 12.229 秒、90 次原生程序调用，含 11 次构建或复核入口。另有三次计内反汇编及三次计外诊断读取。未进行速度比较。

**外部复现。** 在新的本地检出中用 PowerShell 7 单独检查已存档源包。批次目录必须不存在。日常重建可直接运行包内程序。

```powershell
.\experiments\direct\cold.ps1 -Run v07
```

## 通向完整自举的备选

1. **先检验能否重建自身。** 用已有工具交叉产生一份最小实现，要求它能读入自己的全部描述，输出下一份可用实现，再由新实现重建和处理一项结构不同的任务。先列必要的状态、控制、字节、构建和失败语义，可用小解释器承载。若必须手工补齐某个函数，记录缺口。若两代相同仍应测试错误固定点。借鉴 [Rust 分阶段构建](https://rustc-dev-guide.rust-lang.org/building/bootstrapping/what-bootstrapping-does.html)，阶段相同只支持对应构建结论。
2. **再缩减种子。** 对照 [GNU Mes](https://www.gnu.org/software/mes/manual/mes.pdf) 的分级路线与当前 MA。计算种子和运行库字节、独立重写难度、代数、冷构建时间与总工程量。若外部链接器或预装解释器仍必需，列作依赖。给定已声明种子、系统接口和输入，离线移除外部构建工具后重建编译器、工具库和样例，才讨论该平台工具链独立。
3. **另一条路是加强证明。** [CakeML 的后端与引导](https://cakeml.org/jfp19.pdf)展示了在逻辑中构造编译器及正确性证明的路线，接口层仍需列明假设。若暂时无法承担整套证明，优先使用[逐份验译](../history/b04-05.md#验译排除了什么)与异构参照。[Alive2](https://web.ist.utl.pt/nuno.lopes/pubs/alive2-pldi21.pdf)说明限额外可能漏检。[多样化双重编译](https://dwheeler.com/trusting-trust/dissertation/html/wheeler-trusting-trust-ddc.html)依赖可信替代路径和父代关系。手写检查器、可复现构建、形式化证明分别记录。

**取舍**　运行缺口优先。第 1 条在原生子集已有实例，保留逐份核对，优先处理能影响真实任务的反例。第 2 条在种子确实阻碍部署或独立复现时投入。完整后端的指令选择、寄存器分配、栈、链接、装载、运行库与系统服务仍是长期问题。旧版[分层设计与跨层对照](https://github.com/shang0616/CCL/blob/267faebc1d0c116617dd630c3c39e4e34fd1137716a9c93efdb5461e90485267/docs/research/bootstrap.md#最小核心有四个不同的代价)保留动机。计算原语少、种子小、执行便宜与可信基础小分别衡量。按[机制替换合同](../planning/m0.md#k1-跨层机制替换)比较分配、调度、精度和执行策略。跨层控制允许重选实现，必须继续核对别名、活引用、失败隔离、未决状态与安全恢复。
