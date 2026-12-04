# ADR 0012 : Un tableau de bord statique et un historique des audits

- **Statut** : acceptée
- **Date** : 2026-12-04

## Contexte
Un rapport Markdown se lit mal à plusieurs dépôts et ne montre pas l'évolution. Les organisateurs ont conseillé un
tableau de bord. Il doit rester sans dépendance (ADR 0008) et sans serveur.

## Décision
- Chaque audit ajoute une ligne à `results/<dépôt>/history.jsonl` (date, moteur, totaux par axe et sévérité).
- `dashboard.py` génère **une seule page** `docs/index.html` (environ 45 Ko) : données intégrées et masquées, onglet par
  dépôt, indicateurs par axe, courbe d'historique, filtres par axe, sévérité et texte. La page respecte elle-même ce
  qu'on audite : contrastes conformes, navigation clavier, thèmes clair et sombre, aucune ressource externe.
- Il génère aussi `results/README.md`, l'index des rapports lisible directement sur GitHub.

## Alternatives écartées
- **Application web (Flask, React)** : serveur à héberger et dépendances.
- **Grafana ou outil de BI** : disproportionné pour quelques dépôts.

## Conséquences
- Publiable tel quel avec GitHub Pages (dossier `docs/`).
- Relancer l'audit après la fusion des PR montre la baisse des constats dans le temps.
