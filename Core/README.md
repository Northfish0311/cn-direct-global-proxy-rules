# Northfish Core

适用于 iOS 15 及以上的 Swift 规则和选点库。应用在设备本地加载随包提供的 Smart 规则。该库不记录域名，不访问网络，不包含节点和凭据。

```swift
import NorthfishCore

let router = try Router()
var selector = NodeSelector(nodes: ["A", "B"])
selector.report("A", for: .video, latencyMS: 95)
selector.report("B", for: .video, latencyMS: 45)
let route = try router.match("r1.googlevideo.com")
let decision = selector.choose(route)
```

调用方串行持有 selector，按服务组输入实测握手延迟。节点连接故障时报告 nil，暂停该节点 30 秒。普通站点 HTTP 报错不算节点故障。无数据时按输入顺序选择。AI 保持现有可用节点，其他组在延迟优势超过 80 毫秒时切换。手动固定的节点不可用时拒绝连接。

域名输入使用 ASCII 或 IDNA A-label。未知地址需要调用方提供可信的两字母 GeoIP 结果。缺少结果时返回 needsGeoIP，不能据此直连。当前不提供 DNS 解析、GeoIP 数据库、实际流量转发、签名 App 或 VPN 扩展。

仓库根目录执行 `swift test --package-path Core`。分支 CI 另做 iOS 模拟器编译，不能替代真机测试。
