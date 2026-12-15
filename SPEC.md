# CCL 有效规范及版本索引

[当前研究任务及权限](docs/planning/current.md)单独维护。初知研究 v0.1 沿用第 25 章的计算定位，不修订语言规范、不增加认知类型或冻结架构。下列协议和历史授权仅在各自版本与范围内解释。

原始长期基线为 [CCL 语言与编译器技术规范 v0.1](CCL_语言与编译器技术规范_v0.1.md)，SHA-256 `A5F66CF2122D8DE0D251475B94C3B9ACF31B426A1BEE11F44E8F035EC5FCE3C9`。原文件不原地改写。

以下增补及局部 RFC 与基线共同构成当前设计依据；仅在各自明确生效的范围使用版本化修订，不将原型行为或尚未Accepted的推荐反向当作已冻结规范。

- [第 25 章 与现有高性能语言的差异化设计及技术借鉴 v1](docs/spec/25-differentiation-v1.md)：根据用户补充的长期定位新增。
- [RFC 0001 首个子集 S0 v1](docs/rfc/0001-first-subset-v1.md)：只固定本轮运行验证所需语义。
- [RFC 0004 宿主绑定整数输入 v1](docs/rfc/0004-host-bound-integer-input-v1.md)：有限只读绑定、拥有数组、快照与双位置诊断；不提供完整文件IO，不改既有调用/数值规则。
- [ADR 0001 总体方向与有限实施授权](docs/adr/0001-accepted-direction-v1.md)。
- [ADR 0002 Rust GNU 工具链](docs/adr/0002-rust-gnu-v1.md)。

## 文件命名推荐基线 未 Accepted

- [CCL 文件命名与扩展名规范 v0.1](CCL_文件命名与扩展名规范_v0.1.md)，455行，原始 SHA-256 `AAF5D2B5A3F76B04D523FC38441AAA4EB843E19377FA355791A0D21E089EF478`，原样纳入。
- [D13 推荐决策与接受门 v2](docs/adr/0013-file-naming-v2.md)：统一源码`.cclng`、Core IR`.ccir`、CCL项目清单`ccl.toml`和锁`ccl.lock`。状态Recommended，不是Accepted，不声称全球唯一。
- [D02文件/locale集成RFC0002 v2](docs/rfc/0002-file-types-and-locales-v2.md)、[生态检查v2](docs/audit/d13-extension-ecosystem-v2.md)、[P0验收状态](docs/planning/d13-acceptance.json)。
- [RFC0003 结构深度边界](docs/rfc/0003-s0-resource-depth-v1.md)、[ADR0004 有限自动本机实验](docs/adr/0004-native-core-experiment-v1.md)。
- [RFC0003 v2：解析验证路径及当前边界](docs/rfc/0003-s0-resource-depth-v2.md)、[ADR0005：有限用户函数及位置写入实验](docs/adr/0005-native-functions-and-span-experiment-v1.md)。既有调用语义不变。
- [ADR0006：位置策略汇编/采样方法](docs/adr/0006-span-assembly-sampling-v1.md)只记录实验依据，不改变默认策略或语义；S3已按当前范围收尾，cold未采纳。
- [ADR0007：已有能力的统一执行入口](docs/adr/0007-unified-execution-entry-v1.md)明确两条执行路径、能力拒绝和错误定位，不改变S0语义。
- [ADR0007 v2：结果与诊断契约](docs/adr/0007-unified-execution-entry-v2.md)修复S4评审发现的旧高亮/另存为旧结果/编译器宿主故障适配/函数名显示；v1和历史证据保留。
- [ADR0008：入口构建与产物身份](docs/adr/0008-entry-build-identity-v1.md)明确D11/D12的Cargo增量构建、失败拒绝、来源记录和窗口固定副本；不修改语言语义或D13接受状态。

当前S0支持`.cclng`、文件/项目/CLI选择、类型分流及显式IR输出；历史`.ccl`作为已知兼容类型保留，只有该兼容入口仍无配置默认en。最小清单不是完整包管理，完整D13/编辑器/Unicode项目索引尚未验收。Cargo.toml/Cargo.lock继续属于Rust实现。

当前有含普通用户函数的有限Core IR子集经C/GCC生成本机程序的实验，不是完整本机后端。单一性能候选未显示收益，默认策略未改变。本机、GPU、持续认知、持续学习、连续递归自改仍是长期目标；运行闭环或有限实验不等于长期体系验收。

## 独立研究应用协议

[证据推导与全量失效重算微型样机v0.1](docs/cognition/evidence-mini-v0.1.md)仅固定该研究程序的数据协议和有限世界语义，使用已有S0函数/数组/输入输出，不增加语言核心或认知IR类型。[工程与研究结论](docs/reports/evidence-mini-v0.1-delivery.md)分栏；当前没有跨运行持久记忆或增量失效算法验收。

[预算内主动求证启动稿v0.3.1](docs/cognition/active-observation-task-v0.3.1.md)合并完整v0.3与用户三项澄清，授权范围仅为静态有限环境中的主动观察/证据控制应用。[实现设计v0.1](docs/cognition/active-observation-design-v0.1.md)固定应用协议校验顺序、公开历史和资源边界；不修改语言语义、原规范或D13状态。旧BFS/证明检查复用，固定策略不计学习，未知不计不可达，工程通过与策略优势分别验收。

[跨回合经验任务书v0.2.1](docs/cognition/experience-learning-task-v0.2.1.md)是独立应用协议和实验边界，合并330范围优先、F0/F1和SELECT启动分母三项澄清。[ADR0009](docs/adr/0009-experience-learning-v1.md)记录有限全局偏好、单写者/唯一提交与离线同构工具的理由、替代和成本。此协议不扩语言/IR/运行时；有限宿主快照不验收完整P6，固定学习规则不自改。旧规范、既有验收、D13 Recommended和长期目标不变。

[ADR0010恢复绑定修复](docs/adr/0010-experience-recovery-bindings-v1.md)只收紧宿主来源／待结算恢复与独立审计。原F0/F1和288/768不改写；新修复冻结、已见任务回归与原未见评价分列，不修改CCL数据协议或语言语义。
