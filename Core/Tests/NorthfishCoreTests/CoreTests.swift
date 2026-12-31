import XCTest
@testable import NorthfishCore

final class CoreTests: XCTestCase {
    func testSmart() throws {
        let r = try Router()
        XCTAssertEqual(r.count, 207)
        let samples: [String: Route] = [
            "CHATGPT.com.": .ai, "gemini.google.com": .ai, "www.google.com": .main,
            "r1.googlevideo.com": .video, "raw.githubusercontent.com": .github,
            "api.push.apple.com": .push, "mesu.apple.com": .direct, "a.cn": .direct,
            "1.1.1.1": .main, "100.127.255.255": .direct, "127.0.0.1": .direct,
            "::1": .direct, "fe80::a": .direct, "fd00::1": .direct
        ]
        for (host, expected) in samples { XCTAssertEqual(try r.match(host), expected, host) }
        for host in ["evilchatgpt.com", "100.128.0.0", "2001:db8::1", "unknown.example"] {
            XCTAssertNil(try r.match(host))
            XCTAssertEqual(try r.match(host, country: "cn"), .direct)
            XCTAssertEqual(try r.match(host, country: "US"), .main)
        }
        for host in ["a..cn", ".", "https://chatgpt.com", "bad host", "1.1.1.1\0.cn"] {
            XCTAssertThrowsError(try r.match(host))
        }
    }

    func testOrderAndInvalidInput() throws {
        let end = "\nGEOIP,CN,DIRECT\nFINAL,NF-Main"
        let r = try Router(source: "DOMAIN-KEYWORD,abc,NF-AI\nDOMAIN,abc.test,DIRECT" + end)
        XCTAssertEqual(try r.match("abc.test"), .ai)
        XCTAssertThrowsError(try Router(source: "DOMAIN,test,BAD" + end))
        XCTAssertThrowsError(try Router(source: "IP-CIDR,1.2.3.4/33,DIRECT,no-resolve" + end))
    }

    func testFailClosed() {
        var s = NodeSelector(nodes: ["DIRECT", "REJECT", ""])
        XCTAssertEqual(s.choose(.ai), .reject)
        XCTAssertEqual(s.choose(nil), .needsGeoIP)
        XCTAssertEqual(s.choose(.direct), .direct)
    }

    func testStickinessAndCooldown() {
        var s = NodeSelector(nodes: ["A", "B"])
        XCTAssertEqual(s.choose(.ai, now: 0), .upstream("A"))
        s.report("B", for: .ai, latencyMS: 10, now: 1)
        XCTAssertEqual(s.choose(.ai, now: 2), .upstream("A"))
        s.report("A", for: .ai, latencyMS: nil, now: 3)
        XCTAssertEqual(s.choose(.ai, now: 4), .upstream("B"))
        XCTAssertEqual(s.choose(.video, pinned: "A", now: 5), .reject)
        s.report("B", for: .video, latencyMS: nil, now: 6)
        XCTAssertEqual(s.choose(.ai, now: 7), .reject)
        XCTAssertEqual(s.choose(.video, now: 33), .upstream("A"))
    }

    func testHysteresis() {
        var s = NodeSelector(nodes: ["A", "B"])
        s.report("A", for: .video, latencyMS: 100)
        XCTAssertEqual(s.choose(.video), .upstream("A"))
        s.report("B", for: .video, latencyMS: 60)
        XCTAssertEqual(s.choose(.video), .upstream("A"))
        s.report("A", for: .video, latencyMS: 500)
        XCTAssertEqual(s.choose(.video), .upstream("B"))
        XCTAssertEqual(s.choose(.github), .upstream("A"))
    }
}
