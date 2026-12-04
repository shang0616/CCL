# D13 扩展名生态检查 v2

日期：2026-12-04，America/Los_Angeles。继承[v1供应方及目录证据](d13-extension-ecosystem.md)，不改写旧快照。结论仍为推荐，未Accepted，**不声称全球唯一**。

## 本轮新增检索

[连接式GitHub代码搜索记录](../evidence/s1/d13-connected-code-search.json)使用已连接GitHub的只读API，按extension过滤并排除shang0616/CCL，每项最多取5条。

| 后缀 | 本轮total_count | 解释 |
|---|---:|---|
| .cclng | 0 | 查询索引未命中，不排除未索引/私有/其他生态 |
| .ccir | 0 | 同上；CCIR名字近似不等于同后缀 |
| .ccl | 7712 | 含真实既有用途，也有Dockerfile等命名；不能把每个结果都当同种语言 |
| .cclx | 1 | 命中FilesForEveryExtension的合成占位，不把它当运行格式证据；Cytech实际用途依据v1供应方资料 |
| .cclsrc | 0 | 无命中不等于排他性注册，仍是较长候选 |

已出现其他名为CCL的项目，例如[Categorical Configuration Language自己的示例](https://github.com/chshersh/ccl/blob/9c9ad66545130f35b75cb61fbc4943c1cefe3785/example.ccl)。这说明项目简称及后缀都需区分来源，不擅自改本项目定位，也不作权属判断。

[新目录/Marketplace/Windows快照](../evidence/s1/d13-ecosystem-current-v2.json)重新查询Linguist、shared-mime-info、IANA、5个关键词、6个选定清单及本机关联。检查范围与v1相同，未安装插件或写注册表。未认证HTTP代码搜索仍401，与已连接GitHub查询成功是两条不同访问路径；GitLab401未解决。早一份本轮快照保留静态日期字段，新v2显式传入客户端日期，UTC采集时间不改写。

复现目录采集：`python tools/audit_file_extensions.py --client-date YYYY-MM-DD --output NEW.json`。脚本拒绝覆盖已有快照。连接式查询的URL、总数、返回项目路径及blob身份记录在JSON；索引/服务权限和覆盖会变化。

## 集成验证及剩余边界

[本轮生产检查](../evidence/s1/verification.json)验证新源码类型、项目/文件/CLI选择、Unicode路径、BOM/CRLF、IR输出路径和互斥输入。历史`.ccl`仍是兼容种类，普通源码入口始终拒绝`.ccir`；不存在靠“JSON恰好解析失败”充当类型识别的做法。

完整形似/NFC项目索引、macOS/Linux实机、真实编辑器/LSP、完整包/名称权属覆盖和发布安装关联仍未验收。公开目录无命中不是注册证据；D13保持Recommended。
