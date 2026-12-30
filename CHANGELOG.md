# 更新说明

## Surge 订阅接入与自动检查

补充[已有订阅组接入说明](SURGE.md)，区分本地代理与订阅组成员。单独修改配置、生成器或测试时也运行自动检查。离线查询遇到需要 IP 归属的规则时显示“出口待定”。本次没有更改任何客户端配置或下载地址。

## 新增 Surge 201

[Surge 独立模板](Northfish-Surge-201.conf)与 Privacy 201 共用 201 条分流规则，保留 112 条直连。支持手动选点和 Smart。模板不含节点，使用前请阅读[导入说明](SURGE.md)。原有 Shadowrocket、Stash 文件和下载地址保持不变。

## 2026-12-29 · 三个版本集中到 main

| 配置 | 本次变化 |
|---|---|
| [Privacy 201](Northfish-Privacy-201.conf) | 比[上版](https://github.com/Northfish0311/shadowrocket-stash-cn-rules/blob/bb1d4b4bed56f5d6cb514554da401f960962f904/Northfish-Privacy-201.conf)多一条精确的 `t.co` 代理匹配，`googlemail.com` 和子域改由已有的 `google` 关键字覆盖。DNS 和 UDP 设置不变。 |
| [Classic 198](Northfish-Classic-198.conf) | 与原有的 `main/Shadowrocket.conf` 一致。 |
| [Legacy 195](Northfish-Legacy-195.conf) | 与原有的 `main/archive/Northfish-Legacy-195.conf` 一致。 |

三份配置保留相同的 112 条直连规则。X 短链接跳转后的目标网站会单独匹配。原有分支和旧订阅地址仍保留原内容，要测试新版 201，请用 [main 导入地址](README.md#shadowrocket-导入地址)。

## 2026-12-27 · 补录 12 月 26 日的历史配置

按北京时间列出主分支的变更。以下时间来自 Git 提交，无法据此确定手机当时的下载时间、缓存或实际启用的配置。

| 12 月 26 日 | 配置 | 分流规则 |
| --- | --- | --- |
| 12:57:46 | [Legacy 195](archive/Northfish-Legacy-195.conf) · [原始提交](https://github.com/Northfish0311/shadowrocket-stash-cn-rules/blob/16863379c90f5d1b195f0df82f6ad08322457767/Shadowrocket.conf) | 去掉 7 条已被 `DOMAIN-SUFFIX,cn,DIRECT` 覆盖的直连规则。到 [23:15 的提交](https://github.com/Northfish0311/shadowrocket-stash-cn-rules/blob/257326f998cd25bcdc05d6b849a474e48a6bb456/Shadowrocket.conf) 仍为同一文件 |
| 23:22:56 | [Classic 198](https://github.com/Northfish0311/shadowrocket-stash-cn-rules/blob/49e22b1411410dca328770ea0186ae898378c1f3/Shadowrocket.conf) | 保留 112 条直连规则，增加 3 条代理规则 |

195 和 198 都只有 `[Rule]` 段。198 新增以下三行，其余内容相同。

```ini
DOMAIN-SUFFIX,gmail.com,PROXY
DOMAIN-SUFFIX,googlemail.com,PROXY
DOMAIN-KEYWORD,google,PROXY
```

以新连接为例，195 版对 `gmail.com` 和 `www.google.co.jp` 继续按 IP 归属及兜底策略判断，198 版直接命中代理规则。两版对 `www.google.cn` 都优先命中 `.cn` 直连，对 `www.youtube.com`、`r1.googlevideo.com` 和 `chatgpt.com` 的首条匹配规则也相同。

归档保留原文件，不覆盖现有订阅。比较速度时固定设备、网络和节点，依次测试 198、195、198，记录同一网页的首次加载时间和同一清晰度视频的缓冲次数。

## 2026-12-27 · Shadowrocket 双版本命名

| Shadowrocket 配置 | 适用场景 | 导入链接 |
|---|---|---|
| **Northfish Privacy 201** · 隐私增强版 | 在小火箭中使用经代理转发的主备加密 DNS | [jsDelivr](https://cdn.jsdelivr.net/gh/Northfish0311/shadowrocket-stash-cn-rules@ios-201-dns/Northfish-Privacy-201.conf) · [GitHub Raw](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/ios-201-dns/Northfish-Privacy-201.conf) |
| **Northfish Classic 198** · 经典版 | 保留原有 DNS 设置，按原始规则分流 | [jsDelivr](https://cdn.jsdelivr.net/gh/Northfish0311/shadowrocket-stash-cn-rules@ios-198/Northfish-Classic-198.conf) · [GitHub Raw](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/ios-198/Northfish-Classic-198.conf) |

本次为两个版本分别增加了带名称的下载文件。原有 `Shadowrocket.conf` 链接继续可用，同一分支的新旧文件内容完全相同。已经导入的配置可以继续使用。两个版本均需自备节点，默认手动选择。本次未更改 Stash 文件或主分支的分流配置。

### 版本差异

| 项目 | Classic 198 | Privacy 201 |
| --- | --- | --- |
| 直连规则 | 112 条 | 相同的 112 条 |
| 代理规则（含兜底） | 86 条 | 89 条 |
| 明确直连的域名 | 沿用客户端设置 | 使用系统 DNS |
| DNS 覆写 | 沿用客户端设置 | Google DoH 主用，Cloudflare DoH 备用，均指定经默认节点转发 |
| 代理不支持 UDP 时 | 沿用客户端设置 | 拒绝该 UDP 请求，部分应用可能无法连接 |

201 版相对 198 版新增 `oaistatsig.com` 及子域名、`cdn.openaimerge.com` 精确主机和目标 IP `1.1.1.1/32` 三条代理规则。最后一条使用 `no-resolve`，匹配该地址的所有端口。201-DNS 早已包含这些设置，本次改名没有改变解析和路由行为。

### 隐私边界

- 使用配置模式和可信的加密节点时，命中代理的连接通常由代理解析域名。客户端需要使用 DNS 覆写时，201 版将主备 DoH 请求经默认节点转发。两者共用一条线路，节点离线时可能同时不可用。
- 明确直连的域名仍可由系统 DNS 解析。仅根据 IP 归属判断的流量可能命中 `GEOIP,CN,DIRECT`。对五个指定地址的 53 端口做 DNS 接管，无法覆盖每个应用内置的解析器。
- 运营商仍可能看到节点地址、连接时间和流量大小。节点运营方及实际处理查询的解析服务可能看到目标信息。规则无法保证匿名或零泄漏。
- 对照 [Shadowrocket 社区手册](https://github.com/LOWERTOP/Shadowrocket/wiki) 和 [EFF 对加密连接的说明](https://ssd.eff.org/module/what-should-i-know-about-encryption)。静态检查不能代替 iPhone 上的 DNS 抓包和实际测速。

### 验证和回退

在小火箭中使用「配置」模式，保持同一节点和网络。打开新连接，核对连接记录中 `chatgpt.com`、`github.com` 命中代理，`baidu.com` 命中直连。若遇到解析或 UDP 兼容问题，在配置列表中选回 Classic 198 或此前已保存的配置。无需删除节点或订阅。
