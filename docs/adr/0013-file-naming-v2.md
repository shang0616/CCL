# D13 文件命名集成状态 v2

日期：2026-12-04，America/Los_Angeles。状态：**Recommended / Proposed，未Accepted**。继承[v1理由和备选](0013-file-naming-v1.md)与两份原始规范，不改基线字节。当前工具规则见[RFC0002 v2](../rfc/0002-file-types-and-locales-v2.md)。

## 已接入的范围

- 所有新源码共用`.cclng`；check/run/emit-ir按后缀识别源码，check-ir识别`.ccir`，先于内容解析拒绝混用。未知后缀E_FILETYPE；显式legacy IR入口也不能覆盖源码后缀。
- 文件locale声明优先项目默认；显式CLI与文件不同报冲突，没有文件声明时CLI可覆盖项目默认。新源码无来源报缺配置；最近/显式项目清单、仓库边界及坏清单都有测试。
- UTF-8有界读取、首部BOM、LF/CRLF、Unicode/空格文件名和原始byte spans进入生产路径。元数据按等长空白遮罩，BOM不变更后续字节位置。
- emit-ir支持`--output FILE.ccir`，不覆盖现有目标；完整导出可由check-ir验证。canonical是调试投影，不能当完整Program重新导入。
- `.ccl`是明确识别的历史兼容种类，保留旧样例和无locale时的en默认及提示；该例外不扩展到新`.cclng`。`--legacy-ir`仅兼容旧json/log导出。

代码：[files.rs](../../compiler/files.rs)、[main.rs](../../compiler/main.rs)、[syntax.rs](../../compiler/syntax.rs)。测试：[9项文件集成测试](../../tests/files.rs)、[本轮31条命令/17条断言](../evidence/s1/verification.json)，Debug/Release均执行；旧49项S0测试保留通过。旧9项差距作为历史观察保留，新行为不反写历史日志。

## 冲突检查与未完成项

[新生态审计](../audit/d13-extension-ecosystem-v2.md)补充连接式GitHub代码搜索：排除本项目，`.cclng`/`.ccir`在本轮索引查询均为0命中，`.ccl`有既有文件。它不证明全球唯一、命名权属或平台注册；GitLab及macOS等仍有缺口。

完整AST规范化等价工具、多文件NFC/大小写/形似冲突索引、完整Unicode profile、真实编辑器/LSP/关联、跨平台验收、完整配置schema、依赖锁生成、TOML语言包和缓存均未完成。`ccl.toml`只是版本化最小schema；`ccl.lock`没有解析器/生成器，Rust Cargo文件不改名。不用配置样本、静态编辑器JSON或缓存目录制造功能进度。

逐门证据见[d13-acceptance.json](../planning/d13-acceptance.json)。局部生产功能通过不自动接受D13，也不冻结完整语言语法/内存模型。迁移仍须先清单和dry-run、显式兼容周期、编辑工具与文档联动；不重写历史源码/证据。
