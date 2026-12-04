# ADR 0002 首个子集采用隔离 Rust GNU 工具链 v1

日期：2026-12-03。状态：Selected for first subset，实际就绪状态以构建证据为准。

Rust 1.100.1（官方 stable 清单日期 2026-11-27），Windows host/target 均为 x86_64-pc-windows-gnu。Rustup/Cargo 存于项目 `.tools`；不修改用户 PATH、不安装 MSVC。选 GNU 是因为初期依赖全为 Rust，已有 MinGW GCC 可作为链接器候选，没有 MSVC 原生库兼容要求。

[Rustup Windows 文档](https://rust-lang.github.io/rustup/installation/windows.html)明确区分 GNU 和 MSVC ABI；MSVC 路线需要相应 Visual Studio 链接器/库，GNU 基础用途不要求 MSVC，含原生依赖的 crate 仍需各自验证。因此之前“Windows Rust 一律需要 MSVC”的描述被本 ADR 修正。

备选 MSVC 适于 Visual Studio 库及后续某些 LLVM 预构建包，但本机组件不全，安装成本更高。今后接 C++/LLVM 原生依赖时重新核对 ABI，不把 GNU 和 MSVC 对象混链。Linux 工具链为后续可移植性验证，不宣称本轮已验证。

依赖：serde/serde_json 用于带版本 IR 和证据，unicode-ident/normalization 用于标识符；精确版本及传递依赖固定 Cargo.lock。它们不引入 LLM、Python 执行器、LLVM/MLIR SDK 或设备运行依赖。许可证及依赖清单随构建证据保存；项目发布许可证尚未代用户选定。

下载清单及安装器 SHA-256 保存于 `.tools/downloads/download-evidence.json`，可移植证据另归档至 docs/evidence。只有实际 cargo build/test、链接及执行完成才标记开发环境可用；G++/Clang 的既有探针不替代这些验证。
