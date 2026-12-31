import Foundation
#if canImport(Network)
import Network
#endif

/// An explicitly configured upstream. TLS uses system trust and hostname checks.
public struct Upstream: Sendable {
    public enum Transport: Sendable { case tcp, tls }
    public let id: String
    public let host: String
    public let port: UInt16
    public let transport: Transport

    public init?(id: String, host: String, port: UInt16, transport: Transport = .tls) {
        guard port > 0, !id.isEmpty, id.trimmingCharacters(in: .whitespacesAndNewlines) == id,
              !["DIRECT", "REJECT"].contains(id.uppercased()),
              !host.isEmpty, host.utf8.count <= 253,
              host.utf8.allSatisfy({ (65...90).contains($0) || (97...122).contains($0) ||
                  (48...57).contains($0) || [45, 46, 58].contains($0) })
        else { return nil }
        self.id = id
        self.host = host
        self.port = port
        self.transport = transport
    }
}

public enum ProbeResult: Sendable, Equatable {
    case ready(milliseconds: Double), failed, timedOut, cancelled
}

#if canImport(Network)
/// All mutable state is confined to the serial queue. A cancelled task never reports a failure.
final class ConnectionProbe: @unchecked Sendable {
    private let queue = DispatchQueue(label: "NorthfishCore.probe")
    private var connection: NWConnection?
    private var continuation: CheckedContinuation<ProbeResult, Never>?
    private var stopped = false

    static func measure(_ node: Upstream, timeout: TimeInterval) async -> ProbeResult {
        let probe = ConnectionProbe()
        return await withTaskCancellationHandler(operation: {
            await withCheckedContinuation { continuation in
                probe.queue.async {
                    guard !probe.stopped else {
                        continuation.resume(returning: .cancelled)
                        return
                    }
                    probe.continuation = continuation
                    probe.start(node, timeout)
                }
            }
        }, onCancel: {
            probe.queue.async { probe.finish(.cancelled) }
        })
    }

    private func start(_ node: Upstream, _ timeout: TimeInterval) {
        guard let port = NWEndpoint.Port(rawValue: node.port) else {
            finish(.failed)
            return
        }
        let parameters: NWParameters = node.transport == .tls ? .tls : .tcp
        let link = NWConnection(host: NWEndpoint.Host(node.host), port: port, using: parameters)
        connection = link
        let start = DispatchTime.now().uptimeNanoseconds
        link.stateUpdateHandler = { [self] state in
            switch state {
            case .ready:
                let elapsed = DispatchTime.now().uptimeNanoseconds - start
                self.finish(.ready(milliseconds: Double(elapsed) / 1_000_000))
            case .failed: self.finish(.failed)
            case .cancelled: self.finish(.cancelled)
            default: break // Waiting may recover within the deadline.
            }
        }
        queue.asyncAfter(deadline: .now() + timeout) { [weak self] in self?.finish(.timedOut) }
        link.start(queue: queue)
    }

    private func finish(_ result: ProbeResult) {
        guard !stopped else { return }
        stopped = true
        connection?.stateUpdateHandler = nil
        connection?.cancel()
        connection = nil
        continuation?.resume(returning: result)
        continuation = nil
    }
}
#endif
