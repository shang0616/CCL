# CCL 与初知（CHUZHI）

**[初知整体研究总览 v0.2](docs/reports/chuzhi-review-v0.2.md)**　[科学研究原则](docs/adr/0014-chuzhi-research-v2.md) · [全程审计](docs/reports/chuzhi-audit-v0.2.md) · [认知架构图](docs/cognition/chuzhi-architecture-v0.2.md) · [成长环境与学习](docs/cognition/chuzhi-environments-v0.2.md) · [回执实验原稿](docs/cognition/chuzhi-next-v0.1.md)

[当前研究进度](docs/planning/current.md) · [R21 指认澄清](docs/evidence/clarify/public-01/score.json) · [R22 范围修订](docs/evidence/sensebook/public-01/score.json) · [R23 交互结果](docs/evidence/desk/public-01/score.json)

## 初知中文指认实验台

Windows 下双击 [启动初知.cmd](启动初知.cmd)，或在项目根目录运行 `python -B -X utf8 experiments/desk/console.py`。使用本机现有的 `target/release/ccl.exe` 与 Python。加 `--demo` 可看一次[澄清演示](docs/evidence/desk-entry/cli-01/actual.json)。只操作内存副本。

依次输入下面几行。前两处 X 都在锚点右边时，第二个也恰好是最外的一个。换成三个 X 后，初知会要求区分这两种指法。

```text
原文 |XX
把青羽 X 改为 Y
记住 第2个
原文 |XXX
把青羽 X 改为 Y
记住 右边最外
```

核对预览后逐字输入本次显示的确认指令，或输入「取消」。单次指认用「第2个」。输入「帮助」查看约定、说话人、撤回和更正命令。位置关系限于锚点左右的最近、第二和最外。隐性变义仍需人检查。

默认结束进程就忘记。跨次使用可在命令后加 `--remember demo`，以后用同名档案重启。约定、别名和说话人**明文**留在 `target/chuzhi-desk/user-demo.json`，不会保存原文与确认码。按单写者设计。说话人名称只区分用法，不能认证身份。

## 历史研究入口

**[初知 R14 v0.1 阶段总报告](docs/reports/初知阶段汇总-R14-v0.1.md)**　候选一致时主动寻找反例。两种方法各发现 4/5 组，也共同漏掉一组。已用外部表及另一运行库核对。[唯一清单](docs/planning/current.md)

**[初知 R13 v0.1 阶段总报告](docs/reports/初知阶段汇总-R13-v0.1.md)**　实际操作反馈帮助修订限定条件。均衡选点未过替换门槛，保留类外反例和局部反证。[唯一清单](docs/planning/current.md)

**[初知 R12 v0.1 阶段总报告](docs/reports/初知阶段汇总-R12-v0.1.md)**　日程和单向通路两域，按需核验使可判定数从 12 增至 52/72。两法同分，保留简单法。另发现 3 个时间语义反例。[唯一清单](docs/planning/current.md)

**[初知 R11 v0.1 阶段总报告](docs/reports/初知阶段汇总-R11-v0.1.md)**　票件交接与会议排期共用范围记录。主动确认净省 14 问，新增两次误办。采用明示范围、版本表和缺项澄清。[唯一清单](docs/planning/current.md)

**[初知 R10 v0.1 阶段总报告](docs/reports/初知阶段汇总-R10-v0.1.md)**　六个新站点，96 单。学习法少问 41 次目的，净增 95 分，多出两次误投，保留缺项澄清法。[唯一清单](docs/planning/current.md)

**[初知 R9 v0.1 阶段总报告](docs/reports/初知阶段汇总-R9-v0.1.md)**　隐藏班次后，投递、争议和退回改变后续任务。条件法比同格最近少问 24 次，误投相同。事后简单查表也能覆盖新搭配。[唯一清单](docs/planning/current.md)

**[初知 R8 v0.1 阶段总报告](docs/reports/初知阶段汇总-R8-v0.1.md)**　跨会话从交接回执推断词义与角色。552 题中完整正确 396、错 6、暂缓 150。补查有条件收益，未达到替换简单方法的门槛。[唯一清单](docs/planning/current.md)

**[初知 R7 v0.1 阶段总报告](docs/reports/初知阶段汇总-R7-v0.1.md)**　从登记回执学习接法，为未见目标组合路径。人工接口下完整证明 64/64，改变接口后 33/64。批内保留未过门槛，附原始失败和勘误。[唯一清单](docs/planning/current.md)

