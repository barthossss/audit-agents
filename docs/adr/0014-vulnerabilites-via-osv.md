# ADR 0014 : Vulnérabilités des dépendances via OSV.dev

- **Statut** : acceptée, complète l'[ADR 0003](0003-pre-scan-deterministe.md)
- **Date** : 2026-12-04

## Contexte
Le pré-scan (ADR 0003) repérait les dépendances vulnérables avec une table de CVE écrite à la main : une dizaine de
paquets, à tenir à jour, et aveugle à tout le reste. Sur `audit-05-piscine`, elle ne voyait rien.

## Décision
`auditor/osv.py` interroge [OSV.dev](https://osv.dev), la base ouverte utilisée par `npm audit`, `pip-audit` et les
avis de sécurité GitHub, pour chaque dépendance déclarée (`package.json`, `requirements.txt`, bibliothèques chargées
depuis un CDN) :
- une requête groupée pour tout le dépôt, puis le détail des avis (CVE, gravité, version corrigée) ;
- la gravité OSV donne la sévérité du constat (critical → critique, high/moderate → majeur, low → mineur) ;
- les réponses sont mises en cache (`~/.cache/audit-agents/osv.json`) ;
- hors ligne, ou avec `AUDIT_OFFLINE=1`, la table statique reste le repli.

Seuls les noms et versions des paquets sont envoyés, jamais le code audité.

## Conséquences
- `audit-finale` : `ejs 3.1.6` passe en critique (CVE-2022-29078, exécution de code), `sqlite3` et `moment` sont
  confirmés avec leurs CVE ; `audit-05-piscine` : `compression 1.7.5` est signalé.
- La version testée est la version minimale déclarée (`^4.17.1` → 4.17.1) : la version réellement installée peut être
  plus récente. Le constat le précise en renvoyant à `npm audit`.
- Le pré-scan prend 1 à 3 secondes de plus au premier passage, quasi rien ensuite grâce au cache.
