"""Build Stash 201 without touching the legacy 198 downloads."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Northfish-Privacy-201.conf"
BASE = "Northfish-Stash-201"
DNS = """dns:
  follow-rule: true
  default-nameserver:
    - system
  proxy-server-nameserver:
    - system
  nameserver:
    - https://1.1.1.1/dns-query
  nameserver-policy:
"""
GROUP = """proxy-groups:
  - name: Northfish201
    type: select
    include-all: true
    proxies:
      - REJECT
# Optional: uncomment the next six lines together after adding real nodes.
# Replace both names with actual local proxies. Never use an empty Smart group.
#      - NorthfishSmart
#  - name: NorthfishSmart
#    type: smart
#    proxies:
#      - "Node A"
#      - "Node B"
"""


def generate():
    rules, policy = [], {}
    for raw in SOURCE.read_text(encoding="utf-8").split("[Rule]", 1)[1].splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        fields = line.split(",")
        kind = fields[0]
        if kind not in {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD",
                        "IP-CIDR", "IP-CIDR6", "GEOIP", "FINAL"}:
            raise ValueError(line)
        if kind == "FINAL":
            fields[0] = "MATCH"
        target = fields[1 if kind == "FINAL" else 2]
        if target not in {"PROXY", "DIRECT"}:
            raise ValueError(line)
        if target == "DIRECT" and kind in {"DOMAIN", "DOMAIN-SUFFIX"}:
            key = ("+." if kind == "DOMAIN-SUFFIX" else "") + fields[1]
            if key in policy:
                raise ValueError(key)
            policy[key] = "system"
        rules.append(",".join(fields))
    if len(rules) != 201 or rules[-2:] != ["GEOIP,CN,DIRECT", "MATCH,PROXY"]:
        raise ValueError("Unexpected 201 fallback or length")
    if "IP-CIDR,1.1.1.1/32,PROXY,no-resolve" not in rules:
        raise ValueError("Missing DoH route")
    dns = DNS + "".join(f"    '{key}': {value}\n" for key, value in policy.items())
    snippet = "rules:\n" + "".join(f"  - {rule}\n" for rule in rules)
    routed = snippet.replace(",PROXY", ",Northfish201")
    return {
        BASE + "-Rules.yaml": "# Replace PROXY with your group name. Rules only.\n" + snippet,
        BASE + ".yaml": "# Stash 5.1+ | Add your own nodes and select one.\n"
        "mode: rule\nlog-level: warning\nproxies: []\n" + dns + GROUP + routed,
        BASE + ".stoverride": "name: Northfish Stash 201\n"
        "# Replaces DNS and rules while enabled. Select a node in Northfish201.\n"
        + dns.replace("dns:", "dns: #!replace", 1) + GROUP
        + routed.replace("rules:", "rules: #!replace", 1),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    for name, content in generate().items():
        path = ROOT / name
        if check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                raise SystemExit(f"Regenerate {name} with python scripts/build_stash_201.py")
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
