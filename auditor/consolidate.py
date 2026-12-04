"""Consolidate several independent audit passes of the same code into one report.

    python3 -m auditor.consolidate results/<dépôt> passe1/findings.json passe2/findings.json [--baseline old.json]

Each pass is a full audit (its own agents, its own verifier). Findings are paired across passes with the matching
of auditor/compare.py; a finding is kept if at least one pass found it and its verifier kept it. Every finding
records how many passes found it (`passes`): 2/2 is a finding confirmed independently by two models.
The most severe rating wins; the location and wording of the first pass are kept.
"""
import argparse
import json
from pathlib import Path

from . import compare, report

RANK = {"critique": 0, "majeur": 1, "mineur": 2}


def consolidate(docs):
    merged = [dict(f, passes=1, found_by=[0]) for f in docs[0]["findings"]]
    for k, d in enumerate(docs[1:], start=1):
        pairs, new, _ = compare.pair(merged, d["findings"])
        for m, f in pairs:
            m["passes"] += 1
            m["found_by"].append(k)
            m["sources"] = sorted(set(m["sources"]) | set(f["sources"]))
            if RANK.get(f["severity"], 3) < RANK.get(m["severity"], 3):
                m["severity"] = f["severity"]
        merged += [dict(f, passes=1, found_by=[k]) for f in new]
    merged.sort(key=lambda f: (list(compare.AXES).index(f["axis"]), RANK.get(f["severity"], 3), -f["passes"],
                               f.get("file") or "", f.get("line") or 0))
    return merged


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("out", type=Path)
    ap.add_argument("passes", nargs="+", type=Path)
    ap.add_argument("--baseline", type=Path, help="audit précédent, pour la section de comparaison")
    a = ap.parse_args()
    docs = [json.loads(p.read_text()) for p in a.passes]
    findings = consolidate(docs)
    metas = [d["meta"] for d in docs]
    eng = lambda m: (m.get("models") or {}).get("agents") or m.get("model")
    ver = lambda m: (m.get("models") or {}).get("verifier") or m.get("verifier")
    meta = dict(metas[-1])
    meta.update(
        date=max(m["date"] for m in metas),
        seconds=round(sum(m["seconds"] for m in metas), 1),
        models={"agents": " + ".join(eng(m) for m in metas), "verifier": " + ".join(dict.fromkeys(ver(m) for m in metas))},
        model=" + ".join(m.get("model") or "" for m in metas),
        consolidated=[{"date": m["date"], "agents": eng(m), "verifier": ver(m),
                       "findings": len(d["findings"])} for m, d in zip(metas, docs)],
        llm_findings=sum(1 for f in findings if "llm" in f["sources"]),
        static_findings=sum(1 for f in findings if "static" in f["sources"]),
        rejected=sum(m.get("rejected", 0) for m in metas))
    n = len(docs)
    both = sum(f["passes"] == n for f in findings)
    extra = [f"## Vérification multiple ({n} passages indépendants)", "",
             "| Passage | Date | Agents | Vérificateur | Constats retenus |", "|---|---|---|---|---:|"]
    extra += [f"| {i + 1} | {c['date']} | `{c['agents']}` | `{c['verifier']}` | {c['findings']} |"
              for i, c in enumerate(meta["consolidated"])]
    extra += ["", f"**{both}** constat(s) trouvé(s) par les {n} passages (confirmés indépendamment), "
                  f"**{len(findings) - both}** par un seul passage (gardés : contre-vérifiés par leur vérificateur).",
              "", "| Axe | Sévérité | Emplacement | Constat | Passages |", "|---|---|---|---|---|"]
    extra += [f"| {compare.AXES[f['axis']]} | {f['severity']} | `{f.get('file') or '-'}"
              + (f":{f['line']}`" if f.get("line") else "`") + f" | {compare._esc(f['title'])} | "
              + f"{f['passes']}/{n} |" for f in findings]
    sections = ["\n".join(extra)]
    if a.baseline:
        prev = json.loads(a.baseline.read_text())
        res = compare.compare(prev, {"meta": meta, "findings": findings}, set())
        meta["comparison"] = compare.summary(res)
        sections.append(compare.markdown(res, meta))
    a.out.mkdir(parents=True, exist_ok=True)
    report.write(a.out, meta, findings, "\n\n".join(sections))
    report.append_history(a.out, meta, findings)
    print(f"{a.out}: {len(findings)} constats, {both} confirmés par les {n} passages")


if __name__ == "__main__":
    main()
