"""Compare an audit with the previous one on the same repository.

Each previous finding is paired with at most one current finding (same axis and file, then same rule
or close title/line). What is left is classified according to whether the audited code changed:

    code unchanged   new = new discovery (model, coverage)   missing = not found again (variance or false positive)
    code changed     new in a modified file = possible regression   missing in a modified file = possibly fixed

    python3 -m auditor.compare results/<repo>/findings.json old_findings.json
"""
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

AXES = {"accessibility": "Accessibilité", "security": "Sécurité", "greenit": "Green IT"}
SEV_RANK = {"critique": 0, "majeur": 1, "mineur": 2}
STOP = {"dans", "avec", "sans", "pour", "les", "des", "une", "sur", "par", "est", "sont", "aux", "qui", "pas",
        "the", "and", "with", "from", "that", "this", "non", "trop", "tout", "tous", "chaque"}


def _words(title):
    t = unicodedata.normalize("NFKD", title.lower()).encode("ascii", "ignore").decode()
    return {w for w in re.findall(r"[a-z0-9]{3,}", t) if w not in STOP}


def _score(a, b):
    if a["axis"] != b["axis"] or a.get("file") != b.get("file"):
        return 0.0
    if a.get("rule") and a.get("rule") == b.get("rule"):
        return 1.0 + (a.get("line") == b.get("line"))
    wa, wb = _words(a.get("title", "")), _words(b.get("title", ""))
    s = len(wa & wb) / max(1, len(wa | wb))
    la, lb = a.get("line"), b.get("line")
    if la and lb and abs(la - lb) <= 3:
        s += 0.3
    return s


def pair(prev, cur, threshold=0.35):
    """Greedy best-score pairing. Returns (pairs [(p, c)], new [c], missing [p])."""
    cands = sorted(((_score(p, c), i, j) for i, p in enumerate(prev) for j, c in enumerate(cur)), reverse=True)
    used_p, used_c, pairs = set(), set(), []
    for s, i, j in cands:
        if s < threshold:
            break
        if i in used_p or j in used_c:
            continue
        used_p.add(i), used_c.add(j)
        pairs.append((prev[i], cur[j]))
    return (pairs, [c for j, c in enumerate(cur) if j not in used_c],
            [p for i, p in enumerate(prev) if i not in used_p])


def compare(prev_doc, cur_doc, changed_files=None):
    """prev_doc / cur_doc: the {"meta", "findings"} documents. changed_files: set of paths modified between
    the two audited commits, None when the code is identical (or unknown)."""
    prev, cur = prev_doc["findings"], cur_doc["findings"]
    pairs, new, missing = pair(prev, cur)
    code_changed = None if changed_files is None else bool(changed_files)  # None: unknown
    ch = changed_files or set()
    for p, c in pairs:  # tag each current finding for the dashboard
        c["delta"] = "réévalué" if p["severity"] != c["severity"] else "retrouvé"
    for c in new:
        c["delta"] = "régression" if code_changed and c.get("file") in ch else "nouveau"
    res = {
        "previous": {k: prev_doc["meta"].get(k) for k in ("date", "model", "verifier", "models", "commit")},
        "code_changed": code_changed,
        "changed_files": sorted(ch),
        "counts": {ax: [sum(f["axis"] == ax for f in prev), sum(f["axis"] == ax for f in cur)] for ax in AXES},
        "matched": len(pairs),
        "severity_changes": [{"before": p["severity"], **c} for p, c in pairs if p["severity"] != c["severity"]],
        "regressions": [c for c in new if code_changed and c.get("file") in ch],
        "new": [c for c in new if not (code_changed and c.get("file") in ch)],
        "fixed": [p for p in missing if code_changed and p.get("file") in ch],
        "not_found": [p for p in missing if not (code_changed and p.get("file") in ch)],
    }
    return res


def summary(res):
    """Short form stored in findings.json and history.jsonl."""
    return {"previous_date": res["previous"]["date"], "code_changed": res["code_changed"], "matched": res["matched"],
            **{k: len(res[k]) for k in ("new", "not_found", "regressions", "fixed", "severity_changes")},
            "missing_items": [{k: f.get(k) for k in ("axis", "severity", "file", "line", "title")}
                              for f in res["fixed"] + res["not_found"]]}


