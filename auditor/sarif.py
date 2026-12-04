"""SARIF 2.1.0 export, the format read by GitHub Code Scanning (Security tab, annotations on pull requests)."""
import json
import re
from pathlib import Path

from .redact import redact_obj

LEVEL = {"critique": "error", "majeur": "warning", "mineur": "note"}
SECURITY_SEVERITY = {"critique": "9.0", "majeur": "6.0", "mineur": "3.0"}  # GitHub's critical/high/medium bands
AXIS_TAG = {"accessibility": "accessibilite", "security": "security", "greenit": "green-it"}
SCHEMA = "https://json.schemastore.org/sarif-2.1.0.json"


def rule_id(f: dict) -> str:
    if f.get("rule"):
        return f"{f['axis']}/{f['rule']}"
    slug = re.sub(r"[^a-z0-9]+", "-", f["title"].lower())[:50].strip("-")
    return f"{f['axis']}/agent/{slug or 'constat'}"


def to_sarif(meta: dict, findings: list[dict]) -> dict:
    rules, results = {}, []
    for f in findings:
        rid = rule_id(f)
        props = {"tags": [AXIS_TAG[f["axis"]], f["severity"]]}
        if f["axis"] == "security":
            props["security-severity"] = SECURITY_SEVERITY[f["severity"]]
        rules.setdefault(rid, {"id": rid, "name": rid.replace("/", "_"),
                               "shortDescription": {"text": f["title"][:120]},
                               "help": {"text": f["fix"] or f["title"]},
                               "defaultConfiguration": {"level": LEVEL[f["severity"]]},
                               "properties": props})
        loc = {"artifactLocation": {"uri": f["file"]}}
        if f.get("line"):
            loc["region"] = {"startLine": f["line"]}
        results.append({"ruleId": rid, "level": LEVEL[f["severity"]],
                        "message": {"text": f"{f['title']}\nCorrection : {f['fix']}" if f["fix"] else f["title"]},
                        "locations": [{"physicalLocation": loc}],
                        "properties": {"axe": f["axis"], "severite": f["severity"], "sources": f["sources"]}})
    tool = {"driver": {"name": "audit-agents", "informationUri": "https://github.com/barthossss/audit-agents",
                       "rules": list(rules.values())}}
    engine = " + ".join(x for x in (meta.get("model"), meta.get("verifier")) if x) or "pré-scan"
    return {"$schema": SCHEMA, "version": "2.1.0",
            "runs": [{"tool": tool, "results": results,
                      "properties": {"cible": meta.get("target"), "date": meta.get("date"), "moteur": engine}}]}


def write(out_dir: Path, meta: dict, findings: list[dict]):
    (out_dir / "findings.sarif").write_text(json.dumps(redact_obj(to_sarif(meta, findings)), ensure_ascii=False, indent=1))


if __name__ == "__main__":  # python3 -m auditor.sarif results/<dépôt>  : convertit un findings.json existant
    import sys
    d = Path(sys.argv[1])
    data = json.loads((d / "findings.json").read_text())
    write(d, data["meta"], data["findings"])
    print(d / "findings.sarif")
