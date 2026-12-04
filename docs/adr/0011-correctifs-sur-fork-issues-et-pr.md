# ADR 0011 : Des constats aux correctifs, sur un fork : issues et pull requests

- **Statut** : acceptée, complétée par l'[ADR 0015](0015-verification-automatique-des-correctifs.md)
- **Date** : 2026-12-04

## Contexte
Un rapport ne corrige rien. Les organisateurs nous ont encouragés à faire un projet utilisable au-delà du hackathon :
les constats doivent entrer dans le flux de travail normal d'une équipe. Écrire sur les dépôts des organisateurs n'est
en revanche ni demandé ni acceptable.

## Décision
`fix.py results/<dépôt>` :
1. forke le dépôt sur le compte de l'utilisateur et **vérifie** que la cible est bien un fork lui appartenant, sinon
   s'arrête ;
2. ouvre une issue par constat critique ou majeur, avec des labels d'axe et de sévérité et un lien vers la ligne ; un
   marqueur caché rend l'opération **idempotente** ;
3. pour chaque axe, crée une branche `audit/<axe>`, fait écrire les correctifs par un agent (Codex, bac à sable limité au
   clone) avec la consigne de corrections minimales, sans toucher aux binaires, et ouvre **une PR par axe** qui ferme
   ses issues (`Closes #n`) ;
4. vise explicitement le fork (`gh pr create --repo <fork>`), `gh` visant sinon le dépôt d'origine.

## Alternatives écartées
- **Une PR par constat** : 39 PR pour `audit-finale`, impossibles à relire.
- **Une seule PR** : mélange les axes, qui n'ont pas les mêmes relecteurs.
- **Correctifs appliqués sans revue** : chaque PR porte l'avertissement « à relire et tester avant fusion ».

## Conséquences
- `audit-finale` : 39 issues et 3 PR ; `audit-05-piscine` : 8 issues et 2 PR, toutes sur nos forks.
- Les correctifs ne sont pas testés automatiquement : c'est la principale limite (voir la feuille de route).
