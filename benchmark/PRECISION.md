# Précision, rappel et jetons par audit

![Précision et rappel par dépôt et modèle. Les chiffres par passage figurent dans le tableau.](precision.png)

## Périmètre

Trois passages par modèle et par corpus le 4 décembre 2026. Chaque modèle reçoit les mêmes fichiers HTML ou EJS numérotés et le même inventaire des tailles d’images. La référence est calculée par un parseur HTML et la taille réelle des fichiers pour trois règles : attribut `alt` absent, attribut `lang` absent, image de plus de 200 Kio. Un attribut vide est présent au sens de la première règle. Les rapprochements exigent une règle, un chemin et une ligne identiques. Les images lourdes portent la ligne 0.

| Corpus | Données fournies | Constats de référence | Révision |
|---|---:|---:|---|
| Dépôt piégé | 1 472 octets | 6 | Fixture du dépôt et médias générés |
| audit-05-piscine | 4 080 octets | 1 | `27b258a` |
| audit-finale | 4 494 octets | 6 | `b2d17d7` |

Ce test ciblé couvre l’accessibilité et le Green IT. Le benchmark historique couvre les trois axes, et les rapports complets documentent les écarts entre les deux audits précédents. Les tailles ci-dessus mesurent le contenu fourni hors consigne. Les trois corpus restent petits.

## Mesures par passage

Précision = VP / (VP + FP). Rappel = VP / (VP + FN). Les jetons proviennent de l’API native d’Ollama ou de l’événement `turn.completed` de Codex CLI. Les jetons en cache de Codex sont inclus dans l’entrée. Le client et les tokeniseurs contribuent aux écarts de volume. Le temps inclut la latence et, selon le passage local, le chargement du modèle. La facture et la consommation électrique n’ont pas été mesurées.

