#!/usr/bin/env python3
"""Explain which rule a domain (or IP) hits, in file order (first match wins).

    python scripts/explain.py baidu.com
    python scripts/explain.py discord.net
    python scripts/explain.py 1.1.1.1
    python scripts/explain.py github.com -f Stash.yaml

For a domain, IP-CIDR and GEOIP rules are skipped because they need a resolved
address; the output says so when nothing else matched (that path is where DNS
pollution can misroute a blocked domain, see fq-book).
"""
import argparse
import ipaddress
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_FILE = ROOT / "Shadowrocket.conf"
RULE_RE = re.compile(r"^(?:-\s*)?(DOMAIN(?:-SUFFIX|-KEYWORD)?|IP-CIDR6?|GEOIP|FINAL|MATCH),(.+)$")


def load(path):
    rules = []
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        match = RULE_RE.match(line)
        if not match:
            continue
        kind, rest = match.group(1), match.group(2)
        if kind == "MATCH":
            kind = "FINAL"
        parts = [part.strip() for part in rest.split(",")]
        rules.append({"line": number, "kind": kind, "parts": parts, "raw": line})
    return rules


def match_domain(host, rule):
    target = rule["parts"][0].lower() if rule["parts"] else ""
    if rule["kind"] == "DOMAIN":
        return host == target, f"完全等于 {target}"
    if rule["kind"] == "DOMAIN-SUFFIX":
        hit = host == target or host.endswith("." + target)
        return hit, f"以 .{target} 结尾" if hit else ""
    if rule["kind"] == "DOMAIN-KEYWORD":
        hit = target in host
        return hit, f"包含关键字 {target}" if hit else ""
    return False, ""


def match_ip(address, rule):
    if not rule["kind"].startswith("IP-CIDR"):
        return False, ""
    try:
        network = ipaddress.ip_network(rule["parts"][0], strict=False)
    except (ValueError, IndexError):
        return False, ""
    hit = address.version == network.version and address in network
    return hit, f"落在 {network}" if hit else ""


def explain(value, path):
    rules = load(path)
    print(f"文件: {path.name}（{len(rules)} 条规则，自上而下命中即停）")

    try:
        address = ipaddress.ip_address(value)
    except ValueError:
        address = None

    if address is not None:
        print(f"输入: {value}（按 IP 判定）")
        for rule in rules:
            hit, why = match_ip(address, rule)
            if hit:
                policy = rule["parts"][1] if len(rule["parts"]) > 1 else "?"
                print(f"  ✅ 命中 {rule['raw']}  （{path.name}:{rule['line']}，{why}）→ 出口: {policy}")
                return
            if rule["kind"] in ("GEOIP", "FINAL"):
                print(f"  ➡️  未命中任何网段规则，将由 {rule['raw']} 判定（{path.name}:{rule['line']}）")
                if rule["kind"] == "GEOIP":
                    print("     提示: GEOIP 需要 GeoIP 数据库，离线无法确认该 IP 的归属")
                return
        print("  ➡️  没有命中任何规则")
        return

    host = value.strip().lower().rstrip(".")
    print(f"输入: {host}（按域名判定）")
    skipped_geoip = False
    for rule in rules:
        if rule["kind"] in ("IP-CIDR", "IP-CIDR6"):
            continue
        if rule["kind"] == "GEOIP":
            skipped_geoip = True
            continue
        if rule["kind"] == "FINAL":
            print(f"  ➡️  没命中域名规则，落到 {rule['raw']}（{path.name}:{rule['line']}）")
            if skipped_geoip:
                print("     之后先按 GEOIP,CN 判定：解析到国内 IP → 直连，国外 IP → 代理。")
                print("     ⚠️ 如果这是被墙域名且 DNS 被污染到假国内 IP，会被误判直连（见 fq-book）；")
                print("        确认被墙的话，建议在 4/4b 段补一条 DOMAIN-SUFFIX 规则。")
            return
        hit, why = match_domain(host, rule)
        if hit:
            policy = rule["parts"][1] if len(rule["parts"]) > 1 else "?"
            print(f"  ✅ 命中 {rule['raw']}  （{path.name}:{rule['line']}，{why}）→ 出口: {policy}")
            return
    print("  ➡️ 没有命中任何规则")


def main():
    parser = argparse.ArgumentParser(
        description="显示域名或 IP 命中的分流规则"
    )
    parser.add_argument("values", nargs="*", help="要查询的域名或 IP")
    parser.add_argument(
        "-f",
        "--file",
        default=DEFAULT_FILE.name,
        help="规则文件（相对于仓库根目录；默认 Shadowrocket.conf）",
    )
    args = parser.parse_args()

    if not args.values:
        parser.print_help()
        return 2

    path = Path(args.file)
    if not path.is_absolute():
        path = ROOT / path
    if not path.is_file():
        print(f"错误：找不到规则文件 {path}", file=sys.stderr)
        return 2

    for value in args.values:
        explain(value, path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
