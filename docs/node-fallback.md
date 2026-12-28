# 视频线路的主备切换

只有一个节点时直接使用原配置。主节点经常断线，且有第二条可用线路时，再考虑下面的示例。主节点能连但下载很慢时，连通性检查可能仍会通过，这时手动切换更可靠。

在副本里操作。先分别验证两个节点能播放同一个视频，再将示例中的 `Primary` 和 `Backup` 换成客户端已有的两个唯一节点名。避免用含逗号的名称。不要加入 `DIRECT`，不要留下空组。探测会从节点向 Google 的测试地址发起 HTTPS 请求，可能消耗订阅流量。两条线路都要能正常访问该地址。

## Shadowrocket

在配置中加入以下分组。若已有 `[Proxy Group]`，只添加组定义。分组语法参见[社区配置示例](https://github.com/LOWERTOP/Shadowrocket/blob/main/lazy_group.conf)。

```ini
[Proxy Group]
VideoBackup = fallback,Primary,Backup,url=https://www.gstatic.com/generate_204,interval=300,timeout=10
```

在 `[Rule]` 中**原位替换**下面五条规则对应的策略。保留原顺序，特别是 `googlevideo.com` 必须在 `DOMAIN-KEYWORD,google` 之前。追加到文件末尾不会生效。

```ini
DOMAIN-SUFFIX,googlevideo.com,VideoBackup
DOMAIN-SUFFIX,youtube.com,VideoBackup
DOMAIN,www.youtube-nocookie.com,VideoBackup
DOMAIN-SUFFIX,youtu.be,VideoBackup
DOMAIN-SUFFIX,ytimg.com,VideoBackup
```

其余域名继续按各自的原始规则匹配。这里仅覆盖所列域名，无法保证应用的所有请求都切换。配置中的 `#proxy` 仍指向默认节点。默认节点断开时，依赖该节点的 DNS 请求可能失败。此时先切换首页节点。

## Stash

在已有节点的配置副本中，将以下列表项放进现有 `proxy-groups:`，不要覆盖主选择组。按上面的示例把 `rules:` 中五条规则的策略改为 `VideoBackup`，保留 YAML 的列表前缀和顺序。按 [Stash 策略组文档](https://stash.wiki/proxy-protocols/proxy-groups)，空组可能按直连处理，导入后务必确认两个成员都出现。

```yaml
  - name: VideoBackup
    type: fallback
    proxies:
      - Primary
      - Backup
    url: https://www.gstatic.com/generate_204
    interval: 300
```

## 验证与回退

1. 在同一网络固定清晰度，分别用两条线路打开同一视频。记录首次出画时间、连续播放一分钟的卡顿次数，以及连接记录里的出口。测速页面的延迟无法代表持续下载速度。
2. 启用副本，确认新建的媒体连接命中 `VideoBackup`。打开一个非视频代理网站和一个原本直连的网站，核对它们的策略没有变化。
3. 若能在测试环境单独暂停主线路，等客户端完成健康检查后重新发起播放，检查新连接是否切到备用。300 秒是检查间隔，无法保证切换时限或已有连接不中断。无法单独暂停时将此项记为未测。
4. 若分组为空、路径异常或出现直连，立即切回原配置。这里的分组仅供手动试验，未在 iPhone 上验证。

## 设计依据

- [free-home-line 的使用说明](https://github.com/Jonnyhlkw/free-home-line#readme)建议优先保留可用出口。[其中一份生成脚本](https://github.com/Jonnyhlkw/free-home-line/blob/HEAD/scripts/make_auto_best_yaml.py#L68-L82)仍采用定时竞速。这里选主备顺序，避免仅因几毫秒的差异切换。
- [Resin 的异常反馈](https://github.com/Resinat/Resin/blob/HEAD/internal/proxy/health.go)和[按域名比较延迟](https://github.com/Resinat/Resin/blob/HEAD/internal/routing/latency_eval.go)需要运行时状态。普通规则无法复现这些功能，所以验证时同时看实际播放表现。
