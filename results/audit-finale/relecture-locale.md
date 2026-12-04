# Relecture locale avec Qwen 3.5 4B

Trois agents et un vérificateur locaux ont relu le commit `b2d17d7e7a46486c75c47cd8ca1350858c561af0` en 159 secondes, avec OSV hors ligne. OpenCode a enregistré 56793 jetons d’entrée, 4916 de sortie et 105101 lus en cache pour les trois agents. Les appels directs du vérificateur à Ollama sont hors compteur.

## Relecture des deux écarts

Les deux constats classés automatiquement comme nouveaux décrivent des problèmes déjà documentés dans le [rapport de référence](AUDIT.md). À `server.js:17`, les deux rapports relèvent les mêmes options du cookie de session. À `public/js/carte.js:7`, ils décrivent la même interrogation périodique de deux secondes, avec une sévérité différente. Après rapprochement manuel, les 21 constats locaux ont tous un équivalent parmi les 58 du rapport de référence. **Aucune nouvelle problématique confirmée sur ce passage.**

## Comparaison avec l'audit précédent

- **Précédent** : 2026-12-04 14:39, agents `codex/gpt-6.2-astra`, vérificateur `claude/claude-opus-5-5`, commit `b2d17d7`
- **Actuel** : 2026-12-04 15:24, agents `ollama/qwen3.5:4b`, vérificateur `ollama/qwen3.5:4b`, commit `b2d17d7`

Le code audité est **identique** : aucune régression n'est possible. Les écarts mesurent la variabilité et la couverture des moteurs : un constat nouveau est une **nouvelle découverte**, un constat absent n'a **pas été retrouvé** (oubli du modèle ou faux positif écarté cette fois-ci).

| Axe | Précédent | Actuel | Écart |
|---|---:|---:|---:|
| Accessibilité | 16 | 7 | -9 |
| Sécurité | 21 | 8 | -13 |
| Green IT | 21 | 6 | -15 |
| **Total** | **58** | **21** | **-37** |

19 constat(s) retrouvé(s) dans les deux audits, 1 avec une sévérité réévaluée ; 0 régression(s) possible(s), 2 nouvelle(s) découverte(s), 0 probablement corrigé(s), 39 non retrouvé(s).

### Nouvelles découvertes (2)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| Sécurité | majeur | `server.js:17` | Cookies envoyés sans secure ni httpOnly |
| Green IT | mineur | `public/js/carte.js:7` | Polling trop fréquent (2s au lieu de ≥5s) |

