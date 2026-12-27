#!/usr/bin/env python3
"""Build the importable Stash profile from the canonical rule snippet."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "Stash.yaml"
OUTPUT = ROOT / "Stash-Import.yaml"
HEADER = """# Complete Stash profile generated from Stash.yaml rules.
# This template contains no proxy nodes or subscription URL.
mode: rule
log-level: warning
ipv6: true
dns:
  enable: true
  ipv6: true
  enhanced-mode: fake-ip
  follow-rule: true
  default-nameserver:
    - 223.5.5.5
    - 119.29.29.29
  nameserver:
    - https://1.1.1.1/dns-query
  proxy-server-nameserver:
    - 223.5.5.5
    - 119.29.29.29
  # Keep the original resolvers for explicitly direct domains only.
  nameserver-policy:
"""
GROUPS = """\
proxies: []
proxy-groups:
  - name: PROXY
    type: select
    proxies:
      - REJECT

"""


def direct_dns_rules(rules: str) -> str:
    """Mirror DIRECT exact/suffix rules, without widening exact host exceptions."""
    lines = []
    for raw in rules.splitlines():
        line = raw.strip()
        if not line.startswith(("- DOMAIN,", "- DOMAIN-SUFFIX,")):
            continue
        kind, host, policy = (s.strip() for s in line[2:].split(","))
        if policy == "DIRECT":
            key = "+." + host if kind == "DOMAIN-SUFFIX" else host
            lines.append(f"    '{key}': [https://doh.pub/dns-query, https://dns.alidns.com/dns-query]")
    return "".join(line + "\n" for line in lines)


def generate() -> str:
    source = SOURCE.read_text(encoding="utf-8")
    _, separator, rules = source.partition("rules:\n")
    if not separator:
        raise ValueError(f"{SOURCE.name} has no rules: section")
    return HEADER + direct_dns_rules(rules) + GROUPS + "rules:\n" + rules.rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="fail if the committed profile is not up to date",
    )
    args = parser.parse_args()
    content = generate()

    if args.check:
        if not OUTPUT.is_file() or OUTPUT.read_text(encoding="utf-8") != content:
            print(f"{OUTPUT.name} is out of date; run python3 scripts/build_stash_profile.py")
            return 1
        print(f"{OUTPUT.name} is up to date")
        return 0

    OUTPUT.write_text(content, encoding="utf-8")
    print(f"Generated {OUTPUT.name}")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as error:
        print(error, file=sys.stderr)
        raise SystemExit(1) from error