**[初知 R6 v0.1 阶段总报告](docs/reports/初知阶段汇总-R6-v0.1.md)**　三条分别学习的关系接入同一条推导链。35 项中 26 项初见时各有证明却无共同证明，变化后完成 31 项。类外 4 项均失败。[唯一清单](docs/planning/current.md)

**[初知 R5 v0.1 阶段总报告](docs/reports/初知阶段汇总-R5-v0.1.md)**　从回执发现支持关系，再交 E1 修订。限定组 344 项相符，错接后 117 项结论正确但证明有误。保留类外失败。[唯一清单](docs/planning/current.md)

**[初知 R4 v0.1 阶段总报告](docs/reports/初知阶段汇总-R4-v0.1.md)**　整份来源留出。学得条件 560，直接采用 540，精确匹配 564。两项替换门槛未过，记录了同条件内的修订误伤。[唯一清单](docs/planning/current.md)

**[初知 R3 v0.1 阶段总报告](docs/reports/初知阶段汇总-R3-v0.1.md)**　暂定预测与行动选择已分开。16 个来源的三项推荐门槛均未过，保留简单计划基线。[唯一清单](docs/planning/current.md)

**[初知 R2 v0.1 阶段总报告](docs/reports/初知阶段汇总-R2-v0.1.md)**　旧解释满足经历时主动找反例。可组合表达式，两项收益门槛均未过。主组主动净分 992，最简规则 1110。[唯一清单](docs/planning/current.md)

**[初知 R1 v0.1 阶段总报告](docs/reports/初知阶段汇总-R1-v0.1.md)**　从多次经历发现适用条件。限定空间内未见组合 576/576，最近邻与两层树同分。四属性反例暴露了教学经历的盲点。[唯一清单](docs/planning/current.md)

**[初知 F v0.3 阶段总报告](docs/reports/初知阶段汇总-F-v0.3.md)**　[原阶段报告](docs/reports/wait-value-v1.md)　严格同投入未过，自主预算按合同通过，优势对样本敏感。双渠道优化结束。[实际轨迹](experiments/wait-value/README.md) · [适用条件研究建议](docs/cognition/applicability-review-v1.md) · [唯一清单](docs/planning/current.md)

**[初知 F v0.2 主动复查阶段汇总](docs/reports/recheck-v1.md)**　在线候选 141/240，相对禁买净增 850，仍比时间衰减法少 290。未达到付费收益门槛。[实际回放](experiments/recheck/README.md) · [根因和研究路线](docs/reports/recheck-methods-v1.md) · [唯一清单](docs/planning/current.md)

**[跨会话经验学习 F v0.1 汇总](docs/reports/receipt-learning-v1.md)**　主组分条件统计 56/64，全局统计 35/64，清空经历 31/64。最近一次反馈的离线基线也达 56/64。限定机制通过，未证明长期净收益。[运行与回放](experiments/receipt-learning/README.md) · [唯一清单](docs/planning/current.md)

**初知（CHUZHI）是智能系统研究主体，CCL 提供计算语言、执行机制和实验基础设施。** [E1 断言资格样机](docs/reports/e1-v0.1.md)的有限结果已原则接受。[D0 v0.4 阶段汇总](docs/reports/d0-v0.4.md)记录新版产品语义下 16 段、60 轮公开检查和语言习得方案。尚无独立留出及中文自然度结果。[v0.3](docs/reports/d0-v0.3.md) 旧边界 8/11，原判保留。[v0.2](docs/reports/d0-v0.2.md) 原正式结果仍为 50/72 段，未通过。G2 暂停，后续路线按实际证据重审。

**[初知 L0a 预检汇总](docs/reports/l0a-v0.1.md)**　镜像指认无法区分两个动作。一次澄清就能补全词表，但简单匹配和查询顺序足以解题，原方案不进入 L0b。[实际源码与复核入口](experiments/l0a/README.md)保留两次中止及续查记录。D0 仍为规则交互基线。

从[唯一任务清单与授权](docs/planning/current.md)进入，查阅[原能力审查](docs/reports/chuzhi-audit-v0.1.md)、[项目审计结论与 G 系列归档索引](docs/reports/chuzhi-archive-2026-12-15.md)和[跨学科研究、依赖与实验设计](docs/cognition/chuzhi-foundations-v0.1.md)。

## 试用初知 D0

在本次构建所在的 Windows 项目根目录执行下列命令。省略 `--demo` 可交互输入，`/退出` 离开。会话原文将保存在本地，请使用模拟信息。

```powershell
python -B -X utf8 experiments/d0/v04/chat.py --demo
python -B -X utf8 experiments/d0/v04/chat.py --scene 推导 --demo
```

