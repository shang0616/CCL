# 当前唯一任务清单 · CCL 第二代

[技术规范 v2.3](../../SPEC.md) · [ADR 0015](../adr/0015-machine-native.md) · [ADR 0016](../adr/0016-knowledge.md) · [ADR 0017](../adr/0017-interactive-feedback.md) · [ADR 0018](../adr/0018-information-fidelity.md) · [需求](../traceability/requirements.md)

1. **当前基线**　机器原生方向生效。已完成[工程审计](../audit/generation-2.md)和[候选架构评审](../research/machine-native.md)。加入[知识学习与自主研究](../research/knowledge.md)及[机器参考目录](../reference/catalog.json)。目录分别标明第一代示范和实验引用，第二代正式语义、性能验收及初知掌握均未确定。
2. **M0 已完成**　[方案与复核入口](m0.md) · [机器总账](../evidence/m0/index.json)。24 个起点、六种实现组合。保留局部更新与索引文本对照，图方案未过扩展门槛，不追加同题调优。D1 只验证第一代示例。没有选定最终架构。
3. **B1 有限可行**　[自举研究与复核入口](../research/bootstrap.md) · [机器总账](../evidence/b1/index.json)。第一代 CCL 构造并解释的五指令实验语言可表达自身结构检查器。91 帧双路径轨迹一致，两个错误检查器仍通过结构检查。N13 开放。
4. **B2 受限自汇编完成**　[研究与复现](../research/bootstrap.md) · [机器总账](../evidence/b2/index.json)。MA 可重建自身和其他程序，现有完整编译器及本机执行器仍依赖外部工具。保留错误汇编器重建自身的反例。
5. **B2 后续已完成受限自解释**　[临时表与嵌套执行](../research/bootstrap.md) · [三批总账](../evidence/b2d/index.json)。保留只读前缀法和有界临时表。MA8 解释器可运行自己的镜像并执行小程序。未知故障层级和同码误判保留。
6. **B3 完成有限验证**　[只读共享与故障位置](../research/bootstrap.md#b3-只读共享与故障位置) · [机器总账](../evidence/b3/index.json)。固定双层解释器下，一份镜像能支持更长输入。嵌套重建 T 同时受容量和取指限制。[样本勘误与成本捷径](../research/fidelity.md#b3-只读复核)另记。
7. **B4 有限验译完成**　[执行与复核](../research/bootstrap.md#b4-公开执行与独立复算) · [总账](../evidence/b4/index.json)。逐份核验拦下可重复错译。保留源算法错误、标签掩盖和脱离调用的回执错配。
8. **B5 单次调用内交接完成**　[实现与复核](../research/bootstrap.md#b5-单次调用内交接) · [总账](../evidence/b5/index.json)。两种 MA8 汇编器能从原文自重建和相互生成。固定应用优先直接装载。保留超限却给出完整输出的反例。下一项优先[撤去生成器的能力对照](m0.md#b6-撤去生成器后失去什么)，另定预算。暂缓 L1、完整工具链和编译器改写。
9. **待验证**　[交互式结构编辑与实时反馈](../research/interactive-feedback.md)纳入架构评审。[I1](m0.md#i1-连续编辑与反馈资格) 只做后续验证设计，未启动。B3 仅模拟了迟到回执，不构成 I1 验收。[N20 信息保真](../research/fidelity.md)纳入评审，[Q1](m0.md#q1-转换后还能回答什么)为候选。继续优先自举，其他研究不自动启动。
10. **暂停**　R23 后的初知常规推进及其他历史任务全部暂停。保留已经产生的本地成果，禁止补跑旧正式组、重定旧成绩。仅在新授权下恢复。历史清单及其中的操作授权均已失效。
11. **维护**　按[归档目录](../history/README.md)查旧版，在现行矩阵记录新研究。历史完整性、现行文档一致性和新能力实测分开判定。
