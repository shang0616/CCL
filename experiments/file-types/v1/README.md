# D13 文件种类与 locale 的 P0 隔离原型

状态：实验候选，不是CCL生产功能或Accepted决策。来源为根目录文件命名规范和RFC0002。现有compiler/runtime源码不导入此模块；不改注册表、全局编辑器配置或既有`.ccl`文件。

```powershell
.\tools\cargo.ps1 build --locked
python tools/verify_file_policy.py
python tools/audit_file_extensions.py
```

命令从仓库根执行。第一个验证使用Python标准库，输出在docs/evidence/d13；第二个只读公开网络目录及本机文件关联，可能受网络/登录/索引范围限制。

`policy_probe.py`试验后缀分流、显式locale来源及冲突、首行/BOM/CRLF位置、最小TOML字段和可移植路径键。代表性Latin/Cyrillic形似样例不是完整UTS39实现。`fixtures/ccl.lock`只测TOML字段形状，不是依赖解析器输出，也不是生产锁。

`fixtures/`中英文`.cclng`文件是实验副本，原S0样例与基准路径保留。当前实际CLI通过显式`--locale`做检查/运行/IR导出；文件级locale并未因此生效。验证还显式记录未知后缀接受、IR与源码后缀可混用等差距，观察符合当前实现不等于D13验收通过。

`editor-prototype/`只有未安装/未发布的VS Code语言贡献和简化TextMate语法。JSON、代表性正则、统一源码languageId与IR分离有静态检查，尚无编辑器宿主、Oniguruma、LSP、格式化或重命名运行证据；IR语法临时包含JSON以显示S0导出，不冻结将来的`.ccir`格式。

本轮实测56项候选检查、3项实际输出/IR等价断言（合计59项断言）和19次CLI观察，9项观察为生产差距；harness通过与d13_ready_for_acceptance=false同时成立。正式采用之前仍须完成[阶段门](../../../docs/planning/d13-acceptance.json)。
