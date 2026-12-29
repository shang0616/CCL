# CCL · 初知 CHUZHI

**CCL** 研究面向 AI 与未来 AGI 的机器原生计算语言。**初知** 研究智能如何从经历中学习、发现认识缺口并验证自己的判断。两者共用一条研究路线，让计算结果和真实失败推动下一次修改。

[第二代技术规范 v2.3](SPEC.md) · [当前进度与下一问](docs/planning/current.md) · [研究导航](docs/research/reading-guide.md) · [需求与反证条件](docs/traceability/requirements.md)

## 当前能做什么

在 **Windows x64** 上，从一个 **54,272 字节**的可信初始程序和配套源码出发，CCL 已能重建受限工具链、编译新程序、处理模拟观察，并跨进程恢复明确登记的中文约定。原生包的重建与运行无需 Python、Rust、C++、GCC 或 LLVM。首次生成镜像和外部核验的依赖见[自举记录](docs/research/bootstrap.md#缩减首个镜像)。

|想验证的问题|试验包与操作|实际结果|
|---|---|---|
|能否从一个程序重建工具链？|[Root 1](docs/evidence/root/b01/CCL-Root-1.zip) · [操作](root/使用说明.txt)|[连续两代重建](docs/research/bootstrap.md#缩减首个镜像)，两个目录的 47 个文件逐项相同，含 15 个程序。|
|旧编译器能否构建改过的编译器？|[Renew 1](docs/evidence/root/v02/CCL-Renew-1.zip) · [操作](root/换代.txt)|[开发者修改了缓冲区复用方式](docs/research/bootstrap.md#旧编译器能否构建改过的编译器)。两份编译器镜像改变，其余 13 个程序相同。镜像与源码版本错配时自检拒绝继续。|
|恢复后还能信任哪些内容？|[Witness 1](docs/evidence/witness/v03/CCL-Witness-1.zip) · [操作](witness/使用说明.txt)|[28 对快照](docs/research/bootstrap.md#恢复时能否沿用一整套结果)覆盖缺件、改动、登记截短和分叉。两边一起退回同一旧版时仍会报告相同。|

自举覆盖能编译自身的整数、布尔和向量子集。完整语言自举、无种子引导、初知自主习得语言和自主修改编译器仍未验证。第二代架构保持开放。

## 首次运行建议用 Root 1

在 GitHub 打开上表中的 ZIP，选择 **Download raw file**。先核对来源及下方 SHA-256。每个包单独解压到全新的私有本地 NTFS 目录，避免链接与并发写入。仅使用可信源码和模拟数据，原生程序没有沙箱。

**在 Root 解压目录逐步运行。每步退出码为 0 才继续。** PowerShell 中可用 `$LASTEXITCODE` 查看上一条命令的退出码。若出错，保留目录，停用本次生成的所有文件。三个包的 `start.exe` 职责不同，切勿混用。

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

### 下载校验

在下载目录可用 `Get-FileHash .\CCL-Root-1.zip -Algorithm SHA256` 核对摘要。下方的 `Root/`、`Renew/` 分别代表各自的解压根目录。换代时另核对生成的 `old/start.exe`，再决定是否复制。

```text
1ae576ed04eadeef7c5d7a09e5e9d6f7094bbdee8836e39da99728c77bb7b1ae  CCL-Root-1.zip
87527c50b0ce187b3095e52fd99d45f724b50a2f88a9c3445e2561e10634ede0  Root/base.exe
5f60df87e30489a258d06e7369c0a67174ac260eb8d57bbcad037d4502b7485b  CCL-Renew-1.zip
cff34188320c422aaf5ea671c304076bb23dfe93adda4c1dd0b0a5d3e481bd5c  Renew/old/start.exe
4bce7094bc581d274b6f8fb88e069ece7c5e72d27ffbd19fefdce77a881eecc9  CCL-Witness-1.zip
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

## 本地检索与检查

完整 Git 检出使用 Python 3.12 和 Git 做外部核验。以下命令依次定位 N13、检查现行文档与归档、运行治理回归。

```powershell
python -B -X utf8 tools/traceability.py --lookup N13
python -B -X utf8 tools/document_check.py --require-tracked
python -B -X utf8 -m unittest discover -s tests -p test_governance.py
```

修改现行输入后用 `python -B -X utf8 tools/traceability.py --write` 更新三份派生文件。历史验收复核用 `python -B -X utf8 tools/check_v1.py`。原 Rust 测试仅在已有锁定工具链及依赖时执行 `cargo test --locked --offline`，发布配置追加 `--release`。

[架构取舍](docs/research/machine-native.md) · [候选与停止条件](docs/planning/m0.md) · [自举证据](docs/research/bootstrap.md) · [历史与复现](docs/history/README.md) · [实现审计](docs/audit/generation-2.md)
