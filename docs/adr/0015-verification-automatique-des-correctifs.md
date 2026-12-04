# ADR 0015 : Vérification automatique des correctifs avant relecture

- **Statut** : acceptée, complète l'[ADR 0011](0011-correctifs-sur-fork-issues-et-pr.md)
- **Date** : 2026-12-04

## Contexte
Les PR de correctifs sont écrites par un agent (ADR 0011). Sans contrôle, le relecteur ne sait pas si le code
compile encore ni si les problèmes ont vraiment disparu. Lancer les tests du dépôt audité suppose d'installer ses
dépendances et d'exécuter son code : coûteux et risqué sur un dépôt inconnu.

## Décision
`auditor/checkfix.py`, appelé par `fix.py` pour chaque branche de correctifs (et par `fix.py --check-prs` pour les PR
existantes), sans exécuter le code du dépôt :
1. **syntaxe** de chaque fichier modifié (`node --check`, `py_compile`, analyse JSON) ;
2. **pré-scan avant/après** sur l'axe de la PR : constats résolus, restants et **introduits** par la correction.

Le résultat est ajouté à la PR (commentaire mis à jour à chaque passage). Il précise ce qui n'est pas vérifiable :
les constats trouvés par les agents seuls et les fichiers sans vérificateur (gabarits, CSS).

## Conséquences
- Sur `audit-finale`, la PR sécurité passe de 8 constats du pré-scan à 0, la PR accessibilité de 8 à 3 ; la PR Green IT
  signale une image WebP de 436 Ko créée par l'agent (mieux que le PNG de 3 Mo, mais au-dessus du seuil).
- La vérification a révélé un **faux positif du pré-scan** (deux chaînes constantes concaténées prises pour une
  injection SQL dans la requête corrigée) : la règle a été resserrée et un test ajouté.
- L'exécution des tests du dépôt audité dans un bac à sable reste à faire (feuille de route).