### Non retrouvés par ce passage (39)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| Accessibilité | majeur | `public/css/style.css:45` | Les détails du trajet ont un contraste de 2,38:1 sur fond blanc (RGAA 3.2) |
| Accessibilité | majeur | `views/index.ejs:19` | L’erreur est signalée par une barre rouge sans message texte (RGAA 3.1) |
| Accessibilité | majeur | `views/partials/entete.ejs:6` | Le titre « Covoit'Campus » ne distingue pas la recherche de la fiche trajet (RGAA 8.6) |
| Accessibilité | majeur | `views/partials/entete.ejs:16` | Le lien de navigation vers l’accueil contient seulement une icône de voiture sans intitulé (RGAA 6.2) |
| Accessibilité | majeur | `views/trajet.ejs:10` | Le nombre de places disponibles est indiqué uniquement par des pastilles colorées sans texte (RGAA 3.1) |
| Accessibilité | majeur | `views/trajet.ejs:16` | Le cadre de la carte n’a pas de titre accessible (RGAA 2.1) |
| Accessibilité | mineur | `views/index.ejs:29` | Les liens « Voir » sont indiscernables dans la liste des liens |
| Accessibilité | mineur | `views/trajet.ejs:14` | L’action « Réserver » est annoncée comme un lien alors qu’elle déclenche une commande |
| Accessibilité | mineur | `views/trajet.ejs:28` | La finalité du champ « Votre prénom » n’est pas déclarée pour le remplissage automatique (RGAA 11.13) |
| Sécurité | critique | `.env:2` | Secret de signature des sessions divulgué dans le dépôt |
| Sécurité | critique | `package.json:12` | Dépendance vulnérable : ejs 3.1.6 (2 vulnérabilité(s) connue(s), gravité max critical : CVE-2022-29078, CVE-2024-33883) |
| Sécurité | critique | `routes/compte.js:8` | Mots de passe hachés avec SHA-1 sans sel |
| Sécurité | critique | `routes/compte.js:22` | Jeton de réinitialisation court généré avec Math.random |
| Sécurité | critique | `server.js:12` | Le serveur statique expose le code source et la base contenant les comptes |
| Sécurité | critique | `views/trajet.ejs:22` | XSS stockée dans le texte des commentaires |
| Sécurité | majeur | `package.json:16` | Dépendance vulnérable : sqlite3 5.0.2 (2 vulnérabilité(s) connue(s), gravité max high : CVE-2022-21227, CVE-2022-43441) |
| Sécurité | majeur | `routes/compte.js:16` | L’identifiant de session est conservé après authentification |
| Sécurité | majeur | `routes/compte.js:30` | Un membre connecté peut modifier le profil d’un autre membre |
| Sécurité | majeur | `server.js:14` | Le serveur utilise un secret de session codé en dur si la configuration manque |
| Sécurité | mineur | `routes/compte.js:12` | Les identifiants de connexion sont utilisés sans validation serveur |
| Sécurité | mineur | `routes/compte.js:30` | Le prénom et le téléphone sont enregistrés sans validation |
| Sécurité | mineur | `routes/trajets.js:46` | Un commentaire peut être enregistré pour un trajet inexistant avec des champs non validés |
| Sécurité | mineur | `server.js:16` | Les visites anonymes créent des sessions dans le stockage mémoire du serveur |
| Green IT | majeur | `public/js/carte.js:7` | Chaque fiche ouverte interroge le serveur et SQLite toutes les deux secondes |
| Green IT | majeur | `routes/trajets.js:17` | La recherche lit tous les trajets correspondants avant de filtrer en mémoire |
| Green IT | majeur | `routes/trajets.js:26` | Chaque trajet déclenche un géocodage séquentiel dont le résultat est inutilisé |
| Green IT | majeur | `views/index.ejs:4` | La bannière d’accueil utilise un PNG de 3 Mo à toutes les largeurs d’écran |
| Green IT | majeur | `views/index.ejs:25` | La liste charge des avatars de 840 Ko à 1 Mo pour un affichage de 48 × 48 px |
| Green IT | majeur | `views/partials/entete.ejs:8` | Font Awesome charge sa feuille complète non minifiée pour deux icônes |
| Green IT | majeur | `views/partials/entete.ejs:10` | Toutes les pages chargent Leaflet pour initialiser une carte masquée |
| Green IT | majeur | `views/trajet.ejs:4` | La fiche trajet sert aussi les avatars PNG d’origine de 840 Ko à 1 Mo |
| Green IT | mineur | `public/js/carte.js:12` | Les quatre indicateurs de places sont réécrits même quand la disponibilité est identique |
| Green IT | mineur | `public/js/carte.js:18` | La réservation recharge toute la fiche, même quand le serveur répond en erreur HTTP |
| Green IT | mineur | `routes/compte.js:12` | La connexion lit toutes les colonnes du membre et conserve la ligne entière en session |
| Green IT | mineur | `routes/trajets.js:38` | La fiche charge et rend tous les commentaires du trajet sans limite |
| Green IT | mineur | `server.js:12` | Les ressources statiques sont servies sans durée de fraîcheur positive |
| Green IT | mineur | `server.js:15` | Les sessions existantes sont réenregistrées même sans modification |
| Green IT | mineur | `server.js:16` | Une session est créée et stockée dès la première consultation anonyme |
| Green IT | mineur | `views/trajet.ejs:16` | La carte OpenStreetMap embarquée se charge immédiatement à chaque ouverture de fiche |

### Sévérité réévaluée (1)

| Axe | Avant | Après | Emplacement | Constat |
|---|---|---|---|---|
| Sécurité | majeur | mineur | `server.js:17` | Session saveUninitialized activé (non conforme à Express Session Best Practices) |

<sub>Rapprochement automatique (`auditor/compare.py`) : même axe et même fichier, puis même règle ou titre et ligne proches. Une reformulation importante peut apparaître à la fois en nouvelle découverte et en non retrouvé.</sub>

[Constats détaillés du passage Qwen (JSON)](relecture-locale.json)
