import unittest
from scripts.build_smart import SERVICES, generate, read, routes


class SmartTest(unittest.TestCase):
    def test_parity(self):
        expected = routes()
        original = [r[4:] for r in read("Northfish-Stash-201-Rules.yaml").splitlines()
                    if r.startswith("  - ")]
        self.assertEqual([r for r in expected if ",DIRECT" in r],
                         [r for r in original if ",DIRECT" in r])
        self.assertEqual(len(set(expected)), 207)
        self.assertEqual(expected[-2:], ["GEOIP,CN,DIRECT", "MATCH,NF-Main"])
        self.assertIn("IP-CIDR,1.1.1.1/32,NF-Main,no-resolve", expected)
        for name, text in generate().items():
            self.assertEqual(read(name), text)
            if name.endswith(".conf"):
                body = text.split("[Rule]\n")[1].split("[Host]")[0].strip()
                actual = body.replace("FINAL,", "MATCH,").splitlines()
                definitions = text.split("[Proxy Group]\n")[1].split("\n\n")[0].splitlines()
                groups = {line.split(" = ")[0] for line in definitions}
                first = "PROXY" if "Shadowrocket" in name else "REJECT"
                self.assertIn("NF-Main=select," + first + ",", text.replace(" ", ""))
            else:
                actual = [r[4:] for r in text.split("\nrules:")[1].splitlines()[1:]]
                groups = {r.split(": ")[1] for r in text.splitlines() if r.startswith("  - name: ")}
                self.assertIn("      - REJECT\n      - NF-Auto", text)
                self.assertIn("  follow-rule: true", text)
            self.assertEqual(actual, expected)
            self.assertTrue({"NF-Main", "NF-Auto", *SERVICES} <= groups)
            for rule in actual:
                self.assertIn(rule.split(",")[1 if rule.startswith("MATCH,") else 2],
                              groups | {"DIRECT"})

    def test_first_match(self):
        for host, want in {"gemini.google.com": "NF-AI", "api.openai.com": "NF-AI",
                           "media.googlevideo.com": "NF-Video", "youtu.be": "NF-Video",
                           "raw.githubusercontent.com": "NF-GitHub", "api.push.apple.com": "NF-Push",
                           "mesu.apple.com": "DIRECT", "www.baidu.com": "DIRECT",
                           "www.google.com": "NF-Main"}.items():
            for rule in routes():
                kind, value, target, *_ = rule.split(",") + [""]
                if ((kind == "DOMAIN" and host == value) or
                    (kind == "DOMAIN-SUFFIX" and (host == value or host.endswith("." + value))) or
                    (kind == "DOMAIN-KEYWORD" and value in host)):
                    self.assertEqual(target, want, host)
                    break
            else:
                self.fail(host)
