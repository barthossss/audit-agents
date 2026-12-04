#!/usr/bin/env python3
"""Audit a code repository on 3 axes (accessibility, security, green IT) with one agent per axis.

    python3 audit.py <chemin-ou-url-git> [--model ollama/qwen3.5:4b] [--budget 45]
"""
import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from auditor import redact
from auditor import agents, backends, compare, inventory, merge, report, static_checks, verify

AXES = ["accessibility", "security", "greenit"]
HERE = Path(__file__).resolve().parent


def log(msg):
    print(msg, flush=True)


def keep_awake():
    """Re-run ourselves under systemd-inhibit so the laptop cannot sleep during a long audit."""
    if os.environ.get("AUDIT_AWAKE") or not shutil.which("systemd-inhibit"):
        return
    os.environ["AUDIT_AWAKE"] = "1"
    try:
        os.execvp("systemd-inhibit", ["systemd-inhibit", "--what=sleep:idle:handle-lid-switch", "--who=audit-agents",
                                      "--why=Audit en cours", sys.executable, *sys.argv])
    except OSError:
        pass  # no permission: carry on without it


def safe_name(name):
    """Repository name used in temporary and output paths: never empty, '.', '..' or containing a separator
    (an URL ending in '/..' would otherwise make the cleanup delete a parent directory)."""
    name = re.sub(r"[^A-Za-z0-9._-]", "_", name).strip(".") or "depot"
    return name


def git_head(path):
    """Commit (sha, ISO date) of the audited repository, None outside git."""
    r = subprocess.run(["git", "-C", str(path), "log", "-1", "--format=%H %cI"], capture_output=True, text=True)
    return dict(zip(("sha", "date"), r.stdout.split())) if r.returncode == 0 and r.stdout.strip() else None


