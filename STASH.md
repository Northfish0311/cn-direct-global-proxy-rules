# Stash 201

[已有订阅用覆写](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Stash-201.stoverride) · [独立模板](Northfish-Stash-201.yaml) · [纯规则](Northfish-Stash-201-Rules.yaml)

## 已有订阅

1. 保留原配置，确认 Stash 5.1 或更高版本，原配置有顶层节点或代理集，且没有同名的 `Northfish201`。如果只有其他策略组内的订阅，建议用下方纯规则。
2. 在覆写管理中用上面的覆写链接添加并启用，使用规则模式。覆写会替换生效配置中的整个 `dns`、`rules`，包括自定义内网 DNS 和旧分流，保留节点、代理集和原策略组。避免同时启用其他改写这些字段的覆写。
3. 在 `Northfish201` 手选可信节点。首项是 `REJECT`，只有这一项时先停用覆写，检查订阅。不要把它当成自动选点。
4. 在请求记录中确认 `github.com` 命中 Northfish201、`www.baidu.com` 走 DIRECT。清除 DNS 缓存或重连后检查到 `1.1.1.1:443` 的 DoH 连接所用策略。停用覆写即可恢复底层配置。

## 独立模板和纯规则

- 完整版不含节点。在本地副本中把 `proxies: []` 换成自己的节点列表，再到 Northfish201 选择节点。不要把订阅链接或私钥提交到公开仓库。
- 纯规则只含 `rules`，将 `,PROXY` 换成已有代理组名，保留行尾的 `,no-resolve`。在配置副本里替换原规则段，不要追加到旧 MATCH 之后。原 DNS 不变。
- 可选 Smart 仅供本地编辑。在模板或覆写副本中取消 NorthfishSmart 示例六行的注释，把 Node A 和 Node B 改为两个实际节点名，加载后在 Northfish201 中选 NorthfishSmart。不要留空组，[Stash 会按直连处理空组](https://stash.wiki/proxy-protocols/proxy-groups)。

## DNS 和版本边界

完整版和覆写启用 [follow-rule](https://stash.wiki/features/dns-server)，默认 DoH 到 1.1.1.1 走 Northfish201。102 条显式直连域名及后缀使用系统 DNS，节点域名也使用系统 DNS，避免递归。仅凭 GeoIP 命中的直连流量仍可能先经远端解析，影响 CDN 选址。应用自带的 DNS 和其他覆写可能改变结果。规则不保证提速或匿名。

旧版 [Stash.yaml](Stash.yaml) 和 [Stash-Import.yaml](Stash-Import.yaml) 保留 198。新版不自动覆盖旧链接。参阅 [Stash 覆写合并规则](https://stash.wiki/configuration/override)。

运行 `python scripts/build_stash_201.py` 从 Northfish-Privacy-201.conf 生成三个文件。用 `--check` 检查同步。
