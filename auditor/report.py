"""Render the audit report (Markdown) and the machine-readable findings (JSON)."""
import json
from collections import Counter

from .merge import SEVERITIES
from . import sarif
from .redact import redact, redact_obj

AXIS_TITLES = {"accessibility": "Accessibilité", "security": "Sécurité", "greenit": "Green IT"}
SEV_ICON = {"critique": "Critique", "majeur": "Majeur", "mineur": "Mineur"}
SRC = {"llm": "agent", "static": "pré-scan"}


def esc(s):
    return str(s).replace("|", "\\|").replace("\n", " ")


def markdown(meta, findings):
    c = Counter((f["axis"], f["severity"]) for f in findings)
    L = [f"# Rapport d'audit : `{meta['target']}`", "",
         f"- **Date** : {meta['date']}",
         f"- **Moteur** : agents `{(meta.get('models') or {}).get('agents') or meta['model']}`" + (f", vérificateur `{(meta.get('models') or {}).get('verifier') or meta['verifier']}`" if meta.get("verifier") else "") if meta["model"] else "- **Mode** : pré-scan seul (sans LLM)",
         f"- **Fichiers analysés** : {meta['files']} ({meta['text_files']} fichiers texte)",
         f"- **Durée** : {meta['seconds'] / 60:.1f} min",
         f"- **Constats** : {len(findings)}",
         *([f"- **Attention, audit {meta['status']}** : certains lots n'ont été couverts que par le pré-scan."]
           if meta.get("status", "complet") != "complet" else []), "",
         "## Synthèse", "",
         "| Axe | Critique | Majeur | Mineur | Total |", "|---|---|---|---|---|"]
    for ax, title in AXIS_TITLES.items():
        n = [c[(ax, s)] for s in SEVERITIES]
        L.append(f"| {title} | {n[0]} | {n[1]} | {n[2]} | **{sum(n)}** |")
    L.append(f"| **Total** | {sum(c[(a, 'critique')] for a in AXIS_TITLES)} | {sum(c[(a, 'majeur')] for a in AXIS_TITLES)} "
             f"| {sum(c[(a, 'mineur')] for a in AXIS_TITLES)} | **{len(findings)}** |")
    L += ["", "> Source : *agent* = trouvé par l'agent LLM de l'axe puis contre-vérifié sur le code par l'agent vérificateur, "
              "*pré-scan* = règle déterministe, *agent + pré-scan* = confirmé par les deux.", ""]
    crit = [f for f in findings if f["severity"] == "critique"]
    if crit:
        L += ["### À corriger en priorité", ""]
        L += [f"1. **{esc(f['title'])}** ({AXIS_TITLES[f['axis']]}) : `{f['file']}{':' + str(f['line']) if f['line'] else ''}`" for f in crit[:15]]
        L.append("")
    for ax, title in AXIS_TITLES.items():
        items = [f for f in findings if f["axis"] == ax]
        L += [f"## {title} ({len(items)})", ""]
        if not items:
            L += ["Aucun problème détecté.", ""]
            continue
        L += ["| # | Sévérité | Emplacement | Problème | Correction proposée | Source |", "|---|---|---|---|---|---|"]
        for i, f in enumerate(items, 1):
            loc = f"`{f['file']}{':' + str(f['line']) if f['line'] else ''}`"
            L.append(f"| {i} | {SEV_ICON[f['severity']]} | {loc} | {esc(f['title'])} | {esc(f['fix'])} | "
                     f"{' + '.join(SRC.get(s, s) for s in f['sources'])} |")
        L.append("")
    if meta.get("rejected"):
        L += [f"<sub>{meta['rejected']} constat(s) écarté(s) par l'agent vérificateur (faux positifs, détail dans `raw/faux_positifs_ecartes.json`).</sub>", ""]
    if meta.get("dropped"):
        L += [f"<sub>{meta['dropped']} constat(s) de l'agent écarté(s) car ils citaient un fichier inexistant (hallucination).</sub>", ""]
    return "\n".join(L)


def append_history(out_dir, meta, findings):
    """One line per finished audit: lets the dashboard show how a repository evolves after fixes."""
    c = Counter((f["axis"], f["severity"]) for f in findings)
    entry = {"date": meta["date"], "model": meta.get("model"), "verifier": meta.get("verifier"),
             "models": meta.get("models"), "commit": meta.get("commit"), "comparison": meta.get("comparison"),
             "status": meta.get("status"), "total": len(findings),
             "counts": {ax: {s: c[(ax, s)] for s in SEVERITIES} for ax in AXIS_TITLES}}
    with open(out_dir / "history.jsonl", "a") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def write(out_dir, meta, findings, comparison_md=None):
    # secrets found in the audited repo must never be written (push protection, leak)
    md = markdown(meta, findings) + ("\n\n" + comparison_md + "\n" if comparison_md else "")
    (out_dir / "AUDIT.md").write_text(redact(md))
    (out_dir / "findings.json").write_text(json.dumps(redact_obj({"meta": meta, "findings": findings}),
                                                      ensure_ascii=False, indent=2))
    sarif.write(out_dir, meta, findings)
