# 初知研究工作区与 CCL 能力审查 v0.1

2026-12-15 · [权限与目标](../planning/current.md) · [研究依据、依赖和预算](../cognition/chuzhi-foundations-v0.1.md)

**判断**　现有 S0 足够表达小规模整数事件、版本检查、查询及有限选择。最先要解决的是何时有资格断言、何时必须保留不确定，以及如何发现把教师答案当成理解的错误。尚无证据表明先改语言核心或增加硬件能解决这些问题。

## 调整范围与取证

起点为 D:/ccl，main 与本地 origin/main 同指 4a8a2061596be58947bce5f51bd2d7bf2013d2199642bbc8e697eb2a37c00c98，工作树干净。验收点仍为 67338ff54。按 Git 清单检查 118087 个跟踪路径，检索证据目录外 77 份 Markdown，核对根规范全文及两份基线哈希、增补、入口、13 份 ADR、6 份 RFC、17 项规划文件、17 份报告、研究协议和需求矩阵。对照源码、测试、冻结清单和代表性日志。未逐条复算原始试次，未查询远端或假定其他工作区也没有记录。

|范围|此前|本轮实际文件与处理|
|---|---|---|
|修改|工程入口突出恢复补丁，沿用早期推送授权，旧实施表标为当前|[README](../../README.md) 补研究入口，[AGENTS](../../AGENTS.md) 收窄权限并指向唯一清单，[SPEC](../../SPEC.md) 分开研究与规范|
|新增|缺初知统一的研究管理与证据分级|[docs/planning/current.md](../planning/current.md)、本文件 docs/reports/chuzhi-audit-v0.1.md、[docs/cognition/chuzhi-foundations-v0.1.md](../cognition/chuzhi-foundations-v0.1.md)|
|全部原位保留|旧版日期、任务、结果和冻结身份|除上述三个修改文件外，基点所有跟踪文件原样保留。两份根规范、Cargo 配置、启动程序、compiler、runtime、locales、examples、experiments、tests、benchmarks、tools 和 docs 原文件均不迁移。忽略目录 .tools、target 不作验收材料|

完整保留清单可由 `git ls-tree -r --name-only 4a8a20615` 排除上述三项修改得到。原 [docs/evidence](../evidence/) 共 117808 个跟踪文件，Git 树 ID 为 `2f3bdbeea82c2d0f914a7f91d2577462daf4dd55ac26ae0d6ab3ae6789cbbb8b`。树 ID 用于定位版本，不代替执行证明。旧审计 JSON 只说明当时版本。

## 历史证据与能力边界

下表均为原报告口径，未新增测试或性能测量。Windows GNU、单 crate 有限验收不跨平台继承。原始记录按 [evidence](../evidence/) 下同名批次查找，含开发失败和未完成记录。

