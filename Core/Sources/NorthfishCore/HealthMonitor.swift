import Foundation

public struct HealthSnapshot: Sendable {
    public let last: ProbeResult
    public let samples: Int
    public let failureRate: Double
    public let jitterMS: Double?
    public let lastChecked: TimeInterval
    public let retryAfter: TimeInterval?
}

private struct History {
    var window = [ProbeResult]()
    var sequence = 0
    var checked = -Double.infinity
    var retry: TimeInterval?

    mutating func append(_ result: ProbeResult, now: TimeInterval) {
        sequence += 1
        checked = now
        window.append(result)
        if window.count > 20 { window.removeFirst() }
        if case .ready = result { retry = nil } else { retry = now + 30 }
    }

    var snapshot: HealthSnapshot {
        let values = window.compactMap { value -> Double? in
            if case let .ready(ms) = value { return ms }
            return nil
        }
        var delta = 0.0
        for (a, b) in zip(values, values.dropFirst()) { delta += abs(a - b) }
        return HealthSnapshot(last: window.last!, samples: window.count,
            failureRate: Double(window.count - values.count) / Double(window.count),
            jitterMS: values.count > 1 ? delta / Double(values.count - 1) : nil,
            lastChecked: checked, retryAfter: retry)
    }
}

/// Refresh from the foreground or a tunnel lifecycle callback. No implicit background task.
public actor HealthMonitor {
    public enum MonitorError: Error { case invalidConfiguration, busy }
    typealias Probe = @Sendable (Upstream, TimeInterval) async -> ProbeResult
    private let endpoints: [Upstream]
    private let timeout: TimeInterval
    private let measure: Probe
    private let clock: @Sendable () -> TimeInterval
    private var selector: NodeSelector
    private var history = [String: History]()
    private var active = false
    private var generation = 0

    #if canImport(Network)
    public init(nodes: [Upstream], timeout: TimeInterval = 5) throws {
        try self.init(nodes: nodes, timeout: timeout,
            clock: { ProcessInfo.processInfo.systemUptime },
            probe: { await ConnectionProbe.measure($0, timeout: $1) })
    }

    #endif

    init(nodes: [Upstream], timeout: TimeInterval,
         clock: @escaping @Sendable () -> TimeInterval, probe: @escaping Probe) throws {
        let ids = nodes.map { $0.id }
        guard Set(ids).count == ids.count, (0.1...30).contains(timeout) else {
            throw MonitorError.invalidConfiguration
        }
        self.endpoints = nodes
        self.timeout = timeout
        self.measure = probe
        self.clock = clock
        selector = NodeSelector(nodes: ids)
    }

    public func snapshot() -> [String: HealthSnapshot] { history.mapValues { $0.snapshot } }

    /// Discard in-flight observations from the old network, including delayed successes.
    public func resetNetwork() {
        generation += 1
        history.removeAll()
        selector = NodeSelector(nodes: endpoints.map { $0.id })
    }

    public func choose(_ route: Route?, pinned: String? = nil) -> Decision {
        let now = clock()
        let available = history.compactMap { key, entry -> String? in
            guard entry.retry == nil, now >= entry.checked, now - entry.checked < 120 else { return nil }
            return key
        }
        return selector.choose(route, pinned: pinned, now: now, eligible: Set(available))
    }

    /// Call only for transport failures, not destination HTTP status codes.
    public func reportFailure(_ id: String) {
        guard endpoints.contains(where: { $0.id == id }) else { return }
        record(id, .failed)
    }

    private func record(_ id: String, _ result: ProbeResult) {
        let now = clock()
        if result == .cancelled { return }
        history[id, default: History()].append(result, now: now)
        if case let .ready(ms) = result {
            for route in [Route.main, .ai, .video, .github, .push] {
                selector.report(id, for: route, latencyMS: ms, now: now)
            }
        } else {
            selector.report(id, for: .main, latencyMS: nil, now: now)
        }
    }

    /// Up to three concurrent probes. Each update is visible as soon as the probe finishes.
    public func refresh() async throws {
        guard !active else { throw MonitorError.busy }
        active = true
        defer { active = false }
        let epoch = generation
        let probe = measure, deadline = timeout
        var remaining = endpoints.makeIterator()
        await withTaskGroup(of: (String, ProbeResult, Int).self) { group in
            var pending = 0
            while !Task.isCancelled && epoch == generation {
                while pending < 3, let node = remaining.next() {
                    let entry = history[node.id]
                    if let retry = entry?.retry, retry > clock() { continue }
                    let token = entry?.sequence ?? 0
                    group.addTask { (node.id, await probe(node, deadline), token) }
                    pending += 1
                }
                guard let (id, result, token) = await group.next() else { break }
                pending -= 1
                guard !Task.isCancelled, epoch == generation else { break }
                if (history[id]?.sequence ?? 0) == token {
                    record(id, result)
                }
            }
            group.cancelAll()
        }
        try Task.checkCancellation()
        if epoch != generation { throw CancellationError() }
    }
}
