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

    def test_stash_import_profile_is_generated_from_rules(self):
        content = build_stash_profile.generate()
        self.assertEqual(content, build_stash_profile.OUTPUT.read_text(encoding="utf-8"))
        self.assertIn("https://doh.pub/dns-query", content)
        self.assertIn("respect-rules: true", content)
        self.assertIn("      - REJECT\n", content)

    def test_shadowrocket_config_has_encrypted_dns_and_rejects_unsupported_udp(self):
        content = check_rules.CONF.read_text(encoding="utf-8")
        parser = configparser.ConfigParser(interpolation=None)
        parser.read_string(content.split("[Rule]", 1)[0])
        general = parser["General"]
        self.assertTrue(general.getboolean("dns-direct-system"))
        for key in ("dns-server", "fallback-dns-server"):
            self.assertEqual(general[key], "https://dns.google/dns-query#proxy=PROXY")
        self.assertIn("hijack-dns = 8.8.8.8:53,8.8.4.4:53,1.1.1.1:53,1.0.0.1:53,9.9.9.9:53", content)
        self.assertIn("udp-policy-not-supported-behaviour = REJECT", content)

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
