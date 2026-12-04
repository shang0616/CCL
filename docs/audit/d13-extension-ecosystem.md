# D13 文件后缀及工具生态冲突检查

检查日期：2026-12-03，America/Los_Angeles。范围：公开目录及供应方资料、选定编辑器扩展清单、本机Windows只读关联，以及当前S0兼容性。结论：**保留`.cclng`/`.ccir`推荐，未取得全球唯一性或完整发布验收证据；D13不Accepted。**

## 后缀和命名冲突

| 名称 | 本轮观察 | 结论及影响 |
|---|---|---|
| `.ccl` | Ansys官方文档列出CFX CCL文件；选定Marketplace插件清单含`.ccl`和语言ID`ccl` | 有实际既有用途，不推荐作为新源码默认后缀 |
| `.cclx` | Cytech官方Comfigurator/Comfort说明使用该文件后缀 | 有既有用途，不推荐 |
| `.cclsrc` | 本轮目录/精确查询未找到明确同后缀源码登记；关键词CCLSRC可出现于其他系统命名中 | 不把名字近似当同后缀冲突；未选主要是长度取舍，不是排他性判断 |
| `.cclng` | Linguist/共享MIME快照未命中；Marketplace cclng关键词查询未返回扩展；本机未关联 | 仅是所查范围无命中，不排除未索引、私有、未来或其他生态用途 |
| `.ccir` | 所查目录没有同后缀命中；Marketplace ccir结果来自publisher字符串ccirello，抽查清单不注册此后缀 | 搜索命中需区分词条与后缀；仍无全域排他证明 |
| `CCIR`名称 | AOTX公开文档使用CCIR概念，其文件后缀是`.aotxccir` | 属标识相近，不能冒称同`.ccir`后缀冲突；CCL IR须携带自己的schema身份 |
| `ccl.toml` / `ccl.lock` | 推荐用户项目文件；当前仓库宿主使用Cargo.toml/Cargo.lock | 两层构建身份分开，不重命名Rust文件；全局代码搜索未完成，不声称固定文件名从未被别人采用 |

直接证据：[Ansys CFX文件说明](https://ansyshelp.ansys.com/public/Views/Secured/corp/v252/en/pdf/Ansys_CFX-Pre_Users_Guide.pdf#page=50)、[Cytech文件说明](https://www.cytech.biz/crl_comfort_app_convertor.php)、[AOTX自己的格式说明](https://aotx.federatedindustrial.com/docs/ccir-format/)。仅归纳文件命名事实，不继承其语义或性能结论。

## 目录及编辑器抽查

[ecosystem-snapshot.json](../evidence/d13/ecosystem-snapshot.json)保存URL、时间、内容摘要、版本、结果及覆盖限制，可用`python tools/audit_file_extensions.py`重新采集。重复采集可能得到不同结果，应保留版本历史。

- [GitHub Linguist languages.yml](https://raw.githubusercontent.com/github-linguist/linguist/main/lib/linguist/languages.yml)：本轮快照未列出所查5个后缀；这甚至不能排除已由供应商证实的`.ccl`用途，说明目录缺项不能证明唯一。
- [freedesktop shared-mime-info](https://gitlab.freedesktop.org/xdg/shared-mime-info/-/raw/master/data/freedesktop.org.xml.in)：本轮精确glob检查未命中所查后缀，只代表这份数据库快照，不代表所有Linux系统。
- [IANA媒体类型](https://www.iana.org/assignments/media-types/media-types.xhtml)：未发现名称含cclng/ccir的登记。该登记是MIME命名空间，不是源码后缀排他性注册表；本轮未注册MIME。
- VS Code Marketplace：按cclng/ccir/ccl/cclx/cclsrc各查首页最多100条。抽查6个发布清单，其中DSHICS.ccl-tools、u2berggeist.cfxlanguage和jason-whittle.cerner-ccl-language-support使用`ccl`语言ID且列`.ccl`。ccirello的两项清单无这些语言后缀贡献。清单URL、版本和摘要在快照；不把关键词结果当完整后缀枚举，未安装任何扩展。

因此原型暂用`cclng`源码languageId和独立IR ID，不覆盖已有`ccl`语言注册；并不声称`cclng`这个ID已经被平台保留给CCL。[VS Code语言贡献机制](https://code.visualstudio.com/api/references/contribution-points#contributes.languages)

## 平台与公开检索缺口

Windows只读HKEY_CLASSES_ROOT中未发现5个目标后缀项；没有写注册表或更改用户文件关联。本机没有关联不等于其他安装不存在关联。命名、大小写和保留名规则依据[Microsoft官方资料](https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file)，真实跨平台行为仍需测试。

GitHub和GitLab的未认证全局代码搜索API均返回401，记录为未完成而非零结果；普通网页精确检索也不覆盖私有/未索引代码，且应排除本项目自身命中。未做macOS Launch Services/UTI实机测试；[Apple类型声明文档](https://developer.apple.com/documentation/uniformtypeidentifiers/defining-file-and-data-types-for-your-app.md)只能指导后续声明，不构成该命名已注册的证明。商标/项目名称权属及全面包管理器检索未完成，不作相关保证。

## 当前实现与推荐规则的冲突

[policy-probe.json](../evidence/d13/policy-probe.json)分别记录56项候选检查、3项实际输出/IR等价断言、19次实际CLI观察，以及9项生产差距。主要差距是默认英文、未知后缀接受、指令被注释规则忽略、项目默认值未读取、IR/源码未按后缀分流、BOM和`--output`缺口。

只因当前CLI可以打开`.cclng`/Unicode路径并在显式locale下产生等价IR，不能说完整D13已实现；静态编辑器清单检查也不能代替VS Code/Oniguruma/LSP实跑。生产源码和现有`.ccl`证据没有修改，P0剩余项见[验收状态](../planning/d13-acceptance.json)。
