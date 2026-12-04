# ADR 0005 : Codex audite, Claude vérifie

- **Statut** : acceptée
- **Date** : 2026-12-04

## Contexte
Sur `audit-05-piscine`, un code volontairement soigné, le modèle local `qwen3.5:4b` produisait 7 faux positifs sur 10
constats (données pourtant validées, liste blanche ignorée, fichier d'exemple pris pour un secret). Sur un code propre,
**la précision compte plus que le rappel** : un rapport bruité perd la confiance du lecteur.

Mesures sur le dépôt piégé du benchmark (3 runs par axe) :

| Moteur | Rappel | Bruit (constats hors vérité terrain / run) | Temps |
|---|---|---|---|
| Claude | 100 % | 3,7 | 1,4 min |
| Codex | 97 % | 1,3 | 2,1 min |
| ornith:9b (local) | 98 % | 3,2 | 8,3 min |

## Décision
- Les **agents d'axe** tournent sur **Codex**, le moteur le moins bruité.
- Un **agent vérificateur** (`auditor/verify.py`) tourne sur **Claude**, une autre famille de modèle : pour chaque
  constat venu d'un agent seul, il relit l'extrait de code cité et répond `confirmé` (sévérité éventuellement ajustée)
  ou `faux positif` (avec la raison). Il connaît les faux positifs typiques (donnée validée, `.env.example`, erreur
  journalisée côté serveur seulement, route publique, constat hors axe).
- En cas d'erreur du vérificateur, le constat est **conservé** : on ne perd jamais un vrai positif sur une panne.

## Alternatives écartées
- **Même modèle pour auditer et vérifier** : il tend à confirmer ses propres erreurs.
- **Claude seul** : meilleur rappel mais plus de bruit ; le vérificateur aurait davantage à filtrer.
- **Vote à trois modèles** : trois fois le coût pour un gain non mesuré.

## Conséquences
- `audit-finale` : 5 faux positifs écartés, 51 constats retenus ; `audit-05-piscine` : 2 écartés, 16 retenus.
- Les constats écartés restent consultables (`raw/faux_positifs_ecartes.json`) : le filtrage est auditable.
- Les vérifications cloud tournent 4 en parallèle ; un vérificateur local les enchaîne (un seul GPU).
