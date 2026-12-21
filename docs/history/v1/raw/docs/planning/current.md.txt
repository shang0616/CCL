# 初知 CHUZHI 与 CCL｜研究现状、方向和授权 v0.2

2026-12-17 · 唯一有效任务清单 · **R21–R23 达到有限中文指认、澄清、记忆修订与一次确认的可运行里程碑，停在这里审视方向。**

[启动初知](../../启动初知.cmd) · [入口说明](../../README.md#初知中文指认实验台) · [Windows 入口实录](../evidence/desk-entry/cli-01/actual.json) · [逐轮记录](../evidence/desk/public-01/turns.jsonl) · [三阶段只读复核](../../experiments/desk/analysis/check.py)。限定在本机内存文本和六种位置关系，稳定范围由人声明，隐性变义仍可能产生错误预览。下一优先问题是当已有表示无法表达用户指认时，能否从不同情境的修正中发现新的参照物和关系，例如“乙后那个”。换对象和措辞验证，先与字面匹配及直接询问比较。尚未实施。按[协作规则](../../AGENTS.md)继续，暂停单独的阶段汇总 Markdown。

[规范索引](../../SPEC.md) · [第 25 章](../spec/25-differentiation-v1.md) · [整体总览](../reports/chuzhi-review-v0.2.md) · [科学原则 ADR 0014](../adr/0014-chuzhi-research-v2.md) · [有效性审计](../reports/chuzhi-audit-v0.2.md)

## 总体目标与研究原则

初知（CHUZHI）是自主认知、持续学习、自然语言交流和未来自主改进的研究主体。CCL 是服务于初知的计算语言、执行机制与实验基础设施。人和 AI 的判断都可能出错，CCL、Transformer、模型和硬件均可依证据替换。初知要从有限计算、记忆、反馈和探索规则出发，通过实际经历、教学和反复实践认识世界，主动求证，保存并修订知识，形成可迁移的方法。远期检验能否连产生、选择、验证改进的方法也持续改善。聊天表现、外挂记忆、参数或记录增长都不能单独证明成长。

CCL 继续面向人与 AI，保留母语低门槛、多语言统一语义、安全、高性能、并行、异构计算及受控递归改进全部目标。现阶段优先利用 CCL 实算和独立参照，允许按表示、正确性及真实成本更换实现，不把宿主或外部教师的能力计入初知自主学习。类型、IR、存储与执行架构可以演进。由具体失败提出最小变更，先说明语义、替代、成本、兼容、迁移和退出条件，经审阅再实施。允许复用成熟工具与库，分账记录实际计算责任。

- 先列先验和可见信息，隔离教师、候选、隐藏任务、验证和恢复。不得内置待学答案或让候选改评分。结论绑定来源、条件、版本与反例。预测不得冒充事实。
- 将观察结果、理论解释、个人构想和项目假设分开。预先规定对照、独立单位、资源和停止条件。保留失败、未完成、退化和成本。方向接受不代表机制成立。
- 保留可用中文交互和自主语言学习两项目标。先验、经验作用、未见任务净收益、旧能力保持和新结构形成分别检验。近期排除图像、语音、多模态、机器人和复杂物理环境。架构开放，接受推翻原方案的证据。

## 本轮清单与退出点

|事项|状态与交付|
|---|---|
|核查工作区、调整目标、整理历史|保留[原本地审查](../reports/chuzhi-audit-v0.1.md)。[项目归档索引](../reports/chuzhi-archive-2026-12-15.md)已纳入完整审计报告、G1、G2 v0.1 与 G2 v0.2 原始 ZIP 和展开文件|
|项目状态|采纳[审计 §3 的逐项目状态](../reports/CCL-CHUZHI-ReadOnly-Audit-and-Roadmap-2026-12-15.md)为 cdbf71395 基线，后续变化只在本页登记。67338ff54、S4–S6 五项范围、D13 Recommended、易学性未验证不变|
|E1|[启动稿](../cognition/e1-v0.1.md)与[正式结果](../reports/e1-v0.1.md)。一次冻结，48/48 例符合预期，含 4 例截断、2 例拒绝、1 例真实计划故障。仅 Windows GNU 有限应用通过，用户原则接受限定结果。原正式组不再运行|
|D0 v0.2|[设计审阅与准入](../cognition/d0-review-v0.2.md)、[阶段汇总与失败分析](../reports/d0-v0.2.md)、[试用入口](../../examples/d0/README.md)。规则版已接入 E1 和真实数量程序。公开组 72/72 段，同一开发者另编的留出组 50/72 段、联合 269/312 轮，发生模拟误写，未验收。双人自然度未测，未接模型。|
|D0 v0.3|[阶段汇总](../reports/d0-v0.3.md)、[语义和动作协议](../cognition/d0-protocol-v0.3.md)、[人评设计](../cognition/d0-evaluation-v0.3.md)、[技术路线](../reports/chuzhi-language-routes-v0.3.md)、[自主习得候选](../cognition/language-learning-candidate-v0.3.md)。仅公开验证。P 66/72，H-old 67/72（未拆分旧标签 64/72），边界 8/11，新增 84/84 轮。自然度未测，无新留出成绩。|
|D0 v0.4|[阶段汇总](../reports/d0-v0.4.md)、[产品判定](../cognition/d0-product-v0.4.md)、[原始对话](../reports/d0-dialogues-v0.4.md)、[独立评价设计](../cognition/d0-independent-evaluation-v0.4.md)。新合同公开检查首批 58/60，补全省略核验角色后 60/60，16/16 段。5 次模拟未污染主状态。用户已认可限定公开结果。保留为规则基线，无独立留出及自然度结果。|
|语言习得|[技术路线比较](../reports/language-acquisition-routes-v0.4.md)与[L0 任务书审阅稿](../cognition/language-acquisition-l0-review.md)。按[预检方案](../cognition/l0a-preflight.md)完成 [L0a 有限预检](../reports/l0a-v0.1.md)。616 组词义与 10 组角色解释两解相符。公开题序泄漏，简单基线完整覆盖。许可 5/6 精确符合，另 1 项追问无写入。见[源码与原始证据](../../experiments/l0a/README.md)。不进入 L0b。|
|研究方向更新|[关联、调度、主动质疑与计算](../cognition/chuzhi-architecture-v0.2.md)和[环境、语言、结构学习](../cognition/chuzhi-environments-v0.2.md)为候选设计。整体方向已认可。已实施下列 F 系列及 R1 至 R23 有限实验。|
|跨会话经验 F v0.1|[实施合同](../cognition/receipt-learning-v1.md)、[真实源码与回放](../../experiments/receipt-learning/README.md)、[公开比较](../reports/receipt-learning-v1.md)及[资源账](../reports/receipt-learning-resources.csv)。Windows GNU 上完成 12 个世界、192 次教学和 96 个决定点。主分析 4 对，分条件 56/64、全局 35/64、清空 31/64、错史 10/64。通过事前有限门槛。离线最近法同分。仅可撤销条件统计、原始经历恢复及受限调度。未证明长期回本或自主形成认知结构。|
|主动复查 F v0.2|[事前合同](../cognition/recheck-v1.md)、[源码与回放](../../experiments/recheck/README.md)、[方法比较](../reports/recheck-methods-v1.md)及[公开结果](../reports/recheck-v1.md)。4 块 × 6 族，每合同每法 240 个主请求。实际 CCL 决定付费 20 次，14 次反馈改变下一主选。候选 141/240、净值 16650，对禁买 +850，低于时间衰减 290，未过收益门槛。保留反例及预检常量勘误。|
|信息获取时机 F v0.3|[合同](../cognition/wait-value-v1.md)、[原问题及求解](../reports/wait-value-methods-v1.md)、[源码回放](../../experiments/wait-value/README.md)、[结果与资源](../reports/wait-value-v1.md)。8 块，每块 8 个相关情形。严格同投入 10568，对 KG 时机法 −160，未过。自主预算 10696，对随机时机 +88，6/8 块胜，按合同通过。剔除单块时有 5/8 不再领先。结束双渠道优化。|
|适用条件发现 R1 v0.1|[事前合同与程序](../../experiments/applicability/contract.md)、[CCL 学习程序](../../examples/applicability/learn.cclng)、[公开实测](../evidence/applicability/public-01/score.json)和[单文件汇总](../reports/初知阶段汇总-R1-v0.1.md)。9 组镜像，受限 44 种条件内新物件同组合及未见组合各 576/576，最近邻和两层树同分。四属性等效解释在未见组合上给出完全相反的答案。仅限受约束关系筛选和计划，未自主产生新解释。|
|主动寻找反例与生成解释 R2 v0.1|[事前合同](../../experiments/blindspot/contract.md)、[CCL 程序](../../examples/blindspot/probe.cclng)、[结果](../evidence/blindspot/public-01/score.json)及[单文件汇总](../reports/初知阶段汇总-R2-v0.1.md)。8 块主组，等费选点只赢 3 块，自主支出净分 992，低于最简规则 1110。两门均未过。能按需组合一层修正式，与预扩库在本批行为相同，未形成新表示。类外挑战 13 项预测错误。|
|取证与知识使用分离 R3 v0.1|[合同](../../experiments/use-policy/contract.md)、[CCL 实现](../../examples/use-policy/use.cclng)、[实测](../evidence/use-policy/public-01/score.json)及[单文件汇总](../reports/初知阶段汇总-R3-v0.1.md)。8 图和 8 份文本。固定不额外查时，风险筛选 938，简单基线 1086。固定作答时，按价值等费选点 934，随机 915，自主支出 948。三项跨来源推荐门槛均未过。保留暂定预测与行动分离，不外推自主表示或领域知识迁移。|
|经历共享与局部修订 R4 v0.1|[合同](../../experiments/sharing/contract.md)、[CCL 实现](../../examples/sharing/share.cclng)、[实测](../evidence/sharing/public-01/score.json)及[单文件汇总](../reports/初知阶段汇总-R4-v0.1.md)。整份另留 8 图和 8 文件，初见时学得条件 560，直接采用 540，精确匹配 564。图上错配计划完全相同。学得条件和动态停借均未过替换门槛，同条件内仍有误伤。|
|支持依赖与修订 R5 v0.1|[合同](../../experiments/dependency/contract.md)、[CCL 实现](../../examples/dependency/learn.cclng)、[实测](../evidence/dependency/public-01/score.json)及[单文件汇总](../reports/初知阶段汇总-R5-v0.1.md)。限定语法下从经历恢复 43/43 个结构，简单读表法打平。接 E1 主组 344 项相符。错接后 117 项结论相同但依据错误。保留首次无区分度及类外 4 项失败。|
|组合证明与补证 R6 v0.1|[合同](../../experiments/composition/contract.md)、[CCL 实现](../../examples/composition/join.cclng)、[实测](../evidence/composition/public-01/score.json)及[单文件汇总](../reports/初知阶段汇总-R6-v0.1.md)。给定接口下三关系组合。35 个类内隐态初见有 26 个各有证明但无共同证明，变化后完成 31 项、暂缓 4 项。补查净分 102，简单对照 100 多完成两项。类外 4 项均失败。|
|接口学习与目标组合 R7 v0.1|[合同及输入修订](../../experiments/wiring/contract.md)、[CCL 实现](../../examples/wiring/connect.cclng)、[原分](../evidence/wiring-01a/public-01/score.json)、[勘误及复用账](../evidence/wiring-review-01/reconciled.json)及[单文件汇总](../reports/初知阶段汇总-R7-v0.1.md)。人工接口下按经历连接，三步内 64 项完整证明均正确，全表组合打平。批内保留仅 8/16 份省步骤，未过门槛。接口改变后仅 33/64。|
|跨会话语境与角色复用 R8 v0.1|[合同](../../experiments/continuity/contract.md)、[CCL 实现](../../examples/continuity/learn.cclng)、[实测](../evidence/continuity/public-01/score.json)及[单文件汇总](../reports/初知阶段汇总-R8-v0.1.md)。显式版本查表。人工给定条件轴下按回执恢复用法。末两根一致净分 114，同格最近 96，替换门槛未过。去补查 102。保留 6 次隐含变化早期误判。|
|隐藏班次与交接行动 R9 v0.1|[合同](../../experiments/handover/contract.md)、[CCL 实现](../../examples/handover/act.cclng)、[实测](../evidence/handover/public-01/score.json)及[单文件汇总](../reports/初知阶段汇总-R9-v0.1.md)。沿用 R8 旧账，模拟票位决定下一单。条件法净分 516，同格最近 468，各误投 12。三项限定判据通过，事后相反组合查表同样覆盖 24 项新搭配。|
|语言、意图与澄清 R10 v0.1|[合同](../../experiments/intent/contract.md)、[CCL 实现](../../examples/intent/choose.cclng)、[实测](../evidence/intent/public-01/score.json)及[单文件汇总](../reports/初知阶段汇总-R10-v0.1.md)。六个合成新站、96 单。学习法净分 551，缺项法 456。跨站及站内更新达到限定收益线。发生两次误投和一次答非所求，未通过替换门槛。|
|历史认识的适用范围与提问 R11 v0.1|[合同](../../experiments/scope/contract.md)、[CCL 实现](../../examples/scope/reuse.cclng)、[实测](../evidence/scope/public-01/score.json)及[单文件汇总](../reports/初知阶段汇总-R11-v0.1.md)。明示范围与版本表加缺项澄清净分 1428，主动确认范围 1410。受限问题构造得到验证，两域各新增一次误办，未通过替换门槛。|
|从目标和证据发现缺口 R12 v0.1|[合同](../../experiments/gap/contract.md)、[CCL](../../examples/gap/seek.cclng)、[总账](../evidence/gap/public-01/score.json)及[单文件汇总](../reports/初知阶段汇总-R12-v0.1.md)。静态可判 12/72，在线两法各 52/72、69 问、净 347。查共用条件未过替换门槛。保留 3 个漏查反证和 3 个时间语义反例。|
|由后果验证和修订前提 R13 v0.1|[合同](../../experiments/revision/contract.md)、[CCL](../../examples/revision/revise.cclng)、[总账](../evidence/revision/public-01/score.json)及[单文件汇总](../reports/初知阶段汇总-R13-v0.1.md)。旧规则 146/216，首个分歧 203/216，均衡 216/216。净分 0、31、46，均衡仅赢 4/8 组。6 个受限分支中 3 项反证、3 项未知。保留类外失败。|
|主动挑战前提 R14 v0.1|[合同](../../experiments/challenge/contract.md)、[CCL](../../examples/challenge/find.cclng)、[总账](../evidence/challenge/public-01/score.json)和[单文件汇总](../reports/初知阶段汇总-R14-v0.1.md)。5 组存在反例，固定边界与最大距离均发现 4 组，随机法 3 组，包含共同漏项。已核对外部表与异构实现，无独立人员盲审。|
|局部定位与修订 R15 v0.1|[合同](../../experiments/localize/contract.md)、[CCL](../../examples/localize/locate.cclng)、[原始干预](../evidence/localize/public-01/changes.jsonl)与[复核总账](../evidence/localize/verify-01/score.json)。25 对、150 次干预及逐根撤回、25 次恢复。解码仅需单项检查。写入换背景后完整位置表误拒 555、漏判 552，共 3,634 项相关比较。保留首次核验的元组与列表类型错误，仅修核验输入表示后复核，未重跑学习。|
|数值适用范围 R16 v0.1|[合同](../../experiments/quantities/contract.md)、[CCL](../../examples/quantities/infer.cclng)、[入口](../../experiments/quantities/launch.py)与[总账](../evidence/quantities/public-01/score.json)。Windows GNU 解释器从 R15 的 50 个输入出发，三种操作分别拟合，在每种 723 个相关新输入上全对，无补问和离线最简整数式打平。3 次探查消除 133 项候选分歧，收益门槛未过。双段复制公开组拒判 648 项，开发手例仍有唯一候选误判。保留首次归档比较失败。只验证预置线性语法，未做独立人审。|
|中间检查与受阻定位 R17 v0.1|[合同](../../experiments/checkpoints/contract.md)、[CCL](../../examples/checkpoints/inspect.cclng)、[入口](../../experiments/checkpoints/launch.py)、[总账](../evidence/checkpoints/public-01/score.json)。两类操作各两种次序，每支 125 个相关输入。三法最终成败均全对。仅看末态定位 180/500，320 未决。简单检查和联合均衡各 500/500，撤中间证据均丢失 320 项，恢复一致。含两次公用反证计费，三法净值 170、488、486。R16 开发旧式被实测推翻，R13 既有表能判复制成败。事后有 6 套固定三问也足够，不推断自主选点优势。人工给定两步和关系语法，同作者无外部盲审。|
|从读取后果修订前提 R18 v0.1|[合同](../../experiments/segments/contract.md)、[CCL](../../examples/segments/main.cclng)、[入口](../../experiments/segments/launch.py)、[复核](../evidence/segments/verify-01/score.json)。五个实际接口按位置读取，CCL 只获命中位。旧计划 38/125，首个分歧与均衡各问 13 次，各 125/125，未丢旧对。起点和三种单位预装。保留简单法。|
|重复对象与跨会话定位 R19 v0.1|[合同](../../experiments/anchors/contract.md)、[CCL](../../examples/anchors/main.cclng)、[入口](../../experiments/anchors/launch.py)、[复核](../evidence/anchors/verify-01/score.json)。五份旧记录交叉五个接口。只查原文值时 200 项中 68 正确、66 未改、66 误改。副本单点标记后按需校准 200/200，800 次拒绝对照原文不变。稳定时 5 问对 13，变更时 72 对 52，合计 77 高于离线重校准 65。依赖同接口绑定和特制诊断输入，未取得总体费用优势。|
|合成指代与行动反馈 R20 v0.1|[合同](../../experiments/referents/contract.md)、[CCL](../../examples/referents/main.cclng)、[入口](../../experiments/referents/launch.py)、[复核](../evidence/referents/verify-01/score.json)。四对镜像的人工句框和角色语法。12 次练习使新搭配从 40 对、32 未决到 72/72，首个猜测 56/72，简单分组同为 72/72。保留 48/48。仅评价侧加入未示范的例外后 24 项误改。保留[首次入口失败](../evidence/referents/pre-01/failure.txt)，开发小组新增正确数等于练习数，未过净收益线。未独立盲审。|
|指认与澄清 R21 v0.1|[合同](../../experiments/clarify/contract.md)、[CCL](../../examples/clarify/main.cclng)、[总账](../evidence/clarify/public-01/score.json)。重放 R20 原组和例外，单凭预览 72/72、48/72；在明示稳定前提下各问 24 次，两组均 72/72。每短语只问一次同分，只记序号各 36/72。历史公开材料，非新增留出。|
|用法范围与局部修订 R22 v0.1|[合同](../../experiments/sensebook/contract.md)、[CCL](../../examples/sensebook/main.cclng)、[总账](../evidence/sensebook/public-01/score.json)。问 10 次，28 个可改目标全对，2 个不存在未写。6 项撤下关键证据后重新不确定，恢复正确，30 旁项保持。固定再问边缘位置同样 10 次。替代依据为注入记录，未证明来源独立。无提示全部换侧会错 6 项是反事实推算。|
|可交互修订 R23 v0.1|[合同](../../experiments/desk/contract.md)、[交互程序](../../experiments/desk/console.py)、[总账](../evidence/desk/public-01/score.json)。R22 原 CCL 在 5 个进程、126 轮脚本中给出 35 次预览，7 次确认替换，拒绝 18 次无效确认及一次跨范围撤回。首批开发替换符错误由全文核对拦截。[失败原件](../evidence/desk/dev-01/failure.txt)已保留。独审促成原文和确认码逐字核对、拒绝无效请求后清除目标、类外更正不撤旧依据。未测并发、多用户认证或自由中文。|
|G 系列|G1 有限验证，G2 v0.1 零入库，v0.2 无稳定 CPU 优势，两域鉴别力不足。G2 暂停，正式迁移、L-use、G3 未启动。保留结构抽象，不为补齐 H₆ 或追求正迁移继续投入|

## 当前能力与证据边界

下表在已采纳的审计基线上登记有效范围。审计原稿里的待批、存放位置和估算均是历史快照。当前结论按单项任务划分，不改变[901 条原需求](../traceability/requirements.csv)的编号或完整目标。

|对象|状态及限制|证据|
|---|---|---|
|S0、S1–S3、宿主整数输入|限定已验证。双语前端、类型化 IR、解释器和有限本机子集；cold 未采纳，不证明整体性能优势|[S0](../reports/s0-delivery.md)、[S3](../reports/s3-span-analysis.md)、[输入](../reports/bound-input-delivery.md)|
|S4–S6、D13、易学性|入口限定已验收。固定副本限前端/解释器，窗口创建与初始化分记，旧 Rust 结果按身份沿用，构建与保存计成本，成功失败及旧需求保留。D13 部分接入，单人辅助试点不能证明易学|[S6](../reports/s6-delivery.md)、[D13](d13-acceptance.json)、[试点](../reports/s1-learnability.md)|
|证据、主动观察、经验恢复|各自有限验证，非通用持续学习。E1 新增必要依赖与背景引用的区分，未验证来源真实性|[证据样机](../reports/evidence-mini-v0.1-delivery.md)、[观察](../reports/active-observation-v0.1-delivery.md)、[归属补丁](../reports/experience-recovery-v0.1.2.md)、[E1 账本](../reports/e1-resources-v0.1.csv)|
|G1、G2|Linux 解释器限定。G1 有改善但未达实用门槛。G2 保留参数化模板、按需生成和六原语候选。若重启需重新设计评价环境。完整原工作树仍未知|[源码、归档与复查](../reports/chuzhi-archive-2026-12-15.md)|
|长期能力|通用 IO、并发、张量、GPU、P6–P8 尚无整体验收。多代算子生成和学习器自主改进未启动|[规范与范围](../../SPEC.md)、[研究依据](../cognition/chuzhi-foundations-v0.1.md)|

<details>
<summary>截至 R12 的历史认可与各轮退出记录</summary>

总体方向已认可，E1 限定结果已原则接受，D0 v0.2 原判未通过，v0.3 旧边界组未过，v0.4 完成新版产品语义的有限公开验证，L0a 原结论已认可，不进入原 L0b。F v0.1 限定成果已认可并结束，F v0.2 已认可原判并结束，F v0.3 原判已认可，双渠道优化结束，R1 v0.1 原判已认可，结束旧 44 种条件的成绩优化。R2 v0.1 原判已认可，R3 v0.1 三项原判已认可，R4 v0.1 两项原判已认可，R5 v0.1 三项限定原判已认可，R6 v0.1 限定成果已认可，R7 v0.1 连接迁移成果及缓存未过门槛的原判已认可。R8 v0.1 原判已认可，结束接口单项优化。R9 v0.1 限定结论已认可，结束旧搭配扩展。R10 v0.1 原判已认可，保留缺项澄清。R11 v0.1 原判已认可，结束偏好复用的单独优化。R12 v0.1 原判已认可，采用简单约束求解加按需核验。

[原任务书](../cognition/chuzhi-next-v0.1.md)经修订后获得一次实施授权，F v0.1 已结束。保留首次入口失败、单次公开比较、全部开发反例与独立复核，不因成绩追加样本。另获有限授权的 F v0.2 已完成一次公开比较和事后核对。用户接受 F v0.2 原判。本次 F v0.3 有限授权已执行完毕，保留未通过的严格组、通过但敏感的自主组、初次导入失败与无鉴别力的压力例。时间衰减法保留为简单参照。用户认可 [F v0.3 原判](../reports/初知阶段汇总-F-v0.3.md)，正式结束双渠道优化。[适用条件建议](../cognition/applicability-review-v1.md)经本轮另行授权后完成 R1 预检、最小学习机制、一次公开验证和独立程序复核。保留首次解析失败及类外反例。用户已接受 R1 有限结论，结束原 44 条件的成绩优化。R2 获另行授权，已完成两项预检、有限实现、一次公开验证与复核。保留未过收益门槛和类外错误。用户认可 R2 限定原判，停止旧题优化。R3 另获有限授权，完成预检、一次公开验证与复核。采用全局最少错作本批低成本计划基线，不改变事实与行动许可。用户认可 R3 三项原判，结束旧题风险阈值调整。R4 经另行授权，完成预检、最小实现、一次公开比较及独立程序复核。保留简单计划基线和条件追溯能力。用户认可 R4 限定原判，停止匹配条件优化。R5 另获有限授权，已完成首次停止、修订预检、最小实现、一次公开比较及独立程序复核。保留相似检索与证明修订的分工建议。用户认可 R5 受限原判，保留相似检索与证明修订的分工，结束 43 种绑定优化。R6 经另行授权完成预检、最小实现、一次公开比较和复核。保留开发核验失败及类外反例，停止本轮补证策略研究。用户认可 R6 限定成果，结束补证优化。R7 经另行授权完成预检、最小实现、一次完整外测与复核，保留首次开发失败、材料入口中止及混计字段勘误。采用临时反查作为本批简单方法。用户认可 R7 限定成果，结束缓存优化。R8 经另行授权完成预检、最小实施、一次公开比较及独立程序复核。保留临时组合和局部修订，建议结束接口单项优化。用户认可 R8 原判，结束接口单项优化。R9 另获授权完成预检、有限实施、一次公开比较与复核。保留首次启动失败、误投和简单查表反例。用户认可 R9 限定结论，结束旧搭配扩展。R10 另获授权完成预检、有限实施、一次整站留出比较和独立程序复核。保留缺项澄清基线及错误记录。用户认可 R10 原判，不再优化旧权重。R11 经另行授权完成有限预检、最小实施、一次两域公开比较及独立程序复核。采用明示范围、版本表和缺项澄清，结束偏好复用局部优化。用户已认可 R11 原判。R12 经另行授权完成有限预检、最小实现、一次两域公开比较与独立程序复核。采用简单约束求解加按需核验，结束排期及选问顺序的局部优化。R12 原判已认可。

</details>

**L0a 边界**　L0a 三批原始记录及两次中止均已保留。累计 CPU 3.156 秒、墙钟 3.538 秒、峰值提交 25,837,568 字节、证据 258,404 字节，未超 120 秒、300 秒、512 MiB、32 MiB 上限。原任务不具备 L0b 准入条件。保留原问题作为反例。未经另行确认不启动改题、重跑或新预检。

**历史边界**　v0.3 保留全部失败，历史问句、更新通知与副本预览的授权差异已在 v0.4 另立合同。未启动新正式冻结或留出评价。D0 v0.2 正式组已执行一次，原判不变。[失败复审](../reports/d0-review-failures-v0.2.md)建议优先区分询问与动作、核对版本和标签。保留[全部 312 轮](../reports/d0-dialogues-v0.2.md)和[原判](../evidence/d0-v0.2/formal-01/score.json)。D0 与 E1 正式组均不重跑。

## 路线与权限

八个相互关联的方向为认知架构、成长环境、自主学习、自主思考与元认知、自然语言交互、底层计算、持续改进及科学验证。按一条具体经历决定先做什么。有限实验已表明过去回执可以改变新会话的合法选择，额外取证的价值须扣除等待和自然反馈的机会成本，语言接口继承 D0 与 E1 的证据边界，仍须单独检验语言习得。E2 保持与修订、E3 主动观察、E4 中文接地、E5 教师撤离、跨任务结构复用、多代结构演化及受控学习机制改进均保留为后续候选。结构复用仍是核心方向，重启须先证明新环境足以区分目标。各阶段根据实测、外部研究与瓶颈重新选择。对话工程与自身语言习得分别验收，正常交流不能证明 AGI。

R13 至 R23 各完成有限预检、最小实现、一次公开比较与另进程复核。超出范围的研究、新正式冻结、独立留出及人评、L0b、递归自改、外部模型调用、采购、历史大文件迁移、Git 提交或推送仍需另行确认。旧授权不沿用。

[累积修订](accepted-revisions.md)、[P0/P1](p0-p1-plan.md)、各阶段计划、启动稿、风险和验证目录均按原日期阅读。其“当前”“下一步”不构成新任务。语言规则仍查 SPEC，工程验收仍查原报告。本页只管理研究优先级与授权。
