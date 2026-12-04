# CCL 首个运行子集 S0

CCL 面向人类和 AI 共同使用。长期目标包括母语表达、高性能数据与并行计算、GPU、证据驱动认知、持续学习和连续递归自改。技术借鉴与研究目标见 [有效规范索引](SPEC.md)及[差异化设计增补](docs/spec/25-differentiation-v1.md)。

[D13文件命名推荐](docs/adr/0013-file-naming-v1.md)已纳入：未来统一`.cclng`源码、`.ccir` IR、`ccl.toml`及`ccl.lock`。D13尚未Accepted；当前S0仍按以下历史`.ccl`样例运行，不自动读取项目/文件locale。有限公开检索不构成扩展名全球唯一性证明，见[冲突检查及剩余验收](docs/audit/d13-extension-ecosystem.md)。

当前交付是 **Rust 实现的中文/英文前端 → 类型与参数模式检查 → 类型化 CFG Core IR → 参照解释器**。包含真实程序、错误诊断、IR 导出及自动测试。它还不是完整语言，也没有 CCL 自动本机/GPU 后端或认知运行时；易学性尚无实际用户研究证据。

## 构建与运行

已验证平台为 Windows x64。固定 Rust 1.100.1 GNU ABI，使用 PATH 中的 MinGW GCC 链接器；MSVC 是另一条路线，不能混用它的对象/原生库。首次安装只写项目 `.tools`，不改全局 PATH：

```powershell
.\tools\bootstrap.ps1
.\tools\cargo.ps1 build --locked
.\tools\ccl.ps1 check examples/zh-CN/statistics.ccl --locale zh-CN
.\tools\ccl.ps1 run examples/zh-CN/statistics.ccl --locale zh-CN
.\tools\ccl.ps1 run examples/en/statistics.ccl --locale en
.\tools\ccl.ps1 emit-ir examples/en/statistics.ccl --canonical
```

两份统计程序均输出 `5050`、`2550`、`100`。它们使用 `1..101`，范围左闭右开。最初的 `1..100` 验收样例已修正；它实际对应总和 4950、偶数和 2450。

```powershell
.\tools\cargo.ps1 test --locked
.\tools\cargo.ps1 test --release --locked
python tools/verify.py
python tools/benchmark.py
```

`verify.py` 还需 PATH 中 Clang 和 GCC，用于独立手工 native 探针；只运行 CCL 基础程序不需要 Clang、LLVM SDK、Python、LLM 或 GPU。Python 仅用于复现验证/报告。完整工具版本和实际结果保存于 [S0 验证证据](docs/evidence/s0/verification.json)。离线构建还需要预先取得 Cargo.lock 中固定的 crate 缓存；锁文件本身不等于所有依赖已经离线分发。

## 从样例理解规则

[样例指南](examples/README.md)覆盖数组统计、函数分解、只读调用后继续复用、原地修改、返回新数据、显式消费和错误修复。

- 普通数组参数默认只读：`total(data)` 不消费、不深拷贝数据。
- 原地修改显式写 `change(mut data)`，中文为 `逐项加一(可变 数据)`。
- 消费已有数组显式写 `finish(take data)`；需要复制时用 `clone(data)`。
- `set(mut data, 0, len(data))` 的读写借用重叠会被拒绝。先算长度再调用写入；普通函数和内建函数遵守相同规则。

S0 的唯一具体规则见 [RFC 0001 v1](docs/rfc/0001-first-subset-v1.md)。后续语法及完整借用模型没有全部冻结。

## 评审与证据

- [D13 纳入报告](docs/reports/d13-integration.md)：推荐命名、D02 补充、需求追踪、实测差距及剩余验收。
- [S0 交付报告](docs/reports/s0-delivery.md)：首个运行子集、命令结果、未完成能力及后续计划。
- [总体方案](docs/design/technical-proposal.md)与[P0/P1 当前实施表](docs/planning/p0-p1-plan.md)。
- [完整需求 CSV](docs/traceability/requirements.csv)、[阅读视图](docs/traceability/requirements.md)、[来源映射](docs/traceability/source-map.json)、[状态统计](docs/traceability/matrix-summary.json)。原有需求 ID 保持不变。
- [验证目录](docs/planning/validation-catalog.md)、[风险与研究](docs/planning/risks-and-research.md)、[文档核验结果](docs/audit/document-verification.json)。
- [初始工作区审计](docs/audit/workspace-audit.md)：保留初始只有规范时的观察，不作为当前实现状态。

远端专用仓库为 [shang0616/CCL](https://github.com/shang0616/CCL)。原始 v0.1 文件保持哈希身份，设计变更记录在版本化 RFC/ADR 和规范增补中。研究实验完成和长期能力得到验证分别记录。
