# Rapports d'audit

Généré par `dashboard.py`. Vue interactive : [tableau de bord en ligne](https://barthossss.github.io/audit-agents/) (source : [docs/index.html](../docs/index.html)).

| Dépôt | Date | Moteur | Accessibilité | Sécurité | Green IT | Critiques | Total | Rapport |
|---|---|---|---|---|---|---|---|---|
| [audit-05-piscine](https://github.com/RoxaneGall/audit-05-piscine.git) | 2026-12-04 14:38 | `codex/gpt-6.2-astra + vérif. claude/claude-opus-5-5` | 2 | 8 | 7 | 1 | **17** | [AUDIT.md](audit-05-piscine/AUDIT.md) · [JSON](audit-05-piscine/findings.json) |
| [audit-agents](/tmp/claude-1000/s/584211717149/scratchpad/audit-agents) | 2026-12-04 14:56 | `claude/claude-opus-5-5 + vérif. claude/claude-opus-5-5` | 9 | 26 | 6 | 8 | **41** | [AUDIT.md](audit-agents/AUDIT.md) · [JSON](audit-agents/findings.json) |
| [audit-finale](https://github.com/RoxaneGall/audit-finale.git) | 2026-12-04 14:39 | `codex/gpt-6.2-astra + vérif. claude/claude-opus-5-5` | 16 | 21 | 21 | 10 | **58** | [AUDIT.md](audit-finale/AUDIT.md) · [JSON](audit-finale/findings.json) |

Chaque dossier contient aussi `raw/` : prompts envoyés aux agents, réponses brutes et faux positifs écartés.
