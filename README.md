# CCL · 初知 CHUZHI

**CCL** 研究面向 AI 与未来 AGI 的机器原生计算语言。**[初知 CHUZHI](docs/research/knowledge.md)** 独立研究智能如何从有限初始能力出发，发现缺口、学习和创造方法。两条主线同步推进，共享实验经历，分别检验计算是否可靠、主体学到了什么。

[第二代技术规范 v2.3](SPEC.md) · [当前进度与下一问](docs/planning/current.md) · [研究导航](docs/research/reading-guide.md) · [需求与反证条件](docs/traceability/requirements.md)

## 当前能做什么

[Duet 1 源包](docs/evidence/duet/v04/CCL-Duet-1.zip) 在 Windows x64 上重建两个原生 CCL 程序。按[操作说明](duet/使用说明.txt)运行，可观察初知候选如何根据经历选择测量方法，以及两个目标共享一次计算后，撤回依据为什么只影响部分结论。

[Fetch 1 源包](docs/evidence/fetch/v05/CCL-Fetch-1.zip) 可在 Windows x64 重建三个原生 CCL 程序。一个发现计算缺口、决定是否请求，另一个核对权限并计算，第三个用另存的输入复核。按[操作说明](fetch/使用说明.txt)可重现 15 步任务，看到一次回执如何触发下一次请求，以及条件改版后旧回执为何失效。

