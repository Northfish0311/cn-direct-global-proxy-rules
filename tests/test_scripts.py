import configparser
import io
import ipaddress
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

from scripts import build_stash_profile, check_rules, explain


class CheckRulesTests(unittest.TestCase):
    def test_repository_rules_pass(self):
        with redirect_stdout(io.StringIO()):
            result = check_rules.main()
        self.assertEqual(result, 0)

    def test_privacy_201_downloads_are_identical(self):
        named = check_rules.CONF.with_name("Northfish-Privacy-201.conf")
        self.assertEqual(named.read_bytes(), check_rules.CONF.read_bytes())
        self.assertEqual(len(explain.load(named)), 201)

    def test_stash_import_profile_is_generated_from_rules(self):
        content = build_stash_profile.generate()
        self.assertEqual(content, build_stash_profile.OUTPUT.read_text(encoding="utf-8"))
        self.assertIn("  follow-rule: true\n", content)
        self.assertIn("  nameserver:\n    - https://1.1.1.1/dns-query\n  proxy-server-nameserver:", content)
        self.assertIn("      - REJECT\n", content)

    def test_shadowrocket_config_has_encrypted_dns_and_rejects_unsupported_udp(self):
        content = check_rules.CONF.read_text(encoding="utf-8")
        parser = configparser.ConfigParser(interpolation=None)
        parser.read_string(content.split("[Rule]", 1)[0])
        general = parser["General"]
        self.assertEqual(general["dns-server"], "https://dns.google/dns-query#proxy")
        self.assertEqual(general["fallback-dns-server"], "https://cloudflare-dns.com/dns-query#proxy")
        self.assertTrue(general.getboolean("dns-direct-system"))
        self.assertIs(general.getboolean("always-ip-address"), False)
        self.assertEqual(general["udp-policy-not-supported-behaviour"], "REJECT")
        self.assertTrue({"8.8.8.8:53", "8.8.4.4:53", "1.1.1.1:53",
                         "1.0.0.1:53", "9.9.9.9:53"} <= set(general["hijack-dns"].split(",")))

    def test_shadowrocket_documented_dns_matches_profile(self):
        general = check_rules.CONF.read_text(encoding="utf-8").split("[Rule]", 1)[0].strip()
        readme = (check_rules.CONF.parent / "README.md").read_text(encoding="utf-8")
        self.assertIn("```ini\n" + general + "\n```", readme)

    def test_optional_video_group_replaces_only_first_matching_proxy_rules(self):
        guide = (check_rules.CONF.parent / "docs/node-fallback.md").read_text(encoding="utf-8")
        examples = [line for line in guide.splitlines() if line.startswith(("DOMAIN-SUFFIX,", "DOMAIN,"))]
        self.assertEqual(len(set(examples)), 5)
        for path in (check_rules.CONF, check_rules.YAML, build_stash_profile.OUTPUT):
            rules = explain.load(path)
            for example in examples:
                kind, host, group = example.split(",")
                self.assertEqual(group, "VideoBackup")
                with self.subTest(file=path.name, host=host):
                    probe = host if kind == "DOMAIN" else "www." + host
                    first = next(r for r in rules if explain.match_domain(probe, r)[0])
                    self.assertEqual((first["kind"], first["parts"]), (kind, [host, "PROXY"]))

    def test_dns_exceptions_match_only_explicit_direct_domains(self):
        rules = explain.load(check_rules.YAML)
        expected = {("+." if r["kind"] == "DOMAIN-SUFFIX" else "") + r["parts"][0]
                    for r in rules if r["kind"] in ("DOMAIN", "DOMAIN-SUFFIX")
                    and r["parts"][1] == "DIRECT"}
        block = build_stash_profile.generate().split("  nameserver-policy:\n")[1].split("proxies:")[0]
        actual = [line.split("'")[1] for line in block.splitlines()]
        self.assertCountEqual(actual, expected)
        self.assertIn("gs.apple.com", actual)
        self.assertNotIn("+.apple.com", actual)
        self.assertIn("+.cn", actual)

    def test_proxy_endpoints_and_direct_exceptions_win_before_geoip(self):
        cases = {
            "api.openai.com": "PROXY", "ws.chatgpt.com": "PROXY",
            "files.oaiusercontent.com": "PROXY", "a.oaistatsig.com": "PROXY",
            "cdn.openaimerge.com": "PROXY", "github.com": "PROXY",
            "www.youtube-nocookie.com": "PROXY", "r1.googlevideo.com": "PROXY",
            "github-cloud.s3.amazonaws.com": "PROXY", "cloudflare-dns.com": "PROXY",
            "www.google.com": "PROXY", "fonts.googleapis.com": "PROXY",
            "lh3.googleusercontent.com": "PROXY",
            "dns.google": "PROXY", "google.cn": "DIRECT",
            "gs.apple.com": "DIRECT", "www.baidu.com": "DIRECT",
        }
        for path in (check_rules.CONF, check_rules.YAML, build_stash_profile.OUTPUT):
            rules = explain.load(path)
            early = rules[:next(i for i, r in enumerate(rules) if r["kind"] == "GEOIP")]
            for host, policy in cases.items():
                with self.subTest(file=path.name, host=host):
                    first = next((r for r in early if explain.match_domain(host, r)[0]), None)
                    self.assertIsNotNone(first)
                    self.assertEqual(check_rules.policy_of(first), policy)
            ip = ipaddress.ip_address("1.1.1.1")
            first = next((r for r in early if explain.match_ip(ip, r)[0]), None)
            self.assertIsNotNone(first)
            self.assertEqual(first["parts"], ["1.1.1.1/32", "PROXY", "no-resolve"])

    def test_shared_hosts_are_exact_matches_only(self):
        rules = explain.load(check_rules.CONF)
        hosts = ("www.youtube-nocookie.com", "github-cloud.s3.amazonaws.com", "cloudflare-dns.com")
        for host in hosts:
            with self.subTest(host=host):
                first = next((r for r in rules if explain.match_domain(host, r)[0]), None)
                self.assertIsNotNone(first)
                self.assertEqual((first["kind"], first["parts"]), ("DOMAIN", [host, "PROXY"]))
        for host in ("other.s3.amazonaws.com", "other.youtube-nocookie.com", "other.cloudflare-dns.com"):
            self.assertFalse(any(explain.match_domain(host, r)[0] for r in rules), host)

    def test_privacy_regressions_fail_lint(self):
        cases = [
            ("FINAL,PROXY", "FINAL,DIRECT", check_rules.check_sections, "兜底策略"),
            ("IP-CIDR,10.0.0.0/8,DIRECT,no-resolve", "IP-CIDR,10.0.0.0/8,DIRECT",
             check_rules.check_order, "缺少 no-resolve"),
            ("[Rule]", "[Rule]\nDOMAIN-KEYWORD,openai,DIRECT",
             check_rules.check_policy_conflicts, "先命中"),
            ("GEOIP,CN,DIRECT", "GEOIP,CN,DIRECT,no-resolve",
             check_rules.check_sections, "不加 no-resolve"),
            ("GEOIP,CN,DIRECT", "DOMAIN-SUFFIX,openaimerge.com,DIRECT\nGEOIP,CN,DIRECT",
             check_rules.check_policy_conflicts, "直连 DNS 例外"),
        ]
        original = check_rules.CONF.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "broken.conf"
            for before, after, check, expected in cases:
                with self.subTest(regression=after):
                    path.write_text(original.replace(before, after), encoding="utf-8")
                    problems = []
                    check(check_rules.load(path, path.name, problems), path.name, problems)
                    self.assertTrue(any(expected in p for p in problems), problems)

    def test_direct_rules_cannot_silently_expand(self):
        # Exercise the linter on changed input, including a split DNS endpoint.
        changes = [
            ("DOMAIN,api.github.com,DIRECT", "先命中"),
            ("DOMAIN-SUFFIX,assets.github.com,DIRECT", "先命中"),
            ("DOMAIN,fonts.googleapis.com,DIRECT", "先命中"),
            ("IP-CIDR,1.1.0.0/16,DIRECT,no-resolve", "重叠"),
            ("IP-CIDR,0.0.0.0/0,DIRECT,no-resolve", "重叠"),
            ("IP-CIDR6,::/0,DIRECT,no-resolve", "超出"),
            ("GEOIP,US,DIRECT", "GEOIP"),
            ("DOMAIN-SUFFIX,github..com,PROXY", "域名不合法"),
        ]
        original = check_rules.CONF.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "changed.conf"
            for new_rule, message in changes:
                with self.subTest(new_rule=new_rule):
                    changed = original.replace("[Rule]\n", f"[Rule]\n{new_rule}\n", 1)
                    path.write_text(changed, encoding="utf-8")
                    problems = []
                    rules = check_rules.load(path, path.name, problems)
                    for check in (check_rules.check_syntax, check_rules.check_sections,
                                  check_rules.check_policy_conflicts):
                        check(rules, path.name, problems)
                    self.assertTrue(any(message in p for p in problems), problems)

    def test_section_check_requires_one_cn_and_final(self):
        rules = [
            {"line": 1, "kind": "GEOIP", "parts": ["CN", "DIRECT"], "raw": "GEOIP,CN,DIRECT"},
            {"line": 2, "kind": "FINAL", "parts": ["PROXY"], "raw": "FINAL,PROXY"},
        ]
        problems = []
        check_rules.check_sections(rules, "test.conf", problems)
        self.assertEqual(problems, [])

    def test_load_reports_unknown_or_malformed_rule_lines(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "rules.conf"
            path.write_text(
                "[Rule]\nDOMAIN-SUFIX,example.com,PROXY\n"
                "IP-CIDR 192.0.2.0/24,DIRECT\n",
                encoding="utf-8",
            )
            problems = []
            rules = check_rules.load(path, "test.conf", problems)

        self.assertEqual(rules, [])
        self.assertEqual(len(problems), 2)
        self.assertIn("无法识别的规则行", problems[0])
        self.assertIn("无法识别的规则行", problems[1])

    def test_policy_conflict_is_detected(self):
        rules = [
            {"line": 1, "kind": "DOMAIN-SUFFIX", "parts": ["example.com", "DIRECT"], "raw": "DOMAIN-SUFFIX,example.com,DIRECT"},
            {"line": 2, "kind": "DOMAIN-SUFFIX", "parts": ["example.com", "PROXY"], "raw": "DOMAIN-SUFFIX,example.com,PROXY"},
        ]
        problems = []
        check_rules.check_policy_conflicts(rules, "test.conf", problems)
        self.assertEqual(len(problems), 1)
        self.assertIn("策略冲突", problems[0])

    def test_suffix_conflicts_respect_domain_boundaries(self):
        rules = [
            {"line": 1, "kind": "DOMAIN", "parts": ["notgithub.com", "DIRECT"]},
            {"line": 2, "kind": "DOMAIN-SUFFIX", "parts": ["github.com", "PROXY"]},
        ]
        problems = []
        check_rules.check_policy_conflicts(rules, "test.conf", problems)
        self.assertEqual(problems, [])

    def test_syntax_rejects_wrong_cidr_family_and_unknown_policy(self):
        rules = [
            {
                "line": 1,
                "kind": "IP-CIDR6",
                "parts": ["192.168.0.0/16", "DIRECT"],
                "raw": "IP-CIDR6,192.168.0.0/16,DIRECT",
            },
            {
                "line": 2,
                "kind": "DOMAIN-SUFFIX",
                "parts": ["example.com", "PROXY-GROUP"],
                "raw": "DOMAIN-SUFFIX,example.com,PROXY-GROUP",
            },
        ]
        problems = []
        check_rules.check_syntax(rules, "test.conf", problems)
        self.assertEqual(len(problems), 2)
        self.assertTrue(any("必须使用 IPv6" in problem for problem in problems))
        self.assertTrue(any("DIRECT 或 PROXY" in problem for problem in problems))

    def test_syntax_rejects_extra_domain_fields(self):
        rules = [
            {
                "line": 1,
                "kind": "DOMAIN",
                "parts": ["example.com", "DIRECT", "no-resolve"],
                "raw": "DOMAIN,example.com,DIRECT,no-resolve",
            }
        ]
        problems = []
        check_rules.check_syntax(rules, "test.conf", problems)
        self.assertEqual(len(problems), 1)
        self.assertIn("字段数", problems[0])


class ExplainTests(unittest.TestCase):
    def test_no_resolve_controls_whether_an_unresolved_host_can_skip_a_cidr(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "cidr.conf"
            for flag, expected in (("", "出口待定"), (",no-resolve", "FINAL,PROXY")):
                path.write_text(f"[Rule]\nIP-CIDR,10.0.0.0/8,DIRECT{flag}\nFINAL,PROXY\n",
                                encoding="utf-8")
                with self.subTest(flag=flag), redirect_stdout(io.StringIO()) as out:
                    explain.explain("host.example", path)
                    self.assertIn(expected, out.getvalue())

    def test_geoip_is_undecided_even_with_later_domain_or_final_rule(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "geo.conf"
            path.write_text("[Rule]\nGEOIP,CN,DIRECT\nDOMAIN,test.example,PROXY\n"
                            "FINAL,PROXY\n", encoding="utf-8")
            for host in ("test.example", "unlisted.example"):
                with self.subTest(host=host), redirect_stdout(io.StringIO()) as out:
                    explain.explain(host, path)
                    self.assertIn("出口待定", out.getvalue())
                    self.assertIn("GEOIP,CN,DIRECT", out.getvalue())
                    self.assertNotIn("PROXY", out.getvalue())

    def test_google_country_domain_and_gmail_use_proxy_rules(self):
        rules = explain.load(check_rules.CONF)
        cases = (
            ("google.co.jp", "DOMAIN-KEYWORD", "google"),
            ("mail.googlemail.com", "DOMAIN-SUFFIX", "googlemail.com"),
        )
        for host, expected_kind, expected_target in cases:
            matched = None
            for rule in rules:
                if not rule["kind"].startswith("DOMAIN"):
                    continue
                if explain.match_domain(host, rule)[0]:
                    matched = rule
                    break

            self.assertIsNotNone(matched, host)
            self.assertEqual(matched["kind"], expected_kind)
            self.assertEqual(matched["parts"][0], expected_target)
            self.assertEqual(matched["parts"][1], "PROXY")

    def test_domain_suffix_matches_subdomain(self):
        rule = {
            "kind": "DOMAIN-SUFFIX",
            "parts": ["baidu.com", "DIRECT"],
        }
        hit, reason = explain.match_domain("tieba.baidu.com", rule)
        self.assertTrue(hit)
        self.assertIn("baidu.com", reason)

    def test_private_ip_matches_cidr(self):
        rule = {
            "kind": "IP-CIDR",
            "parts": ["192.168.0.0/16", "DIRECT", "no-resolve"],
        }
        address = ipaddress.ip_address("192.168.1.20")
        hit, reason = explain.match_ip(address, rule)
        self.assertTrue(hit)
        self.assertIn("192.168.0.0/16", reason)


if __name__ == "__main__":
    unittest.main()
