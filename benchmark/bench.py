#!/usr/bin/env python3
"""Benchmark models on a repo with planted issues (same engines as the audit pipeline).

Usage: python3 bench.py run MODEL [MODEL...]     # e.g. qwen3.5:4b (local, via OpenCode), codex, claude, claude/opus
       python3 bench.py score                    # scores everything in results/
"""
import json, os, re, shutil, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from auditor import backends  # noqa: E402
REPO = HERE / "repo"
RESULTS = HERE / "results"
OPENCODE = os.path.expanduser("~/.opencode/bin/opencode")
TIMEOUT = int(os.environ.get("BENCH_TIMEOUT", "900"))
AXES = ["accessibility", "security", "greenit"]
REPEAT = int(os.environ.get("BENCH_REPEAT", "3"))


def slug(model):
    return re.sub(r"[^a-zA-Z0-9.]+", "_", model)


def run(models):
    prompts = json.loads((HERE / "prompts.json").read_text())
    suffix = (HERE / "suffix.txt").read_text()
    RESULTS.mkdir(exist_ok=True)
    for model in models:
        for rep, axis in [(r, a) for r in range(1, REPEAT + 1) for a in AXES]:
            out = RESULTS / f"{slug(model)}__{axis}__r{rep}.json"
            if out.exists():
                print(f"skip {model} {axis} (already done)")
                continue
            work = Path(tempfile.mkdtemp(prefix="bench_"))
            shutil.copytree(REPO, work / "repo")
            print(f"run  {model} {axis} r{rep} ...", flush=True)
            t0 = time.time()
            engine = model if backends.engine(model)[0] != "ollama" or model.startswith("ollama/") else f"ollama/{model}"
            # _call, not run: no fallback to another model during a benchmark
            text, status = backends._call(engine, prompts[axis] + suffix, work / "repo", TIMEOUT, tools=True)
            dt = time.time() - t0
            text = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", text)
            out.write_text(json.dumps({"model": model, "axis": axis, "seconds": round(dt, 1),
                                       "status": status, "rep": rep, "output": text}, ensure_ascii=False, indent=1))
            print(f"     done in {dt:.0f}s ({status})", flush=True)
            shutil.rmtree(work, ignore_errors=True)


def extract_findings(text):
    blocks = re.findall(r"```(?:json)?\s*(\[.*?\])\s*```", text, re.S)
    if not blocks:
        m = re.search(r"\[\s*\{.*\}\s*\]", text, re.S)
        blocks = [m.group(0)] if m else []
    for b in reversed(blocks):
        try:
            data = json.loads(b)
            if isinstance(data, list):
                return [f for f in data if isinstance(f, dict)], True
        except json.JSONDecodeError:
            # tolerant fallback: salvage each {...} object, even malformed ones
            out = []
            for obj in re.findall(r"\{[^{}]*\}", b):
                try:
                    out.append(json.loads(obj))
                except json.JSONDecodeError:
                    fm = re.search(r'"file"\s*:\s*"([^"]*)"', obj)
                    out.append({"file": fm.group(1) if fm else "", "raw": obj})
            if out:
                return out, False
    return [], False


def score():
    gt = json.loads((HERE / "ground_truth.json").read_text())
    rows = {}
    for f in sorted(RESULTS.glob("*.json")):
        r = json.loads(f.read_text())
        findings, valid = extract_findings(r["output"])
        hits = set()
        unmatched = 0
        for fd in findings:
            ffile = str(fd.get("file", "")).lower()
            ftext = " ".join(str(v) for v in fd.values()).lower()
            matched = False
            for item in gt[r["axis"]]:
                if any(x.lower() in ffile for x in item["files"]) and re.search(item["re"], ftext, re.I):
                    hits.add(item["id"])
                    matched = True
            unmatched += not matched
        row = rows.setdefault(r["model"], {"secs": 0, "found": 0, "total": 0, "extra": 0, "nfind": 0, "bad_json": 0, "runs": 0, "fail": [], "missed": {}, "ax": {}})
        row["runs"] += 1
        row["secs"] += r["seconds"]
        row["found"] += len(hits)
        row["total"] += len(gt[r["axis"]])
        row["extra"] += unmatched
        row["nfind"] += len(findings)
        row["bad_json"] += not valid
        a = row["ax"].setdefault(r["axis"], [0, 0])
        a[0] += len(hits); a[1] += len(gt[r["axis"]])
        if r["status"] != "exit 0":
            row["fail"].append(f"{r['axis']}:{r['status']}")
        for i in gt[r["axis"]]:
            if i["id"] not in hits:
                row["missed"][i["id"]] = row["missed"].get(i["id"], 0) + 1

    pct = lambda a: f"{100*a[0]/a[1]:.0f}%" if a and a[1] else "-"
    print("| Modèle | Runs | A11y | Sécu | Green | **Rappel** | Constats/run (non mappés) | JSON cassé | Temps moyen / audit 3 axes |")
    print("|" + "---|" * 9)
    for m, r in sorted(rows.items(), key=lambda kv: -kv[1]["found"] / max(kv[1]["total"], 1)):
        n = r["runs"]
        print(f"| {m} | {n // 3} | {pct(r['ax'].get('accessibility'))} | {pct(r['ax'].get('security'))} | {pct(r['ax'].get('greenit'))} | "
              f"**{100*r['found']/max(r['total'],1):.0f}%** | {r['nfind']/n:.1f} ({r['extra']/n:.1f}) | {r['bad_json']}/{n} | "
              f"{3*r['secs']/n/60:.1f} min {' '.join(sorted(set(r['fail'])))} |")
    print()
    for m, r in rows.items():
        miss = sorted(r["missed"].items(), key=lambda kv: -kv[1])
        print(f"- {m} rate : " + (", ".join(f"{k}({v}/{r['runs']//3})" for k, v in miss) or "rien"))


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "run":
        run(sys.argv[2:])
    elif len(sys.argv) == 2 and sys.argv[1] == "score":
        score()
    else:
        print(__doc__)
