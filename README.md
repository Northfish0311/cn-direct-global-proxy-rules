# 国内直连，其他流量代理

适用于 Shadowrocket（小火箭）、Surge 和 Stash 的分流规则。国内常用网站和 Apple 系统更新直连，其余流量按规则分流。

规则本身不含节点、不含订阅，只负责判断"哪条流量该走哪条路"。

---

## Northfish Smart · 独立测试版

[小火箭](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Shadowrocket-Smart.conf) · [Stash 订阅覆写](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Stash-Smart.stoverride) · [Stash 完整版](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Stash-Smart.yaml) · [Surge](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Surge-Smart.conf) · [接入和回退](SMART.md)

AI、视频、GitHub、Apple 推送可独立选择节点。Stash 和 Surge 需先在 NF-Main 选节点。旧版地址保持不变。

## Stash 201

[完整版](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Stash-201.yaml) · [纯规则](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Stash-201-Rules.yaml) · [已有订阅用覆写](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Stash-201.stoverride) · [接入与回退](STASH.md)

完整版和覆写适用 Stash 5.1+。在规则模式下进入 Northfish201 手选节点，首项为 REJECT。覆写启用时会替换 DNS 和规则，保留订阅节点。只想换规则可用纯规则版。

旧地址 [Stash.yaml](Stash.yaml) 和 [Stash-Import.yaml](Stash-Import.yaml) 继续提供 198。

## Surge 201 · 手动选择与 Smart

[配置文件](Northfish-Surge-201.conf) · [GitHub Raw](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Surge-201.conf) · [导入与验证](SURGE.md)

在 Surge 中通过 URL 下载，保留现用配置。先在本地副本中添加自己的节点，再将 `Northfish` 从 `REJECT` 改为一个固定节点或 `NorthfishSmart`。使用规则模式。

```text
https://cdn.jsdelivr.net/gh/Northfish0311/shadowrocket-stash-cn-rules@main/Northfish-Surge-201.conf
```

## Shadowrocket 导入地址

三个版本都在 `main` 根目录。小火箭中打开「配置」→「＋」→「从 URL 下载」，复制下面对应的地址。保留三份配置，测试时逐个勾选，全局路由选择「配置」。

| 版本 | 文件 | 适用场景 |
|---|---|---|
| 隐私增强版 | [Privacy 201](Northfish-Privacy-201.conf) | 测试主备加密 DNS 与新增的 X 短链接规则 |
| 经典版 | [Classic 198](Northfish-Classic-198.conf) | 沿用原 DNS 设置，与旧地址 `Shadowrocket.conf` 内容相同 |
| 历史版 | [Legacy 195](Northfish-Legacy-195.conf) | 与 12 月 26 日的历史配置对照 |

### Northfish Privacy 201 · 隐私增强版

主备加密 DNS 均指定默认代理节点。搜索 `DOMAIN,t.co,PROXY` 可核对是否下载到了本次新版。此前的 `ios-201-dns` 分支地址仍保留上一版。

```text
https://cdn.jsdelivr.net/gh/Northfish0311/shadowrocket-stash-cn-rules@main/Northfish-Privacy-201.conf
```

GitHub Raw 备用地址

```text
https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Privacy-201.conf
```

### Northfish Classic 198 · 经典版

保留原有 DNS 设置，使用最初的 198 条规则。

```text
https://cdn.jsdelivr.net/gh/Northfish0311/shadowrocket-stash-cn-rules@main/Northfish-Classic-198.conf
```

GitHub Raw 备用地址

```text
https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Classic-198.conf
```

原地址继续可用，`main/Shadowrocket.conf` 保持 198 条。已导入旧版的用户可以继续使用原配置。[查看更新说明与隐私边界](CHANGELOG.md)

### Northfish Legacy 195 · 历史版

**Northfish Legacy 195** 是 2026 年 12 月 26 日晚 23:22 前主分支使用的配置。它比 Classic 198 少三条 Google 相关代理规则。两版的直连规则一致。

```text
https://cdn.jsdelivr.net/gh/Northfish0311/shadowrocket-stash-cn-rules@main/Northfish-Legacy-195.conf
```

GitHub Raw 备用地址

```text
https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Legacy-195.conf
```

原来的 [195 归档](archive/Northfish-Legacy-195.conf) 保持不变。对比速度时保持网络、节点和视频清晰度相同。每次切换配置后重新建立连接，分别记录网页首次打开时间、视频缓冲次数和大文件稳定下载速度。

## 启用配置

若不确定节点是否可用，可先在首页选择节点，临时把「全局路由」设为「代理」并访问 `google.com`。确认能打开后，按下面的步骤切回「配置」。

1. 在「配置」列表中按照文件名选中刚下载的版本，确认旁边出现勾选标记。
2. 回到首页，选择可用节点，把「全局路由」设为「配置」，打开连接开关。首次使用时按系统提示允许添加 VPN 配置。

### 确认设置成功

| 打开 | 正常结果 |
|---|---|
| `https://ip.sb` | 显示国外 IP |
| `baidu.com` | 能正常打开 |

