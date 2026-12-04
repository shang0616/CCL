# RFC 0002 文件种类与 locale 元数据候选 v1

历史候选版本，保留首次隔离模型证据；当前已实现的有限工具规则见[v2](0002-file-types-and-locales-v2.md)。下文“当前S0”指首次D13纳入时点。

日期：2026-12-03。状态：**P0 Experimental，未 Accepted**。关联 D02/D13。作用：给文件命名规范所需的边界提供可检查候选规则，供P0验证；不改写RFC0001已经运行的S0，也不声称项目清单/锁定/编辑器已实现。

## 文件种类与语言选择分开

推荐源码后缀统一`.cclng`、IR后缀`.ccir`。候选输入识别对ASCII后缀大小写不敏感，工具生成小写；路径身份仍保留原大小写，不把路径改写为小写。未知后缀含`.cclng.bak`报告E_FILETYPE；源码命令接到IR或check-ir接到源码报告E_INPUT_KIND，不按文件内容猜测。

旧`.ccl`仍是S0历史样例；候选新策略默认不接受，是否设置显式兼容选项须在迁移阶段记录。`.ccir`仍必须检查内部schema和操作，后缀不能证明内容可信。外部IR执行不因D13加入而开放。

## locale 的候选优先级

| 输入 | 候选结论 |
|---|---|
| 有合法文件指令，无冲突CLI | 文件locale，优先于项目默认值 |
| 文件指令与显式CLI相同 | 使用文件声明 |
| 文件指令与显式CLI不同 | E_LOCALE_CONFLICT，列出两来源；不静默覆盖 |
| 无文件指令，有显式CLI | CLI选择；可覆盖项目默认值 |
| 仅项目ccl.toml默认值 | 使用source.default_locale |
| 三者皆缺失 | E_LOCALE_MISSING，不默认英文，不统计中英文单词数量 |

理由：文件声明可表达作者意图；调用方显式矛盾应暴露。备选“CLI总覆盖”适合批处理但可能静默改变含义；备选“文件总覆盖且忽略CLI”掩盖调用错误；候选采用冲突诊断，增加少量配置说明成本。只有项目/文件/CLI选择语言包，不从后缀、Unicode文件名或源码字符比例推导语言。

这尚不是S0生产规则。S0仍只消费CLI的locale或默认en，不查找项目清单，`#!ccl`被普通注释规则忽略；替换该默认行为须完成D13验收及版本化迁移。

## 首行指令候选语法

```text
#!ccl locale=zh-CN
#!ccl locale=en
```

候选文法：原始首行允许一个UTF-8 BOM；之后精确小写`#!ccl`、至少一个ASCII空格、`locale=`和已安装的大小写明确locale标签，末尾可有空格/Tab。S0安装包集合为en/zh-CN，未来标签由语言包注册，不能据此限制长期多语言目标。

不允许空行/缩进先于指令、重复指令、附加未知字段或其他拼写。关键字/格式错误E_LOCALE_DIRECTIVE，未知或错误大小写标签E_LOCALE_UNKNOWN，位置错误E_LOCALE_POSITION，重复E_LOCALE_DUPLICATE；非法UTF-8为E_ENCODING。指令不是可执行表达式。源码BOM、CRLF和指令字节范围保留原始offset，后续不能通过删行把诊断行号移位。

`#!ccl`外形类似Unix shebang，本候选只承诺由CCL驱动读取元数据，不承诺直接作为操作系统可执行脚本入口。Linux的脚本加载有其解释器规则，不能由这一文件内指令自动推出跨平台启动支持。[execve手册](https://man7.org/linux/man-pages/man2/execve.2.html)

## 清单及锁文件候选边界

`ccl.toml`用版本化schema声明language_version、source.default_locale等；未知字段和不兼容schema须诊断，不能静默忽略。项目发现根边界、嵌套项目、命令行项目选择及模块身份还需下一轮独立实现规则；本探针仅对显式给定清单的最小字段作验证。

`ccl.lock`应锁依赖/来源/摘要/语言包及必要输入，不存绝对路径、凭据；目前只提供TOML字段形状样例，不存在依赖解析、稳定锁文件生成或真实语言包制品哈希验收。Cargo.toml/Cargo.lock继续服务宿主Rust实现，不更名。

## Unicode 路径和模块身份

候选：保留实际操作系统路径和原始诊断显示，不自动重命名/翻译。用逐路径组件NFC加大小写折叠建立保守的可移植冲突键；同项目中键相同的不同拼写报告冲突并列出原名。它不是对所有文件系统相等性的证明，也不能以规范化后的字符串直接替换原路径去打开文件。

Windows保留名、控制字符和平台不兼容字符须检查；文件名为中文不改变locale，也不自动变成另一语言的公开符号。[Microsoft文件命名规则](https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file)

完整形似检测应锁定Unicode/UTS39数据版本并给条件明确的诊断，不一概禁止正常汉字/拉丁组合。当前隔离模型使用Python记录的数据版本和少量Latin/Cyrillic对抗样例，不能声称UTS39合规、与Rust标识符数据版本已统一或macOS/Linux实机已通过。

## 编辑器身份

原型统一源码languageId=`cclng`，中英文共享TextMate scope；locale交给前端/未来LSP配置。IR使用独立原型ID，S0 IR临时按JSON显示。语言别名高亮不应反向决定执行语义；prototype grammar不是完整parser。

已有若干插件使用`ccl`语言ID，原型避免覆盖这些ID或`.ccl`关联。VS Code的extensions/filenames/firstLine只能贡献识别，不能自动获得LSP、重命名、格式化或GitHub支持。[VS Code贡献点](https://code.visualstudio.com/api/references/contribution-points#contributes.languages)

GitHub Linguist需要上游语言/扩展/语法支持流程；本轮未提交申请，不写`linguist-language=CCL`假装未知语言已识别。[Linguist贡献要求](https://github.com/github-linguist/linguist/blob/main/CONTRIBUTING.md)

## 验证与退出

使用[隔离原型](../../experiments/file-types/v1/README.md)区分候选模型、既有CLI兼容观察和生产差距。真实编辑器、完整形似检查、未知后缀/缺locale诊断、项目/文件优先级和构建脚本接入都未完成，因此不能据模型通过把D13标记Accepted。