def changed_since(work, prev_meta, commit):
    """Files modified between the previously audited commit and this one; empty when the code is identical.
    Older reports did not record the commit: if the current commit predates the previous audit, it is the same."""
    if not commit:
        return None
    prev_sha = prev_meta.get("commit")
    if not prev_sha:
        if commit["date"][:16].replace("T", " ") <= prev_meta.get("date", ""):
            prev_meta["commit"] = commit["sha"]  # inferred: the code has not moved since the previous audit
            return set()
        return None
    if prev_sha == commit["sha"]:
        return set()
    subprocess.run(["git", "-C", str(work), "fetch", "-q", "--deepen=200"], capture_output=True)
    r = subprocess.run(["git", "-C", str(work), "diff", "--name-only", prev_sha, commit["sha"]],
                       capture_output=True, text=True)
    return set(r.stdout.split()) if r.returncode == 0 else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="dossier local ou URL git du dépôt à auditer")
    ap.add_argument("--model", default="ollama/qwen3.5:4b",
                    help="moteur des agents d'axe : ollama/<modèle> (local via OpenCode), codex[/<modèle>], claude[/<modèle>]")
    ap.add_argument("--axes", default=",".join(AXES), help="axes à auditer, séparés par des virgules")
    ap.add_argument("--out", help="dossier de sortie (défaut : results/<nom-du-dépôt>)")
    ap.add_argument("--batch-kb", type=int, default=40, help="taille max de code par lot envoyé à un agent")
    ap.add_argument("--timeout", type=int, default=900, help="timeout d'un agent sur un lot, en secondes")
    ap.add_argument("--budget", type=float, default=0,
                    help="budget total en minutes (0 = illimité) : au-delà, plus aucun lot n'est lancé, "
                         "le temps restant est réparti entre les axes et le rapport est écrit avec ce qui a été fait")
    ap.add_argument("--static-only", action="store_true", help="pré-scan seul, sans LLM (secours, < 1 s)")
    ap.add_argument("--verifier", help="moteur de l'agent vérificateur (défaut : le même que --model), "
                                       "ex. claude, codex, ollama/qwen3.5:4b")
    ap.add_argument("--verify-passes", type=int, default=2,
                    help="passages du vérificateur nécessaires pour écarter un constat (défaut 2 : un rejet est revérifié)")
    ap.add_argument("--no-verify", action="store_true", help="ne pas lancer l'agent vérificateur des faux positifs")
    a = ap.parse_args()
    axes = [x.strip() for x in a.axes.split(",") if x.strip()]
    if not all(x in AXES for x in axes):
        ap.error(f"axes possibles : {AXES}")
    if not a.static_only:
        on_battery = any(Path(b, "status").read_text().strip() == "Discharging"
                         for b in Path("/sys/class/power_supply").glob("BAT*"))
        if on_battery and not any(t in a.model for t in ("4b", "2b", "0.8b")):
            log(f"⚠ Sur batterie avec {a.model} : GPU+CPU à fond, risque de coupure brutale. "
                "Branche le chargeur ou utilise --model ollama/qwen3.5:4b. (Le rapport est écrit après chaque lot.)")
        keep_awake()

    t0 = time.time()
    deadline = t0 + a.budget * 60 if a.budget else None
    tmp = Path(tempfile.mkdtemp(prefix="audit_"))
    if a.target.startswith(("http://", "https://", "git@")):
        name = safe_name(a.target.rstrip("/").rsplit("/", 1)[-1].removesuffix(".git"))
        log(f"Clonage de {a.target} ...")
        for attempt in range(1, 4):  # event Wi-Fi: retry before giving up
            shutil.rmtree(tmp / name, ignore_errors=True)
            if subprocess.run(["git", "clone", "--depth", "1", a.target, str(tmp / name)]).returncode == 0:
                break
            log(f"Échec du clonage (essai {attempt}/3), nouvelle tentative ...")
            time.sleep(3 * attempt)
        else:
            sys.exit(f"Impossible de cloner {a.target} : clone-le à la main puis passe le dossier local à audit.py")
    else:
        src = Path(a.target).resolve()
        if not src.is_dir():
            ap.error(f"{src} n'est pas un dossier")
        name = safe_name(src.name)
        # the agents run with --auto: they work on a copy so the audited repo is never modified
        shutil.copytree(src, tmp / name, symlinks=True,
                        ignore=shutil.ignore_patterns(".git", "node_modules", ".venv", "venv", "__pycache__"))
    work = tmp / name
    repo_git = work if (work / ".git").exists() else Path(a.target).resolve()  # local copies skip .git
    commit = git_head(repo_git)
    (work / "opencode.json").unlink(missing_ok=True)
    shutil.copy(HERE / "opencode.json", work / "opencode.json")
    # expertise skills (RGAA checklist, false-positive guide, contrast calculator) for the agents
    if (HERE / ".claude" / "skills").is_dir():
        shutil.copytree(HERE / ".claude" / "skills", work / ".claude" / "skills", dirs_exist_ok=True)

    out = Path(a.out) if a.out else HERE / "results" / name
    raw = out / "raw"
    previous = None  # last finished audit of this repository, to report what changed
    try:
        previous = json.loads((out / "findings.json").read_text())
        if previous["meta"].get("status") == "en cours":
            previous = None
    except (OSError, ValueError, KeyError):
        pass
    if raw.exists():
        shutil.rmtree(raw)
    # history.jsonl is kept across runs (tracking over time); everything else is regenerated
    raw.mkdir(parents=True)

    files = inventory.scan(work)
    text_files = [f for f in files if f.is_text]
    line_counts = {f.rel: ((work / f.rel).read_text(errors="replace").count("\n") + 1) if f.is_text else 0 for f in files}
    log(f"Inventaire : {len(files)} fichiers ({len(text_files)} texte), "
        f"{inventory.human(sum(f.size for f in files))}")

    static = [s for s in static_checks.run(work, files) if s["axis"] in axes]
    log(f"Pré-scan déterministe : {len(static)} constats")

    llm_findings, stats = [], {}
    state = {"status": "complet"}

    rejected = []

    meta_verifier = None if a.static_only or a.no_verify else (a.verifier or a.model)

    def write_report(final=False):
        llm_ok, dropped = merge.normalize(llm_findings, work, line_counts)
        static_ok, _ = merge.normalize(static, work, line_counts)
        findings = merge.dedupe(static_ok + llm_ok)  # static first so the pre-scan's exact location wins
        if final and not a.static_only and not a.no_verify:
            try:
                findings, rej = verify.verify(findings, work, a.verifier or a.model, log, deadline=deadline,
                                             passes=a.verify_passes)
                rejected.extend(rej)
            except KeyboardInterrupt:
                log("Vérification interrompue : constats gardés sans contre-vérification")
            (raw / "faux_positifs_ecartes.json").write_text(redact.redact(json.dumps(rejected, ensure_ascii=False, indent=2)))
        meta = {"target": a.target, "name": name, "date": dt.datetime.now().strftime("%Y-%m-%d %H:%M"),
                "model": None if a.static_only else a.model,
                "verifier": None if a.static_only or a.no_verify else (a.verifier or a.model), "axes": axes, "files": len(files),
                "text_files": len(text_files), "seconds": round(time.time() - t0, 1), "agent_stats": stats,
                "llm_findings": len(llm_ok), "static_findings": len(static_ok), "dropped": len(dropped),
                "rejected": len(rejected), "verify_passes": a.verify_passes, "status": state["status"] if final else "en cours",
                "commit": commit and commit["sha"],
                "models": {"agents": backends.resolved(None if a.static_only else a.model),
                           "verifier": backends.resolved(meta_verifier)}}
        comparison = None
        if final and previous:
            comparison = compare.compare(previous, {"meta": meta, "findings": findings},
                                         changed_since(repo_git, previous["meta"], commit))
            meta["comparison"] = compare.summary(comparison)
        report.write(out, meta, findings, compare.markdown(comparison, meta) if comparison else None)
        return findings, llm_ok, static_ok, dropped, meta

    write_report()  # a report exists from the very first second (pre-scan only)
    if not a.static_only:
        assets = inventory.heavy_assets(files)
        plan = [(axis, inventory.batches(inventory.files_for_axis(axis, files), a.batch_kb)) for axis in axes]
        try:
            for k, (axis, bs) in enumerate(plan):
                log(f"Agent {axis} : {sum(len(b) for b in bs)} fichiers en {len(bs)} lot(s)")
                # share what is left of the budget fairly between the remaining axes
                axis_deadline = None
                if deadline:  # 85 % of the budget for the axis agents, the rest for the verifier
                    axes_end = t0 + 0.85 * (deadline - t0)
                    axis_deadline = time.time() + max(0, axes_end - time.time()) / (len(plan) - k)

                def on_batch(items):
                    llm_findings.extend(items)
                    write_report()

                _, stats[axis] = agents.audit_axis(axis, bs, static, assets, work, a.model, a.timeout, raw, log,
                                                   deadline=axis_deadline, on_batch=on_batch)
                if stats[axis]["skipped"]:
                    state["status"] = "partiel (budget de temps atteint)"
        except KeyboardInterrupt:
            state["status"] = "partiel (interrompu)"
            log("\nInterrompu : écriture du rapport avec ce qui a déjà été audité ...")

    findings, llm_ok, static_ok, dropped, meta = write_report(final=True)
    report.append_history(out, meta, findings)
    shutil.rmtree(tmp, ignore_errors=True)
    log(f"\n{len(findings)} constats ({len(llm_ok)} agents, {len(static_ok)} pré-scan, "
        f"{len(dropped)} hallucinations et {len(rejected)} faux positifs écartés) en {meta['seconds'] / 60:.1f} min, audit {meta['status']}")
    log(f"Rapport : {out / 'AUDIT.md'}")


if __name__ == "__main__":
    sys.exit(main())
