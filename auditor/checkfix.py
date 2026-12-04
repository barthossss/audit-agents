"""Automatic checks of a fix branch, before a human reviews it:
1. syntax of every modified file (node --check, py_compile, JSON parsing);
2. deterministic pre-scan on the base and on the fix branch: which findings disappeared, which appeared.
The LLM-only findings cannot be checked this way: the report says so instead of pretending."""
import json
import py_compile
import shutil
import subprocess
from collections import Counter
from pathlib import Path

from . import inventory, static_checks

AXIS_NAMES = {"accessibility": "Accessibilité", "security": "Sécurité", "greenit": "Green IT"}


def _git(repo, *args):
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True).stdout


def syntax(repo: Path, files: list[str]) -> list[tuple[str, str, str]]:
    """[(file, 'ok'|'erreur'|'non vérifié', detail)] for the modified text files."""
    out = []
    node = shutil.which("node")
    for rel in files:
        p = repo / rel
        if not p.exists():
            out.append((rel, "ok", "supprimé"))
            continue
        ext = p.suffix.lower()
        try:
            if ext in (".js", ".mjs", ".cjs") and node:
                r = subprocess.run([node, "--check", str(p)], capture_output=True, text=True, timeout=30)
                out.append((rel, "ok" if r.returncode == 0 else "erreur", r.stderr.strip().splitlines()[-1] if r.returncode else ""))
            elif ext == ".py":
                py_compile.compile(str(p), doraise=True)
                out.append((rel, "ok", ""))
            elif ext == ".json":
                json.loads(p.read_text())
                out.append((rel, "ok", ""))
            else:
                out.append((rel, "non vérifié", f"pas de vérificateur pour {ext or 'ce fichier'}"))
        except (py_compile.PyCompileError, ValueError) as e:
            out.append((rel, "erreur", str(e).splitlines()[0][:200]))
    return out


def prescan(repo: Path, axis: str) -> Counter:
    files = inventory.scan(repo)
    return Counter((f["rule"], f["file"], f["title"]) for f in static_checks.run(repo, files) if f["axis"] == axis)


def check(repo: Path, base: str, head: str, axis: str) -> dict:
    """repo: a git clone where both refs exist. Leaves `head` checked out."""
    changed = [l for l in _git(repo, "diff", "--name-only", f"{base}...{head}").splitlines() if l]
    _git(repo, "checkout", "--quiet", base)
    before = prescan(repo, axis)
    _git(repo, "checkout", "--quiet", head)
    after = prescan(repo, axis)
    return {"syntax": syntax(repo, changed), "resolved": sorted((before - after).elements()),
            "introduced": sorted((after - before).elements()), "remaining": sum(after.values()), "before": sum(before.values())}


def markdown(res: dict, axis: str) -> str:
    syn = res["syntax"]
    errors = [s for s in syn if s[1] == "erreur"]
    L = ["### Vérification automatique", "",
         f"**Syntaxe des fichiers modifiés** : {sum(s[1] == 'ok' for s in syn)} ok, {len(errors)} en erreur, "
         f"{sum(s[1] == 'non vérifié' for s in syn)} non vérifiables (gabarits, CSS…)."]
    L += [f"- `{f}` : {d}" for f, _, d in errors]
    L += ["", f"**Pré-scan déterministe ({AXIS_NAMES[axis]})** : {res['before']} constat(s) avant, {res['remaining']} après."]
    if res["resolved"]:
        L += ["", "Résolus :"] + [f"- `{f}` : {t}" for _, f, t in res["resolved"]]
    if res["introduced"]:
        L += ["", "**Introduits par la correction** (à examiner) :"] + [f"- `{f}` : {t}" for _, f, t in res["introduced"]]
    L += ["", "<sub>Les constats trouvés par les agents seuls (logique métier, contexte) ne sont pas vérifiables par des "
              "règles : ils restent à relire. Les tests du projet ne sont pas lancés (dépendances non installées).</sub>"]
    return "\n".join(L)
