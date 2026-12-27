# 更新说明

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
