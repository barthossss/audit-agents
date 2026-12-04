"""Verifier agent: re-reads the cited code for each finding of the axis agents and rejects false positives.

Small models over-report (an `ORDER BY` fed by a whitelist flagged as SQL injection, a `.env.example`
flagged as a leak...). The jury reads the reports, so every claim the axis agents make is checked
against the code it cites, by a second agent with a narrow, single question.
"""
import json
import re
import tempfile
import urllib.request
from pathlib import Path

from . import backends

OLLAMA = "http://127.0.0.1:11434/api/chat"
AXIS_NAMES = {"accessibility": "accessibilité", "security": "sécurité", "greenit": "Green IT / écoconception"}

SYSTEM = """Tu es un relecteur d'audit de code, expert et sceptique. On te donne un constat d'audit et le code cité.
Ta seule tâche : dire si le constat est VRAI dans ce code précis.

C'est un FAUX POSITIF si par exemple :
- le problème n'apparaît pas dans le code montré (ex : on dit « pas de <title> » alors qu'il y en a un) ;
- la donnée est déjà validée, échappée, paramétrée ou issue d'une liste blanche (ex : colonne SQL choisie dans un objet constant) ;
- c'est un fichier d'exemple (.env.example, fixture de test) avec des valeurs factices ;
- l'erreur est seulement journalisée côté serveur et le client reçoit un message générique ;
- innerHTML reçoit une chaîne constante ou vide (pas de donnée externe) ;
- une route publique en lecture seule est signalée comme « sans authentification » alors qu'elle doit être publique ;
- le constat ne relève PAS de l'axe indiqué (ex : un alt manquant classé en sécurité ou en Green IT).

Réponds UNIQUEMENT en JSON : {"verdict": "confirme" ou "faux_positif", "severite": "critique|majeur|mineur", "raison": "une phrase"}"""


def excerpt(root: Path, rel: str, line, radius=12, whole_max=4000) -> str:
    try:
        lines = (root / rel).read_text(errors="replace").splitlines()
    except OSError:
        return ""
    text = "\n".join(lines)
    if line is None or len(text) <= whole_max:
        lo, hi = 0, len(lines) if len(text) <= whole_max else min(len(lines), 120)
    else:
        lo, hi = max(0, line - 1 - radius), min(len(lines), line + radius)
    return "\n".join(f"{i + 1:4d}  {lines[i]}" for i in range(lo, hi))


def ask(model: str, prompt: str, timeout=180) -> dict:
    if backends.engine(model)[0] != "ollama":  # cloud verifier (Claude / Codex), no tools: the code is in the prompt
        with tempfile.TemporaryDirectory() as d:
            text, _, _, _ = backends.run(model, SYSTEM + "\n\n" + prompt, Path(d), timeout, tools=False, log=lambda m: None)
        m = re.search(r"\{[^{}]*\"verdict\"[^{}]*\}", text, re.S)
        return json.loads(m.group(0)) if m else {}
    model = model.split("/", 1)[1] if model.startswith("ollama/") else model
    body = json.dumps({"model": model, "stream": False, "format": "json", "think": False,
                       "options": {"temperature": 0},
                       "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]}).encode()
    req = urllib.request.Request(OLLAMA, data=body, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        content = json.loads(r.read())["message"]["content"]
    m = re.search(r"\{.*\}", content, re.S)
    return json.loads(m.group(0)) if m else {}


def check_one(f: dict, root: Path, model: str, deadline=None) -> str:
    """Ask the verifier about one finding. Returns 'kept' or 'rejected' (and annotates f)."""
    import time
    if deadline and time.time() > deadline:
        f["verification"] = "non vérifié (budget)"
        return "kept"
    code = excerpt(root, f["file"], f["line"])
    prompt = (f"Axe : {AXIS_NAMES[f['axis']]}\nConstat : {f['title']}\nCorrection proposée : {f['fix']}\n"
              f"Fichier : {f['file']}" + (f", ligne {f['line']}" if f["line"] else "") +
              f"\n\nCode :\n```\n{code}\n```")
    try:
        v = ask(model, prompt)
    except Exception as e:  # noqa: BLE001 - keep the finding if the verifier fails
        f["verification"] = f"non vérifié ({type(e).__name__})"
        return "kept"
    f["verification"] = str(v.get("raison", ""))[:300]
    if "faux" in str(v.get("verdict", "")).lower():
        return "rejected"
    sev = str(v.get("severite", "")).lower()
    if sev in ("critique", "majeur", "mineur"):
        f["severity"] = sev
    return "kept"


def check_n(f: dict, root: Path, model: str, deadline=None, passes: int = 1) -> str:
    """A finding is rejected only if `passes` independent checks all call it a false positive: one verdict of
    an LLM is noisy, and losing a true positive costs more than keeping a doubtful finding."""
    reasons = []
    for _ in range(max(1, passes)):
        if check_one(f, root, model, deadline) == "kept":
            if reasons:
                f["verification"] = f"confirmé au passage {len(reasons) + 1} (rejeté avant : {reasons[0][:150]})"
            return "kept"
        reasons.append(f.get("verification", ""))
    f["verification"] = f"rejeté par {len(reasons)} passage(s) : {reasons[-1]}"[:300]
    return "rejected"


def verify(findings: list[dict], root: Path, model: str, log, deadline=None, passes: int = 1) -> tuple[list[dict], list[dict]]:
    """Check the LLM-only findings. Findings confirmed by the deterministic pre-scan are kept as is.
    Returns (kept, rejected); on any error a finding is kept (never lose a true positive to a crash).
    Cloud verifiers run 4 checks in parallel; a local model runs them one by one (single GPU)."""
    from concurrent.futures import ThreadPoolExecutor
    todo = [f for f in findings if f["sources"] == ["llm"]]
    log(f"Agent vérificateur ({model}) : {len(todo)} constats à contre-vérifier"
        + (f", rejet confirmé par {passes} passages" if passes > 1 else ""))
    workers = 1 if backends.engine(model)[0] == "ollama" else 4
    with ThreadPoolExecutor(max_workers=workers) as pool:
        verdicts = dict(zip(map(id, todo), pool.map(lambda f: check_n(f, root, model, deadline, passes), todo)))
    kept = [f for f in findings if verdicts.get(id(f), "kept") == "kept"]
    rejected = [f for f in findings if verdicts.get(id(f)) == "rejected"]
    log(f"Agent vérificateur : {len(rejected)} faux positif(s) écarté(s), {len(kept)} constats conservés")
    return kept, rejected
