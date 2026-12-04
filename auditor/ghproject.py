"""One GitHub Project per audited repository, linked to the fork, holding every audit issue.

Each item gets the fields Axe and Sévérité (single select) so the board can be grouped and filtered, and the
Status Todo. Idempotent: the project is found by title, existing items and fields are reused.
"""
import json
import subprocess

AXE = {"accessibility": "Accessibilité", "security": "Sécurité", "greenit": "Green IT"}
SEV = {"critique": "Critique", "majeur": "Majeur", "mineur": "Mineur"}


def _gh(*args, check=True):
    p = subprocess.run(["gh", *args], capture_output=True, text=True)
    if check and p.returncode:
        raise RuntimeError(f"gh {' '.join(args[:3])} … : {p.stderr.strip()[:300]}")
    return p.stdout.strip()


def _field(number, owner, name, options):
    fields = json.loads(_gh("project", "field-list", str(number), "--owner", owner, "--format", "json"))["fields"]
    f = next((x for x in fields if x["name"] == name), None)
    if not f:
        _gh("project", "field-create", str(number), "--owner", owner, "--name", name,
            "--data-type", "SINGLE_SELECT", "--single-select-options", ",".join(options))
        fields = json.loads(_gh("project", "field-list", str(number), "--owner", owner, "--format", "json"))["fields"]
        f = next(x for x in fields if x["name"] == name)
    return f["id"], {o["name"]: o["id"] for o in f.get("options", [])}


def sync(fork, owner, findings, log=print):
    """Create or reuse the project of `fork`, link it, add every issue of `findings` (f["issue"]) with its fields.
    Returns the project URL."""
    repo = fork.split("/")[1]
    title = f"Audit {repo}"
    projects = json.loads(_gh("project", "list", "--owner", owner, "--format", "json", "--limit", "100"))["projects"]
    p = next((x for x in projects if x["title"] == title), None)
    if not p:
        p = json.loads(_gh("project", "create", "--owner", owner, "--title", title, "--format", "json"))
    num, pid = p["number"], p["id"]
    _gh("project", "link", str(num), "--owner", owner, "--repo", fork, check=False)
    _gh("project", "edit", str(num), "--owner", owner, "--readme",
        f"Constats de l'audit de [{repo}](https://github.com/{fork}) par "
        f"[audit-agents](https://github.com/{owner}/audit-agents) : une issue par constat, champs Axe et Sévérité.",
        "--description", "Accessibilité, sécurité et Green IT : une issue par constat", check=False)
    ax_id, ax_opt = _field(num, owner, "Axe", AXE.values())
    sev_id, sev_opt = _field(num, owner, "Sévérité", SEV.values())
    st_id, st_opt = _field(num, owner, "Status", [])
    items = json.loads(_gh("project", "item-list", str(num), "--owner", owner, "--format", "json", "--limit", "500"))
    have = {i["content"].get("number"): i["id"] for i in items["items"] if i.get("content", {}).get("number")}
    for f in findings:
        n = f.get("issue")
        if not n:
            continue
        iid = have.get(n) or json.loads(_gh("project", "item-add", str(num), "--owner", owner, "--url",
                                            f"https://github.com/{fork}/issues/{n}", "--format", "json"))["id"]
        for fid, opt in ((ax_id, ax_opt.get(AXE[f["axis"]])), (sev_id, sev_opt.get(SEV[f["severity"]])),
                         (st_id, None if n in have else st_opt.get("Todo"))):
            if opt:
                _gh("project", "item-edit", "--id", iid, "--project-id", pid, "--field-id", fid,
                    "--single-select-option-id", opt, check=False)
    vis = _gh("project", "edit", str(num), "--owner", owner, "--visibility", "PUBLIC", check=False)
    url = f"https://github.com/users/{owner}/projects/{num}"
    log(f"Projet {url} : {sum(1 for f in findings if f.get('issue'))} issue(s)"
        + ("" if vis is not None else ""))
    return url
