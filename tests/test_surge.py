import configparser
import unittest

from scripts import build_surge, explain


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
