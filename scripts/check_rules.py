#!/usr/bin/env python3
"""Lint the split-routing rules in Shadowrocket.conf and Stash profiles.

Checks, in order:
  1. All rule files carry the same sequence (yaml MATCH == conf FINAL).
  2. No duplicate rules.
  3. No DOMAIN-SUFFIX / DOMAIN already covered by an earlier DOMAIN-SUFFIX.
  4. Ordering: FINAL/MATCH is last; every proxy domain and every CIDR comes
     before GEOIP,CN (DNS pollution would otherwise send blocked domains to a
     fake CN IP and match GEOIP,DIRECT).
  5. Syntax: known rule types, comma parts, policy, valid domain and CIDR.
  6. Section invariants: exactly one GEOIP,CN rule, one final fallback, and no
     conflicting DIRECT/PROXY suffix policies.

No third-party dependencies. Exit 0 = pass, 1 = problems found.
"""
import ipaddress
import re
import sys
from pathlib import Path

if __package__:
    from . import build_surge
else:
    import build_surge

ROOT = Path(__file__).resolve().parent.parent
CONF = ROOT / "Shadowrocket.conf"
YAML = ROOT / "Stash.yaml"

RULE_RE = re.compile(r"^(?:-\s*)?(DOMAIN(?:-SUFFIX|-KEYWORD)?|IP-CIDR6?|GEOIP|FINAL|MATCH),(.+)$")
LABEL_RE = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?")
# Explicit IP bypasses in this profile are limited to local and shared networks.
LOCAL_RANGES = tuple(map(ipaddress.ip_network, (
    "127.0.0.0/8", "10.0.0.0/8", "172.16.0.0/12", "192.168.0.0/16",
    "100.64.0.0/10", "169.254.0.0/16", "::1/128", "fe80::/10", "fc00::/7",
)))


def load(path, name, problems, *, yaml_profile=False):
    """Return the rule list of one file with line numbers and normalized kind."""
    rules = []
    in_rules = not yaml_profile
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("[") and line.endswith("]"):
            in_rules = line == "[Rule]"
            continue
        if line == "rules:":
            if yaml_profile:
                in_rules = True
            continue
        if not in_rules:
            continue
        match = RULE_RE.match(line)
        if not match:
            problems.append(f"{name}:{number} 无法识别的规则行: {line}")
            continue
        kind, rest = match.group(1), match.group(2)
        # Stash/Clash uses MATCH where Shadowrocket uses FINAL.
        if kind == "MATCH":
            kind = "FINAL"
        parts = [part.strip() for part in rest.split(",")]
        rules.append({"line": number, "kind": kind, "parts": parts, "raw": line})
    return rules


def policy_of(rule):
    """Policy is the last comma part; FINAL has only the policy itself."""
    if rule["kind"] == "FINAL":
        return rule["parts"][0] if rule["parts"] else ""
    return rule["parts"][1] if len(rule["parts"]) > 1 else ""


def target_of(rule):
    return rule["parts"][0] if rule["parts"] else ""


def check_syntax(rules, name, problems):
    for rule in rules:
        where = f"{name}:{rule['line']}"
        if rule["kind"] == "FINAL":
            valid_lengths = (1,)
        elif rule["kind"] in ("IP-CIDR", "IP-CIDR6", "GEOIP"):
            valid_lengths = (2, 3)
        else:
            valid_lengths = (2,)

        if len(rule["parts"]) not in valid_lengths:
            expected = " 或 ".join(map(str, valid_lengths))
            problems.append(
                f"{where} 字段数应为 {expected}: {rule['raw']}"
            )
            continue

        policy = policy_of(rule)
        if policy not in ("DIRECT", "PROXY"):
            problems.append(f"{where} 出口策略必须是 DIRECT 或 PROXY: {rule['raw']}")
        if len(rule["parts"]) == 3 and rule["parts"][2] != "no-resolve":
            problems.append(f"{where} 可选参数只能是 no-resolve: {rule['raw']}")

        if rule["kind"] in ("DOMAIN", "DOMAIN-SUFFIX"):
            host = target_of(rule)
            if len(host) > 253 or not all(LABEL_RE.fullmatch(x) for x in host.split(".")):
                problems.append(f"{where} 域名不合法: {host}")
        elif rule["kind"] == "DOMAIN-KEYWORD":
            if not re.fullmatch(r"[A-Za-z0-9.-]+", target_of(rule)):
                problems.append(f"{where} 关键字不合法: {target_of(rule)}")
            if policy == "DIRECT":
                problems.append(f"{where} 直连域名请使用 DOMAIN 或 DOMAIN-SUFFIX，以便同步 DNS 策略")
        elif rule["kind"].startswith("IP-CIDR"):
            try:
                network = ipaddress.ip_network(target_of(rule))
            except ValueError as error:
                problems.append(f"{where} CIDR 不合法: {target_of(rule)} ({error})")
            else:
                expected_version = 6 if rule["kind"] == "IP-CIDR6" else 4
                if network.version != expected_version:
                    problems.append(
                        f"{where} {rule['kind']} 必须使用 IPv{expected_version} 地址: "
                        f"{target_of(rule)}"
                    )
                if policy == "DIRECT" and not any(
                    network.version == local.version and network.subnet_of(local)
                    for local in LOCAL_RANGES
                ):
                    problems.append(f"{where} 直连网段超出本地或共享地址范围: {network}")
        elif rule["kind"] == "GEOIP" and not re.fullmatch(r"[A-Z]{2}", target_of(rule)):
            problems.append(f"{where} GEOIP 国家码不合法: {target_of(rule)}")


