"""Comparaison de deux audits : nouvelles découvertes, non retrouvés, régressions et corrections."""
import unittest

from auditor import compare


def F(axis="security", file="app.js", line=10, title="Injection SQL dans la recherche", rule=None, sev="majeur"):
    return {"axis": axis, "severity": sev, "file": file, "line": line, "title": title, "rule": rule}


def doc(findings, **meta):
    return {"meta": {"date": "2026-12-04 10:00", **meta}, "findings": findings}


class Comparaison(unittest.TestCase):
    def test_reformulation_rapprochee(self):
        prev = [F(title="Injection SQL dans la recherche des trajets")]
        cur = [F(line=11, title="Recherche des trajets vulnérable à une injection SQL", sev="critique")]
        r = compare.compare(doc(prev), doc(cur), set())
        self.assertEqual((r["matched"], len(r["new"]), len(r["not_found"])), (1, 0, 0))
        self.assertEqual(r["severity_changes"][0]["before"], "majeur")

    def test_meme_regle_meme_fichier(self):
        r = compare.compare(doc([F(rule="sqli", title="a")]), doc([F(rule="sqli", line=40, title="b")]), set())
        self.assertEqual(r["matched"], 1)

    def test_code_identique_pas_de_regression(self):
        r = compare.compare(doc([F(file="a.js")]), doc([F(file="b.js")]), set())
        self.assertEqual((len(r["new"]), len(r["not_found"]), len(r["regressions"]), len(r["fixed"])), (1, 1, 0, 0))
        self.assertIn("identique", compare.markdown(r, {"date": "x"}))

    def test_code_modifie_regression_et_correction(self):
        prev = [F(file="a.js", title="Mot de passe en clair"), F(file="c.js", title="Image sans alt", axis="accessibility")]
        cur = [F(file="b.js", title="Clé API codée en dur")]
        r = compare.compare(doc(prev), doc(cur), {"a.js", "b.js"})
        self.assertEqual([f["file"] for f in r["regressions"]], ["b.js"])
        self.assertEqual([f["file"] for f in r["fixed"]], ["a.js"])
        self.assertEqual([f["file"] for f in r["not_found"]], ["c.js"])

    def test_commit_inconnu(self):
        r = compare.compare(doc([]), doc([F()]), None)
        self.assertIsNone(r["code_changed"])
        self.assertIn("Impossible de savoir", compare.markdown(r, {"date": "x"}))


if __name__ == "__main__":
    unittest.main()
