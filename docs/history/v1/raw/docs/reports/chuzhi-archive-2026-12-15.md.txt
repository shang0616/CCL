# CCL／初知项目审计结论与 G 系列归档索引

依据 2026-12-15 已审阅的[《CCL／初知：只读项目审计与研究路线重构》](CCL-CHUZHI-ReadOnly-Audit-and-Roadmap-2026-12-15.md)，审计基线为 `cdbf7139545a0df3cca4ecca5c13ab43a56a832f3fc8fa97aab907fe48fa73a3`。本页补充[原审查的本地取证范围](chuzhi-audit-v0.1.md)，保留其当时未见 G1、G2 v0.1 原包的记录。授权只查[唯一任务清单](../planning/current.md)。

## 原件位置与身份

三个原始 ZIP 与[审计原稿](../archives/CCL-CHUZHI-ReadOnly-Audit-and-Roadmap-2026-12-15.md)统一保存在项目的 `docs/archives/`。展开目录沿用各包原名，位于项目根目录。读取源码、冻结记录和运行日志均可直接使用本地文件。原稿保留审计时的位置说明，当前状态以下表为准。

|版本与展开目录|原始 ZIP|字节数|ZIP SHA-256|清单匹配|
|---|---|---:|---|---|
|[G1](../../CCL-G1-reproduction/README.md)|[CCL-G1-reproduction.zip](../archives/CCL-G1-reproduction.zip)|3,764,169|`4ac1ce0575c7a53349d4b734ac7267dd5d686477407b458e9f825fcd690e15e2`|60/60|
|[G2 v0.1](../../CCL-G2-public-reproduction/README.md)|[CCL-G2-public-reproduction.zip](../archives/CCL-G2-public-reproduction.zip)|1,358,938|`fef64ab63f2aa3e4b51c5d1ec07f281a3a8cd4e13af9b62eedcd979045feb82d`|73/73|
|[G2 v0.2](../../CCL-G2-v0.2-public-reproduction/README.md)|[CCL-G2-v0.2-public-reproduction.zip](../archives/CCL-G2-v0.2-public-reproduction.zip)|10,759,282|`f36fec944a76417c6b96e65c9ec8d1149b78d96e8bf02288e30dfea5e93fef36`|64/64|

清单共 197 项，另有三份清单自身。共 200 个展开文件与 ZIP 逐字节一致。G2 v0.2 沿用已有展开目录。其清单 SHA-256 为 `736c3e8549f09049cef8fcab6d9d4a1d0a636f903625e09444097e558f69a920`。三个包足以查阅下列历史结果，原隔离工作树的完整历史和包外资产仍无法确认。

三版历史运行均使用 **Linux x86_64 GNU 真实 CCL 解释器**。共同引擎提交为 `67338ff54b6ee1df9fea34d674ddb65d3bf4b7c98d7b658c3d223d6330670f35`，树为 `d51be2e24f13891575fbc20ac9a8ca55dc1e582cd221a2a7172e87f81df53c74`。v0.2 包内 `baseline/ccl-linux-x86_64-gnu` 的 SHA-256 为 `03324477e5d3c8ba7a0118ecbceb9e32704ec067fce2627efad153a3b9886d53`，与前两版记录相同。归档核对不构成新复现验收，不能外推至 Windows GNU 或 C/GCC 本机路径。

## 分版结果与限制

- **G1，有限规律生成与修订。** `source/generate.cclng` 和 `source/decide.cclng` 执行生成与决策。见 `evidence/freeze-01/frozen.json` 和 `evidence/formal-01/assessment.json`。主集 960 回合，类外另 32。八问条件下 96 对平均少问 0.302083 次，配对差的 95% 区间为 [−0.406, −0.208]。未达到平均至少省一问的正式门槛。类内唯一不保证类外正确。
- **G2 v0.1，公开探针，零入库。** `source/sequence_probe*.cclng` 完成 H₂ 至 H₄，原版和打包版 H₅、H₆ 均在两亿步触发 E_STEPS。16,317 和 104,337 种行为来自独立 Python 参照。39 次抽象尝试得到 7 个模板、13 条来源见证，按原净描述长度合同无一入库。见 `evidence/public-04/catalog-assessment.json` 与 `evidence/one-slot-09/one-slot-assessment.json`。未正式冻结或启动迁移。
- **G2 v0.2，按需合成，归档待续。** `src/demand.cclng` 与平衡变体实现根部一层反向约束。S40 平衡诊断中 TD 和同序 OPT 都生成并执行了六原语候选，仍有 48 个根分区未闭合。P169 无 H₆ 见证。见 `evidence/final-immutable-offline-audit.json` 与 `evidence/supplement-02/`。136 条核心运行有 47 条搜索未闭合。两域各 8 个组合、2 个合格族，低于 16/4 目标，八点唯一分别为 1/8、0/8。高档 TD 与同序 OPT 全域正确数在 S40 均为 3/8，在 P169 均为 2/8，未见一致 CPU 优势。未完成全 H₆ 搜索、正式结构学习、入库或盲测迁移。L-comp、L-use 后续合同未冻结、未实施。

