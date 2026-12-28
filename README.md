# CCL · 初知 CHUZHI

CCL 研究为 AI 和 AGI 创造、运行、学习和自主编程服务的机器原生计算语言。初知研究智能如何形成和持续发展。两者通过实际计算需求和失败相互检验。

**第二代方向已生效，架构尚未选定。** 仓库中可执行的 Rust 编译器、解释器和 C/GCC 子集属于第一代对照。

- [唯一任务清单](docs/planning/current.md) · [第二代技术规范](SPEC.md) · [需求与验证](docs/traceability/requirements.md)
- [CCL、工具与初知怎样分工](docs/research/machine-native.md#哪些能力需要底层保证) · [学习和研究能力如何分项举证](docs/research/knowledge.md#分项举证不设单一成长分数)
- [架构研究与取舍](docs/research/machine-native.md) · [现有工程审计](docs/audit/generation-2.md) · [M0 结果与后续验证路线](docs/planning/m0.md)
- [知识学习与自主研究](docs/research/knowledge.md) · [机器参考目录](docs/reference/catalog.json) · [参考体系维护与验证](docs/adr/0016-knowledge.md)
- [交互式结构编辑与实时反馈研究](docs/research/interactive-feedback.md) · [N19 决定与边界](docs/adr/0017-interactive-feedback.md)
- [信息保真与可恢复边界](docs/research/fidelity.md) · [N20 及既有目标的分工](docs/adr/0018-information-fidelity.md)
- [自举、工具链独立与跨层控制](docs/research/bootstrap.md) · [历史归档、第一代运行说明与复现边界](docs/history/README.md)

在仓库根目录使用 Python 3.12 和 Git 运行只读检查。

```sh
python -B tools/traceability.py
python -B tools/document_check.py
python -B tools/check_v1.py
python -B -m unittest discover -s tests -p test_governance.py
```

第二条仅对来源映射已核对的现行输入列出未跟踪草稿。发布前请用 `python -B tools/document_check.py --require-tracked` 确认这些输入均已纳入 Git。第三条单独核验历史记录。第四条用错误映射、篡改副本等反例检验治理工具。Rust 工程回归可在已备齐锁定工具链和依赖的环境运行 `cargo test --locked --offline`，发布配置追加 `--release`。