[当前运行说明](docs/reports/d0-v0.4.md) · [八轮演示](docs/evidence/d0-v0.4/demo-01/1.txt) · [公开实录](docs/reports/d0-dialogues-v0.4.md) · [语言路线](docs/reports/language-acquisition-routes-v0.4.md) · [原 L0 任务书审阅稿](docs/cognition/language-acquisition-l0-review.md) · [旧版运行说明](examples/d0/README.md)

## 既有语言与应用基线

CCL 面向人类和 AI 共同使用。长期目标包括母语表达、高性能数据与并行计算、GPU、证据驱动认知、持续学习和连续递归自改。技术借鉴与研究目标见 [有效规范索引](SPEC.md)及[差异化设计增补](docs/spec/25-differentiation-v1.md)。

当前已验收交付基线为 **`67338ff54`：实际观察归属恢复补丁 v0.1.2**，限定于 **Windows GNU、单 crate 工作区**。语言仍为 S0 运行子集；有限应用实验、局部恢复补丁和完整语言／认知目标分别记录。该补丁已收尾，后续研究须另行定义任务。

[D13文件命名推荐 v2](docs/adr/0013-file-naming-v2.md)保持Recommended，未Accepted。当前已接入`.cclng`源码、`.ccir` IR、最小`ccl.toml`、项目/文件/CLI locale选择及类型分流；`ccl.lock`生成、TOML语言包和缓存尚未实现。历史`.ccl`保留兼容。有限检索不是全球唯一性证明，见[生态检查v2](docs/audit/d13-extension-ecosystem-v2.md)。

当前正式入口是 **Rust 中文/英文前端 → 类型与参数模式检查 → 类型化 CFG Core IR → 参照解释器**。另有支持有限普通用户函数的Core IR→C/GCC隔离实验，尚无完整本机/GPU后端或认知运行时。一次真实初学者辅助试点已记录困难及未完成题，普通使用窗口与研究记录器分开，易学性目标仍未复测。

第一次使用可双击根目录 **启动CCL.cmd**，每次先调用Cargo增量构建，成功后用本次校验过的编译器副本打开窗口；失败则停止并给出日志路径，不启动旧exe。在同一窗口打开例子、编辑、显式选择“解释运行”或“本机运行（实验）”并定位错误。不支持本机子集时具体诊断，不自动切换路径。六步内容从运行到数组、读取、重复读取、函数、修改；消费单独讲解，无测验或计时。当前需要已有GNU工具链及Python/Tk，详见[中文入门](docs/guides/getting-started-zh-v1.md)。

处理外部整数数据：窗口点 **统计示例 → 选择数据文件 → 解释运行／本机运行**。同一份CCL程序输出数量、顺序checked总和、最小、最大、大于阈值的数量；换数据文件后重跑即可。[程序、数据与简短说明](examples/bound-input/README.md)包含双语源码和命令行方式。[RFC0004](docs/rfc/0004-host-bound-integer-input-v1.md)限定为宿主绑定输入，不是完整文件IO；Python不解析或计算统计。

独立研究程序：[证据推导与全量失效重算微型样机](examples/evidence-mini/README.md)复用相同入口，由CCL实际记录证据、检查候选、查询四种支持状态并处理撤销/更正；宿主只运行和格式化。它使用现有S0，不是完整认知运行时或持久记忆。[报告](docs/reports/evidence-mini-v0.1-delivery.md)将工程结果、冻结后保留集和研究局限分开。

独立主动观察应用：[预算内主动求证样机](examples/active-observation/README.md)让 CCL 从公开历史选择下一次 `inspect`，环境只返回该节点的直接出边，再由 CCL 提交观察依据支持的非空路径或保留未知。正常命令行入口复用 S6，解释/本机配对执行；原搜索与证据核验继续复用，固定 BFS/DFS/LCG 不计学习。[启动稿](docs/cognition/active-observation-task-v0.3.1.md)和[报告](docs/reports/active-observation-v0.1-delivery.md)限定为有限环境控制闭环，不升级此前验收或长期目标。

独立经验应用：[跨回合经验更新与策略选择学习样机](examples/experience-learning/README.md)由 CCL 依据实际反馈更新可恢复的有限计数，并选择既有观察策略；宿主只协调、保存恢复和唯一提交。两次冻结将训练与未见评价分开。无任务特征的冻结状态必然选同一策略，[报告](docs/reports/experience-learning-v0.1-delivery.md)分别判断更新恢复、真实选择变化、默认 BFS 差异及所选固定策略一致性，不外推完整持续学习、持久认知或递归自改。

