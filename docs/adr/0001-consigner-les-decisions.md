# ADR 0001 : Consigner les décisions d'architecture

- **Statut** : acceptée
- **Date** : 2026-12-04

## Contexte
Le projet est construit en une journée par une équipe de trois, avec des assistants de code (Claude Code, Codex,
OpenCode). Le jury lit le dépôt sans démonstration : il doit comprendre *pourquoi* le code est ainsi, pas seulement *ce
qu'il fait*. Les choix ont été faits sous contrainte de temps et souvent tranchés par une mesure.

## Décision
Chaque choix structurant est consigné dans `docs/adr/` au format ADR (Michael Nygard) : contexte, décision,
alternatives écartées, conséquences. Un ADR n'est jamais réécrit : s'il est remplacé, un nouvel ADR le remplace et
l'ancien passe au statut « remplacée par ADR n ».

## Conséquences
- Un nouveau contributeur (humain ou agent, via `AGENTS.md`) retrouve la justification d'un choix avant de le remettre en cause.
- Les chiffres cités renvoient au benchmark (`benchmark/RESULTS.md`) ou aux rapports (`results/`), donc vérifiables.