|阶段及状态|可复查实现与验证|尚不能推出|
|---|---|---|
|S0 有限通过|[语义](../rfc/0001-first-subset-v1.md)及 [S0 报告](s0-delivery.md)。compiler/{syntax,semantic,ir}.rs 和 [解释器](../../runtime/interpreter.rs) 支持中英统一类型化 CFG、函数、分支循环、Bool/I64/F64/Unit、受检整数、只读/修改/消费一维整数数组和 Fault。[Debug 日志](../evidence/s0/logs/test-debug.stdout.log)含 strict_float_rounding_and_order，原 Debug/Release 各 49 项通过|F64 可有 Inf/NaN，无隐式整浮转换。输出文本不提供任意文本计算。手写 LLVM/C 探针不计自动后端，内部 IR 不对任意外来代码承诺安全|
|S1–S3 收尾，cold 未采纳|[S1](s1-delivery.md)、[性能](s1-performance.md)、[单人辅助试点](s1-learnability.md)、[S2](s2-delivery.md)、[对照](s2-performance.md)、[S3](s3-span-analysis.md)。experiments/native-core/v2 有限普通函数降至 C/GCC。N=100000，events=0/1 时 cold 内核中位数约高 4.0%/3.3%，保留 eager|无全语言性能优势，易学性未验证，未确认换后端有益|
|S4–S6 已收尾|[S4](s4-delivery.md)、[S5](s5-entry-review.md)、[S6 v2](s6-delivery.md) 记录双路径窗口、构建身份与失败处理，v1 计划留档|五项边界见下。非完整分发或第二平台验收|
|D13 Recommended|[首次纳入](d13-integration.md)、[ADR0013 v2](../adr/0013-file-naming-v2.md)、[验收表](../planning/d13-acceptance.json) 区分早期建议与后续有限接入|未 Accepted，未证明全球唯一，锁生成、完整工具仍缺|
|绑定输入已交付|[RFC0004](../rfc/0004-host-bound-integer-input-v1.md)、[实现](../../runtime/bound_input.rs)、[双路径验证](bound-input-delivery.md)。宿主选一文件，首次读取最多 1 MiB 字节快照，运行时解析整数，重复读取独立拥有，CCL 统计|未提供通用文件、字符串或持久存储 API|
|证据样机 v0.1 完成|[CCL](../../examples/evidence-mini/evidence.cclng)、[冻结](../evidence/evidence-mini/freeze-01/freeze.json)、[报告](evidence-mini-v0.1-delivery.md)。正路径、精确负支持、替代路径、撤销后全量重算。定向 168 与保留 335 共 503 查询状态正确，有支持 327/327|依赖给定事件。无现实鉴真、增量删除或普遍可靠性证明|
|主动观察 v0.3.1 任务已结束|[CCL](../../examples/active-observation/agent.cclng)、[冻结](../evidence/active-observation/freeze-01/freeze.json)、[交付](active-observation-v0.1-delivery.md)。16 节点静态图，32 配对单元等权成功率 BFS 45.3125%，DFS 与 LCG 各 43.75%|固定选择不计学习，未见相对 BFS 总体优势，未知不代表不可达|
|经验 v0.2.1 任务已结束|[CCL](../../examples/experience-learning/learner.cclng)、[F0-02](../evidence/experience-learning/freeze-training-02/freeze-training.json)、[F1](../evidence/experience-learning/freeze-states-01/freeze-states.json)、[报告](experience-learning-v0.1-delivery.md)。288 训练、768 评价。三终点选择 LCG/LCG/BFS，平均 71.354%，默认 68.750%，平均多 0.00521 次观察|仅 8 个基础图，全局偏好无法逐图选臂。未学新程序，未证明普遍迁移|
|恢复 v0.1.1 与 v0.1.2 分别收尾|[来源修复](experience-recovery-v0.1.1.md) 用[原冻结](../evidence/experience-recovery/freeze-final-02/freeze.json)及 final-02 的 37 项。[归属补丁](experience-recovery-v0.1.2.md) 用[新冻结](../evidence/experience-attribution/freeze-final-01/freeze.json)及[定向结果](../evidence/experience-attribution/final-01/results.json)，14 单元，17 检查、30 实际调用|宿主核对来源、策略、回合与唯一提交，未重训。不得混用旧 F0 与新源码，不补造缺失外围计时|

S4–S6 五项沿用原定义。① 固定副本只覆盖前端/解释器 exe，Python lowerer、C 运行时和 GCC 取自工作区或环境。② 窗口进程创建和初始化分记。③ 旧 Rust 结果按未变身份沿用。④ Cargo、哈希、复制与批次保存计成本。⑤ 保留成功失败、旧需求、证据、D13 和长期目标原状态。

## G 系列独立归档登记

初查后工作区出现未跟踪的 CCL-G2-v0.2-public-reproduction（`README.md`），原位只读保留，不计入本轮新增或上述 Git 树。G1、G2 v0.1 未见各自原包，依据本轮任务书和 v0.2 报告的历史说明登记，不能将本地早期应用改名补位。Linux x86_64 GNU 真实 CCL 解释器结果只在原路径成立，禁止记作 Windows GNU 或 C/GCC 本机结果。

