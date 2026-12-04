# ADR 0008 : Python, bibliothèque standard uniquement

- **Statut** : acceptée
- **Date** : 2026-12-04

## Contexte
Le jury, ou une équipe qui reprend l'outil, doit pouvoir le lancer sans installation. Le jour J, une installation de
paquets qui échoue (réseau, version, conflit) est un risque direct sur le livrable.

## Décision
Python 3.10+ et la seule bibliothèque standard : `subprocess` pour les CLI, `urllib` pour l'API Ollama, `json`, `re`,
`concurrent.futures`. Le tableau de bord est une page HTML autonome sans framework (ADR 0012). `requirements.txt`
l'indique explicitement et liste les outils externes, tous optionnels sauf `git`.

## Alternatives écartées
- **LangChain, CrewAI ou un framework d'agents** : les CLI des moteurs fournissent déjà la boucle d'agent et les outils ;
  un framework ajoutait des dépendances sans capacité nouvelle.
- **Semgrep, axe-core** : voir ADR 0003.

## Conséquences
- `python3 audit.py <dépôt> --static-only` fonctionne sur toute machine qui a Python.
- Le parsing est écrit à la main (JSON tolérant des réponses d'agents, règles du pré-scan), donc à tester avec soin.
