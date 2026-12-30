# Northfish Surge 201

适合在 iPhone 上用同一套分流对比固定节点和 Smart。建议使用支持 Smart 的新版 Surge。此模板只做了静态验证，尚未在 iPhone 真机导入或测速。

## 首次使用

1. 保留原配置。在 Surge 的配置管理中从 URL 下载[模板](https://raw.githubusercontent.com/Northfish0311/shadowrocket-stash-cn-rules/main/Northfish-Surge-201.conf)。若下载的是托管配置，请复制为本地可编辑副本。
2. 在副本的 `[Proxy]` 中添加自己的受信任节点。已有 Surge 配置可只复制其中的节点定义，保留它们依赖的必要设置。请勿把个人副本提交到 GitHub。
3. 选择规则模式。打开 `Northfish` 选择组，确认成员列表正确。首项是 `REJECT`，会拒绝需要代理的连接。只有一个节点时直接选节点。有多个可用节点时可选 `NorthfishSmart`。若看不到节点，先检查它们是否在本配置的 `[Proxy]` 中。
4. 打开新的连接，检查请求记录。预期 `www.baidu.com` 走 DIRECT，`www.youtube.com`、视频主机 `*.googlevideo.com`、`t.co` 和 `github.com` 走 Northfish。核实最终节点。出现异常时切回原配置。

两个组通过 [include-all-proxies](https://manual.nssurge.com/policy-groups/policy-including.html) 引用本配置内的代理。它们不会自动导入其他配置或小火箭中的节点。仅放入愿意用于所有代理站点的线路。

## 已有 Surge 订阅，如何让手动和 Smart 看到同一批节点

如果节点已直接列在 `[Proxy]` 中，保留原模板。若节点来自独立的 `policy-path` 订阅组，下面的操作只在私人副本中完成。

1. 在原配置的 `[Proxy Group]` 里找到**只包含可信代理节点**的订阅组。下文假设组名是 `MyNodes`。复制这条已有的组定义到新副本的同一节，保留原订阅地址与必要依赖。不要把个人地址放进公开仓库或截图。引用本地文件时也要确认副本仍能访问该文件。
2. 用下面两行**替换**副本中的同名组。将两处 `MyNodes` 换成上一步的实际组名。不要重复添加节标题，不要让来源组反向引用这两个组。

```ini
Northfish = select, REJECT, NorthfishSmart, include-other-group=MyNodes
NorthfishSmart = smart, include-other-group=MyNodes
```

3. 刷新订阅，检查两组列出的节点是否一致。手动组额外显示 `REJECT` 和 `NorthfishSmart`。先选单个节点建立新连接，再选 Smart 比较。若订阅为空，回到 `REJECT` 并检查来源组，避免把 `DIRECT` 加入来源组或当作备用。

这个示例只引用指定组，避免导入本机所有节点。根据 [Surge 组成员说明](https://manual.nssurge.com/policy-groups/policy-including.html)，`include-other-group` 展开来源组的成员。直接把一个组名列为 Smart 成员会被[忽略](https://manual.nssurge.com/policy-groups/smart.html)。[手动选择会随配置保存](https://manual.nssurge.com/policy-groups/select.html)，更新后要重新确认选中的节点。上面的两行只适用于已有可用订阅组的副本，不能独立导入。

## 离线核对与设备核对

在仓库根目录执行以下命令，不会发起网络请求。

```sh
python -X utf8 scripts/explain.py -f Northfish-Surge-201.conf www.baidu.com r1.googlevideo.com t.co 1.1.1.1 unlisted.example
```

预期依次为 `DIRECT`、`Northfish`、`Northfish`、`Northfish`、出口待定。命中 `Northfish` 只代表选中了策略组，最终节点取决于该组当前选择。遇到 GeoIP 时，仍需在设备上核对实际解析结果。

如果页面能打开但视频卡顿，请在 Surge 请求记录里同时核对 `youtube.com` 页面与 `googlevideo.com` 媒体请求的实际出口。用同一清晰度和相同的网络比较固定节点与 Smart，避免把节点切换、缓存命中当成规则提速。

## DNS 和 UDP

本版将明确直连的完整主机名及域名后缀映射到 [server:system](https://manual.nssurge.com/dns/local-dns-mapping.html)。其余需由 Surge 解析的请求使用 Cloudflare DoH。使用单一上游，避免并发向多家解析商发送查询。它不可用时解析可能失败。

规则模式下已启用加密 DNS 跟随分流，`1.1.1.1/32` 在 GeoIP 前匹配 Northfish。**节点地址使用域名时，解析循环可能导致加密 DNS 连接改走直连。** 按 [Surge 加密 DNS 手册](https://manual.nssurge.com/dns/encrypted-dns.html)，可使用服务商确认可用的 IP 地址或在私人副本中为节点做准确的主机映射。保留正确的证书校验设置，核查请求日志和 DNS 警告。节点不支持转发 UDP 时，模板指定 REJECT。

## 视频和下载对比

固定网络、视频清晰度和同一下载资源，用固定节点、Smart、原固定节点分别建立新连接。记录实际节点、首次出画时间、缓冲次数和稳定下载速度。若需固定账号出口，手动选择一个节点。

[Smart 官方说明](https://manual.nssurge.com/policy-groups/smart.html)介绍了按站点记录连接表现的机制。Surge iOS 6.1 起对部分 TCP 慢传输的判断依赖历史表现，影响后续新连接，不会迁移正在下载的连接。

## 维护

对照了 [Rabbit-Spec 的策略组](https://github.com/Rabbit-Spec/Surge/blob/323e8b209362a2cc15b6a24afae8b16445d148bd/Conf/Spec/Surge.conf#L68-L72)、[forecho 的订阅组示例](https://github.com/forecho/proxy-config-templates/blob/e7bfd0f6670c026032f3f3eed73f552f05223fe8/surge/Surge.conf#L49-L73)与 [Sukka 的规则分类](https://github.com/SukkaW/Surge#readme)。本项目不自动下载这些仓库的规则或脚本。域名命中前的局域网 IP 规则保留 `no-resolve`，避免仅为网段判断提前解析。

源文件是 `Northfish-Privacy-201.conf`。在仓库根目录运行以下命令，更新并检查 Surge 版本。

```sh
python scripts/build_surge.py
python scripts/build_surge.py --check
python scripts/check_rules.py
python -m unittest discover -s tests
```
