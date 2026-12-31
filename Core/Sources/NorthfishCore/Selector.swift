import Foundation

public enum Decision: Equatable, Sendable {
    case direct, reject, needsGeoIP, upstream(String)
}

/// Hold one instance per trusted subscription. No traffic or credentials are stored.
public struct NodeSelector: Sendable {
    private let nodes: [String]
    private var scores = [Route: [String: Double]]()
    private var last = [Route: String]()
    private var blocked = [String: TimeInterval]()

    public init(nodes: [String]) {
        var seen = Set<String>()
        self.nodes = nodes.filter {
            let clean = $0.trimmingCharacters(in: .whitespacesAndNewlines)
            return !clean.isEmpty && clean == $0 &&
                !["DIRECT", "REJECT"].contains(clean.uppercased()) && seen.insert(clean).inserted
        }
    }

    /// nil denotes a node failure, never an HTTP error from a destination.
    public mutating func report(_ node: String, for route: Route, latencyMS: Double?,
                                now: TimeInterval = ProcessInfo.processInfo.systemUptime) {
        guard nodes.contains(node), route != .direct, now.isFinite else { return }
        guard let ms = latencyMS else {
            blocked[node] = max(blocked[node] ?? -Double.infinity, now + 30)
            return
        }
        guard ms.isFinite, ms >= 0, ms < 3_600_000,
              (blocked[node] ?? -Double.infinity) <= now else { return }
        let old = scores[route]?[node] ?? ms
        scores[route, default: [:]][node] = old * 0.7 + ms * 0.3
    }

    public mutating func choose(_ route: Route?, pinned: String? = nil,
                                now: TimeInterval = ProcessInfo.processInfo.systemUptime,
                                eligible: Set<String>? = nil) -> Decision {
        guard let route else { return .needsGeoIP }
        if route == .direct { return .direct }
        guard now.isFinite else { return .reject }
        let live = nodes.filter {
            (eligible?.contains($0) ?? true) && (blocked[$0] ?? -Double.infinity) <= now
        }
        if let pinned { return live.contains(pinned) ? .upstream(pinned) : .reject }
        let cost = scores[route] ?? [:]
        guard let best = live.min(by: { (cost[$0] ?? .infinity) < (cost[$1] ?? .infinity) })
        else { return .reject }
        if let prev = last[route], live.contains(prev),
           route == .ai || (cost[prev] ?? .infinity) <= (cost[best] ?? .infinity) + 80 {
            return .upstream(prev)
        }
        last[route] = best
        return .upstream(best)
    }
}
