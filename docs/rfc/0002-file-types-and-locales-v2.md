# RFC 0002 文件种类与 locale 集成 v2

状态：本轮S0工具集成规则，D13总体仍Recommended / Proposed，未Accepted。v1候选及历史证据保留。关联D02/D13、FN-0120、FN-0133、FN-0346、FN-0347、FN-0353；完整条款以矩阵来源为准。

## 采用的规则及理由

默认新源码后缀为`.cclng`，所有locale共用。源码入口check/run/emit-ir拒绝`.ccir`（E_INPUT_KIND）；check-ir只接收`.ccir`，拒绝`.cclng`及`.ccl`，即使内容是合法IR。未知后缀E_FILETYPE；ASCII后缀大小写不敏感，原路径及显示不改写。不依内容猜测文件种类。

历史`.ccl`作为明确识别的legacy-source保留，直到迁移方案和弃用周期另行记录；不批量改名样例或历史证据。仅legacy-source在无任何locale来源时沿用en并发出兼容说明；`.cclng`缺来源E_LOCALE_MISSING。check-ir的`--legacy-ir`仅兼容旧`.json`/`.log`调试导出，不能覆盖已知源码后缀。该例外不用于新产物，历史测试脚本可显式选择它。

与v1暂不接受旧后缀的候选不同，保留已知legacy种类避免破坏已有工程入口；代价是维护一个带范围的兼容分支。替代方案为立即强制改名或对所有输入提供force-source；前者破坏历史使用，后者掩盖类型混淆，本轮不选。原规范长期统一新后缀目标不取消。

locale选择采用v1已实验的唯一规则：文件声明优先于项目默认；显式CLI与文件相同则一致，不同则E_LOCALE_CONFLICT并定位文件声明；无文件声明时CLI可覆盖项目默认；仅项目时用项目默认；三者皆缺失的新源码报错。文件/CLI/项目中提供的非法locale都报错，不因为优先级较低而忽略配置错误。en、zh-CN按精确大小写识别，未来由注册包扩展，不依人类语言字数或文件名猜测。

项目发现从输入文件的实际父目录向上，取最近的ccl.toml；遇到.git文件/目录即停止跨仓库查找，系统根也是边界。最近清单即项目边界，不绕过坏清单回退到父项目；项目路径按原样显示。可用`--project PATH`显式选择清单（PATH是清单文件或包含它的目录），不再搜索父目录。`--no-project`用于独立文件，不能与--project并用。

清单用成熟TOML解析器。最小schema `manifest_version=1`，可选package的name/version/language_version（只接受0.1），source的directory/default_locale；未知字段、类型或版本错误拒绝。该子集不承诺build/dependencies/模块解析，遇到这些尚未支持字段给错误而不是忽略。ccl.lock、TOML语言包、缓存仍是后续目标，不伪造包管理能力；Rust Cargo文件身份不变。

实现选择固定toml 0.9.8（parse/serde/std），复用其标准TOML及span支持，Cargo.lock锁传递版本。备选手写解析会遗漏转义/注释/嵌套规则，Python子进程会把实验依赖带入基础CLI，因此不选。成本是新增锁项/传递依赖、包许可证和离线缓存维护；[该版本官方特性/源码](https://docs.rs/crate/toml/0.9.8/features)及本轮metadata/tree可核验。原始规范的示意清单没有冻结schema，实际运行样例须加manifest_version=1；完整build/依赖字段以后另行RFC，不静默忽略。

## 编码 指令与源码位置

读取时源码最多1MiB，IR/清单有单独上限；超限在有界读取时诊断，不先把任意文件读进内存。非法UTF-8 E_ENCODING定位第一个非法字节。允许一个首部UTF-8 BOM，保留其3字节占位；LF/CRLF保留原始字节。首行指令文法沿用v1：`#!ccl`、至少一个ASCII空格、`locale=`、注册locale，末尾允许空白。其他位置/重复/未知字段/错误大小写分别诊断。普通字符串内出现`#!ccl`不是指令。

处理BOM/元数据时用等字节长度空白替换，保留换行；parser及Core IR span指向原始输入。指令与源码文件诊断保留原Unicode路径。ASCII兼容位置替换不改表达式、字符串、注释内容。库compile(source,locale)仍要求调用者明确locale，BOM读取兼容；文件元数据选择只在文件入口统一处理。

## IR 输出与文件写入

emit-ir支持`--output PATH`，要求`.ccir`，可配合--canonical（canonical是调试等价投影，不是可check-ir加载的完整Program）。输出路径不允许覆盖输入的同一实际文件或现有文件；已有目标E_OUTPUT_EXISTS，避免静默丢失源码/证据。父目录须已存在，错误给明确诊断；本轮不自动生成包目录。未给--output仍将IR写stdout，支持既有管线。其他命令使用--output报用法错误。

输出使用create_new防止检查后竞争覆盖，写失败尝试移除本次新建的不完整文件；不会承诺断电后原子提交或修改既有目标。成熟临时文件+原子rename、格式化/LSP及多平台路径冲突验收以后独立推进。

## 验证与状态

生产集成测试覆盖locale所有组合、最近/嵌套/显式清单及停止边界、坏清单、未知类型、源码/IR互斥、输出路径及已有文件、UTF-8/BOM/CRLF/Unicode路径和原始byte spans；与历史49项S0测试并行保留。中英实际输出与canonical IR相同，不改数值、参数或借用语义。

完整Unicode形似profile、项目多文件冲突索引、真实编辑器/关联及macOS/Linux实机尚待验收，局部工具集成不自动接受D13。
