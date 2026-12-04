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
    repos = []
    for d in sorted(p for p in RESULTS.iterdir() if (p / "findings.json").exists()):
        data = json.loads((d / "findings.json").read_text())
        hist = []
        if (d / "history.jsonl").exists():
            hist = [json.loads(l) for l in (d / "history.jsonl").read_text().splitlines() if l.strip()]
        repos.append({"name": d.name, "meta": data["meta"], "findings": data["findings"], "history": hist,
                      "report": f"{repo_url()}/blob/main/results/{d.name}/AUDIT.md" if repo_url()
                                else f"../results/{d.name}/AUDIT.md"})
    return repos


PAGE = r"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Tableau de bord des audits</title>
<style>
:root{--bg:#f7f7f5;--card:#fff;--ink:#1d1d1b;--muted:#5f5f5a;--line:#e3e2dc;--crit:#b42318;--maj:#b54708;--min:#7a6a00;
--a11y:#3b5bdb;--sec:#c2255c;--green:#2b8a3e;--focus:#0b57d0}
@media (prefers-color-scheme:dark){:root:not([data-theme=light]){--bg:#141413;--card:#1e1e1c;--ink:#ecebe6;--muted:#a3a29b;
--line:#34332f;--crit:#ff8a80;--maj:#ffb74d;--min:#e6d36a;--a11y:#91a7ff;--sec:#faa2c1;--green:#8ce99a;--focus:#8ab4f8}}
:root[data-theme=dark]{--bg:#141413;--card:#1e1e1c;--ink:#ecebe6;--muted:#a3a29b;--line:#34332f;--crit:#ff8a80;--maj:#ffb74d;
--min:#e6d36a;--a11y:#91a7ff;--sec:#faa2c1;--green:#8ce99a;--focus:#8ab4f8}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
a{color:var(--focus)}:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.wrap{max-width:1180px;margin:0 auto;padding:24px 16px 48px}
header{display:flex;flex-wrap:wrap;gap:12px;align-items:baseline;justify-content:space-between;margin-bottom:20px}
h1{font-size:1.5rem;margin:0}h2{font-size:1.1rem;margin:0 0 12px}.muted{color:var(--muted)}
.tabs{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px;padding:0;list-style:none}
.tabs button{border:1px solid var(--line);background:var(--card);color:var(--ink);padding:8px 14px;border-radius:999px;cursor:pointer;font:inherit}
.tabs button[aria-selected=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.grid{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));margin-bottom:16px}
.card{background:var(--card);border:1px solid var(--line);border-radius:12px;padding:16px}
.kpi{font-size:2rem;font-weight:700;line-height:1.1}.kpi small{font-size:.9rem;font-weight:400;color:var(--muted)}
.bar{display:flex;height:10px;border-radius:5px;overflow:hidden;background:var(--line);margin:10px 0 6px}
.bar span{display:block}.crit{background:var(--crit)}.maj{background:var(--maj)}.min{background:var(--min)}
.legend{display:flex;gap:12px;flex-wrap:wrap;font-size:.85rem;color:var(--muted)}
.dot{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:4px;vertical-align:-1px}
.filters{display:flex;flex-wrap:wrap;gap:12px;align-items:end;margin:8px 0 12px}
label{font-size:.85rem;color:var(--muted);display:flex;flex-direction:column;gap:4px}
select,input{font:inherit;padding:6px 8px;border:1px solid var(--line);border-radius:8px;background:var(--card);color:var(--ink);min-width:150px}
.table-wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;font-size:.92rem}
th,td{text-align:left;padding:8px 10px;border-bottom:1px solid var(--line);vertical-align:top}th{font-size:.8rem;color:var(--muted);font-weight:600}
.sev{font-weight:600;white-space:nowrap}.sev.critique{color:var(--crit)}.sev.majeur{color:var(--maj)}.sev.mineur{color:var(--min)}
.axis{white-space:nowrap}code{font-size:.85em;word-break:break-all}.src{font-size:.8rem;color:var(--muted);white-space:nowrap}
.spark{display:flex;gap:3px;align-items:end;height:48px;margin-top:8px}.spark i{display:block;width:14px;background:var(--muted);border-radius:2px 2px 0 0}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap}
.empty{padding:24px;text-align:center;color:var(--muted)}
</style>
</head>
<body>
<div class="wrap">
<header>
  <div><h1>Tableau de bord des audits</h1>
  <p class="muted" style="margin:4px 0 0">Accessibilité · Sécurité · Green IT. Généré par <code>dashboard.py</code> le __DATE__.</p></div>
</header>
<nav aria-label="Dépôts audités"><ul class="tabs" id="tabs" role="tablist"></ul></nav>
<main id="main"></main>
</div>
<script>
const DATA = __DATA__;
const AX = {accessibility:["Accessibilité","var(--a11y)"], security:["Sécurité","var(--sec)"], greenit:["Green IT","var(--green)"]};
const SEV = ["critique","majeur","mineur"], SEVC = {critique:"crit",majeur:"maj",mineur:"min"};
const esc = s => String(s ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
let current = 0;

function tabs(){
  const ul = document.getElementById("tabs");
  ul.innerHTML = DATA.map((r,i)=>`<li><button role="tab" aria-selected="${i===current}" data-i="${i}">${esc(r.name)} <span class="muted">(${r.findings.length})</span></button></li>`).join("");
  ul.querySelectorAll("button").forEach(b=>b.addEventListener("click",()=>{current=+b.dataset.i;render()}));
}

function bar(list){
  const n = list.length || 1;
  return `<div class="bar" role="img" aria-label="${SEV.map(s=>list.filter(f=>f.severity===s).length+" "+s).join(", ")}">`+
    SEV.map(s=>`<span class="${SEVC[s]}" style="width:${100*list.filter(f=>f.severity===s).length/n}%"></span>`).join("")+`</div>`;
}

function render(){
  tabs();
  const main = document.getElementById("main");
  if(!DATA.length){ main.innerHTML = '<p class="empty">Aucun audit dans results/.</p>'; return; }
  const r = DATA[current], F = r.findings, m = r.meta;
  const crit = F.filter(f=>f.severity==="critique").length;
  const hist = r.history.slice(-12);
  const hmax = Math.max(1,...hist.map(h=>h.total));
  main.innerHTML = `
  <section class="grid" aria-label="Synthèse">
    <div class="card"><div class="muted">Constats</div><div class="kpi">${F.length}</div>
      ${bar(F)}<div class="legend">${SEV.map(s=>`<span><i class="dot ${SEVC[s]}"></i>${F.filter(f=>f.severity===s).length} ${s}</span>`).join("")}</div></div>
    ${Object.entries(AX).map(([k,[lab,col]])=>{const L=F.filter(f=>f.axis===k);
      return `<div class="card"><div class="muted"><i class="dot" style="background:${col}"></i>${lab}</div><div class="kpi">${L.length}
      <small>${L.filter(f=>f.severity==="critique").length} critique(s)</small></div>${bar(L)}</div>`}).join("")}
    <div class="card"><div class="muted">Historique (${r.history.length} audit${r.history.length>1?"s":""})</div>
      <div class="spark" role="img" aria-label="Nombre de constats par audit : ${hist.map(h=>h.total).join(", ")}">
      ${hist.map(h=>`<i title="${esc(h.date)} : ${h.total}" style="height:${Math.max(4,48*h.total/hmax)}px"></i>`).join("")}</div>
      <div class="muted" style="font-size:.8rem">${esc(m.date)} · ${esc(m.model||"pré-scan")}${m.verifier?" + vérif. "+esc(m.verifier):""}</div></div>
  </section>
  <section class="card" aria-labelledby="t-list">
    <h2 id="t-list">Constats <span class="muted">· <a href="${esc(r.report)}">rapport complet</a></span></h2>
    <div class="filters">
      <label>Axe<select id="f-axis"><option value="">Tous</option>${Object.entries(AX).map(([k,[l]])=>`<option value="${k}">${l}</option>`).join("")}</select></label>
      <label>Sévérité<select id="f-sev"><option value="">Toutes</option>${SEV.map(s=>`<option>${s}</option>`).join("")}</select></label>
      <label>Recherche<input id="f-q" type="search" placeholder="fichier, mot-clé…"></label>
    </div>
    <p id="count" class="muted" aria-live="polite"></p>
    <div class="table-wrap"><table><caption class="sr-only">Constats filtrés</caption>
      <thead><tr><th scope="col">Sévérité</th><th scope="col">Axe</th><th scope="col">Emplacement</th><th scope="col">Problème</th><th scope="col">Correction</th><th scope="col">Source</th></tr></thead>
      <tbody id="rows"></tbody></table></div>
  </section>`;
  const fa=document.getElementById("f-axis"), fs=document.getElementById("f-sev"), fq=document.getElementById("f-q");
  const draw=()=>{
    const q=fq.value.trim().toLowerCase();
    const L=F.filter(f=>(!fa.value||f.axis===fa.value)&&(!fs.value||f.severity===fs.value)&&
      (!q||(f.file+" "+f.title+" "+f.fix).toLowerCase().includes(q)));
    document.getElementById("count").textContent = L.length+" constat(s) affiché(s)";
    document.getElementById("rows").innerHTML = L.map(f=>`<tr><td class="sev ${f.severity}">${f.severity}</td>
      <td class="axis">${AX[f.axis][0]}</td><td><code>${esc(f.file)}${f.line?":"+f.line:""}</code></td>
      <td>${esc(f.title)}</td><td>${esc(f.fix)}</td><td class="src">${f.sources.map(s=>s==="llm"?"agent":"pré-scan").join(" + ")}</td></tr>`).join("")
      || '<tr><td colspan="6" class="empty">Aucun constat pour ces filtres.</td></tr>';
  };
  [fa,fs].forEach(e=>e.addEventListener("change",draw)); fq.addEventListener("input",draw); draw();
}
render();
</script>
</body>
</html>
"""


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
        L.append(f"| [{r['name']}]({m['target']}) | {m['date']} | `{eng}` | {n('accessibility')} | {n('security')} | "
                 f"{n('greenit')} | {sum(f['severity'] == 'critique' for f in F)} | **{len(F)}** | "
                 f"[AUDIT.md]({r['name']}/AUDIT.md) · [JSON]({r['name']}/findings.json) |")
    L += ["", "Chaque dossier contient aussi `raw/` : prompts envoyés aux agents, réponses brutes et faux positifs écartés.", ""]
    (RESULTS / "README.md").write_text("\n".join(L))


def main():
    import datetime as dt
    repos = load()
    results_index(repos)
    data = json.dumps(repos, ensure_ascii=False).replace("</", "<\\/")
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(redact(PAGE.replace("__DATA__", data).replace("__DATE__", dt.datetime.now().strftime("%d/%m/%Y %H:%M"))))
    print(f"{OUT} ({len(repos)} dépôt(s), {sum(len(r['findings']) for r in repos)} constats, "
          f"{OUT.stat().st_size // 1024} Ko)")


if __name__ == "__main__":
    main()
