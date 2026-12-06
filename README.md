# 国内直连，其他流量代理

适用于 Shadowrocket 和 Stash 的规则片段。国内域名和中国大陆 IP 直连，Apple 官方列出的系统更新主机直连，其余流量交给代理策略组。

## 文件

- `Shadowrocket.conf`：复制到 Shadowrocket 配置的 `[Rule]` 段。
- `Stash.yaml`：把 `rules:` 下的规则合并到 Stash 配置。

## 使用

规则按从上到下的顺序匹配。Apple 更新主机和国内流量规则必须放在最后的兜底规则之前。`PROXY` 是占位的策略组名称，导入前需替换成你的配置里的实际代理组名。

Shadowrocket 的 `FINAL,PROXY` 和 Stash 的 `MATCH,PROXY` 必须保持在规则末尾。两份文件是规则片段，不是完整配置，不包含节点或订阅信息。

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

## 参考规则集

通用 Apple 服务规则可参考 [blackmatrix7/ios_rule_script 的 Shadowrocket Apple 规则](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Apple)。该仓库已于 2026-11-28 归档，因此这里只把它作为历史参考。本仓库只维护系统更新主机例外，不复制该项目的大型 Apple 服务规则集。
