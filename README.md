# CCL 首个运行子集 S0

CCL 面向人类和 AI 共同使用。长期目标包括母语表达、高性能数据与并行计算、GPU、证据驱动认知、持续学习和连续递归自改。技术借鉴与研究目标见 [有效规范索引](SPEC.md)及[差异化设计增补](docs/spec/25-differentiation-v1.md)。

[D13文件命名推荐 v2](docs/adr/0013-file-naming-v2.md)保持Recommended，未Accepted。当前已接入`.cclng`源码、`.ccir` IR、最小`ccl.toml`、项目/文件/CLI locale选择及类型分流；`ccl.lock`生成、TOML语言包和缓存尚未实现。历史`.ccl`保留兼容。有限检索不是全球唯一性证明，见[生态检查v2](docs/audit/d13-extension-ecosystem-v2.md)。

当前正式入口是 **Rust 中文/英文前端 → 类型与参数模式检查 → 类型化 CFG Core IR → 参照解释器**。另有单函数Core IR子集自动经C/GCC生成本机程序的隔离实验，尚无完整本机/GPU后端或认知运行时。一次真实初学者辅助试点已记录困难及未完成题，易学性目标仍未验证。

## 构建与运行

已验证平台为 Windows x64。固定 Rust 1.100.1 GNU ABI，使用 PATH 中的 MinGW GCC 链接器；MSVC 是另一条路线，不能混用它的对象/原生库。首次安装只写项目 `.tools`，不改全局 PATH：

```powershell
.\tools\bootstrap.ps1
.\tools\cargo.ps1 build --locked
.\tools\ccl.ps1 check examples/d13/统计.cclng
.\tools\ccl.ps1 run examples/d13/统计.cclng
.\tools\ccl.ps1 run examples/d13/statistics.cclng
.\tools\ccl.ps1 emit-ir examples/d13/statistics.cclng --output target/statistics.ccir
.\tools\ccl.ps1 check-ir target/statistics.ccir
```

两份统计程序均输出 `5050`、`2550`、`100`。它们使用 `1..101`，范围左闭右开。最初的 `1..100` 验收样例已修正；它实际对应总和 4950、偶数和 2450。

中文样例从同目录`ccl.toml`选择语言，英文文件首行声明`#!ccl locale=en`。显式CLI与文件声明冲突会诊断；独立新源码没有任何locale来源会报缺配置。IR输出不覆盖已有文件，重复导出请换新路径。历史`.ccl`样例仍可使用显式`--locale`运行，未批量迁移；源码与IR命令不能混用文件类型。

```powershell
.\tools\cargo.ps1 test --locked
.\tools\cargo.ps1 test --release --locked
python tools/verify_s1.py
python tools/native_core_probe.py --compiler target/release/ccl.exe
python tools/native_core_benchmark.py
```

后两条是有限本机实验，需PATH中的GCC/G++及本地Rust；基础CCL程序不需要Python、Clang、LLVM SDK、LLM或GPU。Python仅用于实验/验证及研究界面。新验证见[S0增量证据](docs/evidence/s1/verification.json)，[历史S0](docs/evidence/s0/verification.json)及D13首次观察保留，不用新结果覆盖。离线构建还需要Cargo.lock固定crate缓存，锁文件本身不等于离线分发完成。

## 从样例理解规则

[样例指南](examples/README.md)覆盖数组统计、函数分解、只读调用后继续复用、原地修改、返回新数据、显式消费和错误修复。

- 普通数组参数默认只读：`total(data)` 不消费、不深拷贝数据。
- 原地修改显式写 `change(mut data)`，中文为 `逐项加一(可变 数据)`。
- 消费已有数组显式写 `finish(take data)`；需要复制时用 `clone(data)`。
- `set(mut data, 0, len(data))` 的读写借用重叠会被拒绝。先算长度再调用写入；普通函数和内建函数遵守相同规则。

S0 的唯一具体规则见 [RFC 0001 v1](docs/rfc/0001-first-subset-v1.md)。后续语法及完整借用模型没有全部冻结。

文件策略见[RFC0002 v2](docs/rfc/0002-file-types-and-locales-v2.md)，结构限制见[RFC0003](docs/rfc/0003-s0-resource-depth-v1.md)。当前表达式AST高度和解释器调用深度均有限制，超限明确诊断；不通过改变结合顺序绕过检查。

## 评审与证据

- [本轮分阶段交付](docs/reports/s1-delivery.md)、[真实性能数据](docs/reports/s1-performance.md)、[初学者观察](docs/reports/s1-learnability.md)。S1是工程批次名，语言仍为S0子集。
- [历史D13纳入报告](docs/reports/d13-integration.md)：首次推荐及当时差距，当前进展见v2决策。
- [S0 交付报告](docs/reports/s0-delivery.md)：首个运行子集、命令结果、未完成能力及后续计划。
- [总体方案](docs/design/technical-proposal.md)与[P0/P1 当前实施表](docs/planning/p0-p1-plan.md)。
- [完整需求 CSV](docs/traceability/requirements.csv)、[阅读视图](docs/traceability/requirements.md)、[来源映射](docs/traceability/source-map.json)、[状态统计](docs/traceability/matrix-summary.json)。原有需求 ID 保持不变。
- [验证目录](docs/planning/validation-catalog.md)、[风险与研究](docs/planning/risks-and-research.md)、[文档核验结果](docs/audit/document-verification.json)。
- [初始工作区审计](docs/audit/workspace-audit.md)：保留初始只有规范时的观察，不作为当前实现状态。

远端专用仓库为 [shang0616/CCL](https://github.com/shang0616/CCL)。原始 v0.1 文件保持哈希身份，设计变更记录在版本化 RFC/ADR 和规范增补中。研究实验完成和长期能力得到验证分别记录。
