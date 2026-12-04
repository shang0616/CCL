# D13 文件命名规范纳入报告

日期：2026-12-03，America/Los_Angeles。交付范围是新增推荐基线、版本化设计、完整追踪和有限 P0 验证。**D13 保持 Recommended / Proposed，未 Accepted**。没有将候选规则接入生产编译器，也没有批量改名现有样例或历史证据。

## 设计与追踪交付

已完整纳入根目录[文件命名与扩展名规范 v0.1](../../CCL_文件命名与扩展名规范_v0.1.md)，455 行、SHA-256 `AAF5D2B5A3F76B04D523FC38441AAA4EB843E19377FA355791A0D21E089EF478`。原语言规范的基线哈希保持不变；新文件自注的2026-12-04日期原样保留。

| 用户要求 | 交付及边界 |
|---|---|
| 统一源码扩展名 | [D13 v1](../adr/0013-file-naming-v1.md)推荐`.cclng`，中英及未来locale共用，不按母语分后缀 |
| Core IR | 推荐`.ccir`，须有schema/version；当前调试JSON不是永久格式或稳定ABI承诺 |
| 项目配置/依赖锁 | 推荐`ccl.toml`/`ccl.lock`；不改Rust的Cargo.toml/Cargo.lock，尚无CCL解析器/依赖锁生成器 |
| D02补充 | [RFC 0002 v1](../rfc/0002-file-types-and-locales-v1.md)覆盖locale来源/冲突、首行元数据、UTF-8/BOM/位置、Unicode路径及编辑器身份；候选规则不覆盖S0 |
| 需求追踪 | [requirements.csv](../traceability/requirements.csv)现有878项：原704条、用户修订15条、差异化增补5条、命名条款154条；原723条ID及条款身份保留 |
| 来源及统计 | [source-map.json](../traceability/source-map.json)保留原1460行映射，另完整映射命名规范455行；[matrix-summary.json](../traceability/matrix-summary.json)明确D13未Accepted及分范围实现状态 |
| P0验收 | [P0/P1计划](../planning/p0-p1-plan.md)新增P0-D13-01至10，分别记录责任、输入、退出证据；[机器状态](../planning/d13-acceptance.json)保留未完成门 |
| 工具生态 | [冲突审计](../audit/d13-extension-ecosystem.md)区分实际冲突、名字近似、有限无命中及检索失败，不作全球唯一性声明 |

文档索引、AGENTS、总体方案、[验证目录](../planning/validation-catalog.md)和[风险清单](../planning/risks-and-research.md)同步更新。新增条款使用FN前缀，不重编号或关闭长期语言、GPU、认知、持续学习与连续递归自改目标。

## 实际执行的检查

| 命令 | 结果与证据 | 证明范围 |
|---|---|---|
| `python tools/audit_file_extensions.py` | [生态快照](../evidence/d13/ecosystem-snapshot.json)：3份公开目录、5个Marketplace查询、6个扩展清单及5个Windows后缀关联只读检查；GitHub/GitLab全局代码搜索均401 | 有限公开生态与本机观察；不是完整检索或注册 |
| `python tools/verify_file_policy.py` | [候选探针与原始日志](../evidence/d13/policy-probe.json)：56项候选检查和3项实际输出/IR等价断言通过，19次实际S0 CLI观察符合所记录预期、发现9项生产差距 | 隔离模型及原S0兼容/差距；不是D13生产验收 |
| `python tools/traceability.py` | 矩阵与来源映射再生成，保留原ID和条款身份 | 追踪文档生成；不是产品能力 |
| `python tools/document_check.py` | [文档核验](../audit/document-verification.json)：27项通过 | 两份原文哈希、逐行来源、旧ID、引用、S0代码/证据一致性及D13未接受状态 |

中英`.cclng`副本在显式locale下实际检查、运行并输出5050/2550/100，canonical Core IR相同；Unicode及空格路径经Windows脚本运行；完整导出另存`.ccir`可用check-ir检查。隔离模型检查文件/项目/CLI组合、错误位置、BOM/CRLF、NFC/大小写及代表性形似冲突。配置/锁仅是候选字段样本；编辑器仅验证JSON、语言贡献及代表性正则，未在实际VS Code、Oniguruma或LSP运行。

编译器和运行时Rust源码未改动；原S0的Debug/Release各49项测试结果通过代码哈希复核沿用，本轮没有重跑或宣称新增全套语言测试。没有新增性能结论。

## 已知差距与后续顺序

当前S0接受未知后缀、缺少locale时默认英文、忽略文件locale行、不读取项目默认值、没有按后缀隔离IR与源码；BOM及`emit-ir --output`也有差距。这些观察在探针中按production-gap保存，不能当作候选设计通过。

已有供应方资料和扩展清单证明`.ccl`、`.cclx`存在用途，编辑器语言ID`ccl`也已有使用者；原型选`cclng`并单列IR身份。所查目录没有命中`.cclng`/`.ccir`，只说明该范围结果。全局代码搜索401、macOS实机、完整插件/包生态和命名权属未完成，不能推导全球唯一性。

接下来先补有限检索覆盖和真实编辑器识别，再按RFC收敛locale冲突及文件类型规则；随后接入生产CLI/前端、项目schema和错误诊断，逐门验证，再制定显式迁移dry-run及兼容周期。新增核心语义取舍仍提交具体影响，不把候选实验视为用户已冻结的全部规则。P0门取得证据后追加接受理由与版本记录，脚本不自动把D13改成Accepted。

复现入口见[隔离实验说明](../../experiments/file-types/v1/README.md)。完整评审包可运行`python tools/review_bundle.py --name CCL-D13-review.zip`生成，保留命名规范、ADR/RFC、全部关联矩阵、验证/风险及实际证据；不覆盖历史S0评审包。
