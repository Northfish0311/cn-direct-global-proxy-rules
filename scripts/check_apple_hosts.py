#!/usr/bin/env python3
"""Check that the Apple update hosts in Shadowrocket.conf still appear on
Apple's public network-hosts page.

Exit codes:
  0  all hosts still listed (or only informational differences)
  1  one or more hosts no longer appear on the page -> needs review
  2  could not fetch / parse the page
"""

from __future__ import annotations

import re
import sys
import urllib.request
from pathlib import Path

PAGE = "https://support.apple.com/zh-cn/101555"
CONF = Path(__file__).resolve().parent.parent / "Shadowrocket.conf"
REPORT = Path(__file__).resolve().parent.parent / "apple-hosts-report.md"
UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)
HOST_RE = re.compile(
    r"\b([a-z0-9][a-z0-9-]*(?:\.[a-z0-9-]+)*\.(?:apple\.com|cdn-apple\.com))\b",
    re.IGNORECASE,
)


def fetch_page() -> str:
    req = urllib.request.Request(
        PAGE,
        headers={"User-Agent": UA, "Accept-Language": "zh-CN,zh;q=0.9"},
    )
    with urllib.request.urlopen(req, timeout=45) as resp:
        charset = resp.headers.get_content_charset() or "utf-8"
        return resp.read().decode(charset, "replace")


def page_hosts(html: str) -> set[str]:
    text = re.sub(r"<script.*?</script>", " ", html, flags=re.S | re.I)
    text = re.sub(r"<style.*?</style>", " ", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    return {h.lower().strip(".") for h in HOST_RE.findall(text)}


def conf_hosts() -> list[str]:
    """Hosts in the Apple section only (between the section 1 and 2 markers)."""
    hosts: list[str] = []
    in_apple = False
    for line in CONF.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("# ---------- 1. Apple"):
            in_apple = True
            continue
        if stripped.startswith("# ---------- 2."):
            break
        if not in_apple or not stripped.startswith("DOMAIN,"):
            continue
        parts = [p.strip() for p in stripped.split(",")]
        if len(parts) >= 3 and parts[2] == "DIRECT":
            hosts.append(parts[1].lower())
    return hosts


def main() -> int:
    try:
        html = fetch_page()
    except Exception as exc:  # noqa: BLE001
        REPORT.write_text(f"# Apple 主机清单检查失败\n\n抓取页面失败：`{exc}`\n", encoding="utf-8")
        print(f"fetch failed: {exc}", file=sys.stderr)
        return 2

    found = page_hosts(html)
    if len(found) < 10:
        REPORT.write_text(
            "# Apple 主机清单检查失败\n\n"
            f"页面解析只得到 {len(found)} 个主机名，页面结构可能已改版。\n",
            encoding="utf-8",
        )
        print(f"parse suspicious: only {len(found)} hosts", file=sys.stderr)
        return 2

    configured = conf_hosts()
    missing = [h for h in configured if h not in found]
    extra = sorted(h for h in found if h not in configured)

    lines = [
        "# Apple 更新主机清单检查",
        "",
        f"- 页面主机数：{len(found)}",
        f"- 配置主机数：{len(configured)}",
        f"- 配置里有、页面没有：{len(missing)}",
        f"- 页面有、配置没有：{len(extra)}",
        "",
    ]
    if missing:
        lines += ["## 需要复核（配置里有，页面已不见）", ""]
        lines += [f"- `{h}`" for h in missing]
        lines.append("")
    if extra:
        lines += ["## 仅供参考（页面出现、未加入配置）", ""]
        lines += [f"- `{h}`" for h in extra[:30]]
        if len(extra) > 30:
            lines.append(f"- …… 其余 {len(extra) - 30} 个省略")
        lines.append("")

    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))

    return 1 if missing else 0


if __name__ == "__main__":
    raise SystemExit(main())
