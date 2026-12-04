#!/usr/bin/env python3
"""Build docs/index.html: a single, dependency-free dashboard of every audit in results/.

    python3 dashboard.py            # then open docs/index.html (or publish docs/ with GitHub Pages)
"""
import json
from pathlib import Path

from auditor.redact import redact

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
OUT = HERE / "docs" / "index.html"


def repo_url():
    """https://github.com/<owner>/<repo> of this project, so report links also work from GitHub Pages."""
    import re, subprocess
    try:
        url = subprocess.run(["git", "remote", "get-url", "origin"], cwd=HERE, capture_output=True, text=True).stdout.strip()
    except OSError:
        return None
    m = re.search(r"github\.com[:/]([^/]+/[^/.]+)", url)
    return f"https://github.com/{m.group(1)}" if m else None


def load():
    remote = repo_url()
    repos = []
    for d in sorted(p for p in RESULTS.iterdir() if (p / "findings.json").exists()):
        data = json.loads((d / "findings.json").read_text())
        hist = []
        if (d / "history.jsonl").exists():
            hist = [json.loads(l) for l in (d / "history.jsonl").read_text().splitlines() if l.strip()]
        links = json.loads((d / "github.json").read_text()) if (d / "github.json").exists() else {}
        issues = json.loads((d / "issues.json").read_text()) if (d / "issues.json").exists() else []
        by_key = {(i["axis"], i["file"], i["line"], i["title"]): i["issue"] for i in issues}
        for f in data["findings"]:
            n = f.get("issue") or by_key.get((f["axis"], f["file"], f["line"], f["title"]))
            if n:
                f["issue"] = n
        base = f"{remote}/blob/main/results/{d.name}" if remote else f"../results/{d.name}"
        repos.append({"name": d.name, "meta": data["meta"], "findings": data["findings"], "history": hist,
                      "links": links, "report": f"{base}/AUDIT.md", "json": f"{base}/findings.json",
                      "sarif": f"{base}/findings.sarif"})
    return repos


# the page itself lives in docs/dashboard.template.html (HTML/CSS/JS without dependencies)
PAGE = (HERE / "docs" / "dashboard.template.html").read_text()


def results_index(repos):
    """results/README.md: the table of every audit, readable directly on GitHub."""
    L = ["# Rapports d'audit", "", "Généré par `dashboard.py`. Vue interactive : [tableau de bord en ligne](https://barthossss.github.io/audit-agents/) (source : [docs/index.html](../docs/index.html)).", "",
         "| Dépôt | Date | Moteur | Accessibilité | Sécurité | Green IT | Critiques | Total | Rapport |",
         "|---|---|---|---|---|---|---|---|---|"]
    for r in repos:
        F, m = r["findings"], r["meta"]
        n = lambda ax: sum(f["axis"] == ax for f in F)
        eng = m.get("model") or "pré-scan"
        if m.get("verifier"):
            eng += f" + vérif. {m['verifier']}"
        target = m["target"]
        label = f"[{r['name']}]({target})" if target.startswith("https://") else r["name"]
        L.append(f"| {label} | {m['date']} | `{eng}` | {n('accessibility')} | {n('security')} | "
                 f"{n('greenit')} | {sum(f['severity'] == 'critique' for f in F)} | **{len(F)}** | "
                 f"[AUDIT.md]({r['name']}/AUDIT.md) · [JSON]({r['name']}/findings.json) |")
    L += ["", "Chaque dossier contient aussi `raw/` : prompts envoyés aux agents, réponses brutes et faux positifs écartés.", ""]
    (RESULTS / "README.md").write_text("\n".join(L))


def main():
    import datetime as dt
    repos = load()
    results_index(repos)
    data = json.dumps(repos, ensure_ascii=False).replace("<", "\\u003c")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(redact(PAGE.replace("__DATA__", data).replace("__DATE__", dt.datetime.now().strftime("%d/%m/%Y %H:%M"))))
    print(f"{OUT} ({len(repos)} dépôt(s), {sum(len(r['findings']) for r in repos)} constats, "
          f"{OUT.stat().st_size // 1024} Ko)")


if __name__ == "__main__":
    main()
