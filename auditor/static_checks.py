"""Deterministic pre-scan: small, verifiable rules.

Their findings go into the report (source "static") and are also handed to the LLM agents
as hints to confirm and complete.
"""
from bisect import bisect_left
from functools import lru_cache
import json
import re
from pathlib import Path

from . import osv
from .inventory import MARKUP, SCRIPT, BACKEND, CONFIG, STYLE, FileInfo, heavy_assets, human, is_env_file


def F(axis, severity, file, line, title, fix, rule):
    return {"axis": axis, "severity": severity, "file": file, "line": line, "title": title,
            "fix": fix, "rule": rule, "sources": ["static"]}


@lru_cache(maxsize=1)
def newline_offsets(text: str):
    return tuple(m.start() for m in re.finditer("\n", text))


def line_of(text: str, pos: int) -> int:
    return bisect_left(newline_offsets(text), pos) + 1


def iter_matches(text, pattern, flags=re.I):
    for m in re.finditer(pattern, text, flags):
        yield m, line_of(text, m.start())


# ---------------------------------------------------------------- security
SECRET_PATTERNS = [
    (r"AKIA[0-9A-Z]{16}", "Clé d'accès AWS en dur"),
    (r"(?:sk|rk)_live_[0-9A-Za-z]{16,}", "Clé secrète Stripe en dur"),
    (r"gh[pousr]_[0-9A-Za-z]{30,}", "Token GitHub en dur"),
    (r"xox[abpr]-[0-9A-Za-z-]{10,}", "Token Slack en dur"),
    (r"AIza[0-9A-Za-z_\-]{35}", "Clé d'API Google en dur"),
    (r"sk-(?:proj-|ant-)?[0-9A-Za-z_\-]{20,}", "Clé d'API (OpenAI/Anthropic) en dur"),
    (r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", "Clé privée commitée"),
    (r"[a-z]+://[^\s:/@'\"]+:[^\s@'\"]{3,}@[^\s'\"]+", "Identifiants dans une URL de connexion"),
    (r"""(?i)\b(?:password|passwd|pwd|secret|secret_key|api_key|apikey|access_token|auth_token|private_key|db_pass\w*)\b["']?\s*[:=]\s*["'][^"'\s]{4,}["']""",
     "Secret / mot de passe en dur"),
]

SEC_CODE_RULES = [
    (r"""\.execute\(\s*f["']|\.execute\([^)]*["']\s*(?:\+|%)|\.execute\([^)]*\.format\(|\b(?:SELECT|INSERT|UPDATE|DELETE|WHERE|VALUES)\b[^\n]*?["']\s*\+\s*(?![\s"'`])""",
     "critique", "Injection SQL : requête construite par concaténation / f-string",
     "Utiliser des requêtes paramétrées (placeholders ? / %s) ou un ORM.", "sqli"),
    (r"\bos\.(?:system|popen)\s*\(|subprocess\.\w+\([^)]*shell\s*=\s*True|child_process\.exec\(|\bexec\(\s*req\.",
     "critique", "Injection de commande possible (exécution shell)",
     "Éviter le shell : subprocess.run([...], shell=False) avec arguments validés / liste blanche.", "cmdi"),
    (r"\bpickle\.loads?\(|\byaml\.load\((?![^)]*SafeLoader)|\bunserialize\(|\bmarshal\.loads\(",
     "critique", "Désérialisation non sûre",
     "Utiliser un format sûr (JSON) ou yaml.safe_load ; ne jamais désérialiser une donnée externe.", "deser"),
    (r"(?<![\w.])eval\s*\(", "majeur", "Utilisation de eval()", "Supprimer eval ; parser explicitement la donnée.", "eval"),
    (r"\b(?:hashlib\.)?(?:md5|sha1)\s*\(", "majeur", "Algorithme de hash faible (MD5/SHA1)",
     "Utiliser bcrypt / argon2 / scrypt pour les mots de passe, SHA-256+ sinon.", "weakhash"),
    (r"debug\s*=\s*True|DEBUG\s*=\s*True|app\.debug\s*=\s*true", "majeur", "Mode debug activé",
     "Désactiver le debug en production (variable d'environnement).", "debug"),
    (r"\.innerHTML\s*\+?=(?!\s*(?:\"[^\"+]*\"|'[^'+]*'|`[^`$]*`)\s*;?[ \t]*(?:\n|$))|\.outerHTML\s*=|document\.write\(|dangerouslySetInnerHTML|v-html=",
     "majeur", "XSS potentielle : injection HTML non échappée",
     "Utiliser textContent / createElement, ou échapper/assainir (DOMPurify).", "xss"),
    (r"verify\s*=\s*False|rejectUnauthorized\s*:\s*false|NODE_TLS_REJECT_UNAUTHORIZED", "majeur",
     "Vérification TLS désactivée", "Réactiver la vérification des certificats.", "tls"),
    (r"""(?:allow_origins|Access-Control-Allow-Origin|origin)["']?\s*[:=]\s*\[?\s*["']\*["']""", "majeur",
     "CORS ouvert à toutes les origines", "Restreindre les origines autorisées à une liste blanche.", "cors"),
    (r"""(?:#|//|/\*|<!--|\*)[^\n]*\b(?:mot de passe|password|mdp|passwd|identifiants?)\b\s*(?:par défaut\s*)?[:=]\s*[^\s,)]{4,}""",
     "majeur", "Mot de passe (compte de démo / par défaut) écrit dans un commentaire",
     "Supprimer le mot de passe du code, forcer sa création/changement au premier lancement.", "comment-password"),
    (r"""expiresIn\s*:\s*["']?(?:[2-9]\d*d|\d{3,}d|\d+[wy]|[1-9]\d{6,})["']?""", "mineur",
     "Jeton d'authentification à durée de vie longue",
     "Réduire la durée (ex. 15 min à 1 h) et utiliser un jeton de rafraîchissement révocable.", "long-token"),
    (r"""host\s*=\s*["']0\.0\.0\.0["']""", "mineur", "Serveur exposé sur toutes les interfaces",
     "Écouter sur 127.0.0.1 derrière un reverse proxy en production.", "bindall"),
]

OUTDATED = {  # offline fallback when OSV.dev is unreachable: package -> (first safe version, note)
    "lodash": ((4, 17, 21), "prototype pollution (CVE-2019-10744, CVE-2020-8203)"),
    "jquery": ((3, 5, 0), "XSS (CVE-2020-11022, CVE-2019-11358)"),
    "moment": ((2, 29, 4), "ReDoS (CVE-2022-31129), projet en maintenance"),
    "express": ((4, 19, 2), "plusieurs CVE (open redirect CVE-2024-29041)"),
    "minimist": ((1, 2, 6), "prototype pollution (CVE-2021-44906)"),
    "axios": ((1, 6, 0), "CSRF / SSRF (CVE-2023-45857)"),
    "handlebars": ((4, 7, 7), "RCE (CVE-2021-23369)"),
    "flask": ((2, 3, 2), "fuite de cookie de session (CVE-2023-30861)"),
    "django": ((4, 2, 0), "versions non maintenues"),
    "requests": ((2, 31, 0), "fuite d'en-tête Proxy-Authorization (CVE-2023-32681)"),
    "pyyaml": ((5, 4, 0), "RCE via full_load (CVE-2020-14343)"),
}


def parse_version(v):
    nums = re.findall(r"\d+", v)
    return tuple(int(n) for n in nums[:3]) + (0,) * (3 - len(nums[:3])) if nums else None


def declared_deps(rel, text):
    """[(ecosystem, name, version string, line)] declared in a manifest or loaded from a CDN."""
    found = []
    if rel.endswith("package.json"):
        try:
            data = json.loads(text)
        except ValueError:
            data = {}
        for section in ("dependencies", "devDependencies"):
            for name, spec in (data.get(section) or {}).items():
                m = re.match(r"[~^>=<\s]*(\d[\w.\-]*)", str(spec))
                if m:
                    at = re.search(rf'"{re.escape(name)}"\s*:', text)
                    found.append(("npm", name, m.group(1), line_of(text, at.start()) if at else None))
        return found
    if rel.endswith("requirements.txt"):
        items, eco = re.finditer(r"^([A-Za-z0-9_.\-]+)\s*==\s*([\d][\w.\-]*)", text, re.M), "PyPI"
    else:
        items, eco = re.finditer(r"""(?:cdn\.jsdelivr\.net/npm|unpkg\.com|cdnjs\.cloudflare\.com/ajax/libs)/([\w.\-]+)[@/]([\d][\w.\-]*)""", text), "npm"
    return [(eco, m.group(1).lower(), m.group(2), line_of(text, m.start())) for m in items]


SEV_FROM_OSV = {"CRITICAL": "critique", "HIGH": "majeur", "MODERATE": "majeur", "MEDIUM": "majeur", "LOW": "mineur"}


def check_deps(rel, text, out):
    deps = declared_deps(rel, text)
    known = osv.lookup([(e, n, v) for e, n, v, _ in deps])
    for eco, name, version, ln in deps:
        if known is not None:  # OSV.dev reachable: authoritative and up to date
            info = known.get((eco, name, version))
            if not info:
                continue
            ids = ", ".join(info["cves"]) or "voir OSV.dev"
            fix = (f"Mettre à jour {name} en >= {info['fixed']}" if info["fixed"] else f"Remplacer ou mettre à jour {name}") + \
                  " puis lancer npm audit / pip-audit." + f" Détail : https://osv.dev/list?q={name}&ecosystem={eco}"
            out.append(F("security", SEV_FROM_OSV.get(info["severity"], "majeur"), rel, ln,
                         f"Dépendance vulnérable : {name} {version} ({info['count']} vulnérabilité(s) connue(s), "
                         f"gravité max {info['severity'].lower()} : {ids})", fix, "deps"))
            continue
        ver = parse_version(version)  # offline: static table of well-known cases
        if name.lower() in OUTDATED and ver and ver < OUTDATED[name.lower()][0]:
            safe, note = OUTDATED[name.lower()]
            out.append(F("security", "majeur", rel, ln, f"Dépendance vulnérable : {name} {version} ({note})",
                         f"Mettre à jour {name} en >= {'.'.join(map(str, safe))} et lancer npm audit / pip-audit.", "deps"))


def security(rel, text, f: FileInfo, out):
    if is_env_file(f.name):
        out.append(F("security", "critique", rel, 1, "Fichier .env commité dans le dépôt",
                     "Retirer le fichier du dépôt (git rm --cached), l'ajouter au .gitignore et faire tourner les secrets.", "dotenv"))
    seen_lines = set()
    for pat, title in SECRET_PATTERNS:
        for m, ln in iter_matches(text, pat, 0):
            val = m.group(0)
            if re.search(r"(?i)example|changeme_?here|your[_-]?|xxx|<.*>|\$\{|process\.env|os\.environ|getenv", val) and "EXAMPLE" not in val:
                continue
            if ln in seen_lines:
                continue
            seen_lines.add(ln)
            out.append(F("security", "critique", rel, ln, title,
                         "Retirer le secret du code, le révoquer/faire tourner, le lire depuis une variable d'environnement ou un coffre (Vault).", "secret"))
    if f.ext in SCRIPT | BACKEND | MARKUP or f.ext in CONFIG:
        for pat, sev, title, fix, rule in SEC_CODE_RULES:
            for m, ln in iter_matches(text, pat):
                out.append(F("security", sev, rel, ln, title, fix, rule))
    if f.name in ("package.json", "requirements.txt") or f.ext in MARKUP:
        check_deps(rel, text, out)


# ----------------------------------------------------------- accessibility
def hex_to_rgb(h):
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def luminance(rgb):
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(c1, c2):
    l1, l2 = sorted((luminance(hex_to_rgb(c1)), luminance(hex_to_rgb(c2))), reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def accessibility(rel, text, f: FileInfo, out):
    if f.ext in MARKUP:
        is_page = re.search(r"<html", text, re.I)
        if is_page and not re.search(r"<html[^>]*\blang\s*=", text, re.I):
            ln = line_of(text, is_page.start())
            out.append(F("accessibility", "majeur", rel, ln, "Langue de la page non déclarée (<html> sans lang)",
                         'Ajouter lang="fr" (ou la langue du contenu) sur <html>.', "lang"))
        if is_page and not re.search(r"<title>\s*\S", text, re.I):
            out.append(F("accessibility", "mineur", rel, 1, "Page sans <title>",
                         "Ajouter un <title> unique et descriptif dans <head>.", "title"))
        # template expressions (<%= x %>, {{ x }}) may contain '>' : blank them, keeping offsets and line numbers
        markup = re.sub(r"<%.*?%>|\{\{.*?\}\}", lambda t: re.sub(r"[^\n]", " ", t.group(0)), text, flags=re.S)
        for m, ln in iter_matches(markup, r"<img\b(?![^>]*\balt\s*=)[^>]*>"):
            out.append(F("accessibility", "majeur", rel, ln, "Image sans attribut alt",
                         'Ajouter un alt descriptif (alt="" si purement décorative).', "img-alt"))
        for m, ln in iter_matches(text, r"<(div|span|li|td|p)\b[^>]*\bon[cC]lick\s*=[^>]*>"):
            if not re.search(r"\brole\s*=|tabindex", m.group(0), re.I):
                out.append(F("accessibility", "majeur", rel, ln,
                             f"<{m.group(1)}> cliquable non utilisable au clavier",
                             "Utiliser un <button> (ou role=\"button\" + tabindex=\"0\" + gestion Enter/Espace).", "click-div"))
        prev = 0
        for m, ln in iter_matches(text, r"<h([1-6])\b"):
            lvl = int(m.group(1))
            if prev and lvl > prev + 1:
                out.append(F("accessibility", "mineur", rel, ln, f"Hiérarchie de titres : saut de h{prev} à h{lvl}",
                             f"Utiliser un h{prev + 1} ou restructurer les titres.", "headings"))
            prev = lvl
        labels_for = set(re.findall(r"<label[^>]*\bfor\s*=\s*[\"']([^\"']+)", text, re.I))
        for m, ln in iter_matches(text, r"<(input|select|textarea)\b[^>]*>"):
            tag = m.group(0)
            if re.search(r"type\s*=\s*[\"']?(hidden|submit|button|reset|image)", tag, re.I):
                continue
            idm = re.search(r"\bid\s*=\s*[\"']([^\"']+)", tag)
            if re.search(r"aria-label(ledby)?\s*=", tag, re.I) or (idm and idm.group(1) in labels_for):
                continue
            out.append(F("accessibility", "majeur", rel, ln, f"Champ <{m.group(1)}> sans label associé",
                         'Ajouter <label for="id">…</label> (le placeholder ne suffit pas).', "label"))
        for m, ln in iter_matches(text, r"<(video|audio)\b[^>]*\bautoplay"):
            out.append(F("accessibility", "mineur", rel, ln, f"Média <{m.group(1)}> en lecture automatique",
                         "Retirer autoplay ou fournir un contrôle pour mettre en pause (RGAA 4.10).", "autoplay"))
    if f.ext in STYLE or f.ext in MARKUP:
        for m, ln in iter_matches(text, r"outline\s*:\s*(?:none|0)\b"):
            out.append(F("accessibility", "majeur", rel, ln, "Focus clavier masqué (outline: none)",
                         "Conserver un indicateur de focus visible (:focus-visible avec outline contrasté).", "focus"))
        for m in re.finditer(r"([^{}]+)\{([^}]*)\}", text):
            body = m.group(2)
            fg = re.search(r"(?<![-\w])color\s*:\s*(#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?)\b", body)
            bg = re.search(r"background(?:-color)?\s*:\s*(#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?)\b", body)
            if fg and bg:
                ratio = contrast(fg.group(1), bg.group(1))
                if ratio < 4.5:
                    out.append(F("accessibility", "majeur", rel, line_of(text, m.start(2)),
                                 f"Contraste insuffisant {fg.group(1)} sur {bg.group(1)} ({ratio:.2f}:1 < 4.5:1) pour « {m.group(1).strip()} »",
                                 "Assombrir le texte ou le fond pour atteindre au moins 4.5:1.", "contrast"))


# ------------------------------------------------------------------ green
HEAVY_LIBS = {"moment": "date-fns / Intl.DateTimeFormat", "jquery": "API DOM native",
              "lodash": "fonctions natives ou lodash-es importé à la carte", "aws-sdk": "@aws-sdk/client-* (v3 modulaire)",
              "left-pad": "String.prototype.padStart", "request": "fetch natif", "underscore": "fonctions natives"}


def greenit(rel, text, f: FileInfo, out):
    if f.ext in MARKUP | STYLE:
        fams = set()
        for m in re.finditer(r"fonts\.googleapis\.com/css2?\?([^\"')\s>]+)", text):
            fams |= set(re.findall(r"family=([^&:]+)", m.group(1)))
        if len(fams) > 2:
            ln = line_of(text, text.find("fonts.googleapis.com"))
            out.append(F("greenit", "mineur", rel, ln, f"{len(fams)} polices Google Fonts chargées",
                         "Limiter à 1-2 familles, auto-héberger en woff2 avec font-display: swap, ou polices système.", "fonts"))
        for m, ln in iter_matches(text, r"<video\b[^>]*\b(autoplay|loop)"):
            out.append(F("greenit", "majeur", rel, ln, "Vidéo en lecture automatique / en boucle",
                         'Retirer autoplay/loop, ajouter preload="none" et un poster léger.', "video"))
    if f.ext in SCRIPT | MARKUP | BACKEND:
        for m, ln in iter_matches(text, r"setInterval\s*\([^;]*?,\s*(\d+)\s*\)", re.S):
            if int(m.group(1)) < 5000:
                out.append(F("greenit", "majeur", rel, ln, f"Polling toutes les {m.group(1)} ms (setInterval)",
                             "Espacer fortement, ou passer à des événements / WebSocket / SSE.", "polling"))
        lines = text.splitlines()
        for i, l in enumerate(lines):
            if re.search(r"\b(fetch|axios\.\w+|requests\.(get|post)|\$\.ajax|\.execute)\s*\(", l):
                ctx = "\n".join(lines[max(0, i - 3):i])
                if re.search(r"\b(for|while)\b\s*\(|\bfor\b .* in |\.forEach\(", ctx):
                    out.append(F("greenit", "majeur", rel, i + 1, "Requête réseau / SQL exécutée dans une boucle",
                                 "Regrouper en une seule requête (pagination côté serveur, batch, JOIN), mettre en cache.", "req-loop"))
        for i, l in enumerate(lines):
            if re.search(r"\.innerHTML\s*\+=", l):
                ctx = "\n".join(lines[max(0, i - 3):i + 1])
                if re.search(r"\b(for|while)\b|\.forEach\(|\.map\(", ctx):
                    out.append(F("greenit", "mineur", rel, i + 1, "Manipulation du DOM répétée dans une boucle (innerHTML +=)",
                                 "Construire le HTML en mémoire (fragment / join) puis l'insérer une seule fois.", "dom-loop"))
    if f.name == "package.json" or f.ext in MARKUP:
        for lib, alt in HEAVY_LIBS.items():
            pat = rf'"{re.escape(lib)}"\s*:' if f.name == "package.json" else rf"<script[^>]+/{re.escape(lib)}[@/.\-]"
            m = re.search(pat, text, re.I)
            if m:
                out.append(F("greenit", "mineur", rel, line_of(text, m.start()), f"Librairie lourde ou superflue : {lib}",
                             f"Remplacer par {alt}.", "heavy-lib"))


def assets(files, out):
    for f in heavy_assets(files, min_kb=200):
        sev = "critique" if f.size > 2 * 1024 * 1024 else "majeur"
        fmt = "" if f.ext in {".webp", ".avif", ".woff2", ".webm"} else " ; convertir en WebP/AVIF (images) ou WebM/H.265 (vidéo)"
        out.append(F("greenit", sev, f.rel, None, f"Fichier média lourd : {human(f.size)}",
                     f"Compresser et redimensionner à la taille d'affichage{fmt} ; charger en lazy-loading.", "heavy-asset"))


def run(root: Path, files: list[FileInfo]) -> list[dict]:
    out = []
    for f in files:
        if not f.is_text:
            continue
        try:
            text = (root / f.rel).read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        security(f.rel, text, f, out)
        accessibility(f.rel, text, f, out)
        greenit(f.rel, text, f, out)
    assets(files, out)
    return out
