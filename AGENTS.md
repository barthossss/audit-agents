# Contexte pour les assistants de code (Claude Code, Codex, OpenCode)

Hackathon Epitech × onepoint (4 décembre 2026) : workflow agentique qui audite un dépôt sur 3 axes
obligatoires (accessibilité, sécurité, Green IT). Chaque constat : axe, sévérité (critique/majeur/mineur),
fichier:ligne, correction. **Le livrable est le dernier commit poussé avant 17h00** (code + résultats). Pas de démo.

## Commandes
- Audit : `python3 audit.py <dossier-ou-url> [--model ollama/ornith:9b] [--budget 45] [--axes security]`
- Secours sans LLM : `python3 audit.py <dépôt> --static-only`
- Vérifications : `./preflight.sh [modèle]`
- Benchmark des modèles : `cd benchmark && python3 bench.py run <modèle> && python3 bench.py score`
- Rapports produits : `results/<dépôt>/AUDIT.md`, `findings.json`, `raw/`

## Architecture (voir README.md)
`auditor/inventory.py` (fichiers par axe, lots) → `auditor/static_checks.py` (règles déterministes)
(+ `auditor/osv.py`) → `auditor/agents.py` (1 agent par axe, prompts dans `agents/*.md`, moteur choisi par
`auditor/backends.py` : Ollama/OpenCode, Codex ou Claude) → `auditor/merge.py` (anti-hallucination, dédoublonnage)
→ `auditor/verify.py` (faux positifs) → `auditor/report.py` + `auditor/sarif.py`. Secrets masqués par `auditor/redact.py`.
Correctifs : `fix.py` (issues, PR, vérification `auditor/checkfix.py`). Décisions : `docs/adr/`.

## Règles pour modifier le code
- Python 3.10+, **bibliothèque standard uniquement** (aucune dépendance à installer).
- Ne jamais écrire de secret en clair dans `results/` : passer par `redact()`. Le hook `hooks/pre-commit` bloque sinon.
- Tests unitaires (bibliothèque standard) : `python3 -m unittest discover -s tests -t .` (à lancer avant chaque commit).
- Tester une modification rapidement : `python3 audit.py benchmark/repo --static-only` puis avec `--model ollama/qwen3.5:4b`.
- Modèles locaux (Ollama, contexte 64k) : `qwen3.5:4b` rapide, `ornith:9b` meilleur (98 % au benchmark, ~4× plus lent).
- Commits fréquents et petits ; pousser après chaque étape qui marche.
- Chaque commit crédite automatiquement l'équipe (`Co-authored-by`, liste dans `.github/CO_AUTHORS`, hook
  `hooks/prepare-commit-msg`). Après un clone : `./hooks/install.sh`. Équipe modifiée : `./hooks/sync-coauthors.sh`.