def _esc(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def _rows(items, before=False):
    items = sorted(items, key=lambda f: (list(AXES).index(f["axis"]), SEV_RANK.get(f["severity"], 3),
                                         f.get("file") or "", f.get("line") or 0))
    head = "| Axe | Sévérité | Emplacement | Constat |"
    if before:
        head = "| Axe | Avant | Après | Emplacement | Constat |"
    out = [head, "|" + "---|" * head.count(" | ") + "---|"]
    for f in items:
        loc = f"`{f.get('file') or '-'}" + (f":{f['line']}`" if f.get("line") else "`")
        sev = f"{f['before']} | {f['severity']}" if before else f["severity"]
        out.append(f"| {AXES[f['axis']]} | {sev} | {loc} | {_esc(f.get('title', ''))} |")
    return out


def _engine(meta):
    m = meta.get("models") or {}
    a = m.get("agents") or meta.get("model") or "pré-scan seul"
    v = m.get("verifier") or meta.get("verifier")
    return f"agents `{a}`" + (f", vérificateur `{v}`" if v else "")


def markdown(res, cur_meta):
    p = res["previous"]
    L = ["## Comparaison avec l'audit précédent", "",
         f"- **Précédent** : {p['date']}, {_engine(p)}" + (f", commit `{p['commit'][:7]}`" if p.get("commit") else ""),
         f"- **Actuel** : {cur_meta['date']}, {_engine(cur_meta)}"
         + (f", commit `{cur_meta['commit'][:7]}`" if cur_meta.get("commit") else ""), ""]
    if res["code_changed"]:
        L += [f"Le code audité a changé ({len(res['changed_files'])} fichier(s) modifié(s)) : un constat nouveau dans un "
              "fichier modifié est une **régression possible**, un constat disparu d'un fichier modifié est "
              "**probablement corrigé**. Ailleurs, les écarts viennent du moteur.", ""]
    elif res["code_changed"] is None:
        L += ["Impossible de savoir si le code audité a changé (commit précédent inconnu) : un constat nouveau peut "
              "être une nouvelle découverte ou une régression, un constat absent un oubli ou une correction.", ""]
    else:
        L += ["Le code audité est **identique** : aucune régression n'est possible. Les écarts mesurent la "
              "variabilité et la couverture des moteurs : un constat nouveau est une **nouvelle découverte**, un "
              "constat absent n'a **pas été retrouvé** (oubli du modèle ou faux positif écarté cette fois-ci).", ""]
    L += ["| Axe | Précédent | Actuel | Écart |", "|---|---:|---:|---:|"]
    tp = tc = 0
    for ax, (a, b) in res["counts"].items():
        L.append(f"| {AXES[ax]} | {a} | {b} | {b - a:+d} |")
        tp, tc = tp + a, tc + b
    L += [f"| **Total** | **{tp}** | **{tc}** | **{tc - tp:+d}** |", ""]
    L += [f"{res['matched']} constat(s) retrouvé(s) dans les deux audits, "
          f"{len(res['severity_changes'])} avec une sévérité réévaluée ; "
          f"{len(res['regressions'])} régression(s) possible(s), {len(res['new'])} nouvelle(s) découverte(s), "
          f"{len(res['fixed'])} probablement corrigé(s), {len(res['not_found'])} non retrouvé(s).", ""]
    for key, title, before in (("regressions", "Régressions possibles", False),
                               ("new", "Nouvelles découvertes", False),
                               ("fixed", "Probablement corrigés", False),
                               ("not_found", "Non retrouvés par ce passage", False),
                               ("severity_changes", "Sévérité réévaluée", True)):
        if res[key]:
            L += [f"### {title} ({len(res[key])})", "", *_rows(res[key], before), ""]
    L.append("<sub>Rapprochement automatique (`auditor/compare.py`) : même axe et même fichier, puis même règle ou "
             "titre et ligne proches. Une reformulation importante peut apparaître à la fois en nouvelle découverte "
             "et en non retrouvé.</sub>")
    return "\n".join(L)


if __name__ == "__main__":
    cur, old = (json.loads(Path(x).read_text()) for x in sys.argv[1:3])
    print(markdown(compare(old, cur), cur["meta"]))
