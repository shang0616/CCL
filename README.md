# CCL · 初知 CHUZHI

CCL 为 AI 与未来 AGI 研究机器可直接构造和改造的计算语言。初知研究智能如何形成认识、主动探索、学习并持续改进。两者用同一次操作的预测、后果与失败相互检验。

**第二代研究方向已生效，架构未定。** 可运行的 Rust 前端、解释器和 C/GCC 子集是第一代对照。

- 从[当前清单](docs/planning/current.md)恢复进度，按[阅读指南](docs/research/reading-guide.md)定位证据。
- [唯一长期规范](SPEC.md) · [需求和反证条件](docs/traceability/requirements.md) · [候选与停止条件](docs/planning/m0.md)
- [架构取舍](docs/research/machine-native.md) · [自举能力与代价](docs/research/bootstrap.md) · [初知如何学习](docs/research/knowledge.md)
- [旧版、过程记录与复现](docs/history/README.md) · [实现审计](docs/audit/generation-2.md)

### 本地检索与检查

在完整检出根目录使用 Python 3.12 和 Git。第一条只查已生成的索引。第二条包含需求追踪、文档链接与归档完整性检查，发布前追加 `--require-tracked`。第三条单独复核历史验收。第四条验证治理工具及反例。

```sh
python -B -X utf8 tools/traceability.py --lookup B27
python -B tools/document_check.py
python -B tools/check_v1.py
python -B -m unittest discover -s tests -p test_governance.py
```

变更现行输入后用 `python -B tools/traceability.py --write` 更新三份派生文件。Rust 工程回归在已有锁定工具链和依赖的环境运行 `cargo test --locked --offline`，发布配置追加 `--release`。
