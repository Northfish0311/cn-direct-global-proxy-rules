import Foundation
#if canImport(Network)
import Network
#endif
import XCTest
@testable import NorthfishCore

private final class TestClock: @unchecked Sendable {
    private let lock = NSLock()
    private var value = 0.0
    func read() -> Double { lock.lock(); defer { lock.unlock() }; return value }
    func set(_ t: Double) { lock.lock(); value = t; lock.unlock() }
}

private actor Counter {
    var pending = 0, peak = 0, total = 0
    func enter() { pending += 1; total += 1; peak = max(peak, pending) }
    func leave() { pending -= 1 }
}

final class HealthTests: XCTestCase {
    private func node(_ id: String, _ port: UInt16 = 443, tls: Bool = false) -> Upstream {
        Upstream(id: id, host: "127.0.0.1", port: port, transport: tls ? .tls : .tcp)!
    }

    func testCooldownAndRecovery() async throws {
        let clock = TestClock()
        let m = try HealthMonitor(nodes: [node("A"), node("B")], timeout: 1,
            clock: { clock.read() }, probe: { n, _ in
                .ready(milliseconds: n.id == "A" ? 5 : 200)
            })
        let cold = await m.choose(.video)
        XCTAssertEqual(cold, .reject)
        try await m.refresh()
        let first = await m.choose(.video)
        XCTAssertEqual(first, .upstream("A"))
        await m.reportFailure("A")
        let backup = await m.choose(.video)
        let pin = await m.choose(.video, pinned: "A")
        XCTAssertEqual(backup, .upstream("B"))
        XCTAssertEqual(pin, .reject)
        clock.set(29)
        try await m.refresh()
        let stats = await m.snapshot()
        XCTAssertEqual(stats["A"]?.samples, 2)
        XCTAssertEqual(stats["A"]?.failureRate, 0.5)
        clock.set(30)
        let before = await m.choose(.video)
        XCTAssertEqual(before, .upstream("B"))
        try await m.refresh()
        let after = await m.choose(.video)
        XCTAssertEqual(after, .upstream("A"))
        clock.set(150)
        let expired = await m.choose(.video)
        XCTAssertEqual(expired, .reject)
        await m.resetNetwork()
        let cleared = await m.snapshot()
        XCTAssertTrue(cleared.isEmpty)
    }

    func testBatchAndJitter() async throws {
        let counter = Counter(), clock = TestClock()
        let nodes = (1...7).map { node(String($0)) }
        let m = try HealthMonitor(nodes: nodes, timeout: 1, clock: { clock.read() },
            probe: { _, _ in
                await counter.enter()
                try? await Task.sleep(nanoseconds: 10_000_000)
                await counter.leave()
                return .ready(milliseconds: 10 + clock.read())
            })
        try await m.refresh()
        clock.set(10)
        try await m.refresh()
        let peak = await counter.peak, total = await counter.total
        XCTAssertLessThanOrEqual(peak, 3)
        XCTAssertEqual(total, 14)
        let stats = await m.snapshot()
        XCTAssertEqual(stats["1"]?.jitterMS, 10)
    }

    func testLateSuccessDoesNotEraseFailure() async throws {
        let counter = Counter()
        let m = try HealthMonitor(nodes: [node("A")], timeout: 1, clock: { 0 },
            probe: { _, _ in
                await counter.enter()
                while await counter.pending == 1 { await Task.yield() }
                return .ready(milliseconds: 10)
            })
        let task = Task { try await m.refresh() }
        while await counter.total == 0 { await Task.yield() }
        await m.reportFailure("A")
        await counter.leave()
        try await task.value
        let chosen = await m.choose(.ai)
        XCTAssertEqual(chosen, .reject)
    }

    func testValidation() throws {
        XCTAssertNil(Upstream(id: "DIRECT", host: "localhost", port: 443))
        XCTAssertNil(Upstream(id: "A", host: "https://user@example.org", port: 443))
        XCTAssertThrowsError(try HealthMonitor(nodes: [node("A"), node("A")], timeout: 1,
                                               clock: { 0 }, probe: { _, _ in .failed }))
        XCTAssertThrowsError(try HealthMonitor(nodes: [], timeout: .nan,
                                               clock: { 0 }, probe: { _, _ in .failed }))
    }

    #if canImport(Network)
    func testRealLoopbackTCPAndStalledTLS() async throws {
        let params = NWParameters.tcp
        params.requiredLocalEndpoint = .hostPort(host: "127.0.0.1", port: .any)
        let listener = try NWListener(using: params)
        let queue = DispatchQueue(label: "test.loopback")
        var accepted = [NWConnection]()
        listener.newConnectionHandler = { link in
            accepted.append(link)
            link.start(queue: queue)
        }
        listener.start(queue: queue)
        defer {
            listener.cancel()
            queue.sync { accepted.forEach { $0.cancel() } }
        }
        for _ in 0..<250 {
            if listener.port != nil { break }
            try await Task.sleep(nanoseconds: 20_000_000)
        }
        let port = try XCTUnwrap(listener.port?.rawValue)
        let tcp = node("local", port), tls = node("silent", port, tls: true)
        let m = try HealthMonitor(nodes: [tls, tcp], timeout: 1)
        try await m.refresh()
        let stats = await m.snapshot()
        guard case .ready(let ms)? = stats["local"]?.last else { return XCTFail("No TCP connection") }
        XCTAssertGreaterThanOrEqual(ms, 0)
        XCTAssertEqual(stats["silent"]?.last, .timedOut)
        let chosen = await m.choose(.main)
        XCTAssertEqual(chosen, .upstream("local"))
        print("loopback TCP ms=\(ms), stalled TLS=timedOut, selected=local")
        let t = Task { await ConnectionProbe.measure(tls, timeout: 10) }
        try await Task.sleep(nanoseconds: 50_000_000)
        t.cancel()
        let cancelled = await t.value
        XCTAssertEqual(cancelled, .cancelled)
    }
    #endif
}