在 **Windows x64** 上，[Station 1](#运行-station-1) 只需可信的 `station.exe` 与 `source`，一次调用就能重建下一代工作目录。新一代可以继续重建和编译，也能接续上一代的模拟任务和中文约定。原生包重建与运行无需 Python、Rust、C++、GCC 或 LLVM。初始信任与外部核验见[自举记录](docs/research/bootstrap.md#由-ccl-组装并核对下一代)。

|想验证的问题|试验包与操作|实际结果|
|---|---|---|
|感知配对靠信号还是背景？|[Prism 结果与复现](docs/research/knowledge.md#配对究竟学到了什么) · [账本](docs/evidence/prism/index.json)|共享背景下最近邻占优。交换背景后两种方法都失准，改变采样也有代价。|
|能从后果学会选哪种测量吗？|[Duet 对照和反例](docs/research/knowledge.md#同一份回执能支持几个目标) · [账本](docs/evidence/duet/index.json)|六种合成设定中，按经历选择关系与次序查表打平。反转后固定旧映射失效。|
|遇到缺口，应该立即取证还是等？|[Fetch 对照](docs/research/bootstrap.md#由计算缺口触发下一次取证) · [账本](docs/evidence/fetch/index.json)|重启后不同经历改变了请求时机。计费后立即取证和只等自然输入打平，按上次经历选择略低。|
|持续输入时何时需要重算？|[Pivot 对照](docs/research/bootstrap.md#原生常驻执行与按需重算) · [账本](docs/evidence/pivot/index.json)|同值换源后按新依据响应撤回。稀疏场景减少节点求值，未证实整体提速。|
|怎样核对历史而只交付结论？|[Ground 原理与限制](docs/research/bootstrap.md#核对完整历史并只交付结论) · [账本](docs/evidence/ground/index.json)|CCL 核对每一步依据。连续交付仍可能透露事件，成套替换仍需独立原件。|
|谁决定可以调阅哪一步？|[Shutter 对照](docs/research/bootstrap.md#由-ccl-决定可交付的观察) · [账本](docs/evidence/shutter/index.json)|CCL 选择和核准调阅。少看可以保护内部状态，也可能漏掉整段轨迹的矛盾。|
|更新正确，观察也可靠吗？|[PairStep 源包](docs/evidence/pairstep/v04/CCL-PairStep-1.zip) · [操作](pairstep/使用说明.txt) · [对照](docs/research/fidelity.md#更新正确能否保证观察正确)|七个程序的 896 项状态更新均符合预测。一个改错的观察器仍报错 56/128 项。|
|相符的回执能证明程序运行过吗？|[Custody 源包](docs/evidence/custody/v05/CCL-Custody-1.zip) · [操作](custody/使用说明.txt) · [对照](docs/research/bootstrap.md#只读准入与源程序复算)|CCL 按源复算检出了六项一致错报。仅用旧输出补齐记录仍会通过。实际启动和记录来源须另核。|
|编译与复核还需逐份调度吗？|[BatchLink 源包](docs/evidence/batchlink/v05/CCL-BatchLink-1.zip) · [操作](batchlink/使用说明.txt) · [对照](docs/research/bootstrap.md#由-ccl-生成并复核一批试改)|48 份样本逐份执行时，主流程从 102 个进程降到 52 个。批内复用只实跑 8 份，一条错误回执也能影响六项。|
|产物相同，改后也相同吗？|[Rebind 源包](docs/evidence/rebind/v05/CCL-Rebind-1.zip) · [操作](rebind/使用说明.txt) · [对照](docs/research/fidelity.md#同一产物能否支持同一次修改) · [账本](docs/evidence/rebind/index.json)|第一组改后输出 923 和 193。第二组改后产物不同，却都输出 13。|
|补查会不会误导修订？|[Crosscheck 源包](docs/evidence/crosscheck/v06/CCL-Crosscheck-1.zip) · [操作](crosscheck/使用说明.txt) · [对照](docs/research/fidelity.md#晚到材料能否改变旧判断) · [账本](docs/evidence/crosscheck/index.json)|按来源去重挡住同根转载，仍有两例条件误答。固定去向且只问结论时，提前读全路径并保留两组支持者即可。|
|哪些历史值得保留？|[Footprint 源包](docs/evidence/footprint/v04/CCL-Footprint-1.zip) · [对照](docs/research/fidelity.md#哪些历史足以复查) · [账本](docs/evidence/footprint/index.json)|同样 40 B 净记录，保留本行贡献比累计值多答对 54 个撤回问题。错误补充材料仍可误导复核。|
|同样显示失败，怎样区分？|[FirstCut 源包](docs/evidence/firstcut/v06/CCL-FirstCut-1.zip) · [对照](docs/research/bootstrap.md#按差异选择下一次检查) · [账本](docs/evidence/firstcut/index.json)|逐次选前缀在两组单处改动中恢复 7/7、8/8。直接获准读取首差位置时更省。|
|只有两次复查机会，先查什么？|[Triage 源包](docs/evidence/triage/v06/CCL-Triage-1.zip) · [实测](docs/research/bootstrap.md#按实际依赖选择复查) · [原始账本](docs/evidence/triage/index.json)|26 个构建呈现中，按序恢复 4 个，按单元或区间计分各恢复 19 个。|
|局部修改后哪些结论仍然有效？|[Splice 源包](docs/evidence/splice/v05/CCL-Splice-1.zip) · [操作](splice/使用说明.txt) · [实测](docs/research/bootstrap.md#父代与局部变更)|同一处修改改变主程序镜像，取证端镜像保持不变。单查改动模块会漏检其他依赖错误。|
|没有成功回执还能继续吗？|[Latch 源包](docs/evidence/latch/v03/CCL-Latch-1.zip) · [操作](latch/使用说明.txt) · [实际断流](docs/evidence/latch/v04/result.json)|两个进程均以 9 退出。重新核对后，一处镜像完整，另一处没有产物。|
|旧依据失效，还能保留答案吗？|[ProofPath 源包](docs/evidence/proofpath/v08/CCL-ProofPath-1.zip) · [操作](proofpath/使用说明.txt) · [对照](docs/research/bootstrap.md#旧证明与新许可)|34 个请求中，10 次复核原路径，11 次换路径，13 次全算。未证明提速。|
|一项待批会拖住哪些任务？|[Weave 源包](docs/evidence/weave/v07/CCL-Weave-1.zip) · [操作](weave/使用说明.txt) · [对照](docs/research/bootstrap.md#未结任务与实际依据)|六项示例中，整队停等、等齐全部输入、按充分依据放行分别完成 0、2、4 项。|
|能否自动交接且分开授权？|[Stride 源包](docs/evidence/stride/v06/CCL-Stride-1.zip) · [运行](stride/使用说明.txt) · [复核](docs/research/bootstrap.md#固定管道与独立许可)|同一五条事件，逐步启动 10 次降为 3 次。缺核准停在账单，送达不明不重送。|
|中断后能否安全续办？|[Tally 复核](docs/research/bootstrap.md#中断后的请求与余额) · [冷启动](docs/evidence/tally/v06/result.json)|失答后同号重送只查旧账。修复同一请求在两个副本取得不同读数时误用核准的问题。|
|谁决定下一次观察？|[Pulse 1](docs/evidence/pulse/v06/CCL-Pulse-1.zip) · [操作](pulse/使用说明.txt) · [交互](docs/research/bootstrap.md#连续任务与按需取证)|只改首份读数，请求从 3 次变为 2 次。原轨迹与逐步运行的 7 份事件字节相同。|
|谁组装下一代，谁能核准它？|[Station 1](docs/evidence/station/v05/CCL-Station-1.zip) · [操作](station/使用说明.txt)|[连续两代的 11 项产物](docs/evidence/station/v05/result.json)逐字节相同。受信父代能拒绝混版。保留未列文件和错误信任起点的反例。|
|CCL 能否独立构建有文件权限的多模块程序？|[Bind 1](docs/evidence/bindkit/v05/CCL-Bind-1.zip) · [操作](bindkit/使用说明.txt)|[编译器重建与恢复](docs/research/bootstrap.md#多模块编译与两域恢复)覆盖 6 个应用，可保存、核对并在空目录恢复模拟任务和中文约定。|
|能否从一个程序重建工具链？|[Root 1](docs/evidence/root/b01/CCL-Root-1.zip) · [操作](root/使用说明.txt)|[连续两代重建](docs/research/bootstrap.md#缩减首个镜像)，两个目录的 47 个文件逐项相同，含 15 个程序。|
|旧编译器能否构建改过的编译器？|[Renew 1](docs/evidence/root/v02/CCL-Renew-1.zip) · [操作](root/换代.txt)|[开发者修改了缓冲区复用方式](docs/research/bootstrap.md#旧编译器能否构建改过的编译器)。两份编译器镜像改变，其余 13 个程序相同。镜像与源码版本错配时自检拒绝继续。|
|恢复后还能信任哪些内容？|[Witness 1](docs/evidence/witness/v03/CCL-Witness-1.zip) · [操作](witness/使用说明.txt)|[28 对快照](docs/research/bootstrap.md#恢复时能否沿用一整套结果)覆盖缺件、改动、登记截短和分叉。两边一起退回同一旧版时仍会报告相同。|

自举覆盖能编译自身的整数、布尔和向量子集。完整语言自举、无种子引导、初知自主习得语言和自主修改编译器仍未验证。第二代架构保持开放。

## 运行 Station 1

先对照[下载校验](#下载校验)核准来源及两份输入。将 [Station 源包](docs/evidence/station/v05/CCL-Station-1.zip) 单独解压到可信、无链接、无并发写入的新 NTFS 本地目录。确保 `bin` 为空。在该目录的 **cmd.exe** 中逐行执行，每步用 `echo %ERRORLEVEL%` 检查退出码，非 0 就停用整份副本。

```bat
echo 1|station.exe
echo 0|station.exe
```

第一行构建，第二行从父代只读复编并逐字节核对。两次都应依次输出 `3 2 4 5 6 7 8 9 10 11 12`，每行一项。只核对指定文件，单看 `ready` 无效。保留独立的可信父代，不执行未核准的候选。这里没有沙箱。

按[包内说明](station/使用说明.txt)继续重建、恢复记录、编译新程序或导出源码。Station 的 `bin/ccl.exe` 使用 Bind 计划，和仓库根的[兼容入口](#兼容入口与中文指认台)命令不同。

## 从 Root 1 复现较小的引导起点

在 GitHub 打开上表中的 ZIP，选择 **Download raw file**。先核对来源及下方 SHA-256。每个包单独解压到全新的私有本地 NTFS 目录，避免链接与并发写入。仅使用可信源码和模拟数据，原生程序没有沙箱。

**在 Root 解压目录逐步运行。每步退出码为 0 才继续。** PowerShell 中可用 `$LASTEXITCODE` 查看上一条命令的退出码。若出错，保留目录，停用本次生成的所有文件。各包的 `start.exe` 职责不同，切勿混用。

|顺序|程序|应看到的文件或结果|
|---|---|---|
|1|`.\base.exe`|从源码核对自身，生成 `mirror.exe` 和 `lift.exe`。|
|2|`.\lift.exe`|生成构建器 `start.exe`。|
|3|`.\start.exe`|生成 11 个程序，包括 `build.exe`、`compile.exe` 和 `keep.exe`。|
|4|`.\build.exe`|再次核对自身和整套工具。|

### 编译并核对第一个程序

另建空目录，只复制 `compile.exe` 和包内的 [`suite/sample.cclng`](suite/sample.cclng)，将后者命名为 `program.cclng`。在该目录运行 `.\compile.exe`。成功后会新建 `program.exe`，已存在的同名文件不会被覆盖。

确认编译成功后，可在 PowerShell 运行下面的示例。它把七个整数逐行送入程序。

```powershell
3, 1, 2, 3, -2, 0, 1 | .\program.exe
```

预期依次输出两行 `3` 和 `1`。最长连续严格递增段有两段，长度都为 3。程序返回第一段 `1, 2, 3` 的起点，索引从 0 开始。见[实测输入输出](docs/evidence/suite/v02/result.json)中的 `task-5`。

### 初知的中文约定与模拟任务

- `turn.exe` 只在内存中工作。`keep.exe` 把明确登记、更正和撤回的记录写入 `p`。登记会当场保存，修改原文另需本次预览的确认码。原文和确认码不跨会话。两者使用 UTF-8 双向字节流，详见[中文交互说明](suite/使用说明.txt)。
- `view.exe` 读取任务，`observe.exe` 还可提交模拟观察。任务记录位于 `w`，与中文约定分开。见[任务协议](native/使用说明.txt)和[初知能力边界](docs/research/knowledge.md#无异常时怎样发现不一致)。
- Witness 只比对列出的程序和 `p` 登记槽。退出码为 0 表示回执完整，仍须读四行结果。首行 0 仅说明指定内容相同，不涵盖 `w`、源码或历史最新性。
- Bind 可从同一份种子另建编译器。按[说明](bindkit/使用说明.txt)在新目录运行 `base.exe`、`lift.exe`、`start.exe`，再用生成的 `linked.exe` 按各目录的 `plan` 编译。应用只认预先绑定的文件槽。恢复依据 `anchor` 含两域原始记录，须独立保管。核对结果单行 0 表示**缺依据**。

### 下载校验

在下载目录可用 `Get-FileHash .\CCL-Root-1.zip -Algorithm SHA256` 核对摘要。下方的 `Root/`、`Renew/` 分别代表各自的解压根目录。换代时另核对生成的 `old/start.exe`，再决定是否复制。

```text
527156e64ac34f34a479ba0fe79c29f9210ee62452875ba6c4c9e5451d3c8fd3  CCL-Duet-1.zip
a3e6debfe0aa3c65020402b6cc04e1e78f73f507b977f7e2f3861b4ea9132be5  CCL-Fetch-1.zip
5d6666467096558ab95c3ccbe945f86d78ce3f8712b1920e852463444fa39be2  CCL-Pivot-1.zip
fe1d596853f169d6aa30a56effa86a2e87f25ce298cbaeb256ce788647ad7908  CCL-Ground-1.zip
c686af0db10c74b2a3bc9ed752ad0fcf96ea161393ad1c34d680673ae70806d2  CCL-Shutter-1.zip
3a04a8bef2c75d9fb4f53c45b1fd9031b4fed3ff3a077a7a3ddbda4990b89c17  CCL-PairStep-1.zip
4b42a87991c5d93e6b56f741e10d03723dd95074e16eecb8f3ac437b965abc70  CCL-Custody-1.zip
b25478cb61d1a2512481bbdf9e180ba7f99b60f6e34fd3ac95ab68f6fe429149  CCL-BatchLink-1.zip
b019b959046fdaadfa3e73ebfca74743d4b055dd56c33df19c510c46661e3e21  CCL-Rebind-1.zip
ba1d26ce4af0da4523adb13fcea49401e215a990e8d31833aafeb46c2838751a  CCL-Crosscheck-1.zip
2c5e80c479e0ec1d978f59a0020d13b6cba36274780c26f313c60999f819baa2  CCL-Footprint-1.zip
11ae7679a03eaeeca67ff6b49256d31d9d6258c8d5517853b61191c44afb4b7f  CCL-FirstCut-1.zip
914281f13d0370a5f3e8d4c801499976c0d6d96f4eb8eed270b283075cf4b1a2  CCL-Triage-1.zip
dad374432b793e20a8e82dc7e3c1705f96c7f6812980f009d92f2696a304cd43  CCL-Splice-1.zip
cbe18a7d52eb03a1115905abaf2de81a274a3ac9a711c0d5a3b4a877dd5ed739  CCL-Latch-1.zip
6e8991247c708ba6198032fd2a85d2df687cbf117914904a04a36666930a990f  CCL-ProofPath-1.zip
4938a124d6845ffe2fa4375ef1b2bbd80adeda9c4cf7db5dbf8d5f83046cb804  CCL-Weave-1.zip
a16f74b4bcf396037a6eb4e77b43300505f37c7235a7e6b6ccbae467f8ca76f6  CCL-Stride-1.zip
81e09a40fa54d6bb2ae577f29f250e29d632aa15edfdd90837e79de04480b568  CCL-Tally-1.zip
1be99ae4271e48ee62e83867637644abfdf757d13a4fba40dc86568dad0a1d54  CCL-Pulse-1.zip
589f028c22b817a698da149dbb40060dc6b446500210c7024649ccee48468fa3  CCL-Station-1.zip
89bb44658d08a22694a8cc4c2185cbea139a2987bf1bec4bcfd43d68a3ad0082  Station/station.exe
bc17f92c85f5602f62c734d65a6af7f16f061516347a6a4228babf82f975c403  Station/source
1ae576ed04eadeef7c5d7a09e5e9d6f7094bbdee8836e39da99728c77bb7b1ae  CCL-Root-1.zip
87527c50b0ce187b3095e52fd99d45f724b50a2f88a9c3445e2561e10634ede0  Root/base.exe
5f60df87e30489a258d06e7369c0a67174ac260eb8d57bbcad037d4502b7485b  CCL-Renew-1.zip
cff34188320c422aaf5ea671c304076bb23dfe93adda4c1dd0b0a5d3e481bd5c  Renew/old/start.exe
4bce7094bc581d274b6f8fb88e069ece7c5e72d27ffbd19fefdce77a881eecc9  CCL-Witness-1.zip
15657f1c71111481e9e66ba59d254876635ecb79014cbdf2ad4d75e6d33a5b9d  CCL-Bind-1.zip
```

## 兼容入口与中文指认台

仓库根的 `启动初知.cmd` 和 `启动CCL.cmd` 仍使用 [C++ 兼容入口](docs/research/bootstrap.md#直接运行与接续)。构建需要 Windows PowerShell 和 MinGW-w64 g++，`-Check` 另需 PowerShell 7。兼容入口的 JSON 档案与原生 `p` 目录不互通。仅在完整检出根目录使用以下命令。

```powershell
powershell.exe -NoProfile -File .\tools\core.ps1 -Rebuild -Check
.\target\seed\ccl.exe rebuild
.\target\seed\chuzhi.exe --demo
.\target\seed\chuzhi.exe --state .\target\words.json
```

`-Rebuild` 从源码重建两个程序。`ccl.exe rebuild` 只重建和核对控制流布局。早期 [Forge 与 Cell 复现方法](docs/research/bootstrap.md#早期原生入口复现)保留作对照。

## 外部研发协作

可选的 [Google Antigravity CLI](https://antigravity.google/docs/cli/reference/) 只用于研发。先在独立空目录核实 `agy login --status` 和交互 `/config` 的 Google AI Pro、Use AI Credits 关闭。新机或切换账号由操作者核实后在仓库执行 `./tools/gemini-review.ps1 -ConfirmPro`，只在本地记账号摘要。订阅变动需重新核实。登录请账户所有者完成。

在 PowerShell 7.4+ 执行 `./tools/gemini-review.ps1` 查实时模型和[剩余额度](https://antigravity.google/docs/plans/)。按任务选一项含推理档的 Gemini ID，再执行 `./tools/gemini-review.ps1 -Model $id -Brief $packet -Task $uniqueName`。只传已审阅的公开或脱敏短文本，不传密钥和私有日志。工具在临时目录使用[严格权限及拒绝规则](https://antigravity.google/docs/permissions/)，只收文本，不自动执行回复。它没有提供操作系统级隔离。前后额度、选择、[返回模型与结果](https://antigravity.google/docs/cli/headless/)留在未跟踪的 `target/peer/<任务>/review.json`。共享额度快照不能归因为逐次账单。不要因限额切换到付费渠道。

## 本地检索与检查

完整 Git 检出使用 Python 3.12 和 Git 做外部核验。以下命令依次定位 N13、检查现行文档与归档、运行治理回归。

```powershell
python -B -X utf8 tools/traceability.py --lookup N13
python -B -X utf8 tools/document_check.py --require-tracked
python -B -X utf8 -m unittest discover -s tests -p test_governance.py
```

修改现行输入后用 `python -B -X utf8 tools/traceability.py --write` 更新三份派生文件。历史验收复核用 `python -B -X utf8 tools/check_v1.py`。原 Rust 测试仅在已有锁定工具链及依赖时执行 `cargo test --locked --offline`，发布配置追加 `--release`。

[架构取舍](docs/research/machine-native.md) · [候选与停止条件](docs/planning/m0.md) · [自举证据](docs/research/bootstrap.md) · [历史与复现](docs/history/README.md) · [实现审计](docs/audit/generation-2.md)
