# ADR 0009 : Budget de temps et rapport incrémental

- **Statut** : acceptée
- **Date** : 2026-12-04

## Contexte
L'heure limite est fixe et un modèle local peut mettre plus de 30 minutes sur un gros dépôt. Lors des essais, un budget
mal réparti consommait tout le temps sur le premier axe et sautait les autres.

## Décision
- `--budget N` : 85 % du temps pour les agents d'axe, réparti entre les axes restants ; le reste pour le vérificateur.
- Chaque axe obtient **au moins son premier lot** audité par son agent, même si le budget est dépassé.
- Le rapport est **réécrit après chaque lot** : un rapport du pré-scan existe dès la première seconde, et Ctrl-C,
  un plantage ou une coupure de courant laissent un rapport partiel, marqué comme tel.
- L'audit empêche la mise en veille de la machine (`systemd-inhibit`).

## Conséquences
- On a toujours quelque chose à commiter avant l'heure limite.
- Un rapport partiel l'indique explicitement en tête, pour ne pas être lu comme complet.
