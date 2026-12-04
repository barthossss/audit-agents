"""Known vulnerabilities of declared dependencies, from OSV.dev (the open database behind npm audit, pip-audit,
GitHub advisories). Cached on disk; returns None when offline so the pre-scan falls back to its static table."""
import json
import os
import re
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

API = "https://api.osv.dev/v1"
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "audit-agents" / "osv.json"
TIMEOUT = 8
RANK = {"CRITICAL": 3, "HIGH": 2, "MODERATE": 1, "MEDIUM": 1, "LOW": 0}


def _post(path, payload):
    req = urllib.request.Request(f"{API}/{path}", data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "audit-agents"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.load(r)


def _get(path):
    req = urllib.request.Request(f"{API}/{path}", headers={"User-Agent": "audit-agents"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
        return json.load(r)


def _vkey(v):
    return tuple(int(n) for n in re.findall(r"\d+", v)[:3])


def _summary(name, vulns):
    """Aggregate the advisories of one package: count, worst severity, CVE ids, first fully fixed version."""
    cves, worst, fixed = [], "LOW", []
    for v in vulns:
        cves += [a for a in v.get("aliases", []) if a.startswith("CVE-")]
        sev = str(v.get("database_specific", {}).get("severity", "LOW")).upper()
        worst = max(worst, sev, key=lambda s: RANK.get(s, 0))
        for aff in v.get("affected", []):
            if aff.get("package", {}).get("name", "").lower() != name.lower():
                continue
            fx = [e["fixed"] for r in aff.get("ranges", []) for e in r.get("events", []) if "fixed" in e]
            if fx:
                fixed.append(min(fx, key=_vkey))
    return {"count": len(vulns), "severity": worst, "cves": sorted(set(cves))[:4],
            "fixed": max(fixed, key=_vkey) if fixed else None}


def lookup(deps: list[tuple[str, str, str]]) -> dict | None:
    """deps: [(ecosystem 'npm'|'PyPI', name, version)] -> {(eco, name, version): summary or None}.
    Returns None if OSV.dev cannot be reached (offline mode, or AUDIT_OFFLINE=1)."""
    if not deps:
        return {}
    if os.environ.get("AUDIT_OFFLINE"):
        return None
    try:
        cache = json.loads(CACHE.read_text())
    except (OSError, ValueError):
        cache = {}
    key = lambda d: f"{d[0]}:{d[1]}@{d[2]}"
    todo = [d for d in deps if key(d) not in cache]
    if todo:
        try:
            res = _post("querybatch", {"queries": [{"package": {"name": n, "ecosystem": e}, "version": v}
                                                   for e, n, v in todo]})["results"]
            with ThreadPoolExecutor(max_workers=8) as pool:
                for d, r in zip(todo, res):
                    ids = [v["id"] for v in r.get("vulns", [])]
                    details = list(pool.map(lambda i: _get(f"vulns/{i}"), ids[:25]))
                    cache[key(d)] = _summary(d[1], details) if details else None
        except (OSError, ValueError, KeyError):
            return None
        try:
            CACHE.parent.mkdir(parents=True, exist_ok=True)
            CACHE.write_text(json.dumps(cache))
        except OSError:
            pass
    return {d: cache.get(key(d)) for d in deps}
