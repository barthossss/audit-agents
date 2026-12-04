"""Validate the agents' findings against the real repository, normalize them and deduplicate."""
import re
from pathlib import Path

SEVERITIES = ["critique", "majeur", "mineur"]
SEV_ALIASES = {
    "critique": "critique", "critical": "critique", "critic": "critique", "high": "majeur", "haute": "majeur",
    "élevée": "majeur", "elevee": "majeur", "majeur": "majeur", "major": "majeur", "majeure": "majeur",
    "medium": "majeur", "moyenne": "majeur", "moyen": "majeur", "mineur": "mineur", "minor": "mineur",
    "mineure": "mineur", "low": "mineur", "faible": "mineur", "info": "mineur",
}


def norm_sev(s) -> str:
    s = str(s or "").strip().lower()
    return SEV_ALIASES.get(s, next((v for k, v in SEV_ALIASES.items() if k in s), "mineur"))


def resolve_file(raw: str, known: dict[str, int]) -> str | None:
    """Map whatever path the model wrote to a real file of the repo (or None if hallucinated)."""
    p = str(raw or "").strip().strip("`'\"").replace("\\", "/")
    p = re.sub(r"^(\./|/)+", "", p)
    p = re.sub(r":\d+$", "", p)
    if p in known:
        return p
    cands = [k for k in known if k.endswith("/" + p) or p.endswith("/" + k)]
    if not cands and "/" not in p:
        cands = [k for k in known if k.rsplit("/", 1)[-1] == p]
    return cands[0] if len(cands) == 1 else None


def normalize(findings, root: Path, line_counts: dict[str, int]):
    kept, dropped = [], []
    for f in findings:
        rel = resolve_file(f.get("file"), line_counts)
        if not rel:
            dropped.append(f)
            continue
        line = f.get("line")
        try:
            line = int(str(line).split("-")[0]) if line not in (None, "", "-") else None
        except ValueError:
            line = None
        n = line_counts[rel]
        if line is not None and (line < 1 or (n and line > n)):
            line = None
        kept.append({
            "axis": f["axis"], "severity": norm_sev(f.get("severity")), "file": rel, "line": line,
            "title": str(f.get("title") or f.get("issue") or f.get("problem") or "").strip()[:300],
            "fix": str(f.get("fix") or f.get("correction") or f.get("recommendation") or "").strip()[:500],
            "rule": f.get("rule"), "sources": list(f.get("sources", [])),
        })
    return kept, dropped


STOP = set("le la les un une des de du d l à a au aux et ou en dans sur pour par avec sans non pas est the of in to is".split())


def words(t):
    return {w for w in re.findall(r"[a-zà-ÿ0-9_]{3,}", t.lower()) if w not in STOP}


def same(a, b) -> bool:
    if a["axis"] != b["axis"] or a["file"] != b["file"]:
        return False
    near = 6 if bool(a.get("rule")) != bool(b.get("rule")) else 2  # a CSS rule spans a few lines
    if a["line"] and b["line"] and abs(a["line"] - b["line"]) > near:
        return False
    if a.get("rule") and b.get("rule"):  # two pre-scan findings: same rule at the same place only
        return a["rule"] == b["rule"] and a["line"] == b["line"]
    if bool(a.get("rule")) != bool(b.get("rule")) and a["line"] is not None and a["line"] == b["line"]:
        return True  # pre-scan + agent pointing at the same line of the same axis: same problem
    wa, wb = words(a["title"]), words(b["title"])
    overlap = len(wa & wb) / max(1, min(len(wa), len(wb)))
    return overlap >= 0.34 or (a["line"] is not None and a["line"] == b["line"] and overlap >= 0.2)


def dedupe(findings):
    out = []
    for f in findings:
        for g in out:
            if same(f, g):
                g["sources"] = sorted(set(g["sources"]) | set(f["sources"]))
                if SEVERITIES.index(f["severity"]) < SEVERITIES.index(g["severity"]):
                    g["severity"] = f["severity"]
                if len(f["fix"]) > len(g["fix"]) and "llm" in f["sources"]:
                    g["fix"] = f["fix"]
                g["line"] = g["line"] or f["line"]
                break
        else:
            out.append(dict(f))
    key = lambda f: (["accessibility", "security", "greenit"].index(f["axis"]),
                     SEVERITIES.index(f["severity"]), f["file"], f["line"] or 0)
    return sorted(out, key=key)
