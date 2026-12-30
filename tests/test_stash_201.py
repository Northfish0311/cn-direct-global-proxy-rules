import unittest

from scripts.build_stash_201 import BASE, ROOT, SOURCE, generate


class Stash201Test(unittest.TestCase):
    def test_parity(self):
        source = SOURCE.read_text(encoding="utf-8").split("[Rule]", 1)[1]
        expected = [s.strip().replace("FINAL,", "MATCH,") for s in source.splitlines()
                    if s.strip() and not s.strip().startswith("#")]
        self.assertEqual(len(expected), 201)
        for name, text in generate().items():
            self.assertEqual(text, (ROOT / name).read_text(encoding="utf-8"))
            rows = text.split("\nrules:", 1)[1].splitlines()[1:]
            self.assertEqual([s.removeprefix("  - ").replace(",Northfish201", ",PROXY")
                              for s in rows], expected)
        self.assertIn("IP-CIDR,1.1.1.1/32,PROXY,no-resolve", expected)

    def test_dns_and_groups(self):
        files = generate()
        snippet = files[BASE + "-Rules.yaml"]
        self.assertNotIn("dns:", snippet)
        direct = set()
        for row in snippet.splitlines():
            if row.startswith("  - DOMAIN") and row.endswith(",DIRECT"):
                kind, host, _ = row[4:].split(",")
                direct.add(("+." if kind == "DOMAIN-SUFFIX" else "") + host)
        self.assertEqual(len(direct), 102)
        for name in (BASE + ".yaml", BASE + ".stoverride"):
            text = files[name]
            self.assertEqual({s.split("'")[1] for s in text.splitlines()
                              if s.endswith("': system")}, direct)
            self.assertIn("  follow-rule: true\n", text)
            self.assertIn("    - https://1.1.1.1/dns-query\n", text)
            self.assertIn("    include-all: true\n    proxies:\n      - REJECT\n", text)
            self.assertNotIn("      - DIRECT", text)
        override = files[BASE + ".stoverride"]
        for key in ("dns", "rules"):
            self.assertIn(f"\n{key}: #!replace\n", override)
        self.assertNotIn("\nproxies:", override)
        self.assertNotIn("\nproxy-providers:", override)
        self.assertIn("\nproxy-groups:\n", override)
