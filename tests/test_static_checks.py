"""Pré-scan déterministe : chaque règle sur un cas positif et un cas négatif (faux positifs déjà rencontrés)."""
import unittest

from auditor import static_checks
from tests.helpers import rules, scan_files


class Securite(unittest.TestCase):
    def test_env_commite(self):
        _, f = scan_files({".env": "PORT=8080\n", ".env.example": "PORT=\n"})
        self.assertIn(("dotenv", ".env"), {(x["rule"], x["file"]) for x in f})
        self.assertNotIn(".env.example", {x["file"] for x in f if x["rule"] == "dotenv"})

    def test_cle_aws(self):
        _, f = scan_files({"config.js": 'const k = "AKIA' + "Q" * 16 + '";\n'})
        self.assertIn("secret", rules(f))

    def test_cle_d_exemple_ignoree(self):
        _, f = scan_files({"config.js": 'const k = process.env.AWS_KEY || "your-key-here";\n'})
        self.assertNotIn("secret", rules(f))

    def test_innerhtml_dynamique_signale(self):
        _, f = scan_files({"app.js": "el.innerHTML = user.comment;\n"})
        self.assertIn("xss", rules(f))

    def test_innerhtml_constant_ignore(self):
        """Faux positif rencontré sur audit-05-piscine : une chaîne constante n'est pas une XSS."""
        _, f = scan_files({"app.js": 'el.innerHTML = "";\nel.innerHTML = \'<li>Aucun créneau</li>\';\n'})
        self.assertNotIn("xss", rules(f))

    def test_dependance_vulnerable(self):
        _, f = scan_files({"package.json": '{"dependencies": {"axios": "0.27.2", "express": "^4.21.2"}}\n'})
        titres = " ".join(x["title"] for x in f if x["rule"] == "deps")
        self.assertIn("axios", titres)
        self.assertNotIn("express", titres)

    def test_jeton_longue_duree(self):
        _, f = scan_files({"auth.js": 'jwt.sign(p, k, { expiresIn: "30d" });\n'})
        self.assertIn("long-token", rules(f))
        _, f = scan_files({"auth.js": 'jwt.sign(p, k, { expiresIn: "2h" });\n'})
        self.assertNotIn("long-token", rules(f))


class Accessibilite(unittest.TestCase):
    PAGE = '<!doctype html><html lang="fr"><head><title>T</title></head><body><h1>A</h1>{}</body></html>\n'

    def test_img_sans_alt(self):
        _, f = scan_files({"index.html": self.PAGE.format('<img src="a.png">')})
        self.assertIn("img-alt", rules(f))
        _, f = scan_files({"index.html": self.PAGE.format('<img src="a.png" alt="">')})
        self.assertNotIn("img-alt", rules(f))

    def test_html_sans_lang(self):
        _, f = scan_files({"index.html": "<html><head><title>T</title></head><body></body></html>\n"})
        self.assertIn("lang", rules(f))

    def test_outline_none(self):
        _, f = scan_files({"style.css": "a:focus { outline: none; }\n"})
        self.assertIn("focus", rules(f))

    def test_ratio_de_contraste(self):
        self.assertAlmostEqual(static_checks.contrast("#777777", "#ffffff"), 4.48, places=2)
        self.assertAlmostEqual(static_checks.contrast("#000", "#fff"), 21.0, places=1)


class GreenIT(unittest.TestCase):
    def test_media_lourd(self):
        _, f = scan_files({"img/big.png": b"\x89PNG" + b"\0" * 400_000, "img/small.png": b"\x89PNG" + b"\0" * 1000})
        lourds = {x["file"] for x in f if x["axis"] == "greenit" and "lourd" in x["title"].lower()}
        self.assertEqual(lourds, {"img/big.png"})

    def test_polling_rapide(self):
        _, f = scan_files({"app.js": "setInterval(refresh, 2000);\n"})
        self.assertIn("polling", rules(f))
        _, f = scan_files({"app.js": "setInterval(refresh, 60000);\n"})
        self.assertNotIn("polling", rules(f))


if __name__ == "__main__":
    unittest.main()
