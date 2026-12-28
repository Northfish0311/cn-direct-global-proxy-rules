# Northfish Privacy 201 · 隐私增强版

[隐私增强版 201](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/ios-201-dns/Northfish-Privacy-201.conf) · [经典版 198](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/ios-198/Northfish-Classic-198.conf)

本分支的 `Northfish-Privacy-201.conf` 和 `Shadowrocket.conf` 内容相同。已导入旧版的用户可以沿用原地址，重新下载并选中新配置。需要对照测试时，请先保留旧版副本。

一份给 Shadowrocket（小火箭）和 Stash 用的分流规则：**国内网站直连，国外网站走代理，Apple 系统更新直连**。

选择 [Shadowrocket 配置](Northfish-Privacy-201.conf)、[Stash 完整模板](Stash-Import.yaml) 或 [Stash 纯规则](Stash.yaml)。请自备节点。只有前两份包含 DNS 设置。

已有两个稳定节点、想给视频流量增加备用线路时，可参考[双节点示例与测试方法](docs/node-fallback.md)。默认配置保留手动选择，不会自动探测订阅里的节点。

## 201 版更新 · 2026-12-28

以下三个主机现在直接命中 `PROXY`，无需先按 IP 归属决定出口。只匹配表中的完整主机名。

| 主机 | 用途 |
|---|---|
| `www.youtube-nocookie.com` | [YouTube 隐私增强模式的嵌入播放器](https://support.google.com/youtube/answer/171780?hl=en) |
| `github-cloud.s3.amazonaws.com` | [GitHub LFS 文件传输](https://docs.github.com/en/actions/reference/runners/github-hosted-runners#communication-requirements-for-github-hosted-runners) |
| `cloudflare-dns.com` | [Cloudflare DoH](https://developers.cloudflare.com/1.1.1.1/encryption/dns-over-https/make-api-requests/) 的主机名。小火箭备用 DNS 原本已指定 `#proxy`，本次补充的是按域名匹配的连接规则 |

与[上一版 201](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/79d82b0ec237cc6c414c77ae65bbce0f63dbdf32/Northfish-Privacy-201.conf)相比，112 条直连规则、DNS 设置和 UDP 策略保持不变。`google.com`、`googleapis.com`、`googleusercontent.com` 及子域继续由已有的 `DOMAIN-KEYWORD,google,PROXY` 覆盖，省下三条重复规则。视频主备示例仍保留独立的 `googlevideo.com` 规则。

下载后可在文件中搜索 `DOMAIN,www.youtube-nocookie.com,PROXY` 确认版本。测试时固定网络、节点和视频清晰度，按旧版、新版、旧版的顺序比较首次出画时间、缓冲次数和同一文件的下载速度。规则命中无法证明实际速度或 DNS 路径。

---

## Shadowrocket（小火箭）：照着做

先准备好两样东西：**Shadowrocket App** 和 **能用的代理节点**。这个仓库只提供分流规则，不提供节点。

### 1. 先确认节点能用

在 Shadowrocket 首页选一个节点，把「全局路由」临时设为 **代理**，打开开关后试着访问 `google.com`。打不开就先检查节点；能打开后继续下一步。

### 2. 下载规则

点底部「配置」→ 右上角 `+` →「从 URL 下载」，粘贴下面任意一个链接后下载。国内网络先试第一条：

```
https://cdn.jsdelivr.net/gh/Northfish0311/shadowrocket-stash-cn-rules@ios-201-dns/Northfish-Privacy-201.conf
```

第一条下载不了，再试第二条：

```
https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/ios-201-dns/Northfish-Privacy-201.conf
```

### 3. 启用规则并开始分流

下载后回到配置列表，**点一下 `Northfish-Privacy-201.conf`，看到旁边出现 ✔️**。然后回首页，选好节点，把「全局路由」设为 **配置**，打开顶部开关。第一次会询问添加 VPN 配置，点「允许」。

### 4. 确认设置成功

| 打开 | 正常结果 |
|---|---|
| `https://ip.sb` | 显示国外 IP |
| `baidu.com` | 能正常打开 |

这两项用于初步检查连通性。要确认具体域名的出口和 DNS 路径，请看下方的[隐私验证步骤](#怎样验证代理路径)。

### iPhone 上确认 201 版实际生效

1. 在「配置」列表选中 `Northfish-Privacy-201.conf`，确认勾选标记，再把首页「全局路由」设为「配置」。只下载文件不会启用规则。[Reddit 上有用户排查分流异常，最后发现漏了「使用配置」](https://www.reddit.com/r/dumbclub/comments/1gtwz2m/)。
2. 关闭正在测试的网页，重新打开 `chatgpt.com`、`github.com` 和 `baidu.com`。在小火箭「数据」或「连接」记录中核对前两者命中 `PROXY`、后者命中 `DIRECT`，并核对实际节点。只看 `ip.sb` 的出口 IP 无法证明每个域名都按规则走。
3. 如要确认 DNS 隐私，用自己管理的路由器或网关查看同一时段是否出现代理域名的明文 DNS 查询。直连域名使用系统 DNS 是本配置的预期行为，通用的 DNS 泄漏网页可能同时显示直连查询，不能单凭其结果判断代理域名泄漏。[Reddit 上的 Shadowrocket DNS 案例](https://www.reddit.com/r/dumbclub/comments/13v9o2d/)也说明，修改 DNS 参数后仍需检查实际路径。

这三步检查路由和 DNS 路径，不能代替同网络、同节点下的速度对照。遇到异常先记录命中规则、节点和时间，再与 198 或 195 版比较。保持 `always-ip-address = false`，因为设为 `true` 会强制所有域名使用本地 DNS 解析，可能偏离代理域名尽量避免本地解析的目标。[参数说明](https://github.com/LOWERTOP/Shadowrocket/wiki)。

**以后更新：** 回到「配置」→ `+` →「从 URL 下载」，重新下载并启用配置。

---

## Stash 用户

从 URL/文件导入的完整配置会把 DNS 隐私设置和分流规则一起带上。DNS 设置属于配置顶层的 `dns:`，不是 `rules:` 里的规则；已有机场配置请按下方说明合并到现有 `dns:`，不要粘进规则列表。

### 已经有能用的机场配置？（推荐）

**改现有配置，不要导入新配置。** 这样能保留你现有的机场节点：

1. 在「配置列表」选中你正在用的机场配置，点「复制当前配置」，给副本起名（例如 `OPNANA-分流`）。原配置保留不动。
2. 选中这个副本，点「编辑」进入文本编辑。
3. 找到 `proxy-groups:`，记下你平时选节点的组名；例如 `name: 🚀 节点选择`，组名就是 `🚀 节点选择`。
4. 找到 `rules:`，用仓库 [Stash.yaml](Stash.yaml) 中 `rules:` 下的规则替换旧规则。保留你自己的 `rules:` 标题。
5. 把规则里所有 `,PROXY` 全部替换成刚才记下的组名，例如替换成 `,🚀 节点选择`；`DIRECT` 不用改。
6. 保存并启用这份备份配置。测试 `baidu.com` 能打开、`google.com` 走代理。

**只要记住：保留机场配置，只换规则；`PROXY` 全部换成你自己的策略组名。**

**同时使用模板的 DNS 分流**时，请在副本中合并 [Stash-Import.yaml](Stash-Import.yaml) 从 `dns:` 开始到 `proxies:` 之前的完整内容。只保留一个 `dns:`。其中的 `nameserver-policy` 为已有直连域名保留原解析服务。别漏掉规则里的 `IP-CIDR,1.1.1.1/32,PROXY,no-resolve`，也要把这条规则中的组名替换成你实际使用的组名。检查原有的 `fallback`、通配域名策略和覆写，避免它们向其他解析器同时发起查询。

例如策略组叫 `🚀 节点选择`，最终规则应类似：

```yaml
rules:
  - DOMAIN-KEYWORD,google,🚀 节点选择
  - IP-CIDR,1.1.1.1/32,🚀 节点选择,no-resolve
  - GEOIP,CN,DIRECT
  - MATCH,🚀 节点选择
```

### 想从 URL/文件导入？

仓库也提供完整模板 [Stash-Import.yaml](Stash-Import.yaml)。在配置列表的「导入」里点「从 URL 下载」，粘贴：

```
https://cdn.jsdelivr.net/gh/Northfish0311/shadowrocket-stash-cn-rules@ios-201-dns/Stash-Import.yaml
```

这会**新建一份配置**，不会沿用机场配置里的节点。模板本身也不含节点；未添加节点时，`PROXY` 组会拒绝连接，不会自动改为直连。导入后要把节点加入 `PROXY` 组并选中。因此，如果你已经有机场配置，请用上面的推荐方法。

从文件导入：先[下载模板](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/ios-201-dns/Stash-Import.yaml)，再在「导入」里选择「从文件中导入」。

---

## 常见问题

**Q：配置下载失败 / 一直转圈**
国内直连 raw.githubusercontent.com 经常超时。换 jsDelivr 链接；还不行就挂上节点再下载。

**Q：Shadowrocket 里全都走了代理，百度也很慢**
「全局路由」选成了「代理」。改成「配置」。

**Q：Shadowrocket 里全都直连，国外网站打不开**
配置没打勾，或者「全局路由」还是「直连」。回 Shadowrocket 第 3 步检查。

**Q：Stash 提示 `PROXY` 找不到**
在现有机场配置中使用规则时，把规则里的所有 `,PROXY` 都换成该配置里的策略组名称。Shadowrocket 用户通常不用改。

**Q：Stash 导入后国外网站还是直连**
模板不带节点。确认已经把自己的节点添加到 `PROXY` 策略组并选中；如果在机场配置副本中使用规则，确认所有 `,PROXY` 都已换成机场配置里的策略组名。

**Q：我是机场订阅生成的配置，改了会被覆盖吗**
会。订阅更新会重写配置文件，手改的规则会丢。两个办法：① 订阅更新后重新导入一次；② 用 Shadowrocket 的「本地配置」单独维护规则。

**Q：规则会收集我的数据吗**
仓库没有内置节点凭据或统计代码。使用配置时，实际收到查询的 DNS 服务商可以看到域名，代理服务商也可能看到目标地址。

**Q：iOS 上要不要再装别的 App**
不用。Shadowrocket 一个就够。

---

## 规则结构（进阶）

Shadowrocket 配置、Stash 规则片段和完整 Stash 配置的规则顺序一致，自上而下匹配，命中即停：

1. **Apple 系统更新主机**（21 个 `DOMAIN`）——只放官方公开的更新/恢复主机，不整域直连 `apple.com`
2. **局域网 / 本机**——`192.168.0.0/16` 等私有网段直连，避免 NAS、投屏、打印机被代理
3. **国内常见域名**——`DOMAIN-SUFFIX,cn` 加一批非 `.cn` 的国内站（`qq.com`、`bilibili.com` 等）
4. **已知国外服务**——`google.com`、`github.com` 等强制代理，放在 `GEOIP` 之前，防止 DNS 污染把被墙站点解析成国内 IP 后误判直连；Google 国家/地区域名由 `DOMAIN-KEYWORD,google` 覆盖，Gmail 域名单独匹配
5. **`GEOIP,CN`**——国内 IP 兜底直连
6. **`FINAL` / `MATCH`**——其余全部代理

`PROXY` 是占位符：Shadowrocket 里指当前选中的节点；Stash 里要替换成实际组名。

## 为什么这样排（GFW 原理）

规则自上而下、命中即停，顺序不是随便排的：

1. **国外域名必须排在 `GEOIP,CN` 之前**——GFW 会污染 DNS，被墙域名常被解析到假的国内 IP；先按域名命中 `PROXY`，才不会被 GeoIP 误判成直连。
2. **Apple 更新主机单独放最前**——只匹配官方更新/恢复主机，不整域直连 `apple.com`。
3. **局域网永远在最前**——否则 NAS、投屏、打印机会被送去代理。

想深入了解 GFW 的工作机制（DNS 污染、缓存投毒、SNI 阻断、SSL 连接阻断），推荐 [《这本书能让你连接互联网》](https://github.com/hoochanlon/fq-book)。

需要去广告、会员解锁这类**脚本改写**（Quantumult X / Surge / Loon），可配合 [githubdulong/Script](https://github.com/githubdulong/Script) 使用——那是脚本层，和本仓库的分流规则互补、互不覆盖。

---
## 已知限制

- Stash 完整模板开启 IPv6。纯规则片段沿用客户端的设置。请在实际网络下分别检查 IPv4 和 IPv6 连接。
- 国内域名列表是手工维护的。新出现的国内服务如果解析到海外 CDN，可能被兜底规则代理；遇到时加一条 `DOMAIN-SUFFIX` 即可。
- `Stash.yaml` 是纯规则片段，不包含 DNS 设置；完整 Stash 模板与 Shadowrocket 配置包含加密 DNS 设置。

## 隐私与安全说明

默认分流会让 `DIRECT` 网站直接连接，`PROXY` 网站经你选的代理连接。代理连接时，本地 Wi-Fi/运营商通常只能看到你连接的代理服务器，**但不能保证完全隐藏访问目标**：直连网站仍可能从目的 IP 或 TLS 域名信息被识别；代理服务商能看到你连接的目标服务器；DNS 服务商能看到发给它的域名查询；应用自带的加密 DNS、遥测和连接特征也不一定由本规则接管。HTTPS 通常会加密页面内容，但不等于隐藏所有元数据。

### Shadowrocket（小火箭）

按 [Shadowrocket 社区手册](https://github.com/LOWERTOP/Shadowrocket/wiki#通用)，明确直连的域名通过 `dns-direct-system = true` 使用系统 DNS，系统解析器能看到这些查询。代理域名通常交给代理解析。`always-ip-address = false` 避免强制对全部目标做本地解析。需要由客户端查询 IP 再分流时，默认经当前节点访问 Google DoH。按社区手册，覆写查询失败或超过 2 秒时启用备用 DNS。备用使用 [Cloudflare DoH](https://developers.cloudflare.com/1.1.1.1/encryption/dns-over-https/make-api-requests/)，同样指定 `#proxy`。发生回退时，第二家解析服务也会收到查询。两者依赖同一个节点，节点断线时仍会失败。节点自身的域名仍可能使用系统 DNS。

`hijack-dns` 只覆盖列出的 5 个地址的 53 端口。代理不支持 UDP 时配置要求拒绝该请求。应用内置的其他 DNS、已有连接和系统例外需要另行验证。

如果你只把 `[Rule]` 合并进自己的配置，这些 `[General]` 设置不会自动生效。请先备份，再将对应设置合并到现有 `[General]`；不要重复添加同名键。

```ini
[General]
dns-direct-system = true
always-ip-address = false
dns-server = https://dns.google/dns-query#proxy
fallback-dns-server = https://cloudflare-dns.com/dns-query#proxy
hijack-dns = 8.8.8.8:53,8.8.4.4:53,1.1.1.1:53,1.0.0.1:53,9.9.9.9:53
udp-policy-not-supported-behaviour = REJECT
```

### Stash

完整模板使用 [Stash 原生 DNS 设置](https://stash.wiki/features/dns-server) 的 `follow-rule: true`。Stash 需要真实解析且未命中特定域名策略时，默认向 `https://1.1.1.1/dns-query` 请求。该 IP 在 GeoIP 之前明确走 `PROXY`。此规则覆盖到该地址的所有端口。模板的 `PROXY` 默认只有 `REJECT`，使用前请加入并选中可用的加密节点。

生成器只为明确直连的完整主机名和域名后缀保留原有的两家 DoH 服务。仅靠 `GEOIP,CN` 才能判断的域名需先解析，可能受代理延迟、代理不可用或 CDN 地区选择影响。节点域名和上游引导解析仍可使用独立的明文 DNS。按官方文档，`proxy-server-nameserver` 需要 iOS/tvOS 3.6+ 或 macOS 4.3+，其他版本应先核对平台支持情况。

`GEOIP,CN` 按目标 IP 的 GeoIP 归属匹配；未命中域名规则时，错误的 DNS 结果仍可能导致误选出口或连接失败。规则清单也不覆盖所有国外域名。

### 怎样验证代理路径

1. 在配置副本上启用规则模式，选用可信的加密节点。检查策略组或自动切换链中是否包含 `DIRECT`。
2. 用新连接访问 `chatgpt.com` 和 `github.com`，在连接记录里核对匹配的规则和最终节点。若 Stash 对默认上游发起查询，检查到 `1.1.1.1:443` 的连接是否走该节点。命中缓存或由代理远端解析时可能没有这条记录。
3. 在自己管理的网关上检查同一时段的 DNS 和出站连接。若出现目标域名的明文查询，或设备直接连接目标服务器，先检查应用内的 DNS、覆写和绕过设置。仅看出口 IP 无法排除 DNS 旁路。
4. 在测试副本中将代理组临时设为拒绝，保持隧道和规则模式开启。用新连接重试代理域名，预期请求失败。测试结束恢复原选择。关闭整个 VPN 无法验证这个行为。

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

- 每周一 02:00 UTC（北京时间 10:00）自动运行
- 有主机消失、或页面抓取失败，会自动开 issue，不会静默通过

本地运行：

```bash
python scripts/check_apple_hosts.py
```

## 本地工具

脚本都在 `scripts/`，只用 Python 标准库，无需安装依赖。

### `check_rules.py` —— 检查规则是否同步

```bash
python scripts/check_rules.py
```

检查 Shadowrocket 配置、Stash 规则片段、完整 Stash 配置三者的规则**序列一致**（yaml 的 `MATCH` 对应 conf 的 `FINAL`）、无重复条目、
无被更早 `DOMAIN-SUFFIX` 覆盖的**冗余条目**（例如 `.cn` 已由 `DOMAIN-SUFFIX,cn` 覆盖，
就不必再写 `12306.cn`）、**顺序**（代理域名和网段必须在 `GEOIP,CN` 之前，`FINAL/MATCH` 必须在最后）、
以及未知规则行、字段数、`DIRECT/PROXY` 策略、域名和 CIDR 地址族等**语法**。

检查器还会阻止直连 DNS 例外与明确代理的主机重叠，拦截超出本地或共享地址范围的直连网段。最后两条必须依次为 `GEOIP,CN,DIRECT` 和 `FINAL,PROXY`，Stash 使用 `MATCH,PROXY`。

修改规则、生成器或测试时，GitHub Actions 同时检查规则、生成的完整模板和单元测试。静态检查验证配置内容，客户端导入和网络路径需另行验证。

```bash
python scripts/build_stash_profile.py --check
python -m unittest discover -s tests -v
```

完整 Stash 配置由 `Stash.yaml` 生成；规则有更新时运行：

```bash
python scripts/build_stash_profile.py
```

### `explain.py` —— 查一个域名会走哪条规则

```bash
python scripts/explain.py baidu.com      # → DIRECT（命中哪条、第几行都会打印）
python scripts/explain.py unlisted.example  # 需要 IP 归属信息时显示“出口待定”
python scripts/explain.py 1.1.1.1        # 按 IP 匹配网段规则
python scripts/explain.py github.com -f Stash.yaml
```

工具只读本地文件。遇到需要解析或查询 IP 归属的规则时，工具会停在该行。实际出口请核对客户端的连接记录。

## 怎么加一条规则

1. 同步修改 `Shadowrocket.conf` 和 `Stash.yaml`，保持顺序一致。国内域名放在第 3 或 3b 段，代理域名放在第 4 或 4b 段。
2. 先检查已有后缀和关键字是否已覆盖目标域名。共享云服务优先使用精确的 `DOMAIN`。
3. 将 `Shadowrocket.conf` 原样复制为 `Northfish-Privacy-201.conf`，运行 `python scripts/build_stash_profile.py` 更新完整模板。
4. 运行 `python scripts/check_rules.py` 和 `python -m unittest discover -s tests`，检查输出后再提交。

---
## 参考规则集

通过 [华润赢目录](https://huarun.win/) 查找候选规则源。ChatGPT 相关域名以 [OpenAI 网络要求](https://help.openai.com/en/articles/9247338) 和 [V2Fly 域名清单](https://github.com/v2fly/domain-list-community/blob/master/data/openai) 交叉核对。Stash 的 DNS 策略参考[配置示例](https://github.com/henrysha1989/stash-config/blob/main/config.yaml)。这几份外部清单不会在运行时下载。

通用 Apple 服务规则可参考 [blackmatrix7/ios_rule_script 的 Shadowrocket Apple 规则](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Apple)。该仓库已归档（最后推送 2026-10-27），因此这里只把它作为历史参考。本仓库只维护系统更新主机例外，不复制该项目的大型 Apple 服务规则集。