| Corpus | Moteur | Passage | VP / FP / FN | Précision | Rappel | Entrée | Sortie | Entrée en cache | Temps (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dépôt piégé | qwen3.5:4b | 1 | 3 / 0 / 3 | 100.0 % | 50.0 % | 671 | 56 | — | 6.85 |
| Dépôt piégé | qwen3.5:4b | 2 | 3 / 0 / 3 | 100.0 % | 50.0 % | 671 | 56 | — | 0.98 |
| Dépôt piégé | qwen3.5:4b | 3 | 3 / 0 / 3 | 100.0 % | 50.0 % | 671 | 56 | — | 6.97 |
| Dépôt piégé | ornith:9b | 1 | 1 / 3 / 5 | 25.0 % | 16.7 % | 729 | 69 | — | 12.71 |
| Dépôt piégé | ornith:9b | 2 | 1 / 3 / 5 | 25.0 % | 16.7 % | 729 | 69 | — | 4.34 |
| Dépôt piégé | ornith:9b | 3 | 1 / 3 / 5 | 25.0 % | 16.7 % | 729 | 69 | — | 9.34 |
| Dépôt piégé | codex | 1 | 6 / 0 / 0 | 100.0 % | 100.0 % | 18057 | 104 | 13696 | 7.15 |
| Dépôt piégé | codex | 2 | 6 / 0 / 0 | 100.0 % | 100.0 % | 18057 | 120 | 13696 | 6.41 |
| Dépôt piégé | codex | 3 | 6 / 0 / 0 | 100.0 % | 100.0 % | 18059 | 120 | 13696 | 9.40 |
| audit-05-piscine | qwen3.5:4b | 1 | 0 / 2 / 1 | 0.0 % | 0.0 % | 1620 | 38 | — | 8.42 |
| audit-05-piscine | qwen3.5:4b | 2 | 0 / 2 / 1 | 0.0 % | 0.0 % | 1620 | 38 | — | 0.71 |
| audit-05-piscine | qwen3.5:4b | 3 | 0 / 2 / 1 | 0.0 % | 0.0 % | 1620 | 38 | — | 6.98 |
| audit-05-piscine | ornith:9b | 1 | 0 / 1 / 1 | 0.0 % | 0.0 % | 1678 | 22 | — | 9.48 |
| audit-05-piscine | ornith:9b | 2 | 0 / 1 / 1 | 0.0 % | 0.0 % | 1678 | 22 | — | 1.07 |
| audit-05-piscine | ornith:9b | 3 | 0 / 1 / 1 | 0.0 % | 0.0 % | 1678 | 22 | — | 6.91 |
| audit-05-piscine | codex | 1 | 1 / 0 / 0 | 100.0 % | 100.0 % | 18880 | 25 | 13696 | 5.02 |
| audit-05-piscine | codex | 2 | 1 / 0 / 0 | 100.0 % | 100.0 % | 18878 | 25 | 13696 | 4.54 |
| audit-05-piscine | codex | 3 | 1 / 0 / 0 | 100.0 % | 100.0 % | 18878 | 25 | 13696 | 4.86 |
| audit-finale | qwen3.5:4b | 1 | 0 / 2 / 6 | 0.0 % | 0.0 % | 1754 | 43 | — | 7.81 |
| audit-finale | qwen3.5:4b | 2 | 0 / 2 / 6 | 0.0 % | 0.0 % | 1754 | 43 | — | 0.75 |
| audit-finale | qwen3.5:4b | 3 | 0 / 2 / 6 | 0.0 % | 0.0 % | 1754 | 43 | — | 7.18 |
| audit-finale | ornith:9b | 1 | 1 / 7 / 5 | 12.5 % | 16.7 % | 1812 | 150 | — | 18.65 |
| audit-finale | ornith:9b | 2 | 1 / 7 / 5 | 12.5 % | 16.7 % | 1812 | 150 | — | 8.34 |
| audit-finale | ornith:9b | 3 | 1 / 7 / 5 | 12.5 % | 16.7 % | 1812 | 150 | — | 12.13 |
| audit-finale | codex | 1 | 6 / 0 / 0 | 100.0 % | 100.0 % | 19033 | 126 | 13696 | 6.97 |
| audit-finale | codex | 2 | 6 / 0 / 0 | 100.0 % | 100.0 % | 19035 | 142 | 13696 | 7.23 |
| audit-finale | codex | 3 | 6 / 0 / 0 | 100.0 % | 100.0 % | 19035 | 142 | 13696 | 6.55 |

Le troisième passage reproduit les mêmes constats, faux positifs et omissions pour les neuf couples corpus–modèle. La précision et le rappel restent identiques. Les jetons et les durées sont consignés individuellement.

## Constats et choix de modèle

- **Contrôles mécaniques, toutes tailles.** Utiliser un parseur et la taille des fichiers. Ces règles coûtent zéro jeton et fournissent la référence de ce test.
- **Petit projet et contrainte hors ligne.** Qwen 4B consomme 727 à 1 797 jetons par passage sur ces entrées et sert de complément économique en jetons. Il omet la moitié des constats du dépôt piégé et tous les constats de référence des deux dépôts réels sur cette tâche. Une validation déterministe est indispensable.
- **Projet intermédiaire ou audit à fort enjeu.** Réserver Codex aux lots qui exigent un raisonnement. Il retrouve tous les constats ciblés sur les neuf passages Codex, avec environ 18 000 à 19 000 jetons d’entrée par passage dont 13 696 comptés en cache. Ornith 9B n’améliore pas assez le rappel sur ce test pour compenser ses faux positifs. Le [benchmark historique](RESULTS.md) donne un classement différent sur des tâches plus larges.
- **Gros dépôt.** Extrapolation à vérifier sur un corpus plus grand. Filtrer avec le pré-scan, découper par module et dédupliquer avant de soumettre les cas ambigus au cloud. Mesurer les jetons sur un lot pilote avant de fixer le budget total.

L’audit ciblé confirme un faux positif du rapport global sur `audit-finale` : l’image de `views/trajet.ejs:4` possède déjà `alt=""`. Le `>` du fragment EJS dans l’attribut `src` coupe la détection textuelle. Ce constat est annoté dans le rapport global. Les volumes des deux audits globaux restent documentés à la [référence précédente](../results/README.md).

## Reproduire

Générer les médias du dépôt piégé avec `python3 benchmark/make_assets.py` si nécessaire, démarrer Ollama avec les deux modèles disponibles, puis lancer :

```bash
python3 benchmark/precision.py --repeat 3 --output /tmp/precision-runs.jsonl benchmark/repo /chemin/audit-05-piscine /chemin/audit-finale
python3 benchmark/plot_precision.py /tmp/precision-runs.jsonl /tmp/precision.png
```

Le tracé requiert Matplotlib. Les [mesures JSONL](precision-runs.jsonl) conservent les faux positifs et les omissions par passage.
