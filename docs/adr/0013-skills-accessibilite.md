# ADR 0013 : L'expertise accessibilité en skills

- **Statut** : acceptée
- **Date** : 2026-12-04

## Contexte
L'accessibilité est l'axe où les modèles sont les moins précis : ils citent des règles approximatives, ratent les
pages reconstruites à partir de partials et calculent mal les contrastes. Le référentiel attendu en France est le RGAA.

## Décision
Deux skills dans `.claude/skills/`, copiées dans le dossier de travail de chaque agent :
- `audit-accessibilite` : méthode (reconstituer chaque page), checklist RGAA 4.1 condensée par thème, barème de
  sévérité, format de sortie citant le critère RGAA, tableau des faux positifs fréquents ;
- `contraste-wcag` : un script qui calcule le ratio de contraste (hex, rgb/rgba, noms CSS, transparence) avec les
  seuils 4,5:1, 3:1 et focus.

## Alternatives écartées
- **Tout mettre dans le prompt** : prompt trop long pour les modèles locaux, et chargé même quand inutile.
- **Laisser le modèle estimer les contrastes** : résultats faux de plusieurs points de ratio lors des essais.

## Conséquences
- Les constats d'accessibilité citent un critère RGAA (par exemple « RGAA 3.2 ») et un ratio calculé.
- Le format des skills est celui de Claude Code ; les autres moteurs lisent les mêmes fichiers comme documentation.
