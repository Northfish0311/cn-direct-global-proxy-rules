import configparser
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from scripts import build_surge, check_rules, explain


class SurgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile = configparser.ConfigParser(allow_no_value=True, interpolation=None,
                                                 delimiters=("=",))
        cls.profile.optionxform = str
        cls.profile.read_string(build_surge.OUTPUT.read_text(encoding="utf-8"))
        cls.source = explain.load(build_surge.SOURCE)

    def test_parity(self):
        self.assertTrue(build_surge.current())
        expected = [r["raw"].replace(",PROXY", ",Northfish") for r in self.source]
        self.assertEqual(list(self.profile["Rule"]), expected)
        self.assertEqual(len(expected), 201)
        self.assertEqual(sum(",DIRECT" in r for r in expected), 112)

    def test_groups(self):
        self.assertEqual(self.profile.sections(), ["General", "Proxy", "Proxy Group", "Rule", "Host"])
        self.assertFalse(self.profile["Proxy"])
        self.assertEqual(dict(self.profile["Proxy Group"]), {
            "Northfish": "select, REJECT, NorthfishSmart, include-all-proxies=true",
            "NorthfishSmart": "smart, include-all-proxies=true",
        })

    def test_subscription_example_uses_one_source_without_direct_fallback(self):
        guide = (build_surge.ROOT / "SURGE.md").read_text(encoding="utf-8")
        example = guide.split("```ini\n", 1)[1].split("```", 1)[0]
        lines = [line for line in example.splitlines() if line.strip()]
        expected = [f"{name} = " + value.replace("include-all-proxies=true",
                                                "include-other-group=MyNodes")
                    for name, value in self.profile["Proxy Group"].items()]
        self.assertEqual(lines, expected)

    def test_dns(self):
        general = self.profile["General"]
        self.assertEqual(general["encrypted-dns-server"], "https://1.1.1.1/dns-query")
        self.assertTrue(general.getboolean("encrypted-dns-follow-outbound-mode"))
        self.assertEqual(general["udp-policy-not-supported-behaviour"], "REJECT")
        rules = list(self.profile["Rule"])
        self.assertLess(rules.index("IP-CIDR,1.1.1.1/32,Northfish,no-resolve"),
                        rules.index("GEOIP,CN,DIRECT"))
        hosts = self.profile["Host"]
        expected = {r["parts"][0] for r in self.source if r["kind"] in
                    ("DOMAIN", "DOMAIN-SUFFIX") and r["parts"][1] == "DIRECT"}
        expected.update("*." + r["parts"][0] for r in self.source
                        if r["kind"] == "DOMAIN-SUFFIX" and r["parts"][1] == "DIRECT")
        self.assertEqual(dict(hosts), dict.fromkeys(expected, "server:system"))
        self.assertNotIn("*.apple.com", hosts)
        self.assertIn("gs.apple.com", hosts)
        self.assertIn("*.cn", hosts)

    def test_dns_exceptions_and_early_resolution_regressions(self):
        source = build_surge.SOURCE.read_text(encoding="utf-8")
        cases = [
            ("[Rule]", "[Rule]\nDOMAIN,api.github.com,DIRECT", "策略冲突"),
            ("GEOIP,CN,DIRECT", "DOMAIN-SUFFIX,openaimerge.com,DIRECT\nGEOIP,CN,DIRECT", "策略冲突"),
            ("GEOIP,CN,DIRECT", "GEOIP,CN,DIRECT,no-resolve", "不加 no-resolve"),
            ("GEOIP,CN,DIRECT", "GEOIP,US,DIRECT\nGEOIP,CN,DIRECT", "倒数第二条"),
            ("10.0.0.0/8,DIRECT,no-resolve", "10.0.0.0/8,DIRECT", "缺少 no-resolve"),
            ("10.0.0.0/8,DIRECT,no-resolve", "0.0.0.0/0,DIRECT,no-resolve", "重叠"),
            ("fc00::/7,DIRECT,no-resolve", "::/0,DIRECT,no-resolve", "超出"),
            ("[Rule]", "[Rule]\nDOMAIN-KEYWORD,example,DIRECT", "同步 DNS"),
            ("[Rule]", "[Rule]\nDOMAIN-SUFFIX,example..org,PROXY", "域名不合法"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "mutated.conf"
            for before, after, reason in cases:
                with self.subTest(after=after):
                    self.assertIn(before, source)
                    path.write_text(source.replace(before, after, 1), encoding="utf-8")
                    problems = []
                    rules = check_rules.load(path, path.name, problems)
                    for check in (check_rules.check_syntax, check_rules.check_order, check_rules.check_sections,
                                  check_rules.check_policy_conflicts):
                        check(rules, path.name, problems)
                    self.assertTrue(any(reason in error for error in problems), problems)

    def test_surge_first_match(self):
        for host, expected in (("r1.googlevideo.com", "Northfish"),
                               ("api.github.com", "Northfish"), ("t.co", "Northfish"),
                               ("www.baidu.com", "DIRECT"), ("google.cn", "DIRECT"),
                               ("1.1.1.1", "Northfish"), ("unlisted.example", "出口待定")):
            with self.subTest(host=host), redirect_stdout(io.StringIO()) as out:
                explain.explain(host, build_surge.OUTPUT)
                self.assertIn("出口待定" if expected == "出口待定" else f"出口: {expected}", out.getvalue())
                if expected == "出口待定":
                    self.assertNotIn("FINAL,Northfish", out.getvalue())
