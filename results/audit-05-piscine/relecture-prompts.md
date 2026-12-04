# Relecture après modification des prompts

Les deux passages utilisent Qwen 3.5 4B sur le même commit avec OSV hors ligne. Le nouveau passage utilise les copies texte isolées et les prompts du commit `b241db2`. La comparaison porte sur la couverture observée. La précision demanderait une annotation indépendante des alertes.

OpenCode a compté 26874 jetons d’entrée, 2055 de sortie et 30544 lus en cache pour les agents. Les appels du vérificateur via Ollama sont hors compteur.

[Données du passage](relecture-prompts.json)

## Comparaison avec l'audit précédent

- **Précédent** : 2026-12-04 15:21, agents `ollama/qwen3.5:4b`, vérificateur `ollama/qwen3.5:4b`, commit `27b258a`
- **Actuel** : 2026-12-04 16:03, agents `ollama/qwen3.5:4b`, vérificateur `ollama/qwen3.5:4b`, commit `27b258a`

Le code audité est **identique** : aucune régression n'est possible. Les écarts mesurent la variabilité et la couverture des moteurs : un constat nouveau est une **nouvelle découverte**, un constat absent n'a **pas été retrouvé** (oubli du modèle ou faux positif écarté cette fois-ci).

| Axe | Précédent | Actuel | Écart |
|---|---:|---:|---:|
| Accessibilité | 1 | 1 | +0 |
| Sécurité | 2 | 2 | +0 |
| Green IT | 0 | 0 | +0 |
| **Total** | **3** | **3** | **+0** |

3 constat(s) retrouvé(s) dans les deux audits, 1 avec une sévérité réévaluée ; 0 régression(s) possible(s), 0 nouvelle(s) découverte(s), 0 probablement corrigé(s), 0 non retrouvé(s).

### Sévérité réévaluée (1)

| Axe | Avant | Après | Emplacement | Constat |
|---|---|---|---|---|
| Sécurité | majeur | mineur | `src/routes/auth.js:20` | Jeton d'authentification à durée de vie longue |

<sub>Rapprochement automatique (`auditor/compare.py`) : même axe et même fichier, puis même règle ou titre et ligne proches. Une reformulation importante peut apparaître à la fois en nouvelle découverte et en non retrouvé.</sub>