def check_duplicates(rules, name, problems):
    seen = {}
    for rule in rules:
        key = (rule["kind"], tuple(rule["parts"]))
        if key in seen:
            problems.append(f"{name}:{rule['line']} 与 {seen[key]} 重复: {rule['raw']}")
        else:
            seen[key] = f"{name}:{rule['line']}"


def check_redundancy(rules, name, problems):
    """A rule already covered by an earlier DOMAIN-SUFFIX adds nothing."""
    suffixes = []
    for rule in rules:
        target = target_of(rule).lower()
        if rule["kind"] == "DOMAIN-SUFFIX":
            for earlier in suffixes:
                if target == earlier or target.endswith("." + earlier):
                    problems.append(
                        f"{name}:{rule['line']} 冗余（已被更早的 DOMAIN-SUFFIX,{earlier} 覆盖）: {rule['raw']}"
                    )
                    break
            suffixes.append(target)
        elif rule["kind"] == "DOMAIN":
            for earlier in suffixes:
                if target == earlier or target.endswith("." + earlier):
                    problems.append(
                        f"{name}:{rule['line']} 冗余（已被更早的 DOMAIN-SUFFIX,{earlier} 覆盖）: {rule['raw']}"
                    )
                    break


def check_order(rules, name, problems):
    if not rules:
        problems.append(f"{name} 没有规则")
        return
    if rules[-1]["kind"] != "FINAL":
        problems.append(f"{name}:{rules[-1]['line']} 最后一条必须是 FINAL/MATCH")
    geoip_index = next((i for i, r in enumerate(rules) if r["kind"] == "GEOIP"), None)
    for index, rule in enumerate(rules):
        where = f"{name}:{rule['line']}"
        if rule["kind"] == "FINAL" and index != len(rules) - 1:
            problems.append(f"{where} FINAL/MATCH 出现在中间: {rule['raw']}")
        if geoip_index is None:
            continue
        if index > geoip_index and rule["kind"].startswith("DOMAIN") and policy_of(rule) == "PROXY":
            problems.append(f"{where} 代理域名排在 GEOIP 之后（DNS 污染会误判直连）: {rule['raw']}")
        if index > geoip_index and rule["kind"].startswith("IP-CIDR"):
            problems.append(f"{where} 网段排在 GEOIP 之后（局域网会漏判）: {rule['raw']}")
        if rule["kind"].startswith("IP-CIDR") and rule["parts"][2:] != ["no-resolve"]:
            problems.append(f"{where} 网段规则缺少 no-resolve，可能提前发起 DNS 查询")


def check_sections(rules, name, problems):
    """Only the penultimate rule may require a country lookup."""
    geoip = [i for i, rule in enumerate(rules) if rule["kind"] == "GEOIP"]
    finals = [rule for rule in rules if rule["kind"] == "FINAL"]

    if len(rules) < 2 or geoip != [len(rules) - 2] or rules[-2]["parts"] != ["CN", "DIRECT"]:
        problems.append(f"{name} 仅允许在倒数第二条使用 GEOIP,CN,DIRECT，不加 no-resolve")
    if len(finals) != 1:
        problems.append(f"{name} 必须且只能有一条 FINAL/MATCH")
    elif policy_of(finals[0]) != "PROXY":
        problems.append(
            f"{name}:{finals[0]['line']} 兜底策略必须是 PROXY"
        )


def covers_domain(rule, host):
    target = target_of(rule).lower()
    if rule["kind"] == "DOMAIN-KEYWORD":
        return target in host
    return host == target or (
        rule["kind"] == "DOMAIN-SUFFIX" and host.endswith("." + target)
    )


