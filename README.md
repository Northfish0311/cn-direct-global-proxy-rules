# 国内直连，其他流量代理

适用于 Shadowrocket 和 Stash 的规则片段。国内域名和中国大陆 IP 直连，Apple 官方列出的系统更新主机直连，其余流量交给代理策略组。

## 文件

- `Shadowrocket.conf`：复制到 Shadowrocket 配置的 `[Rule]` 段。
- `Stash.yaml`：把 `rules:` 下的规则合并到 Stash 配置。
- `scripts/check_apple_hosts.py`：核对 Apple 更新主机清单（见「自动检查」）。
- `.github/workflows/check-apple-hosts.yml`：每周自动运行上面的脚本。

## 规则结构

两份文件顺序一致，自上而下匹配，命中即停：

1. **Apple 系统更新主机**（21 个 `DOMAIN`）——只放官方公开的更新/恢复主机，不整域直连 `apple.com`。
2. **局域网 / 本机**——`192.168.0.0/16`、`10.0.0.0/8` 等私有网段直连，避免 NAS、投屏、打印机被代理。
3. **国内常见域名**——`DOMAIN-SUFFIX,cn` 加一批非 `.cn` 的国内站（`qq.com`、`bilibili.com`、`taobao.com` 等）。
4. **已知国外服务**——`google.com`、`github.com` 等强制代理，放在 `GEOIP` 之前，防止 DNS 污染把被墙站点解析成国内 IP 后误判直连。
5. **`GEOIP,CN`**——按目标 IP 的 GeoIP 归属做国内兜底直连。
6. **`FINAL` / `MATCH`**——其余全部代理。

规则按从上到下的顺序匹配。Apple 更新主机、局域网和国内流量规则必须放在最后的兜底规则之前。

## 使用

`PROXY` 是占位的策略组名称，导入前必须替换成你的配置里的实际代理组名。

- **Shadowrocket**：`PROXY` 指当前选中的代理；你也可以改成具体的策略组名。
- **Stash**：把 `MATCH,PROXY` 改成实际组名，例如 `MATCH,🚀 节点选择`。

Shadowrocket 的 `FINAL,PROXY` 和 Stash 的 `MATCH,PROXY` 必须保持在规则末尾。两份文件是规则片段，不是完整配置，不包含节点或订阅信息。

## 已知限制

- 国内域名列表是手工维护的。新出现的国内服务如果解析到海外 CDN，可能被兜底规则代理；遇到时加一条 `DOMAIN-SUFFIX` 即可。
- IPv6 的分流结果取决于客户端或核心、GeoIP 数据库和当前网络。本规则不设置全局 IPv6 开关；要确认 IPv6 按预期直连或代理，请在目标客户端检查实际连接与命中规则。
- Shadowrocket 没有 `GEOSITE` 规则类型；需要中国域名全集时可改用 `RULE-SET` 引用外部列表。

## DNS 与规则范围

本仓库只提供流量分流规则，不设置 DNS 上游、DNS 劫持或 DoH，也不修改 F50 路由器/热点的 DNS。`GEOIP,CN` 按目标 IP 的 GeoIP 归属匹配；域名先经过上面的域名规则，未命中时才可能走到 GeoIP 规则。此时错误的 DNS 结果可能让规则选错出口或造成连接失败。已列出的国外服务规则只覆盖清单中的域名，不等于所有国外域名都被保护。

### Shadowrocket 可选 DoH 设置

如需给 Shadowrocket 使用 DoH，请在当前启用配置的 `[General]` 段检查并编辑已有的 `dns-server` 项；不要把设置写入本仓库的 `[Rule]` 片段，也不要重复添加相同键。先备份原配置。下面以腾讯云 DNSPod 公共 DNS 的 DoH 地址为格式示例；请先确认该地址在你的网络和 Shadowrocket 版本中可用：

```ini
[General]
dns-server = https://doh.pub/dns-query
```

DoH 会加密客户端到所选解析器之间的 DNS 查询传输，降低途中被篡改的风险；它不能保证解析器返回的结果一定正确，而且解析器仍能看到查询。该设置只影响由 Shadowrocket 处理的 DNS 请求，不会替 Stash（使用其完整配置中的 `dns:` 设置）、F50 热点或使用独立 DoH 的应用配置 DNS。修改后应检查解析结果与规则命中；若解析失败，恢复备份中的原 `dns-server` 值。

## Apple 更新域名来源

Apple 官方网络主机清单将这些主机用于 iOS、iPadOS、watchOS、macOS、tvOS 和 visionOS 的软件更新、恢复或安装流程：

- `appldnld.apple.com`
- `configuration.apple.com`
- `gdmf.apple.com`
- `gg.apple.com`
- `gs.apple.com`
- `ig.apple.com`
- `mesu.apple.com`
- `oscdn.apple.com`
- `osrecovery.apple.com`
- `skl.apple.com`
- `swcdn.apple.com`
- `swdist.apple.com`
- `swdownload.apple.com`
- `swscan.apple.com`
- `updates-http.cdn-apple.com`
- `updates.cdn-apple.com`
- `xp.apple.com`
- `gdmf-ados.apple.com`
- `gsra.apple.com`
- `wkms-public.apple.com`
- `fcs-keys-pub-prod.cdn-apple.com`

来源：[Apple：在企业网络上使用 Apple 产品](https://support.apple.com/zh-cn/101555)。Apple 说明相关 CDN 的 CNAME 记录会变化，因此这里按其公开的服务主机名匹配，没有将整个 `apple.com` 或 `cdn-apple.com` 域设为直连。请在 Apple 更新这份清单后复核本仓库规则。

其他 Apple 服务继续按国内直连、其他走代理的规则处理。若系统更新在你的运营商网络上无法直连，可将对应 Apple 更新主机的策略改为代理后再试。

## 自动检查

`scripts/check_apple_hosts.py` 会抓取上面那份 Apple 官方清单，核对 `Shadowrocket.conf` 里的 21 个更新主机是否仍然在列。

- 每周一 02:00 UTC 由 `.github/workflows/check-apple-hosts.yml` 自动运行。
- 如果有主机从官方清单消失，会自动开 issue（已存在则追加评论）。
- 抓取失败或页面结构变化时同样会开 issue，不会静默通过。

本地运行：

```bash
python scripts/check_apple_hosts.py
```

## 参考规则集

通用 Apple 服务规则可参考 [blackmatrix7/ios_rule_script 的 Shadowrocket Apple 规则](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Apple)。该仓库已归档（最后推送 2026-10-27），因此这里只把它作为历史参考。本仓库只维护系统更新主机例外，不复制该项目的大型 Apple 服务规则集。
