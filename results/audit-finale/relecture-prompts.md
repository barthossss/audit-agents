# Relecture après modification des prompts

Les deux passages utilisent Qwen 3.5 4B sur le même commit avec OSV hors ligne. Le nouveau passage utilise les copies texte isolées et les prompts du commit `b241db2`. La comparaison porte sur la couverture observée. La précision demanderait une annotation indépendante des alertes.

OpenCode a compté 27393 jetons d’entrée, 5184 de sortie et 39076 lus en cache pour les agents. Les appels du vérificateur via Ollama sont hors compteur.

[Données du passage](relecture-prompts.json)

## Rapprochement manuel

Le rapprochement automatique associe à tort le secret de session de repli à l’option `saveUninitialized` du passage précédent. Ces constats ont des causes distinctes. Après relecture, **20 constats sont communs**, deux apparaissent dans ce passage local (secret de repli et hachage SHA-1 des mots de passe) et un ancien constat local manque (création de sessions anonymes). Les deux signaux supplémentaires figurent déjà dans le [rapport de référence](AUDIT.md), respectivement à `server.js:14` et `routes/compte.js:8`. Aucune nouvelle problématique confirmée par rapport à ce rapport.

## Comparaison avec l'audit précédent

- **Précédent** : 2026-12-04 15:24, agents `ollama/qwen3.5:4b`, vérificateur `ollama/qwen3.5:4b`, commit `b2d17d7`
- **Actuel** : 2026-12-04 16:05, agents `ollama/qwen3.5:4b`, vérificateur `ollama/qwen3.5:4b`, commit `b2d17d7`

Le code audité est **identique** : aucune régression n'est possible. Les écarts mesurent la variabilité et la couverture des moteurs : un constat nouveau est une **nouvelle découverte**, un constat absent n'a **pas été retrouvé** (oubli du modèle ou faux positif écarté cette fois-ci).

| Axe | Précédent | Actuel | Écart |
|---|---:|---:|---:|
| Accessibilité | 7 | 7 | +0 |
| Sécurité | 8 | 9 | +1 |
| Green IT | 6 | 6 | +0 |
| **Total** | **21** | **22** | **+1** |

21 constat(s) retrouvé(s) dans les deux audits, 3 avec une sévérité réévaluée ; 0 régression(s) possible(s), 1 nouvelle(s) découverte(s), 0 probablement corrigé(s), 0 non retrouvé(s).

### Nouvelles découvertes (1)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| Sécurité | critique | `routes/compte.js:8` | Hashing des mots de passe avec SHA-1 faible |

### Sévérité réévaluée (3)

| Axe | Avant | Après | Emplacement | Constat |
|---|---|---|---|---|
| Accessibilité | majeur | critique | `public/css/style.css:76` | Focus clavier masqué (outline: none) |
| Accessibilité | majeur | critique | `views/partials/entete.ejs:2` | Langue de la page non déclarée (<html> sans lang) |
| Sécurité | mineur | critique | `server.js:14` | Fallback secret par défaut pour session |

<sub>Rapprochement automatique (`auditor/compare.py`) : même axe et même fichier, puis même règle ou titre et ligne proches. Une reformulation importante peut apparaître à la fois en nouvelle découverte et en non retrouvé.</sub>
