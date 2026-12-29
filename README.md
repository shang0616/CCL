# CCL · 初知 CHUZHI

CCL 为 AI 与未来 AGI 研究机器可直接构造和改造的计算语言。初知研究智能如何形成认识、主动探索、学习并持续改进。两者用同一次操作的预测、后果与失败相互检验。

**第二代研究方向已生效，架构未定。** Windows x64 上，[原生试验包](docs/research/bootstrap.md#独立试验包的重建边界)已能重建工具、编译新程序、处理模拟观察和接续中文指认。原来的桌面命令和兼容前端仍用 C++。Rust 前端、解释器和 C/GCC 子集保留作对照。

- 从[当前清单](docs/planning/current.md)恢复进度，按[阅读指南](docs/research/reading-guide.md)定位证据。
- [唯一长期规范](SPEC.md) · [需求和反证条件](docs/traceability/requirements.md) · [候选与停止条件](docs/planning/m0.md)
- [架构取舍](docs/research/machine-native.md) · [自举能力与代价](docs/research/bootstrap.md) · [初知如何学习](docs/research/knowledge.md)
- [旧版、过程记录与复现](docs/history/README.md) · [实现审计](docs/audit/generation-2.md)

### 无外部开发工具的本地试验

核对 [CCL Root 1 源包](docs/evidence/root/b01/CCL-Root-1.zip)的来源和下列 SHA-256，解压到全新、私有、无链接或并发写者的本地 NTFS 目录。在解压根目录依次运行 `base.exe`、`lift.exe`、`start.exe`、`build.exe`。**每一步退出码为 0 才继续。** 构建器不会自行启动产物。详见[操作方法](root/使用说明.txt)和[净重建范围](docs/research/bootstrap.md#缩减首个镜像)。压缩包与唯一初始程序 `base.exe` 的摘要依次为

```text
1ae576ed04eadeef7c5d7a09e5e9d6f7094bbdee8836e39da99728c77bb7b1ae
87527c50b0ce187b3095e52fd99d45f724b50a2f88a9c3445e2561e10634ede0
```

在另一新目录放入 `compile.exe` 和可信的 `program.cclng`，运行编译器即可生成 `program.exe`。可用[样例](suite/sample.cclng)试编。中文交互用 UTF-8 双向管道。`turn.exe` 只使用内存，`keep.exe` 还会在 `p` 目录保存明确登记的约定。见[使用及故障处置](suite/使用说明.txt)。仅用于本地可信输入和模拟事件，不具备沙箱，不读取原来的 JSON 档案。

两个可选试验须在各自的新目录单独解压，文件名不能混用。

- [编译器换代](docs/evidence/root/v02/CCL-Renew-1.zip)只提供旧镜像。按[换代方法](root/换代.txt)生成和复核改过的编译器。包 SHA-256 为 `5f60df87e30489a258d06e7369c0a67174ac260eb8d57bbcad037d4502b7485b`。复制前核对 `old/start.exe` 为 `cff34188320c422aaf5ea671c304076bb23dfe93adda4c1dd0b0a5d3e481bd5c`。
- [离线恢复比对](docs/evidence/witness/v03/CCL-Witness-1.zip)只比较独立保留的快照和待查副本，[比对结果](witness/使用说明.txt)不能证明两份相同的副本都是最新版。包 SHA-256 为 `4bce7094bc581d274b6f8fb88e069ece7c5e72d27ffbd19fefdce77a881eecc9`。

### 兼容入口与中文指认台

Windows x64 上双击 `启动初知.cmd` 打开中文指认台，`启动CCL.cmd` 接收本地源文件。源码入口用 Windows PowerShell 和 MinGW-w64 g++（实测 14.2.0）离线构建，按输入和产物哈希复用，失败即停。下列 `-Check` 另需 PowerShell 7。核心构建、回归、运行和接续均无需 Rust、Cargo 或 Python。

```powershell
powershell.exe -NoProfile -File .\tools\core.ps1 -Rebuild -Check
.\target\seed\ccl.exe rebuild
.\target\seed\chuzhi.exe --demo
.\target\seed\chuzhi.exe --state .\target\words.json
```

`-Rebuild` 从源码重建两个程序。`ccl.exe rebuild` 仅重建和核验 CCL 控制流布局。程序可单独复制到 Windows x64 上运行，保留原文件名以选择入口。见[职责、接续与复现](docs/research/bootstrap.md#直接运行与接续)。

中文交互依次试「原文 |XX」「把青羽 X 改为 Y」「记住 第2个」。只有逐字确认才修改内存副本，原文和许可不跨会话。可选 `--state` 以本地明文存储明确登记的约定。与上一代独立入口同格式，勿与旧 Tk、Python 指认台或其他模式混用档案。

### 从已有回执恢复原生编译器

在可信检出根目录，用 PowerShell 7 取回记录中的起始镜像。输出文件和目录须为新路径。后续重建仅需要 Windows x64、给定镜像与包内源码。见[运行示例](forge/使用说明.txt)。

```powershell
$d = (New-Item -ItemType Directory -Path "target/native-$([guid]::NewGuid())").FullName
pwsh -NoProfile -File .\forge\recover.ps1 -Out "$d\forge.exe"
if ($LASTEXITCODE -eq 0) { .\forge\rebuild.cmd "$d\forge.exe" "$d\out" }
```

### 在新目录试用原生会话

从上述起始镜像运行 `.\cell\build.cmd "$d\forge.exe" "$d\ready"`，用 [Cell 示例](cell/使用说明.txt)测试接续、撤回和重试。仅限专用本地试验目录，不能识别整段历史退回。[版本核验及中断实测](docs/research/bootstrap.md#谁决定发布与恢复)记录了 CCL 与 Windows 各自承担的职责。

### 本地检索与检查

以下外部治理工具在完整检出根目录使用 Python 3.12 和 Git。第一条只查已生成的索引。第二条包含需求追踪、文档链接与归档完整性检查，发布前追加 `--require-tracked`。第三条单独复核历史验收。第四条验证治理工具及反例。

```sh
python -B -X utf8 tools/traceability.py --lookup B27
python -B tools/document_check.py
python -B tools/check_v1.py
python -B -m unittest discover -s tests -p test_governance.py
```

变更现行输入后用 `python -B tools/traceability.py --write` 更新三份派生文件。仅复核历史 Rust 工程时，在已有锁定工具链和依赖的环境运行 `cargo test --locked --offline`，发布配置追加 `--release`。
