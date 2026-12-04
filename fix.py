#!/usr/bin/env python3
"""From audit to fixes: GitHub issues + one fix pull request per axis, on YOUR fork of the audited repo.

    python3 fix.py results/<dépôt> [--min-severity majeur] [--engine codex] [--dry-run] [--issues-only]

1. forks the audited repository on your account (never writes to the original repository);
2. opens one issue per finding (critique/majeur by default), labelled by axis and severity, idempotently;
3. for each axis, lets a coding agent (Codex by default) apply the suggested fixes on a branch of the fork,
   then opens a pull request on the fork that closes the corresponding issues;
4. checks each fix branch automatically (syntax of modified files, pre-scan before/after) and reports it in the PR.

    python3 fix.py results/<dépôt> --check-prs    # (re)vérifie les PR existantes et commente le résultat
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from auditor import backends, checkfix, compare, ghproject
from auditor.inventory import MEDIA

AXES = {"accessibility": ("accessibilite", "3b5bdb", "Accessibilité"),
        "security": ("securite", "c2255c", "Sécurité"),
        "greenit": ("green-it", "2b8a3e", "Green IT")}
SEVS = {"critique": "b42318", "majeur": "b54708", "mineur": "7a6a00"}
ORDER = ["critique", "majeur", "mineur"]


def gh(*args, check=True, input=None) -> str:
    p = subprocess.run(["gh", *args], capture_output=True, text=True, input=input)
    if check and p.returncode != 0:
        raise SystemExit(f"gh {' '.join(args[:3])} … a échoué : {p.stderr.strip()[:400]}")
    return p.stdout.strip()


def git(*args, cwd) -> str:
    p = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} a échoué : {p.stderr.strip()[:400]}")
    return p.stdout.strip()


def marker(f) -> str:
    key = f"{f['axis']}|{f['file']}|{f['line']}|{f['title']}"
    return "audit-agents:" + hashlib.sha256(key.encode()).hexdigest()[:12]


def issue_body(f, fork, branch) -> str:
    loc = f"{f['file']}" + (f"#L{f['line']}" if f["line"] else "")
    src = " + ".join("agent LLM (contre-vérifié)" if s == "llm" else "pré-scan déterministe" for s in f["sources"])
    return (f"**Axe** : {AXES[f['axis']][2]}  \n**Sévérité** : {f['severity']}  \n"
            f"**Emplacement** : [`{f['file']}{':' + str(f['line']) if f['line'] else ''}`]"
            f"(https://github.com/{fork}/blob/{branch}/{loc})\n\n"
            f"### Problème\n{f['title']}\n\n### Correction proposée\n{f['fix']}\n\n"
            f"<sub>Détecté par [audit-agents](https://github.com/{fork.split('/')[0]}/audit-agents) · source : {src}</sub>\n"
            f"<!-- {marker(f)} -->")


FIX_PROMPT = """Tu corriges des problèmes d'audit ({axis}) dans ce dépôt. Pour CHAQUE issue ci-dessous, applique la
correction proposée avec la modification la plus petite et la plus sûre possible, dans le style du code existant.

Règles :
- Ne modifie que ce qui est nécessaire à ces issues ; aucun refactoring, aucune autre amélioration.
- Ne casse pas le fonctionnement : garde les mêmes routes, noms et comportements visibles (sauf la faille corrigée).
- Secret commité : retire la valeur du code (lecture depuis process.env), supprime le fichier .env du dépôt,
  ajoute-le au .gitignore et crée un .env.example avec des valeurs factices.
- Fichier binaire (image, vidéo) : ne le modifie pas ; corrige seulement le code qui l'utilise si c'est pertinent
  (loading="lazy", dimensions, format).
- Si une issue ne peut pas être corrigée proprement dans le code, ne fais rien pour elle.
- Ne lance pas npm install et n'ajoute pas de dépendance sauf si la correction l'exige explicitement.

Issues :
{issues}