经验样机的[恢复修复 v0.1.1](docs/reports/experience-recovery-v0.1.1.md)补齐 F0 身份、待结算来源、同字节重放及旧成本核对；已验收的[归属补丁 v0.1.2](docs/reports/experience-recovery-v0.1.2.md)进一步在反馈投影和 APPLY 前核对实际观察策略与 SELECT 一致、回合身份与当前学习序列及更新模式一致，独立审计必须同时通过观察核验和来源绑定。错配时拒绝留痕，不执行 APPLY、不生成新经验版本；约定预算内的恢复和唯一提交约束已有定向验证。[只读恢复入口](examples/experience-learning/README.md)使用对应的新修复冻结，严格拒绝旧 F0 与新源码混用。

全部成功、失败、超时及原始证据保留；原 288 次训练、768 次评价及原 37 项恢复回归沿用各自版本，没有为本补丁重新运行或迁移。工程通过不升级为完整持续学习、持久认知、递归自改或架构优势；S4–S6 五项范围说明、D13 Recommended 和长期目标状态不变。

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
python -X utf8 tools/verify_bound_input.py --run-id my-new-input-check
python -X utf8 tools/verify_evidence_mini.py --phase directed --run-id my-new-evidence-check
python tools/traceability.py
python tools/document_check.py
```

输入及入口全套回归仍可使用verify_bound_input，需已有项目GNU工具链、GCC及Python/Tk；[40f8052结果](docs/evidence/bound-input/final-01/results.json)、[S6结果](docs/evidence/s6/final-05/results.json)、[S5历史结果](docs/evidence/s5/repaired-02/results.json)及[S2历史验证](docs/evidence/s2/verification/final-04/report.json)、[S1](docs/evidence/s1/verification.json)、[历史S0](docs/evidence/s0/verification.json)保留。verify_s6及旧记录器属于当时源版本，不把原“Rust未变”断言套到后来的输入能力；40f8052批次Rust已实际重跑。基础CCL解释执行不需要Python、Clang、LLVM SDK、LLM或GPU；Python用于实验/验证与轻量窗口。批次名须为新名称，旧目录拒绝覆盖。历史本机/性能命令见[S2报告](docs/reports/s2-delivery.md)。离线构建还需要固定crate缓存，锁文件本身不等于离线分发完成。

上述输入工作现已按40f8052验收；其Rust重跑属于当时记录。新的证据应用实验未改Rust/运行时/原入口，按身份沿用旧结果，只运行相关评价、程序、资源和入口验证。完整directed→freeze→final复现命令见[独立报告](docs/reports/evidence-mini-v0.1-delivery.md)，不能将directed开发集冒称保留集。新实验只记录限定的执行/验证成本，没有追加旧语言性能实验或优化工程。

## 从样例理解规则

[样例指南](examples/README.md)覆盖数组统计、函数分解、只读调用后继续复用、原地修改、返回新数据、显式消费和错误修复。

- 普通数组参数默认只读：`total(data)` 不消费、不深拷贝数据。
- 原地修改显式写 `change(mut data)`，中文为 `逐项加一(可变 数据)`。
- 消费已有数组显式写 `finish(take data)`；需要复制时用 `clone(data)`。
- `set(mut data, 0, len(data))` 的读写借用重叠会被拒绝。先算长度再调用写入；普通函数和内建函数遵守相同规则。

S0 的唯一具体规则见 [RFC 0001 v1](docs/rfc/0001-first-subset-v1.md)。后续语法及完整借用模型没有全部冻结。

文件策略见[RFC0002 v2](docs/rfc/0002-file-types-and-locales-v2.md)，结构限制及解析路径纠正见[RFC0003 v2](docs/rfc/0003-s0-resource-depth-v2.md)。当前64限制是S0实现边界，不冻结为长期语言上限；不改变结合顺序绕过检查。

## 评审与证据

- [实际观察归属恢复补丁 v0.1.2](docs/reports/experience-recovery-v0.1.2.md)、[ADR0011](docs/adr/0011-experience-observation-attribution-v1.md)：交付基线 `67338ff54`；该版本 14 项相关单元、17 项定向回归和 157 项文档核验通过。30 次真实 CCL 执行分为 24 次夹具准备与 6 次正常 APPLY 重放；受控夹具、复制记录及拒绝阶段零调用分别计量。[新冻结](docs/evidence/experience-attribution/freeze-final-01/freeze.json)、[定向结果](docs/evidence/experience-attribution/final-01/results.json)和[最终文档核验](docs/evidence/experience-attribution/review-03/document-verification.json)保留各自身份，失败与超时见报告。本次自述修订不计为重新验证这些运行结果。
- [恢复来源绑定 v0.1.1](docs/reports/experience-recovery-v0.1.1.md)：原 37 项回归与 final-01/final-02 及其冻结按原版本保留；最终输出关联 invocation-final-02，原 16.194s 外层计时明确注明来源未归档，不以内部耗时替代。
- [跨回合经验样机 v0.1 交付](docs/reports/experience-learning-v0.1-delivery.md)：288 次训练与 768 次评价属于原实验；[F0](docs/evidence/experience-learning/freeze-training-02/freeze-training.json)和[F1](docs/evidence/experience-learning/freeze-states-01/freeze-states.json)未被修复版本覆盖。更新恢复、真实选择变化、未见任务收益分别判断。
- [预算内主动观察样机 v0.1 交付](docs/reports/active-observation-v0.1-delivery.md)：有限环境中的主动观察与证据核验控制闭环；固定策略不计自主学习，原搜索／证明检查能力继续复用。
- [证据微型样机v0.1交付](docs/reports/evidence-mini-v0.1-delivery.md)、[实施表](docs/planning/evidence-mini-plan-v0.1.md)：60定向+32冻结后保留、503查询，完整重算独立参照与双路径/错误/成本记录；不外推现实零幻觉或完整认知能力。

- [独立宿主绑定整数统计交付](docs/reports/bound-input-delivery.md)、[实施表](docs/planning/bound-input-plan-v1.md)：复用S4–S6，运行时解析、CCL统计、双位置诊断及双路径资源对照；不是完整IO或新后端工程。

- [S6：Cargo入口构建与产物身份](docs/reports/s6-delivery.md)、[执行表v2](docs/planning/s6-plan-v2.md)：每次构建、失败停止、源码与二进制摘要、固定副本贯通窗口，40项相关测试及真实PowerShell/隐藏窗口通过。
- [S5：S4入口评审与四类定向修复](docs/reports/s5-entry-review.md)、[实施表](docs/planning/s5-plan.md)：旧高亮、另存为旧结果、编译器故障适配及函数名显示已修复，32项相关测试及隐藏窗口通过；当时的[S6建议](docs/planning/s6-plan.md)保留历史身份，后续实施见S6交付。
- [S4：S3收尾小修与已有能力统一入口](docs/reports/s4-delivery.md)、[有限实施表](docs/planning/s4-plan.md)：3项启动守卫与18项入口相关测试通过，无长基准重跑，cold未采纳，易学性无真人复测。

- [S3：cold位置策略的汇编与采样分析](docs/reports/s3-span-analysis.md)、[后续范围](docs/planning/s3-plan.md)：真实store减少但本次测量未显示加速，共同检查/句柄仍为主要wall-PC落点；记录仪器影响与丢失样本，eager默认和全部检查不变，没有扩大LLVM/GPU。
- [本轮收敛交付](docs/reports/s2-delivery.md)、[单项性能负结果](docs/reports/s2-performance.md)、[下一阶段实施表](docs/planning/s2-plan.md)。S2是工程批次名，语言仍为S0子集；eager默认保留。
- [S1分阶段交付](docs/reports/s1-delivery.md)、[S1性能](docs/reports/s1-performance.md)、[真实初学者观察](docs/reports/s1-learnability.md)保留历史身份，当前参与者没有新增任务。
- [历史D13纳入报告](docs/reports/d13-integration.md)：首次推荐及当时差距，当前进展见v2决策。
- [S0 交付报告](docs/reports/s0-delivery.md)：首个运行子集、命令结果、未完成能力及后续计划。
- [总体方案](docs/design/technical-proposal.md)与[P0/P1 历史实施表](docs/planning/p0-p1-plan.md)。
- [完整需求 CSV](docs/traceability/requirements.csv)、[阅读视图](docs/traceability/requirements.md)、[来源映射](docs/traceability/source-map.json)、[状态统计](docs/traceability/matrix-summary.json)。原有需求 ID 保持不变。
- [验证目录](docs/planning/validation-catalog.md)、[风险与研究](docs/planning/risks-and-research.md)、[文档核验结果](docs/audit/document-verification.json)。
- [初始工作区审计](docs/audit/workspace-audit.md)：保留初始只有规范时的观察，不作为当前实现状态。

远端专用仓库为 [shang0616/CCL](https://github.com/shang0616/CCL)。原始 v0.1 文件保持哈希身份，设计变更记录在版本化 RFC/ADR 和规范增补中。研究实验完成和长期能力得到验证分别记录。
