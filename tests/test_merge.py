"""Fusion : anti-hallucination et dédoublonnage (cas réels rencontrés sur les dépôts du hackathon)."""
import unittest
from pathlib import Path

from auditor import merge


def F(axis="security", file="app.js", line=10, title="t", rule=None, sev="majeur", src=None):
    return {"axis": axis, "severity": sev, "file": file, "line": line, "title": title, "fix": "",
            "rule": rule, "sources": src or (["static"] if rule else ["llm"])}


class Normalisation(unittest.TestCase):
    def test_fichier_hallucine_ecarte(self):
        kept, dropped = merge.normalize([{"axis": "security", "file": "inexistant.js", "line": 1}],
                                        Path("."), {"app.js": 20})
        self.assertEqual((kept, len(dropped)), ([], 1))

    def test_ligne_hors_fichier_retiree(self):
        kept, _ = merge.normalize([{"axis": "security", "file": "./app.js:3", "line": 99, "severity": "High"}],
                                  Path("."), {"app.js": 20})
        self.assertEqual((kept[0]["file"], kept[0]["line"], kept[0]["severity"]), ("app.js", None, "majeur"))

    def test_chemin_partiel_resolu(self):
        self.assertEqual(merge.resolve_file("trajets.js", {"routes/trajets.js": 5}), "routes/trajets.js")
        self.assertIsNone(merge.resolve_file("index.js", {"a/index.js": 1, "b/index.js": 1}))  # ambigu

    def test_severites(self):
        self.assertEqual([merge.norm_sev(s) for s in ("Critical", "élevée", "low", None)],
                         ["critique", "majeur", "mineur", "mineur"])


class Dedoublonnage(unittest.TestCase):
    def test_deux_regles_differentes_meme_fichier_gardees(self):
        """Bug corrigé : titre, textarea et contraste de .btn étaient fusionnés à tort."""
        out = merge.dedupe([F(axis="accessibility", rule="title", line=1),
                            F(axis="accessibility", rule="label", line=2)])
        self.assertEqual(len(out), 2)

    def test_agent_et_pre_scan_meme_ligne_fusionnes(self):
        out = merge.dedupe([F(rule="jwt", title="Jeton longue durée", line=20),
                            F(title="JWT valable 30 jours", line=20, sev="critique")])
        self.assertEqual(len(out), 1)
        self.assertEqual(out[0]["sources"], ["llm", "static"])
        self.assertEqual(out[0]["severity"], "critique")

    def test_regle_css_sur_plusieurs_lignes(self):
        out = merge.dedupe([F(axis="accessibility", rule="contrast", title="Contraste insuffisant .bouton", line=65),
                            F(axis="accessibility", title="Contraste insuffisant du bouton", line=69)])
        self.assertEqual(len(out), 1)

    def test_axes_differents_jamais_fusionnes(self):
        self.assertEqual(len(merge.dedupe([F(axis="security", title="Image lourde"),
                                           F(axis="greenit", title="Image lourde")])), 2)


if __name__ == "__main__":
    unittest.main()
