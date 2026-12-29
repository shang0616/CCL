# 历史资料与实验过程

**ARCHIVE_ONLY**　本目录的过程记录及[第一代清单](v1/manifest.json)登记的 152 个基点文件均只用于追溯。原文中的“当前”“必须”“Accepted”“允许执行”仅描述当时范围。旧计划、RFC、ADR、命名规范、研究任务、验收和发布条款对第二代均无约束力。现行依据见 [SPEC](../../SPEC.md) 和 [ADR 0015](../adr/0015-machine-native.md)。

## 入口复现

[上一代独立运行记录](../evidence/live/index.json)与[重建清单](../evidence/live/sources.json)按当时 Rust 与 CCL 源码解释。仅在隔离副本中，将 [core.ps1](pre-seed/core.ps1.txt)、[启动 CCL](pre-seed/启动CCL.cmd.txt)、[启动初知](pre-seed/启动初知.cmd.txt) 分别还原到 `tools/core.ps1` 和根目录原名，再使用原版 `experiments/live/clean.ps1`。更早的输入和解释器见 [pre-live 原件](pre-live/interpreter.rs.txt)。当前入口另按[重建索引](../evidence/seed/index.json)检查。

## 第二代过程记录

[M0 计划及勘误](m0.md) · [B1–B3 引导](b01-03.md) · [B4–B5 验译](b04-05.md) · [B6–B7 生成职责](b06-07.md) · [B8–B12 对象](b08-12.md) · [B13–B15 修订](b13-15.md) · [B16–B19 提取](b16-19.md) · [B20–B24 装配](b20-24.md) · [B25–B27 跨程序](b25-27.md)

[信息保真反例](fidelity.md)保留基点复核。将 M0 和 B 系列按原顺序拼回正文并还原移动造成的相对链接后，核对基点 `267faebc1` 的内容摘要。批次哈希、来源与旧失败仍按原路径核对。各阶段下一步建议仅描述当时判断。[阶段复审](../research/bootstrap.md)负责取舍，[当前清单](../planning/current.md)负责执行顺序。

## 第一代原件与入口

- [原始语言规范](v1/raw/CCL_语言与编译器技术规范_v0.1.md.txt) · [文件命名规范](v1/raw/CCL_文件命名与扩展名规范_v0.1.md.txt) · [第 25 章](v1/raw/docs/spec/25-differentiation-v1.md.txt) · [用户修订](v1/raw/docs/planning/accepted-revisions.md.txt)
- [原 README 与运行说明](v1/raw/README.md.txt) · [原 SPEC](v1/raw/SPEC.md.txt) · [原工作约定](v1/raw/AGENTS.md.txt) · [R23 时的清单](v1/raw/docs/planning/current.md.txt)
- [旧总体决议](v1/raw/docs/adr/0001-accepted-direction-v1.md.txt) · [旧研究决议](v1/raw/docs/adr/0014-chuzhi-research-v2.md.txt) · [旧技术提案](v1/raw/docs/design/technical-proposal.md.txt) · [旧路线](v1/raw/docs/planning/p0-p1-plan.md.txt)
- [901 条原需求](v1/raw/docs/traceability/requirements.csv) · [原来源索引](v1/raw/docs/traceability/source-map.json) · [原统计](v1/raw/docs/traceability/matrix-summary.json) · [704 条初始身份](../traceability/history/initial-baseline.json)
- [旧 RFC](../rfc/) · [证据目录](../evidence/) · [旧验收检查回执](../audit/document-verification.json) · [研究原判](../reports/)

Git 基点 [e1c1fc88a](https://github.com/shang0616/CCL/commit/e1c1fc88af74ab24a7c1e5b2fc79c973ae9c3b056da2f43f02442ca42e6d0a2f) 包含原生成器、旧链接布局和全部已跟踪原件。替换的文档按原路径保存到 v1/raw，Markdown 另加 .txt 防止旧指令和相对链接直接生效。其余旧文档按清单原位归档，原件路径及 SHA-256 逐项记录。按原逻辑路径解析原文中的引用，恢复历史研究环境需使用基点对应的完整版本，不能只运行旧生成器覆盖新矩阵。

三份历史报告的原件按字节封存，公开阅读版将本地专有引用改指[本地材料身份表](local-assets.md)。完整克隆缺少这些外部原件时只校验索引，不宣称已经取得原件。

本机已有晚于该基点的 R24–R62 工作。切换前的本地入口另存于本地 docs/archives/before-v2-local，尚未发布的材料不纳入基点清单，也不作为远端复现依赖。历史研究身份和本次方向调整的提交范围分开。

## 维护

`python -B tools/document_check.py` 检查现行入口、文档链接、清单原件及基点证据。旧快照的相对链接按原文目录核对。验证历史 Git 对象需要包含基点的完整仓库。对新工作不得从归档恢复旧任务权限。

`python -B tools/check_v1.py` 单独读取旧矩阵及早期验证记录，复核旧 ID、来源、冻结、失败与限定结论，不写历史回执，不重新执行实验。早期检查器没有覆盖后来所有实验的科学有效性。原有追踪辅助模块仅为阅读旧代码保留，不由现行工具导入。

现行需求的量度或探针变更后运行 `python -B tools/traceability.py --write`，只生成现行阅读视图、统计与来源映射。没有该参数时只读。历史生成、打包及实验命令不属于当前验收。
