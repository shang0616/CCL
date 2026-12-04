# CCL 有效规范及版本索引

原始长期基线为 [CCL 语言与编译器技术规范 v0.1](CCL_语言与编译器技术规范_v0.1.md)，SHA-256 `A5F66CF2122D8DE0D251475B94C3B9ACF31B426A1BEE11F44E8F035EC5FCE3C9`。原文件不原地改写。

以下增补及局部 RFC 与基线共同构成当前设计依据；发生差异时以明确列出的版本化修订为准，不将原型行为反向当作长期规范。

- [第 25 章 与现有高性能语言的差异化设计及技术借鉴 v1](docs/spec/25-differentiation-v1.md)：根据用户补充的长期定位新增。
- [RFC 0001 首个子集 S0 v1](docs/rfc/0001-first-subset-v1.md)：只固定本轮运行验证所需语义。
- [ADR 0001 总体方向与有限实施授权](docs/adr/0001-accepted-direction-v1.md)。
- [ADR 0002 Rust GNU 工具链](docs/adr/0002-rust-gnu-v1.md)。

本机、GPU、持续认知、持续学习、连续递归自改仍是长期目标。当前 S0 未实现这些能力；运行闭环不是长期体系验收。