这两项只用于检查基本连通性。请在小火箭连接记录中核对测试域名命中的规则和实际节点。

**以后更新：** 回到「配置」→ `+` →「从 URL 下载」，重新下载并启用配置。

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
201 请先在 Northfish201 中选节点。198 模板不带节点。确认已经把自己的节点添加到 `PROXY` 策略组并选中；如果在机场配置副本中使用规则，确认所有 `,PROXY` 都已换成机场配置里的策略组名。

**Q：我是机场订阅生成的配置，改了会被覆盖吗**
会。订阅更新会重写配置文件，手改的规则会丢。两个办法：① 订阅更新后重新导入一次；② 用 Shadowrocket 的「本地配置」单独维护规则。

**Q：规则会收集我的数据吗**
不会。这份文件只有域名和 IP 段的匹配规则，没有任何节点、密钥或统计代码。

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

- IPv6 的分流结果取决于客户端、GeoIP 数据库和当前网络。本规则不设置全局 IPv6 开关；要确认 IPv6 按预期直连或代理，请在客户端检查实际连接命中情况。
- 国内域名列表是手工维护的。新出现的国内服务如果解析到海外 CDN，可能被兜底规则代理；遇到时加一条 `DOMAIN-SUFFIX` 即可。
- `Shadowrocket.conf` 和 `Stash.yaml` 只提供分流规则。完整的 `Stash-Import.yaml` 另外包含 DNS 设置。

## 隐私与安全说明

默认分流会让 `DIRECT` 网站直接连接，`PROXY` 网站经你选的代理连接。代理连接时，本地 Wi-Fi/运营商通常只能看到你连接的代理服务器，**但不能保证完全隐藏访问目标**：直连网站仍可能从目的 IP 或 TLS 域名信息被识别；代理服务商能看到你连接的目标服务器；DNS 服务商能看到发给它的域名查询；应用自带的加密 DNS、遥测和连接特征也不一定由本规则接管。HTTPS 通常会加密页面内容，但不等于隐藏所有元数据。

### Shadowrocket（小火箭）

195 和 198（含旧地址 `Shadowrocket.conf`）只包含 `[Rule]`，DNS、UDP 和 QUIC 沿用客户端及其他已启用配置的设置。201 的 `[General]` 为主备 DNS 指定 `#proxy`，明确直连的域名使用系统 DNS。节点不支持转发 UDP 时，201 将相关流量设为 `REJECT`。

切换版本时请选中对应的完整文件。只替换 `[Rule]` 会保留原有的 `[General]` 设置，影响版本对照。

### Stash

201 完整版和覆写使用 [follow-rule](https://stash.wiki/features/dns-server) 转发默认 DoH。直连域名例外和节点域名使用系统 DNS。旧版 198 模板保留原字段 `respect-rules`，不能据此确认 DNS 跟随代理。详见 [Stash 说明](STASH.md)。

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
以及未知规则行、字段数、`DIRECT/PROXY` 策略、CIDR 地址族和国家码等**语法**；同时校验 `GEOIP,CN`、
兜底规则和后缀策略冲突。

修改配置、生成器、测试或导入说明时，GitHub Actions 运行规则检查、Surge 与 Stash 生成结果对照和单元测试。测试包含代理域名与直连 DNS 例外冲突、网段和 GeoIP 顺序。已有 Surge 订阅组的用户请看[接入与核对步骤](SURGE.md)。

198 完整 Stash 配置由 `Stash.yaml` 生成；规则有更新时运行：

```bash
python scripts/build_stash_profile.py
```

### `explain.py` —— 查一个域名会走哪条规则

```bash
python scripts/explain.py baidu.com      # → DIRECT（命中哪条、第几行都会打印）
python scripts/explain.py unlisted.example  # 缺少 IP 归属信息时显示出口待定
python scripts/explain.py -f Northfish-Surge-201.conf t.co r1.googlevideo.com
python scripts/explain.py 1.1.1.1        # 按 IP 匹配网段规则
python scripts/explain.py github.com -f Stash.yaml
```

排查「这个站为什么走了代理 / 为什么打不开」时，先跑它，比翻规则文件快。

## 怎么加一条规则

1. **两个文件同步改**，加在相同位置——顺序必须一致，否则 CI 会红
2. 国内站放 `3 / 3b` 段（`DIRECT`），被墙服务放 `4 / 4b` 段（`PROXY`）
3. 不要加被更早后缀覆盖的条目（已有 `DOMAIN-SUFFIX,cn` 就别写 `xxx.cn`）
4. 本地跑 `python scripts/check_rules.py` 确认通过，再提交推送

---
## 参考规则集

通用 Apple 服务规则可参考 [blackmatrix7/ios_rule_script 的 Shadowrocket Apple 规则](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Apple)。该仓库已归档（最后推送 2026-10-27），因此这里只把它作为历史参考。本仓库只维护系统更新主机例外，不复制该项目的大型 Apple 服务规则集。