## 源码、归属与复查

本页管理历史资产定位，阶段状态与授权只在[项目状态](../planning/current.md)更新。从 Dot 研究交付与个人资料库找回的三包作为原研究资产，Windows Codex 负责核对、保存并建立索引。来源按冻结摘要和包内记录归属，不按最后复制文件的客户端归属。不能从同一引擎提交推定应用已合并，原 Dot 工作树包外提交仍未知。审计成稿只读原件与本地链接阅读版分存。

|对象|定位与身份|核验入口|
|---|---|---|
|Windows 主工程|[前端](../../compiler/)、[解释器](../../runtime/interpreter.rs)、[已有证据应用](../../examples/evidence-mini/)。当前工作树从 cdbf71395 出发，语言核心、运行时与 67338ff54 一致|[旧验收](experience-recovery-v0.1.2.md)及[原能力审查](chuzhi-audit-v0.1.md)，不继承 Linux 结果|
|G1|[应用和参照](../../CCL-G1-reproduction/source/)，[冻结](../../CCL-G1-reproduction/evidence/freeze-01/frozen.json) SHA-256 `989e0162b2e45c3e61cbb1b203267d520603837f5686986c8514251cee29c568`|[原复核说明](../../CCL-G1-reproduction/README.md)，source/audit.py，formal-01|
|G2 v0.1|[应用和模板](../../CCL-G2-public-reproduction/source/)，[公开启动稿](../../CCL-G2-public-reproduction/CCL-G2-launch-v0.1.md) SHA-256 `f3f614afd605d8f12eaad1e19e937ddb4fd2fac49d284257558ba8ffdfd027e5`。无正式冻结|[原复核说明](../../CCL-G2-public-reproduction/README.md)，source/verify_saved.py，保留 warm-07 失败及 warm-08|
|G2 v0.2|[按需应用及对照](../../CCL-G2-v0.2-public-reproduction/src/)，[公开协议](../../CCL-G2-v0.2-public-reproduction/CCL-G2-v0.2-public-protocol.md) SHA-256 `a13a7664edce34581354ac25fd21c9419c1466536495bc03dcc37b82d229e656`。未冻结正式迁移|[原复核说明](../../CCL-G2-v0.2-public-reproduction/README.md)，src/verify.py，run-01 与 supplement-02 分批|
|初知 E1|Windows Codex 本地新增[应用](../../examples/e1/lineage.cclng)与[研究程序](../../experiments/e1/v1/)，不属于上述三个包|[启动稿](../cognition/e1-v0.1.md)、[冻结清单](../evidence/e1-v0.1/freeze/manifest.json)|

## 资产管理

本轮复核[三包哈希清单](g-archive-sha256.json)。按仓库相对路径读取 ZIP，先比整包长度与 SHA-256，再比 SHA256SUMS 自身及每项原始字节。核对展开目录的路径集合与内容，不能只比较文件数。三个 ZIP 是可核对的历史副本，展开目录供本地查阅。v0.2 的 65 项和另两组保持原位未跟踪，不自动打包提交。现存 Git 历史证据不删除、不移位、不改行尾。

后续建议将小型源码、启动稿、独立参照、结果报告和摘要清单纳入版本管理。每个批次分开保存开发、冻结、正式、补充和失败记录。大包采用独立只读存储，索引记录来源环境、提交或无提交原因、父版本、平台、工具链、命令、许可范围、归档位置、长度及摘要。失败和部分完成也保留原始输入、输出、退出状态、预算和资源。恢复时先在空目录核对清单，摘要不符即隔离并记录，任何复跑另立批次。仓库内只放索引会降低离线可用性，须先验证第二副本及恢复能力，再另行决定存储介质、访问权限和迁移。当前未改变 Git 忽略、跟踪、发布或备份策略。