|版本|保留结论|缺口与处置|
|---|---|---|
|G1 历史独立保留|成功、失败、负结果与未完成范围待原件核对|v0.2 提到类外盲点，未列完整明细，均不推断，不从 G2 回填|
|G2 v0.1 历史负结果|零入库不变|其余指标待原件，不被 v0.2 覆盖|
|G2 v0.2 公开探针，归档待续|S40-H6 按需求解、六原语实际候选生成执行、根部一层反向约束、小规模剪枝与搜索闭合核验、撤销恢复重算、TD/OPT/DP 与独立强基线比较|未完整搜索 H6，未任意深度递归传播。TD 无一致实际 CPU 优势，高预算相对同序 OPT 无全域正确率提升。两域均未通过任务数与观察鉴别力门槛|
|G2 后续及 G3 未启动|v0.2 无正式结构价值学习、正式入库或盲测迁移。L-comp、L-use 后续合同未实施、未冻结|不扩大序列环境或修补包络争优。后续原件按版本登记来源、平台、冻结摘要、失败、未完成及资源记录，不覆盖或重跑|

### v0.2 公开包可核查部分

协议（`CCL-G2-v0.2-public-protocol.md`） SHA-256 为 `a13a7664edce34581354ac25fd21c9419c1466536495bc03dcc37b82d229e656`。清单（`SHA256SUMS`） 自身 SHA-256 为 `736c3e8549f09049cef8fcab6d9d4a1d0a636f903625e09444097e558f69a920`，本轮读取并核对全部 64 项匹配。包述基点 67338ff54 的树与本地 Git 一致。仅证明与所附清单相符，未独立认证出处、运行二进制或重做语义审计。未跟踪包不随仓库检出，包内路径相对于该本地目录。

据报告 §1–4（`CCL-G2-v0.2-public-report.md`）及包内离线审计（`evidence/final-immutable-offline-audit.json`），src/demand.cclng 与平衡调度变体执行候选，宿主保存目标、评分、外部冷暖参照。145 次含主试 96、机制 40、诊断 2、RSS 校准 7。核心 136 条 CPU 合计 44.032 s，墙钟合计 44.265 s，47 条未闭合。首次借用错误、两次目录末尾序列化错误及原 RSS 污染保留。七次校准峰值 7656–22240 KiB 仅限采样。H₂ 撤销再查的相容集合 1→3→1，计费 4→4→6，不能把撤销当退款。

|域|公共组合、合格族（目标 16、4）|八点唯一|高档 TD / OPT 全域正确|相同样本 CPU 秒 TD / OPT|
|---|---|---|---|---|
|S40|8、2|1/8|3/8、3/8|2.403 / 2.342|
|P169|8、2|0/8|2/8、2/8|2.737 / 2.781|

高档计费工作分别少 22.9% 和 29.3%，不等价于 CPU 提速。低档 P169 多一个正确不足以推广。两域暖 DP 都为 3/8，且需另计准备成本。任务构造超出展开上限与观察不足分属设计和信息问题。报告末尾修复包络建议已暂停。

## 需求关联与验证边界

沿用[矩阵](../traceability/requirements.csv) 901 条 ID，不把用户新方向写成原规范条文。旧修订序号截止 USR-20261203-38，归属补丁另按 [ADR0011](../adr/0011-experience-observation-attribution-v1.md) 与报告追踪。下表为研究交叉索引，无新增产品验收。

|已有 ID|实现与验证依据（上表）|待证方案|
|---|---|---|
|G-02、G-03、CCL-04-0255、CCL-04-0318|S0 双语与绑定输入|E4 中文理解，不能把编程别名当习得|
|G-09、G-11、USR-20261203-35、CCL-12-0811、CCL-12-0826、CCL-20-1325|证据样机，来源鉴真未解|E1 断言与撤销|
|CCL-13-0867、CCL-13-0868、CCL-20-1328、USR-20261203-37、USR-20261203-38|经验与宿主恢复|E2 巩固与保持|
|CCL-14-0915、CCL-20-1329、USR-20261203-36|主动观察|E3 控制收益|
|G-10、CCL-21-1348、CCL-02-0158|无完整产品验证|E5 教师撤离，远期另验自改|
|G-04 至 G-08、CCL-06-0451、CCL-06-0433|S0 数值与 S1–S3 有限性能|条件性数值路线，张量与异构待证|

本轮文档核验覆盖 6 个文件的 157 处仓库内链接，目标均存在。显式引用的需求 ID 均在 901 条矩阵内。两份规范 SHA-256 仍与 AGENTS 所列基线一致，已跟踪差异通过 git diff --check，新增稿另查行尾空格。未核验所有外链的长期可访问性。无新增性能、易学性、跨平台或学习结果。原 P0–P8、子集交付和完整目标分开记载。
