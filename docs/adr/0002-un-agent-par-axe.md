# ADR 0002 : Un agent spécialisé par axe d'audit

- **Statut** : acceptée
- **Date** : 2026-12-04

## Contexte
Le sujet impose trois axes (accessibilité, sécurité, Green IT). Un agent unique « audite ce dépôt » mélange les axes,
classe des constats sur le mauvais axe et s'arrête aux problèmes les plus visibles. Les modèles suivent bien une
consigne précise (« chaque `<img>` a un `alt` ») et mal une consigne vague.

## Décision
Trois agents indépendants, un par axe, chacun avec son prompt (`agents/<axe>.md`) : une checklist courte, un barème de
sévérité et la règle « ne signale que ton axe ». Chaque agent ne reçoit que les fichiers pertinents pour son axe
(`auditor/inventory.py`), découpés en lots d'environ 40 Ko pour tenir dans le contexte d'un modèle local (64k jetons).

## Alternatives écartées
- **Agent unique généraliste** : plus simple, mais constats hors axe et rappel plus faible lors des premiers essais.
- **Un agent par fichier** : trop d'appels, et perte du contexte entre fichiers (un partial EJS n'a de sens qu'avec sa page).

## Conséquences
- Les axes s'exécutent et échouent indépendamment : un axe en échec n'empêche pas les deux autres d'être rapportés.
- Trois appels par lot au lieu d'un : acceptable (1,4 à 2,1 min par audit complet avec les moteurs cloud).
- Les constats doivent être fusionnés et dédoublonnés ensuite (`auditor/merge.py`).
