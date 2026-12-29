# Northfish Surge 201

适合在 iPhone 上用同一套分流对比固定节点和 Smart。建议使用支持 Smart 的新版 Surge。此模板只做了静态验证，尚未在 iPhone 真机导入或测速。

## 首次使用

1. 保留原配置。在 Surge 的配置管理中从 URL 下载[模板](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Surge-201.conf)。若下载的是托管配置，请复制为本地可编辑副本。
2. 在副本的 `[Proxy]` 中添加自己的受信任节点。已有 Surge 配置可只复制其中的节点定义，保留它们依赖的必要设置。请勿把个人副本提交到 GitHub。
3. 选择规则模式。打开 `Northfish` 选择组，确认成员列表正确。首项是 `REJECT`，会拒绝需要代理的连接。只有一个节点时直接选节点。有多个可用节点时可选 `NorthfishSmart`。若看不到节点，先检查它们是否在本配置的 `[Proxy]` 中。
4. 打开新的连接，检查请求记录。预期 `www.baidu.com` 走 DIRECT，`www.youtube.com`、视频主机 `*.googlevideo.com`、`t.co` 和 `github.com` 走 Northfish。核实最终节点。出现异常时切回原配置。

两个组通过 [include-all-proxies](https://manual.nssurge.com/policy-groups/policy-including.html) 引用本配置内的代理。它们不会自动导入其他配置或小火箭中的节点。仅放入愿意用于所有代理站点的线路。

## DNS 和 UDP

本版将明确直连的完整主机名及域名后缀映射到 [server:system](https://manual.nssurge.com/dns/local-dns-mapping.html)。其余需由 Surge 解析的请求使用 Cloudflare DoH。使用单一上游，避免并发向多家解析商发送查询。它不可用时解析可能失败。

规则模式下已启用加密 DNS 跟随分流，`1.1.1.1/32` 在 GeoIP 前匹配 Northfish。**节点地址使用域名时，解析循环可能导致加密 DNS 连接改走直连。** 按 [Surge 加密 DNS 手册](https://manual.nssurge.com/dns/encrypted-dns.html)，可使用服务商确认可用的 IP 地址或在私人副本中为节点做准确的主机映射。保留正确的证书校验设置，核查请求日志和 DNS 警告。节点不支持转发 UDP 时，模板指定 REJECT。

## 视频和下载对比

固定网络、视频清晰度和同一下载资源，用固定节点、Smart、原固定节点分别建立新连接。记录实际节点、首次出画时间、缓冲次数和稳定下载速度。若需固定账号出口，手动选择一个节点。

[Smart 官方说明](https://manual.nssurge.com/policy-groups/smart.html)介绍了按站点记录连接表现的机制。Surge iOS 6.1 起对部分 TCP 慢传输的判断依赖历史表现，影响后续新连接，不会迁移正在下载的连接。

## 维护

源文件是 `Northfish-Privacy-201.conf`。在仓库根目录运行以下命令，更新并检查 Surge 版本。

```sh
python scripts/build_surge.py
python scripts/build_surge.py --check
python scripts/check_rules.py
python -m unittest discover -s tests
```
