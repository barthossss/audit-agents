"""Mask secret values before anything is written to disk.

The report, findings.json and the raw agent logs are committed: if they quoted a real key found
in the audited repo, GitHub push protection would reject the push (or worse, leak the key).
"""
import re

TOKEN = re.compile(
    r"AKIA[0-9A-Z]{16}|(?:sk|rk|pk)_live_[0-9A-Za-z]{10,}|gh[pousr]_[0-9A-Za-z]{20,}|github_pat_[0-9A-Za-z_]{20,}"
    r"|xox[abpr]-[0-9A-Za-z-]{10,}|AIza[0-9A-Za-z_\-]{35}|sk-(?:proj-|ant-)?[0-9A-Za-z_\-]{20,}"
    r"|eyJ[0-9A-Za-z_-]{10,}\.[0-9A-Za-z_-]{10,}\.[0-9A-Za-z_-]{10,}|glpat-[0-9A-Za-z_\-]{20}")
PRIVATE_KEY = re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|$)", re.S)
URL_CREDS = re.compile(r"([a-z][a-z0-9+.-]*://[^\s:/@'\"]+:)([^\s@'\"]{3,})(@)", re.I)
KEYWORD = r"(?:password|passwd|pwd|secret|secret_key|secret_access_key|api_?key|access_?token|auth_?token|token|private_key|client_secret|db_pass\w*)"
QUOTED = re.compile(rf"""(?i)(\b\w*{KEYWORD}\w*["']?\s*[:=]\s*)(["'])([^"'\s]{{4,}})(\2)""")
UNQUOTED = re.compile(rf"""(?im)^(\s*[\w.-]*{KEYWORD}[\w.-]*\s*[:=]\s*)([^\s"'#]{{6,}})\s*$""")
BASE64_40 = re.compile(r"(?<![A-Za-z0-9/+])[A-Za-z0-9/+]{40}(?![A-Za-z0-9/+=])")


def mask(v: str) -> str:
    return v[:4] + "…[MASQUÉ]"


def redact(text: str) -> str:
    if not text:
        return text
    text = PRIVATE_KEY.sub("[CLÉ PRIVÉE MASQUÉE]", text)
    text = TOKEN.sub(lambda m: mask(m.group(0)), text)
    text = URL_CREDS.sub(lambda m: m.group(1) + "****" + m.group(3), text)
    text = QUOTED.sub(lambda m: m.group(1) + m.group(2) + mask(m.group(3)) + m.group(4), text)
    text = UNQUOTED.sub(lambda m: m.group(1) + mask(m.group(2)), text)
    # AWS secret access keys (40 chars base64) that contain a digit and both cases
    text = BASE64_40.sub(lambda m: mask(m.group(0)) if re.search(r"\d", m.group(0)) and re.search(r"[a-z]", m.group(0))
                         and re.search(r"[A-Z]", m.group(0)) else m.group(0), text)
    return text


def redact_obj(o):
    if isinstance(o, str):
        return redact(o)
    if isinstance(o, list):
        return [redact_obj(x) for x in o]
    if isinstance(o, dict):
        return {k: redact_obj(v) for k, v in o.items()}
    return o
