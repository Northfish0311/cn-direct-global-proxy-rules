"""Generate independent Smart profiles from the checked 201 artifacts."""
import argparse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVICES = {
    "NF-AI": """openai.com chatgpt.com oaistatsig.com cdn.openaimerge.com
        anthropic.com claude.ai huggingface.co perplexity.ai midjourney.com
        oaistatic.com oaiusercontent.com claude.com claudeusercontent.com
        githubcopilot.com gemini.google.com generativelanguage.googleapis.com""",
    "NF-Video": """googlevideo.com youtube.com www.youtube-nocookie.com
        youtu.be ytimg.com netflix.com nflxvideo.net twitch.tv disneyplus.com
        vimeo.com dailymotion.com""",
    "NF-GitHub": "github.com githubusercontent.com githubassets.com github-cloud.s3.amazonaws.com github.io",
    "NF-Push": "push.apple.com",
}
TARGET = {host: group for group, hosts in SERVICES.items() for host in hosts.split()}
EXTRA = ["claude.com", "claudeusercontent.com", "githubcopilot.com", "gemini.google.com",
         "generativelanguage.googleapis.com", "push.apple.com"]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def routes():
    result = []
    for raw in read("Northfish-Stash-201-Rules.yaml").splitlines():
        if not raw.startswith("  - "):
            continue
        fields = raw[4:].split(",")
        if fields[:2] == ["DOMAIN-KEYWORD", "google"]:
            result.extend(f"DOMAIN-SUFFIX,{host},{TARGET[host]}" for host in EXTRA)
        index = 1 if fields[0] == "MATCH" else 2
        if fields[index] == "PROXY":
            fields[index] = TARGET.get(fields[1], "NF-Main")
        result.append(",".join(fields))
    if len(result) != 201 + len(EXTRA) or result[-1] != "MATCH,NF-Main":
        raise ValueError("Unexpected 201 input")
    return result


def stash(override):
    ext = ".stoverride" if override else ".yaml"
    base = read("Northfish-Stash-201" + ext).split("proxy-groups:", 1)[0]
    base = base.replace("Northfish Stash 201", "Northfish Smart").replace("Northfish201", "NF-Main")
    groups = "proxy-groups:\n  - name: NF-Auto\n    type: smart\n    include-all: true\n"
    for name in ["NF-Main", *SERVICES]:
        first = "REJECT" if name == "NF-Main" else "NF-Main"
        groups += (f"  - name: {name}\n    type: select\n    include-all: true\n"
                   f"    proxies:\n      - {first}\n      - NF-Auto\n")
    header = "rules: #!replace\n" if override else "rules:\n"
    return base + groups + header + "".join(f"  - {r}\n" for r in routes())


def conf(surge):
    if surge:
        original = read("Northfish-Surge-201.conf")
        general = original[original.index("[General]"):original.index("[Proxy Group]")]
        tail = "\n[Host]" + original.split("[Host]", 1)[1]
        groups = ["NF-Auto = smart, include-all-proxies=true",
                  "NF-Main = select, REJECT, NF-Auto, include-all-proxies=true"]
        groups.extend(f"{name} = select, NF-Main, NF-Auto, include-all-proxies=true"
                      for name in SERVICES)
    else:
        general = read("Northfish-Privacy-201.conf").split("[Rule]", 1)[0]
        tail = ""
        probe = "url=https://www.gstatic.com/generate_204,interval=600,timeout=5"
        nodes = "policy-regex-filter=.+"
        groups = [f"NF-Auto = url-test,{probe},tolerance=80,{nodes}",
                  f"NF-Fallback = fallback,{probe},{nodes}",
                  "NF-Main = select,PROXY,NF-Auto,NF-Fallback,select=0"]
        groups.extend(f"{name} = select,NF-Main,PROXY,NF-Auto,NF-Fallback,select=0,{nodes}"
                      for name in SERVICES)
    body = "\n".join(r.replace("MATCH,", "FINAL,") for r in routes())
    return ("# Northfish Smart | See SMART.md before selecting NF-Auto.\n" + general
            + "[Proxy Group]\n" + "\n".join(groups) + "\n\n[Rule]\n" + body + "\n" + tail)


def generate():
    return {"Northfish-Shadowrocket-Smart.conf": conf(False),
            "Northfish-Surge-Smart.conf": conf(True),
            "Northfish-Stash-Smart.yaml": stash(False),
            "Northfish-Stash-Smart.stoverride": stash(True)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    check = parser.parse_args().check
    for name, content in generate().items():
        if check:
            if read(name) != content:
                raise SystemExit(f"Stale {name}, run python scripts/build_smart.py")
        else:
            (ROOT / name).write_text(content, encoding="utf-8", newline="\n")
