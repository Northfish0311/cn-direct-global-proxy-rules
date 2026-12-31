# Northfish Core

适用于 iOS 15 及以上的 Swift 规则和选点库。应用在设备本地加载随包提供的 Smart 规则。规则匹配离线执行。只有显式调用 HealthMonitor.refresh() 才会向调用方配置的节点发起连接。没有预置远端节点、订阅或凭据。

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

## 主动测量与故障切换

```swift
// host 和 port 取自用户自己的可信节点，TLS 使用系统证书校验。
func selectVideo(host: String, port: UInt16) async throws -> Decision {
    guard let node = Upstream(id: "primary", host: host, port: port) else { return .reject }
    let monitor = try HealthMonitor(nodes: [node])
    try await monitor.refresh()
    return await monitor.choose(.video)
}
```

实际应用中每份订阅长期保留一个 monitor。调用方在前台按需刷新，默认超时 5 秒，最多同时连接 3 个节点。TCP 或 TLS 就绪后立即断开，耗时可能包含系统 DNS 时间。不会发送代理账号、业务请求或下载数据。测量范围不包含代理鉴权、目标站点、带宽或 UDP。所有服务组共享上游建连样本，分别保留选择状态。

- 启动时先 refresh。未测、全部失败、样本超过或达到 120 秒、固定节点不可用时拒绝代理请求。直连与等待 GeoIP 保持原语义。
- 上游连接失败时调用 `await monitor.reportFailure(id)`，再次 choose 选择其他节点。失败者 30 秒后才允许下次 refresh 复测，需成功才重新入选。现有连接不会迁移。
- 切换 Wi-Fi 或蜂窝网络时调用 `await monitor.resetNetwork()`，旧批次结果丢弃。取消并等待旧任务结束后再刷新。并行刷新返回 busy。没有常驻计时器。
- snapshot() 返回内存中最近 20 次观测的失败比例、相邻成功建连耗时绝对差的均值、最后一次状态和单调时钟时间。失败比例不等同于丢包率。

云端测试仅使用模拟样本与本机回环端口。运行 `swift test --package-path Core --filter HealthTests`。需要在 iPhone、iPad 实测真实订阅、功耗和网络切换。

Linux 任务使用注入的可控样本测试逻辑，不提供实际探测器。macOS 任务另测 Network.framework 回环连接并编译 iOS 模拟器目标。
