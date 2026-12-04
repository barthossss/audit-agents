"""Extraction des réponses d'agents, moteurs et repli, vérificateur, masquage des secrets."""
import unittest
from pathlib import Path

from auditor import agents, backends, verify
from auditor.redact import redact


class ExtractionJSON(unittest.TestCase):
    def test_bloc_json(self):
        f, ok = agents.extract_findings('Voici :\n```json\n[{"file": "a.js", "line": 3, "title": "x"}]\n```')
        self.assertTrue(ok)
        self.assertEqual(f[0]["line"], 3)

    def test_un_objet_casse_ne_perd_pas_le_lot(self):
        """Bug corrigé : un seul objet mal formé faisait perdre tout le lot."""
        txt = '[{"file": "a.js", "line": 1, "title": "ok"}, {"file": "b.js", "line": 2, "title": "guillemet " oublié"}]'
        f, ok = agents.extract_findings(txt)
        self.assertFalse(ok)
        self.assertEqual({x["file"] for x in f}, {"a.js", "b.js"})

    def test_reponse_vide(self):
        self.assertEqual(agents.extract_findings("Aucun problème trouvé."), ([], False))
        self.assertEqual(agents.extract_findings("```json\n[]\n```"), ([], True))


class Moteurs(unittest.TestCase):
    def test_engine(self):
        self.assertEqual(backends.engine("codex"), ("codex", None))
        self.assertEqual(backends.engine("claude/opus"), ("claude", "opus"))
        self.assertEqual(backends.engine("ollama/qwen3.5:4b"), ("ollama", "ollama/qwen3.5:4b"))

    def test_repli(self):
        self.assertTrue(backends.failed("", "timeout"))
        self.assertTrue(backends.failed("Error: usage limit reached, try again later", "exit 0"))
        # un rapport de sécurité qui parle de rate limiting n'est pas un quota épuisé
        self.assertFalse(backends.failed('```json\n[{"title": "Pas de rate limit sur /login"}]\n```', "exit 0"))


class Verificateur(unittest.TestCase):
    def setUp(self):
        self.ask = verify.ask

    def tearDown(self):
        verify.ask = self.ask

    def test_faux_positifs_ecartes_et_pre_scan_non_reverifie(self):
        verify.ask = lambda model, prompt: {"verdict": "faux_positif" if "FAUX" in prompt else "confirmé",
                                            "raison": "test", "severite": "mineur"}
        F = [{"axis": "security", "file": "a.py", "line": 1, "title": t, "fix": "", "sources": s, "severity": "majeur"}
             for t, s in (("vrai", ["llm"]), ("FAUX", ["llm"]), ("motif", ["static"]))]
        kept, rejected = verify.verify(F, Path("."), "claude", lambda *_: None)
        self.assertEqual([f["title"] for f in kept], ["vrai", "motif"])
        self.assertEqual([f["title"] for f in rejected], ["FAUX"])
        self.assertEqual(kept[1]["severity"], "majeur")  # le pré-scan n'est pas réévalué

    def test_panne_du_verificateur_garde_le_constat(self):
        def boom(model, prompt):
            raise TimeoutError
        verify.ask = boom
        F = [{"axis": "security", "file": "a.py", "line": 1, "title": "x", "fix": "", "sources": ["llm"], "severity": "majeur"}]
        kept, rejected = verify.verify(F, Path("."), "claude", lambda *_: None)
        self.assertEqual((len(kept), len(rejected)), (1, 0))


class Masquage(unittest.TestCase):
    def test_secrets_masques(self):
        aws = "AKIA" + "Q" * 16
        out = redact(f'key = "{aws}"\nDATABASE_URL=postgres://admin:S3cretPass@db:5432/app\nPASSWORD=hunter2hunter2')
        for secret in (aws, "S3cretPass", "hunter2hunter2"):
            self.assertNotIn(secret, out)

    def test_texte_normal_intact(self):
        txt = "Le mot de passe est vérifié avec SHA-1 (routes/compte.js:8)."
        self.assertEqual(redact(txt), txt)


if __name__ == "__main__":
    unittest.main()


class ExportSARIF(unittest.TestCase):
    def test_structure(self):
        from auditor import sarif
        F = [{"axis": "security", "severity": "critique", "file": "app.js", "line": 3, "title": "eval()",
              "fix": "Supprimer eval", "rule": "eval", "sources": ["static"]},
             {"axis": "greenit", "severity": "mineur", "file": "img/a.png", "line": None, "title": "Image lourde",
              "fix": "", "rule": None, "sources": ["llm"]}]
        s = sarif.to_sarif({"target": "x", "date": "d", "model": "codex"}, F)
        run = s["runs"][0]
        self.assertEqual(s["version"], "2.1.0")
        self.assertEqual([r["level"] for r in run["results"]], ["error", "note"])
        self.assertEqual(run["results"][0]["locations"][0]["physicalLocation"]["region"]["startLine"], 3)
        self.assertNotIn("region", run["results"][1]["locations"][0]["physicalLocation"])
        ids = {r["id"] for r in run["tool"]["driver"]["rules"]}
        self.assertEqual(ids, {"security/eval", "greenit/agent/image-lourde"})
        self.assertEqual(run["tool"]["driver"]["rules"][0]["properties"]["security-severity"], "9.0")
