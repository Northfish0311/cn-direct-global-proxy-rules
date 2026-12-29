"""Generate a standalone Surge profile from the published Privacy 201 rules."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "Northfish-Privacy-201.conf"
OUTPUT = ROOT / "Northfish-Surge-201.conf"
HEADER = """# Northfish Surge 201 | Local template. No nodes or credentials included.
# Add trusted proxies to [Proxy], then change Northfish from REJECT
# to NorthfishSmart or select a single proxy. Use Rule mode.
[General]
encrypted-dns-server = https://1.1.1.1/dns-query
encrypted-dns-follow-outbound-mode = true
udp-policy-not-supported-behaviour = REJECT

[Proxy]
# Add your proxies in a private copy. Never publish credentials.

[Proxy Group]
Northfish = select, REJECT, NorthfishSmart, include-all-proxies=true
NorthfishSmart = smart, include-all-proxies=true

[Rule]
"""


def generate():
    rules = []
    hosts = []
    for raw in SOURCE.read_text(encoding="utf-8").split("[Rule]", 1)[1].splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split(",")
        kind = parts[0]
        if kind not in {"DOMAIN", "DOMAIN-SUFFIX", "DOMAIN-KEYWORD",
                        "IP-CIDR", "IP-CIDR6", "GEOIP", "FINAL"}:
            raise ValueError(f"Unsupported rule: {line}")
        index = 1 if kind == "FINAL" else 2
        if parts[index] == "PROXY":
            parts[index] = "Northfish"
        elif parts[index] != "DIRECT":
            raise ValueError(f"Unknown policy: {line}")
        elif kind in {"DOMAIN", "DOMAIN-SUFFIX"}:
            hosts.append(f"{parts[1]} = server:system")
            if kind == "DOMAIN-SUFFIX":
                hosts.append(f"*.{parts[1]} = server:system")
        rules.append(",".join(parts))
    if len(rules) != 201 or rules[-2:] != ["GEOIP,CN,DIRECT", "FINAL,Northfish"]:
        raise ValueError("Unexpected Privacy 201 rule count or fallback")
    if "IP-CIDR,1.1.1.1/32,Northfish,no-resolve" not in rules:
        raise ValueError("Missing route for the Surge DoH server")
    return HEADER + "\n".join(rules) + "\n\n[Host]\n" + "\n".join(hosts) + "\n"


def current():
    return OUTPUT.is_file() and OUTPUT.read_text(encoding="utf-8") == generate()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    if parser.parse_args().check:
        if not current():
            raise SystemExit("Run python scripts/build_surge.py to refresh the Surge profile")
    else:
        OUTPUT.write_bytes(generate().encode("utf-8"))
    print(f"{OUTPUT.name}: OK")
