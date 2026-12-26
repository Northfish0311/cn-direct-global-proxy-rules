# 国内直连，其他流量代理

一份给 Shadowrocket（小火箭）和 Stash 用的分流规则：**国内网站直连，国外网站走代理，Apple 系统更新直连**。

规则本身不含节点、不含订阅，只负责判断"哪条流量该走哪条路"。

---

## Shadowrocket（小火箭）：照着做

先准备好两样东西：**Shadowrocket App** 和 **能用的代理节点**。这个仓库只提供分流规则，不提供节点。

### 1. 先确认节点能用

在 Shadowrocket 首页选一个节点，把「全局路由」临时设为 **代理**，打开开关后试着访问 `google.com`。打不开就先检查节点；能打开后继续下一步。

### 2. 下载规则

点底部「配置」→ 右上角 `+` →「从 URL 下载」，粘贴下面任意一个链接后下载。国内网络先试第一条：

```
https://cdn.jsdelivr.net/gh/Northfish0311/cn-direct-global-proxy-rules@main/Shadowrocket.conf
```

第一条下载不了，再试第二条：

```
https://raw.githubusercontent.com/Northfish0311/cn-direct-global-proxy-rules/main/Shadowrocket.conf
```

### 3. 启用规则并开始分流

下载后回到配置列表，**点一下 `Shadowrocket.conf`，看到旁边出现 ✔️**。然后回首页，选好节点，把「全局路由」设为 **配置**，打开顶部开关。第一次会询问添加 VPN 配置，点「允许」。

### 4. 确认设置成功

| 打开 | 正常结果 |
|---|---|
| `https://ip.sb` | 显示国外 IP |
| `baidu.com` | 能正常打开 |

两项都正常，就设置好了：**国内直连，国外走代理**。

**以后更新：** 回到「配置」→ `+` →「从 URL 下载」，重新下载并启用配置。

---

## Stash 用户

> **先说结论：** Stash 需要你已经有一份能用的配置和代理节点。如果你没有配置、也不熟悉 YAML，建议先用上面的 Shadowrocket 方法；这个仓库不包含节点，也不是完整的 Stash 配置。

### 跟着做

1. 在 Stash 打开你正在使用的配置，先复制一份备份。
2. 在配置里找到 `proxy-groups:`，记下你平时选节点的策略组名称。比如它叫 `🚀 节点选择`，名称就必须完全照抄。
3. 打开仓库里的 [Stash.yaml](Stash.yaml)，复制 `rules:` 下面所有以 `- ` 开头的规则。
4. 回到你自己的配置，找到 `rules:`，删掉它下面旧的规则列表，再粘贴刚才复制的规则。**保留你自己的 `rules:` 这一行，不要重复粘贴 `rules:` 标题。**
5. 用编辑器的“全部替换”，把规则里的 `,PROXY` 全部替换成 `,🚀 节点选择`（换成第 2 步记下的实际名称）。`DIRECT` 不用改。**不是只改最后一行。**
6. 保存并在 Stash 里启用这份配置，选好节点后测试：国内网站应直连，国外网站应走代理。

例如，策略组叫 `🚀 节点选择` 时，规则应这样写：

```yaml
rules:
  - DOMAIN-SUFFIX,google.com,🚀 节点选择
  - GEOIP,CN,DIRECT
  - MATCH,🚀 节点选择
```

如果出现“找不到策略组”或 YAML 格式错误，优先检查第 2 步的名称是否完全一致，以及缩进有没有被改乱。拿不准时恢复备份，避免整份配置无法启用。

---

## 常见问题

**Q：配置下载失败 / 一直转圈**
国内直连 raw.githubusercontent.com 经常超时。换 jsDelivr 链接；还不行就挂上节点再下载。

**Q：全都走了代理，百度也很慢**
「全局路由」选成了「代理」。改成「配置」。

**Q：全都直连，国外网站打不开**
配置没打勾，或者「全局路由」还是「直连」。回第 2、3 步检查。

**Q：Stash 提示 `PROXY` 找不到**
规则里的 `PROXY` 只是占位名称。按上面的第 5 步，把所有 `,PROXY` 一次全部替换成你配置里的策略组名称。Shadowrocket 用户通常不用改。

**Q：我是机场订阅生成的配置，改了会被覆盖吗**
会。订阅更新会重写配置文件，手改的规则会丢。两个办法：① 订阅更新后重新导入一次；② 用 Shadowrocket 的「本地配置」单独维护规则。

**Q：规则会收集我的数据吗**
不会。这份文件只有域名和 IP 段的匹配规则，没有任何节点、密钥或统计代码。

**Q：iOS 上要不要再装别的 App**
不用。Shadowrocket 一个就够。

---

## 规则结构（进阶）

两份文件顺序一致，自上而下匹配，命中即停：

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
- 本仓库只提供规则片段，不含 DNS 防污染配置。

## DNS 与规则范围

本仓库只提供流量分流规则，不设置 DNS 上游、DNS 劫持或 DoH，也不修改路由器/热点的 DNS。`GEOIP,CN` 按目标 IP 的 GeoIP 归属匹配；域名先经过上面的域名规则，未命中时才可能走到 GeoIP 规则。此时错误的 DNS 结果可能让规则选错出口或造成连接失败。已列出的国外服务规则只覆盖清单中的域名，不等于所有国外域名都被保护。

### Shadowrocket 可选 DoH 设置

如需给 Shadowrocket 使用 DoH，请在当前启用配置的 `[General]` 段检查并编辑已有的 `dns-server` 项；不要把设置写入本仓库的 `[Rule]` 片段，也不要重复添加相同键。先备份原配置。

```ini
[General]
dns-server = https://doh.pub/dns-query
```

DoH 会加密客户端到所选解析器之间的 DNS 查询传输，降低途中被篡改的风险；它不能保证解析器返回的结果一定正确，而且解析器仍能看到查询。该设置只影响由 Shadowrocket 处理的 DNS 请求，不会替 Stash（使用其完整配置中的 `dns:` 设置）或使用独立 DoH 的应用配置 DNS。修改后应检查解析结果与规则命中；若解析失败，恢复备份中的原 `dns-server` 值。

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

两个脚本都在 `scripts/`，只用 Python 标准库，无需安装依赖。

### `check_rules.py` —— 两个文件的体检

```bash
python scripts/check_rules.py
```

检查六项：两文件规则**序列一致**（yaml 的 `MATCH` 对应 conf 的 `FINAL`）、无重复条目、
无被更早 `DOMAIN-SUFFIX` 覆盖的**冗余条目**（例如 `.cn` 已由 `DOMAIN-SUFFIX,cn` 覆盖，
就不必再写 `12306.cn`）、**顺序**（代理域名和网段必须在 `GEOIP,CN` 之前，`FINAL/MATCH` 必须在最后）、
以及未知规则行、字段数、`DIRECT/PROXY` 策略、CIDR 地址族和国家码等**语法**；同时校验 `GEOIP,CN`、
兜底规则和后缀策略冲突。

推送时 GitHub Actions（`.github/workflows/check-rules.yml`）会自动跑同一份检查，不通过就红。

### `explain.py` —— 查一个域名会走哪条规则

```bash
python scripts/explain.py baidu.com      # → DIRECT（命中哪条、第几行都会打印）
python scripts/explain.py discord.net    # 没命中域名规则时，提示 GEOIP 判定和 DNS 污染误判的风险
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
