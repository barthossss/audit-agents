"""LLM engines behind the agents, interchangeable from the command line.

    ollama/<model>        through the OpenCode harness (local, offline, free)       e.g. ollama/ornith:9b
    codex[/<model>]       Codex CLI, read-only sandbox                               e.g. codex
    claude[/<model>]      Claude Code CLI, read-only tools (Read, Glob, Grep)        e.g. claude/sonnet

If a cloud engine fails (quota reached, network down, not logged in), the call is replayed on the
fallback engine (local by default): the audit always finishes, whatever happens to the cloud services.
"""
import json
import os
import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

ANSI = re.compile(r"\x1b\[[0-9;?]*[a-zA-Z]")
QUOTA = re.compile(r"usage limit|rate.?limit(ed)? (reached|exceeded)|quota|exceeded your|429|limit reached|"
                   r"not logged in|please log ?in|authentication|unauthori[sz]ed|ENOTFOUND|EAI_AGAIN|network", re.I)
FALLBACK = os.environ.get("AUDIT_FALLBACK_MODEL", "ollama/qwen3.5:4b")


def _bin(name, *extra):
    return shutil.which(name) or next((p for p in map(os.path.expanduser, extra) if os.path.exists(p)), name)


OPENCODE = os.environ.get("OPENCODE_BIN") or _bin("opencode", "~/.opencode/bin/opencode")
CLAUDE = _bin("claude")
CODEX = _bin("codex")


RESOLVED: dict[str, str] = {}  # engine spec -> exact model that answered, e.g. "codex" -> "codex/gpt-6.2-sol"


FALLBACKS: dict[str, int] = {}  # engine spec -> number of calls replayed on the fallback engine


def resolved(model: str | None) -> str | None:
    """Exact model behind an engine spec, once it has answered at least once (for the reports), with the number
    of calls that had to be replayed on the fallback engine: a report never hides that a weaker model answered."""
    if not model:
        return None
    name = RESOLVED.get(model, model)
    n = FALLBACKS.get(model)
    return f"{name} (repli sur {FALLBACK} pour {n} appel(s))" if n else name


def engine(model: str) -> tuple[str, str | None]:
    kind, _, name = model.partition("/")
    if kind in ("claude", "codex"):
        return kind, name or None
    return "ollama", model


def _run(cmd, cwd, timeout, env=None):
    try:
        p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env,
                           stdin=subprocess.DEVNULL)  # codex/claude would otherwise wait on an open stdin
        return p.stdout, p.stderr, f"exit {p.returncode}"
    except subprocess.TimeoutExpired as e:
        out = e.stdout.decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        return out, "", "timeout"
    except FileNotFoundError:
        return "", f"{cmd[0]} introuvable", "missing"


def _call(model: str, prompt: str, workdir: Path, timeout: int, tools: bool) -> tuple[str, str]:
    kind, name = engine(model)
    if kind == "claude":
        env = {k: v for k, v in os.environ.items()  # use the Claude subscription, not a local gateway
               if k not in ("ANTHROPIC_BASE_URL", "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_API_KEY", "ANTHROPIC_MODEL")}
        cmd = [CLAUDE, "-p", "--output-format", "json", "--no-session-persistence", "--strict-mcp-config",
               "--setting-sources", "user", "--tools", "Read,Glob,Grep,Skill" if tools else ""]
        if name:
            cmd += ["--model", name]
        if tools:
            cmd += ["--allowedTools", "Read,Glob,Grep,Skill"]
        cmd += ["--disallowedTools", "Edit,Write,NotebookEdit,Bash,WebFetch,WebSearch", "--", prompt]
        out, err, status = _run(cmd, workdir, timeout, env)
        try:  # json output: the answer plus the exact model ids that served it
            d = json.loads(out)
            out = str(d.get("result") or "")
            used = [m for m in (d.get("modelUsage") or {}) if "haiku" not in m] or list(d.get("modelUsage") or {})
            if used:
                RESOLVED[model] = "claude/" + used[0]
        except (ValueError, AttributeError):
            pass
        return out + ("\n" + err if status != "exit 0" else ""), status
    if kind == "codex":
        with tempfile.NamedTemporaryFile("r", suffix=".txt", delete=False) as last:
            cmd = [CODEX, "exec", "--skip-git-repo-check", "--ephemeral", "--sandbox", "read-only",
                   "-C", str(workdir), "-o", last.name]
            if name:
                cmd += ["-m", name]
            out, err, status = _run(cmd + [prompt], workdir, timeout)
            final = Path(last.name).read_text(errors="replace")
        os.unlink(last.name)
        m = re.search(r"^model: (\S+)", out + "\n" + err, re.M)  # codex prints its session header
        if m:
            RESOLVED[model] = "codex/" + m.group(1)
        # the last message holds the answer; keep the transcript for the raw logs
        return (final or out) + "\n\n----- transcript -----\n" + out[-20000:] + ("\n" + err[-3000:] if status != "exit 0" else ""), status
    RESOLVED[model] = "ollama/" + name.removeprefix("ollama/")
    out, err, status = _run([OPENCODE, "run", "--archived", "-m", name, prompt], workdir, timeout)
    return out + "\n" + err, status


def failed(text: str, status: str) -> bool:
    """A cloud call is considered lost when it did not exit cleanly, or answered nothing usable
    while mentioning a quota / auth / network problem (a report may legitimately talk about rate limiting)."""
    if status in ("timeout", "missing") or (status != "exit 0" and not text.strip()):
        return True
    has_json = "```json" in text or re.search(r"^\s*[\[{]", text, re.M)
    return status != "exit 0" or (not has_json and bool(QUOTA.search(text)))


def run(model: str, prompt: str, workdir: Path, timeout: int, tools: bool = True, log=print) -> tuple[str, float, str, str]:
    """Returns (text, seconds, status, model actually used)."""
    t0 = time.time()
    text, status = _call(model, prompt, workdir, timeout, tools)
    text = ANSI.sub("", text)
    used = model
    if engine(model)[0] != "ollama" and failed(text, status) and FALLBACK != model:
        log(f"    ⚠ {model} indisponible ({status} : {text.strip()[-120:]!r}) → repli sur {FALLBACK}")
        FALLBACKS[model] = FALLBACKS.get(model, 0) + 1
        text, status = _call(FALLBACK, prompt, workdir, timeout, tools)
        text, used = ANSI.sub("", text), FALLBACK
    return text, time.time() - t0, status, used
