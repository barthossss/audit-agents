# ADR 0010 : Masquer les secrets dans tout ce qui est écrit

- **Statut** : acceptée
- **Date** : 2026-12-04

## Contexte
Un audit de sécurité trouve des secrets et les agents les recopient volontiers dans leurs réponses. Les rapports sont
commités et publics : republier une clé dans le rapport qui la dénonce serait une fuite de plus.

## Décision
- `auditor/redact.py` masque les jetons connus (AWS, Stripe, GitHub, Slack…), les clés privées, les identifiants dans
  les URL et les valeurs de variables secrètes ; tout ce qui est écrit (rapport, JSON, réponses brutes, tableau de
  bord, issues) passe par `redact()`.
- Le hook `hooks/pre-commit` bloque un commit qui contiendrait encore un secret ou un fichier de plus de 50 Mo
  (exceptions : le dépôt piégé du benchmark et les fichiers de motifs eux-mêmes).

## Conséquences
- Les rapports citent l'emplacement d'un secret sans le divulguer.
- Deux barrières indépendantes : une erreur dans l'une est rattrapée par l'autre.
