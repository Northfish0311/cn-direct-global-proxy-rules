# Northfish Smart 使用说明

独立测试版，保留旧配置用于回退。四份文件都不含节点、订阅或账号。只有可信节点才应加入自动选择池。使用规则模式，先选好 NF-Main，再检查各应用组。

| 客户端 | 接入方式 | 首次选择 |
|---|---|---|
| [Shadowrocket](Northfish-Shadowrocket-Smart.conf) | 作为新配置导入，使用已有节点 | NF-Main 默认 PROXY，跟随首页选择。NF-Auto 每 600 秒探测一次，NF-Fallback 按可用性切换 |
| [Stash 5.1+ 覆写](Northfish-Stash-Smart.stoverride) | 添加到已有订阅的覆写管理。先停用 201 覆写，避免重复覆盖 | NF-Main 首项 REJECT，手选节点后再试 NF-Auto |
| [Stash 5.1+ 完整版](Northfish-Stash-Smart.yaml) | 在本地副本中将空 proxies 列表换成自己的节点 | 同上 |
| [Surge](Northfish-Surge-Smart.conf) | 在本地副本的 [Proxy] 中加入节点，使用支持 Smart 的版本 | NF-Main 首项 REJECT，手选节点或 NF-Auto |

Stash 覆写保留底层节点，启用时替换全部 DNS 和规则，可能影响内网解析。原配置不应有同名 NF- 组。Stash 和 Surge 的 NF-Auto 使用原生 smart。仅在确认组内有可用节点后选择自动组，订阅失效时及时切回原配置。[Stash 空组会按直连处理](https://stash.wiki/proxy-protocols/proxy-groups)。Surge 默认只收集本配置的代理，外部订阅可参考 [Surge 说明](SURGE.md)，将来源组加入每一个 NF- 组。不要公开私人配置。

## 规则与核对

四个服务组默认跟随 NF-Main，可以分别固定节点。采用域名匹配，同一应用使用的第三方域名可能走其他组。

| 请求示例 | 预期策略 |
|---|---|
| api.openai.com、gemini.google.com | NF-AI |
| www.youtube.com、视频主机 *.googlevideo.com | NF-Video |
| raw.githubusercontent.com | NF-GitHub |
| api.push.apple.com | NF-Push |
| mesu.apple.com、www.baidu.com | DIRECT |

保留 201 的直连规则。新增 claude.com、claudeusercontent.com、githubcopilot.com、gemini.google.com、generativelanguage.googleapis.com 和 push.apple.com，优先于 Google 关键词与地区兜底。Apple 推送现在显式走代理，若通知异常请切回旧版。DNS 沿用各自 201 模板，服务组选择不代表 DNS 也使用同一出口。

查看请求记录核对实际节点。在同一网络下对同一视频比较固定节点和自动组，记录起播耗时、卡顿和切换次数。延迟探测不能衡量持续带宽。已进行静态检查，仍需真机验证。回退时停用 Smart 覆写或选回原配置。

## 维护

在仓库根目录运行 `python scripts/build_smart.py`，然后执行 `python scripts/build_smart.py --check` 和 `python -m unittest discover -s tests`。
