import Foundation
#if canImport(Darwin)
import Darwin
#else
import Glibc
#endif

public enum Route: String, Sendable {
    case direct = "DIRECT", main = "NF-Main", ai = "NF-AI", video = "NF-Video"
    case github = "NF-GitHub", push = "NF-Push"
}

public enum RoutingError: Error { case invalidRule(Int), missingRules, invalidHost }

private func addressBytes(_ host: String) -> [UInt8]? {
    for family in [AF_INET, AF_INET6] {
        var buf = [UInt8](repeating: 0, count: family == AF_INET ? 4 : 16)
        let ok = buf.withUnsafeMutableBytes { (ptr: UnsafeMutableRawBufferPointer) in
            inet_pton(family, host, ptr.baseAddress)
        }
        if ok == 1 { return buf }
    }
    return nil
}

private struct Network: Sendable {
    let prefix: [UInt8]
    let width: Int
    let route: Route

    func contains(_ ip: [UInt8]) -> Bool {
        guard ip.count == prefix.count else { return false }
        let n = width / 8, bits = width % 8
        guard ip.prefix(n).elementsEqual(prefix.prefix(n)) else { return false }
        return bits == 0 || (ip[n] >> (8 - bits)) == (prefix[n] >> (8 - bits))
    }
}

public struct Router: Sendable {
    private struct Hit: Sendable { let index: Int; let route: Route }
    private var exact = [String: Hit]()
    private var suffix = [String: Hit]()
    private var keywords = [(String, Hit)]()
    private var networks = [Network]()
    public private(set) var count = 0

    public init() throws {
        guard let url = Bundle.module.url(forResource: "Smart", withExtension: "rules")
        else { throw RoutingError.missingRules }
        try self.init(source: String(contentsOf: url, encoding: .utf8))
    }

    init(source: String) throws {
        let rows = source.split(whereSeparator: { $0.isNewline }).map(String.init)
        guard Array(rows.suffix(2)) == ["GEOIP,CN,DIRECT", "FINAL,NF-Main"]
        else { throw RoutingError.missingRules }
        count = rows.count
        for (i, row) in rows.dropLast(2).enumerated() {
            let fields = row.components(separatedBy: ",")
            let error = RoutingError.invalidRule(i + 1)
            guard fields.count >= 3, !fields[1].isEmpty, let route = Route(rawValue: fields[2])
            else { throw error }
            let key = fields[1].lowercased(), hit = Hit(index: i, route: route)
            if fields[0] == "IP-CIDR" || fields[0] == "IP-CIDR6" {
                let pair = key.components(separatedBy: "/")
                guard fields.count == 4, fields[3] == "no-resolve", pair.count == 2,
                      let ip = addressBytes(pair[0]), ip.count == (fields[0] == "IP-CIDR" ? 4 : 16),
                      let width = Int(pair[1]), width >= 0, width <= ip.count * 8
                else { throw error }
                networks.append(Network(prefix: ip, width: width, route: route))
                continue
            }
            guard fields.count == 3 else { throw error }
            switch fields[0] {
            case "DOMAIN": if exact[key] == nil { exact[key] = hit }
            case "DOMAIN-SUFFIX": if suffix[key] == nil { suffix[key] = hit }
            case "DOMAIN-KEYWORD": keywords.append((key, hit))
            default: throw error
            }
        }
    }

    /// Accept ASCII names or literal IPs. nil means a trusted GeoIP result is required.
    public func match(_ input: String, country: String? = nil) throws -> Route? {
        guard !input.isEmpty, input.utf8.count <= 254,
              input.utf8.allSatisfy({ $0 > 0 && $0 < 128 }) else { throw RoutingError.invalidHost }
        var host = input.lowercased()
        if host.last == "." { host.removeLast() }
        if let ip = addressBytes(host) {
            if let n = networks.first(where: { $0.contains(ip) }) { return n.route }
        } else {
            let labels = host.split(separator: ".", omittingEmptySubsequences: false)
            guard host.utf8.count <= 253, labels.allSatisfy({ s in
                (1...63).contains(s.utf8.count) && s.first != "-" && s.last != "-" &&
                s.utf8.allSatisfy { (97...122).contains($0) || (48...57).contains($0) || $0 == 45 }
            }) else { throw RoutingError.invalidHost }
            var best = exact[host]
            for label in labels {
                if let h = suffix[String(host[label.startIndex...])], h.index < (best?.index ?? Int.max) {
                    best = h
                }
            }
            for (word, h) in keywords where h.index < (best?.index ?? Int.max) && host.contains(word) {
                best = h
            }
            if let h = best { return h.route }
        }
        guard let cc = country?.uppercased(), cc.utf8.count == 2,
              cc.utf8.allSatisfy({ (65...90).contains($0) }) else { return nil }
        return cc == "CN" ? .direct : .main
    }
}