def check_policy_conflicts(rules, name, problems):
    """DIRECT DNS exceptions can overlap explicit proxy names in either order."""
    direct = [r for r in rules if r["kind"].startswith("DOMAIN") and policy_of(r) == "DIRECT"]
    networks = []
    for rule in rules:
        kind = rule["kind"]
        if kind.startswith("IP-CIDR"):
            try:
                network = ipaddress.ip_network(target_of(rule))
            except ValueError:
                continue  # Reported by check_syntax.
            for earlier, other in networks:
                if (network.version == other.version and network.overlaps(other)
                        and policy_of(rule) != policy_of(earlier)):
                    problems.append(f"{name}:{rule['line']} 与第 {earlier['line']} 行网段重叠且策略相反")
            networks.append((rule, network))
            continue
        if not kind.startswith("DOMAIN") or policy_of(rule) != "PROXY":
            continue
        target = target_of(rule).lower()
        for bypass in direct:
            host = target_of(bypass).lower()
            # A keyword isn't a hostname. Test it against the DIRECT name only,
            # preserving the deliberate .cn exception for e.g. google.cn.
            if kind != "DOMAIN-KEYWORD" and covers_domain(bypass, target):
                overlap = target
            elif bypass["kind"] != "DOMAIN-KEYWORD" and covers_domain(rule, host):
                overlap = host
            else:
                continue
            reason = "先命中直连" if bypass["line"] < rule["line"] else "命中直连 DNS 例外"
            problems.append(
                f"{name}:{rule['line']} 与第 {bypass['line']} 行策略冲突，{overlap} {reason}"
            )


def sequence(rules):
    return [(rule["kind"], tuple(rule["parts"])) for rule in rules]


def load_downloads(classic, problems):
    """Validate named Shadowrocket downloads separately from the Stash pair."""
    direct = sequence([r for r in classic if policy_of(r) == "DIRECT"])
    profiles = (
        ("Northfish-Legacy-195.conf", 195, ROOT / "archive/Northfish-Legacy-195.conf"),
        ("Northfish-Classic-198.conf", 198, CONF),
        ("Northfish-Privacy-201.conf", 201, None),
    )
    for name, count, source in profiles:
        path = ROOT / name
        if not path.is_file():
            problems.append(f"缺少下载文件 {name}")
            continue
        if source and path.read_text(encoding="utf-8") != source.read_text(encoding="utf-8"):
            problems.append(f"{name} 与原版 {source.relative_to(ROOT)} 不一致")
        rules = load(path, name, problems)
        if len(rules) != count:
            problems.append(f"{name} 应有 {count} 条规则，实际 {len(rules)} 条")
        if sequence([r for r in rules if policy_of(r) == "DIRECT"]) != direct:
            problems.append(f"{name} 直连规则与经典版不同")
        if not rules or rules[-1]["kind"] != "FINAL" or policy_of(rules[-1]) != "PROXY":
            problems.append(f"{name} 最后一条必须是 FINAL,PROXY")
        print(f"{name}: {len(rules)} 条规则")
        yield rules, name


def main():
    problems = []
    if not build_surge.current():
        problems.append("Surge 配置与 201 不同步，请运行 python scripts/build_surge.py")
    conf = load(CONF, "Shadowrocket.conf", problems)
    yaml = load(YAML, "Stash.yaml", problems)
    stash_profile = load(
        ROOT / "Stash-Import.yaml",
        "Stash-Import.yaml",
        problems,
        yaml_profile=True,
    )
    print(f"Shadowrocket.conf: {len(conf)} 条规则")
    print(f"Stash.yaml:        {len(yaml)} 条规则")
    print(f"Stash-Import.yaml: {len(stash_profile)} 条规则")

    reference = sequence(conf)
    for rules, name in (
        (yaml, "Stash.yaml"),
        (stash_profile, "Stash-Import.yaml"),
    ):
        if sequence(rules) != reference:
            problems.append(f"{name} 与 Shadowrocket.conf 的规则序列不一致")
            actual = sequence(rules)
            for i, (expected, found) in enumerate(zip(reference, actual)):
                if expected != found:
                    problems.append(
                        f"  首个差异在第 {i + 1} 条: "
                        f"conf={expected} {name}={found}"
                    )
                    break
            if len(reference) != len(actual):
                problems.append(
                    f"  条数不同: conf={len(reference)} {name}={len(actual)}"
                )
    if not any("规则序列不一致" in problem for problem in problems):
        print("三份文件规则序列: 一致")

    for rules, name in (
        (conf, "Shadowrocket.conf"),
        (yaml, "Stash.yaml"),
        (stash_profile, "Stash-Import.yaml"),
        *load_downloads(conf, problems),
    ):
        check_syntax(rules, name, problems)
        check_duplicates(rules, name, problems)
        check_redundancy(rules, name, problems)
        check_order(rules, name, problems)
        check_sections(rules, name, problems)
        check_policy_conflicts(rules, name, problems)

    if problems:
        print(f"\n发现 {len(problems)} 个问题:")
        for problem in problems:
            print(f"  ❌ {problem}")
        return 1
    print("\n✅ 语法、重复、冗余、顺序检查全部通过")
    return 0


if __name__ == "__main__":
    sys.exit(main())