À la fin, réponds avec une ligne par issue : `#numéro : corrigé` ou `#numéro : non corrigé (raison)`."""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("result_dir", help="dossier de résultats d'un audit (contient findings.json)")
    ap.add_argument("--min-severity", default="majeur", choices=ORDER)
    ap.add_argument("--engine", default="codex", help="agent qui écrit les correctifs : codex[/modèle] ou claude[/modèle]")
    ap.add_argument("--issues-only", action="store_true", help="créer les issues sans proposer de PR")
    ap.add_argument("--project", action="store_true",
                    help="un GitHub Project par dépôt audité, lié au fork, avec toutes ses issues (champs Axe, Sévérité)")
    ap.add_argument("--dry-run", action="store_true", help="afficher le plan sans rien créer")
    ap.add_argument("--timeout", type=int, default=1200)
    ap.add_argument("--check-prs", action="store_true", help="vérifier les PR de correctifs existantes et commenter")
    a = ap.parse_args()

    res = Path(a.result_dir)
    data = json.loads((res / "findings.json").read_text())
    target = data["meta"]["target"]
    m = re.search(r"github\.com[/:]([^/]+)/([^/.]+)", target)
    if not m:
        sys.exit(f"{target} n'est pas un dépôt GitHub")
    upstream = f"{m.group(1)}/{m.group(2)}"
    me = gh("api", "user", "--jq", ".login")
    fork = f"{me}/{m.group(2)}"
    keep = ORDER[:ORDER.index(a.min_severity) + 1]
    findings = [f for f in data["findings"] if f["severity"] in keep]
    print(f"{upstream} → fork {fork} : {len(findings)} constat(s) {'/'.join(keep)}")
    if a.check_prs:
        return check_prs(fork)
    if a.dry_run:
        for f in findings:
            print(f"  [{f['axis']}/{f['severity']}] {f['file']}:{f['line']} {f['title'][:90]}")
        return

    # 1. fork (idempotent) and safety check: we only ever write to a repository we own
    if gh("repo", "view", fork, "--json", "name", check=False) == "":
        gh("repo", "fork", upstream, "--clone=false", "--default-branch-only")
    info = json.loads(gh("repo", "view", fork, "--json", "owner,isFork,defaultBranchRef,parent"))
    if info["owner"]["login"] != me or not info["isFork"]:
        sys.exit(f"Sécurité : {fork} n'est pas un fork appartenant à {me}, arrêt.")
    branch = info["defaultBranchRef"]["name"]
    gh("repo", "edit", fork, "--enable-issues")

    # 2. labels + issues (idempotent thanks to a hidden marker in each issue body)
    for ax, (name, color, label) in AXES.items():
        gh("label", "create", name, "--repo", fork, "--color", color, "--description", label, "--force")
    for sev, color in SEVS.items():
        gh("label", "create", sev, "--repo", fork, "--color", color, "--force")
    sync_issues(fork, branch, findings, data["meta"])
    by_axis = {}
    for f in findings:
        by_axis.setdefault(f["axis"], []).append(f)
    links = {"upstream": f"https://github.com/{upstream}", "mirror": f"https://github.com/{fork}", "branch": branch,
             "issues": f"https://github.com/{fork}/issues"}
    if a.project:
        links["project"] = ghproject.sync(fork, me, findings, log=print)
    (res / "github.json").write_text(json.dumps(links, indent=2))  # read by dashboard.py
    (res / "issues.json").write_text(json.dumps(
        [{"issue": f["issue"], "axis": f["axis"], "severity": f["severity"], "file": f["file"], "line": f["line"],
          "title": f["title"]} for f in findings], ensure_ascii=False, indent=2))
    if a.issues_only:
        return

    # 3. one fix branch + pull request per axis, on the fork only
    prs = []
    with tempfile.TemporaryDirectory(prefix="fix_") as tmp:
        repo = Path(tmp) / m.group(2)
        git("clone", "--quiet", f"https://github.com/{fork}.git", str(repo), cwd=tmp)
        for ax, items in by_axis.items():
            fixable = [f for f in items if Path(f["file"]).suffix.lower() not in MEDIA]
            if not fixable:
                continue
            head = f"audit/{AXES[ax][0]}"
            git("checkout", "--quiet", branch, cwd=repo)
            git("checkout", "--quiet", "-B", head, cwd=repo)
            issues = "\n".join(f"- #{f['issue']} [{f['severity']}] {f['file']}" + (f":{f['line']}" if f["line"] else "") +
                               f" — {f['title']}\n  Correction proposée : {f['fix']}" for f in fixable)
            print(f"\n{AXES[ax][2]} : {len(fixable)} issue(s) → {a.engine} écrit les correctifs …")
            text, secs, status = fix_with_agent(a.engine, FIX_PROMPT.format(axis=AXES[ax][2], issues=issues), repo, a.timeout)
            git("add", "-A", cwd=repo)
            if not git("status", "--porcelain", cwd=repo):
                print(f"  aucun changement ({status}, {secs:.0f}s)")
                continue
            stat = git("diff", "--cached", "--stat", cwd=repo)
            closes = ", ".join(f"#{f['issue']}" for f in fixable)
            git("-c", "user.name=audit-agents", "-c", f"user.email={me}@users.noreply.github.com", "commit", "--quiet",
                "-m", f"fix({AXES[ax][0]}): corrections d'audit {AXES[ax][2]}\n\nRéf. {closes}", cwd=repo)
            git("push", "--quiet", "--force", "origin", head, cwd=repo)
            report = "\n".join(l for l in text.splitlines() if re.match(r"\s*[-*]?\s*`?#\d+", l))[:3000]
            verification = checkfix.markdown(checkfix.check(repo, branch, head, ax), ax)
            body = (f"Corrections proposées par l'agent `{a.engine}` pour les issues {AXES[ax][2]} de l'audit.\n\n"
                    + "\n".join(f"Closes #{f['issue']}" for f in fixable)
                    + f"\n\n### Compte rendu de l'agent\n{report or '_(voir le diff)_'}\n\n### Fichiers modifiés\n```\n{stat}\n```\n\n"
                    + verification + "\n\n"
                    "> **Attention** : correctifs générés automatiquement : à relire et tester avant fusion.")
            existing_pr = gh("pr", "list", "--repo", fork, "--head", head, "--state", "open", "--json", "url", "--jq", ".[0].url", check=False)
            url = existing_pr or gh("pr", "create", "--repo", fork, "--base", branch, "--head", head,
                                    "--title", f"{AXES[ax][2]} : corrections de l'audit ({len(fixable)} issues)",
                                    "--body-file", "-", input=body)
            prs.append(url)
            print(f"  PR : {url}")
    (res / "pull_requests.json").write_text(json.dumps(prs, indent=2))
    print(f"\n{len(findings)} issue(s), {len(prs)} PR sur https://github.com/{fork}")


LABEL_AXIS = {v[0]: k for k, v in AXES.items()}
GONE = ("non-retrouve", "8c8c8c", "Constat absent du dernier audit : à confirmer")
GONE_MARK = "<!-- audit-agents:gone -->"


def parse_issue(i):
    """Rebuild the finding behind an issue of ours (axis, severity, file, line, title) from its labels and body."""
    names = [l["name"] for l in i.get("labels", [])]
    loc = re.search(r"\*\*Emplacement\*\* : \[`([^`:]+)(?::(\d+))?`\]", i["body"] or "")
    title = re.search(r"### Problème\n(.+)", i["body"] or "")
    return {"axis": next((LABEL_AXIS[n] for n in names if n in LABEL_AXIS), None),
            "severity": next((n for n in names if n in SEVS), None), "number": i["number"], "state": i["state"],
            "labels": names, "file": loc and loc.group(1), "line": loc and loc.group(2) and int(loc.group(2)),
            "title": title.group(1).strip() if title else i["title"]}


def sync_issues(fork, branch, findings, meta):
    """One issue per finding, without duplicates across audits: a finding is paired with an existing issue by the
    same matching as the audit comparison (auditor/compare.py), so a reworded finding keeps its issue. Severity
    labels follow the latest audit; open issues whose finding was not found again are labelled, never closed."""
    existing = json.loads(gh("issue", "list", "--repo", fork, "--state", "all", "--limit", "500",
                             "--json", "number,body,labels,state,title"))
    ours = [x for x in map(parse_issue, (i for i in existing if "audit-agents:" in (i["body"] or ""))) if x["axis"]]
    pairs, new, missing = compare.pair(ours, findings)
    gh("label", "create", GONE[0], "--repo", fork, "--color", GONE[1], "--description", GONE[2], "--force")
    for old, f in pairs:
        f["issue"] = old["number"]
        edit = []
        if old["severity"] != f["severity"]:
            edit += ["--add-label", f["severity"]] + (["--remove-label", old["severity"]] if old["severity"] else [])
        if GONE[0] in old["labels"]:
            edit += ["--remove-label", GONE[0]]
        if edit:
            gh("issue", "edit", str(old["number"]), "--repo", fork, *edit, check=False)
        print(f"  issue #{f['issue']} (existante) [{f['axis']}/{f['severity']}] {f['title'][:70]}")
    for f in new:
        url = gh("issue", "create", "--repo", fork, "--title", f"[{AXES[f['axis']][2]}] {f['title'][:180]}",
                 "--label", f"{AXES[f['axis']][0]},{f['severity']}", "--body-file", "-",
                 input=issue_body(f, fork, branch))
        f["issue"] = int(url.rstrip("/").rsplit("/", 1)[-1])
        print(f"  issue #{f['issue']} (nouvelle) [{f['axis']}/{f['severity']}] {f['title'][:70]}")
    engine = (meta.get("models") or {}).get("agents") or meta.get("model")
    for old in missing:
        if old["state"] == "OPEN" and GONE[0] not in old["labels"]:
            gh("issue", "edit", str(old["number"]), "--repo", fork, "--add-label", GONE[0], check=False)
            gh("issue", "comment", str(old["number"]), "--repo", fork, "--body",
               f"Constat non retrouvé par l'audit du {meta['date']} (`{engine}`), sur le même code. "
               f"Il reste ouvert : à confirmer par une relecture.\n{GONE_MARK}", check=False)
            print(f"  issue #{old['number']} non retrouvée → label {GONE[0]}")
    print(f"{len(pairs)} issue(s) reprise(s), {len(new)} créée(s), {len(missing)} sans constat correspondant")


CHECK_MARK = "<!-- audit-agents:check -->"


def check_prs(fork):
    """Run the automatic checks on every open fix PR of the fork and post the result as a comment (once)."""
    by_label = {v[0]: k for k, v in AXES.items()}
    prs = json.loads(gh("pr", "list", "--repo", fork, "--state", "open", "--json", "number,headRefName,baseRefName,url"))
    prs = [p for p in prs if p["headRefName"].startswith("audit/") and p["headRefName"][6:] in by_label]
    with tempfile.TemporaryDirectory(prefix="check_") as tmp:
        repo = Path(tmp) / "repo"
        git("clone", "--quiet", f"https://github.com/{fork}.git", str(repo), cwd=tmp)
        for p in prs:
            ax = by_label[p["headRefName"][6:]]
            git("fetch", "--quiet", "origin", f"{p['headRefName']}:{p['headRefName']}", cwd=repo)
            res = checkfix.check(repo, f"origin/{p['baseRefName']}", p["headRefName"], ax)
            body = checkfix.markdown(res, ax) + "\n" + CHECK_MARK
            done = gh("pr", "view", str(p["number"]), "--repo", fork, "--json", "comments", "--jq",
                      f'[.comments[].body | select(contains("{CHECK_MARK}"))] | length')
            # one check comment per PR, updated in place on each run (it is the last comment we posted)
            edit = [] if done == "0" else ["--edit-last"]
            gh("pr", "comment", str(p["number"]), "--repo", fork, "--body-file", "-", *edit, input=body)
            errors = sum(s[1] == "erreur" for s in res["syntax"])
            print(f"PR #{p['number']} ({AXES[ax][2]}) : syntaxe {errors} erreur(s), pré-scan {res['before']} → "
                  f"{res['remaining']}, {len(res['introduced'])} introduit(s){'' if done == '0' else ' (commentaire mis à jour)'}")


def fix_with_agent(engine, prompt, repo, timeout):
    kind, name = backends.engine(engine)
    if kind == "codex":  # write access limited to the fork's clone
        cmd = [backends.CODEX, "exec", "--skip-git-repo-check", "--ephemeral", "--sandbox", "workspace-write", "-C", str(repo)]
        cmd += (["-m", name] if name else []) + [prompt]
    elif kind == "claude":
        cmd = [backends.CLAUDE, "-p", "--no-session-persistence", "--strict-mcp-config",
               "--allowedTools", "Read,Glob,Grep,Edit,Write", "--disallowedTools", "Bash,WebFetch,WebSearch"]
        cmd += (["--model", name] if name else []) + ["--", prompt]
    else:
        raise SystemExit("--engine : codex[/modèle] ou claude[/modèle]")
    import time
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=repo, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
        return p.stdout, time.time() - t0, f"exit {p.returncode}"
    except subprocess.TimeoutExpired:
        return "", time.time() - t0, "timeout"


if __name__ == "__main__":
    main()
