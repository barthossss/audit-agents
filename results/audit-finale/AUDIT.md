# Rapport d'audit : `https://github.com/RoxaneGall/audit-finale.git`

- **Date** : 2026-12-04 14:39
- **Moteur** : agents `codex/gpt-6.2-astra`, vérificateur `claude/claude-opus-5-5`
- **Fichiers analysés** : 20 (15 fichiers texte)
- **Durée** : 3.2 min
- **Constats** : 58

## Synthèse

| Axe | Critique | Majeur | Mineur | Total |
|---|---|---|---|---|
| Accessibilité | 0 | 12 | 4 | **16** |
| Sécurité | 9 | 8 | 4 | **21** |
| Green IT | 1 | 12 | 8 | **21** |
| **Total** | 10 | 32 | 16 | **58** |

> Source : *agent* = trouvé par l'agent LLM de l'axe puis contre-vérifié sur le code par l'agent vérificateur, *pré-scan* = règle déterministe, *agent + pré-scan* = confirmé par les deux.

### À corriger en priorité

1. **Fichier .env commité dans le dépôt** (Sécurité) : `.env:1`
1. **Dépendance vulnérable : ejs 3.1.6 (2 vulnérabilité(s) connue(s), gravité max critical : CVE-2022-29078, CVE-2024-33883)** (Sécurité) : `package.json:12`
1. **Injection SQL : requête construite par concaténation / f-string** (Sécurité) : `routes/trajets.js:18`
1. **Utilisation de eval()** (Sécurité) : `routes/trajets.js:23`
1. **Le serveur statique expose le code source et la base contenant les comptes** (Sécurité) : `server.js:12`
1. **Secret de signature des sessions divulgué dans le dépôt** (Sécurité) : `.env:2`
1. **Mots de passe hachés avec SHA-1 sans sel** (Sécurité) : `routes/compte.js:8`
1. **Jeton de réinitialisation court généré avec Math.random** (Sécurité) : `routes/compte.js:22`
1. **XSS stockée dans le texte des commentaires** (Sécurité) : `views/trajet.ejs:22`
1. **Fichier média lourd : 3 Mo** (Green IT) : `public/img/campus.png`

## Accessibilité (16)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Majeur | `views/trajet.ejs:10` | Le nombre de places disponibles est indiqué uniquement par des pastilles colorées sans texte (RGAA 3.1) | Afficher « Places disponibles : <%= trajet.places %> sur 4 » à la place du libellé « Places : » et ajouter aria-hidden="true" aux pastilles devenues décoratives. | agent |
| 2 | Majeur | `public/css/style.css:45` | Les détails du trajet ont un contraste de 2,38:1 sur fond blanc (RGAA 3.2) | Remplacer #a8a8a8 par #666 pour obtenir un contraste de 5,74:1. | agent |
| 3 | Majeur | `public/css/style.css:65` | Contraste insuffisant #fff sur #8bc34a (2.10:1 < 4.5:1) pour « .bouton » | Conserver le texte blanc et remplacer le fond par #2e7d32 pour obtenir un contraste de 5,13:1. | agent + pré-scan |
| 4 | Majeur | `public/css/style.css:76` | Focus clavier masqué (outline: none) | Conserver un indicateur de focus visible (:focus-visible avec outline contrasté). | agent + pré-scan |
| 5 | Majeur | `views/index.ejs:9` | Champ <input> sans label associé | Ajouter id="ville" au champ et placer <label for="ville">Ville de départ</label> avant celui-ci. | agent + pré-scan |
| 6 | Majeur | `views/index.ejs:10` | Champ <select> sans label associé | Ajouter id="filtre" au select et le précéder de <label for="filtre">Filtrer les trajets</label>. | agent + pré-scan |
| 7 | Majeur | `views/index.ejs:19` | L’erreur est signalée par une barre rouge sans message texte (RGAA 3.1) | Indiquer la cause de l’erreur en texte dans le paragraphe .message-erreur et retirer sa hauteur fixe de 4px pour laisser le message s’afficher sur plusieurs lignes. | agent |
| 8 | Majeur | `views/index.ejs:25` | Image sans attribut alt | Ajouter alt="" à l’avatar décoratif, le prénom du conducteur étant déjà affiché dans la même fiche. | agent + pré-scan |
| 9 | Majeur | `views/partials/entete.ejs:2` | Langue de la page non déclarée (<html> sans lang) | Ajouter lang="fr" (ou la langue du contenu) sur <html>. | agent + pré-scan |
| 10 | Majeur | `views/partials/entete.ejs:16` | Le lien de navigation vers l’accueil contient seulement une icône de voiture sans intitulé (RGAA 6.2) | Ajouter aria-label="Mon compte" au lien et aria-hidden="true" à son icône. | agent |
| 11 | Majeur | `views/trajet.ejs:16` | Le cadre de la carte n’a pas de titre accessible (RGAA 2.1) | Ajouter title="Carte du secteur du trajet" à l’iframe. | agent |
| 12 | Mineur | `views/index.ejs:27` | Hiérarchie de titres : saut de h1 à h3 | Ajouter un h2 « Trajets proposés » avant la liste pour regrouper les titres h3 des trajets. | agent + pré-scan |
| 13 | Mineur | `views/index.ejs:29` | Les liens « Voir » sont indiscernables dans la liste des liens | Donner à chaque lien un intitulé qui précise le trajet, par exemple « Voir le trajet de <%= t.depart %> à <%= t.arrivee %> ». | agent |
| 14 | Majeur | `views/partials/entete.ejs:6` | Le titre « Covoit'Campus » ne distingue pas la recherche de la fiche trajet (RGAA 8.6) | Passer un titre au partial depuis chaque vue et l’afficher dans <title>, par exemple « Recherche de trajets – Covoit'Campus » pour l’accueil et « Départ → Arrivée – Covoit'Campus » avec les villes du trajet pour la fiche. | agent |
| 15 | Mineur | `views/trajet.ejs:14` | L’action « Réserver » est annoncée comme un lien alors qu’elle déclenche une commande | Remplacer le lien par <button type="button" class="bouton" onclick="reserver(<%= trajet.id %>)">Réserver</button>. | agent |
| 16 | Mineur | `views/trajet.ejs:28` | La finalité du champ « Votre prénom » n’est pas déclarée pour le remplissage automatique (RGAA 11.13) | Ajouter autocomplete="given-name" au champ auteur. | agent |

## Sécurité (21)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Critique | `.env:1` | Fichier .env commité dans le dépôt | Révoquer la clé auprès du fournisseur, injecter sa remplaçante au déploiement, retirer .env du suivi Git et l’ajouter à .gitignore. | agent + pré-scan |
| 2 | Critique | `package.json:12` | Dépendance vulnérable : ejs 3.1.6 (2 vulnérabilité(s) connue(s), gravité max critical : CVE-2022-29078, CVE-2024-33883) | Mettre EJS à niveau vers une version maintenue intégrant les correctifs de la branche 3.1.10 ou ultérieure et vérifier le rendu des deux vues. | agent + pré-scan |
| 3 | Critique | `routes/trajets.js:18` | Injection SQL : requête construite par concaténation / f-string | Valider que ville est une chaîne de longueur bornée, écrire WHERE t.depart LIKE ? et transmettre ['%' + ville + '%'] comme paramètres de db.all. | agent + pré-scan |
| 4 | Critique | `routes/trajets.js:23` | Utilisation de eval() | Supprimer eval. Faire envoyer au formulaire des identifiants de filtre, les associer côté serveur à des prédicats prédéfinis et rejeter tout identifiant inconnu. | agent + pré-scan |
| 5 | Critique | `server.js:12` | Le serveur statique expose le code source et la base contenant les comptes | Remplacer express.static(__dirname) par un montage de /public limité au répertoire public. Stocker covoit.db hors de toute racine servie par HTTP. | agent |
| 6 | Critique | `.env:2` | Secret de signature des sessions divulgué dans le dépôt | Remplacer le secret par une valeur issue d’au moins 32 octets aléatoires, la fournir hors du dépôt et invalider les sessions existantes. | agent |
| 7 | Majeur | `package.json:10` | Dépendance vulnérable : axios 0.27.2 (24 vulnérabilité(s) connue(s), gravité max high : CVE-2023-45857, CVE-2025-27152, CVE-2025-62718, CVE-2026-101902) | Mettre Axios à niveau vers une version maintenue intégrant le correctif des URL absolues et vérifier l’appel au service de géocodage. | agent + pré-scan |
| 8 | Majeur | `package.json:13` | Dépendance vulnérable : express 4.17.1 (2 vulnérabilité(s) connue(s), gravité max moderate : CVE-2024-29041, CVE-2024-43796) | Mettre Express à niveau vers une version maintenue intégrant les correctifs de la branche 4.20.0 ou ultérieure et vérifier les redirections. | agent + pré-scan |
| 9 | Majeur | `package.json:15` | Dépendance vulnérable : moment 2.29.3 (2 vulnérabilité(s) connue(s), gravité max high : CVE-2022-31129, CVE-2026-17495) | Mettre Moment à niveau vers une version intégrant le correctif publié en 2.29.4 et vérifier le formatage des dates de trajet. | agent + pré-scan |
| 10 | Majeur | `package.json:16` | Dépendance vulnérable : sqlite3 5.0.2 (2 vulnérabilité(s) connue(s), gravité max high : CVE-2022-21227, CVE-2022-43441) | Mettre à niveau le paquet Node.js sqlite3 vers une version corrigée pour les deux avis, puis vérifier l’ouverture de la base existante et les requêtes paramétrées. | agent + pré-scan |
| 11 | Critique | `routes/compte.js:8` | Mots de passe hachés avec SHA-1 sans sel | Utiliser Argon2id avec un sel individuel. Charger le compte par courriel, vérifier le mot de passe avec la bibliothèque de hachage et migrer les anciennes empreintes à la connexion ou à la réinitialisation. | agent |
| 12 | Majeur | `routes/compte.js:16` | L’identifiant de session est conservé après authentification | Après vérification du mot de passe, appeler req.session.regenerate puis enregistrer l’identifiant du membre dans la nouvelle session avant la redirection. | agent |
| 13 | Critique | `routes/compte.js:22` | Jeton de réinitialisation court généré avec Math.random | Générer le jeton avec crypto.randomBytes(32), en conserver uniquement une empreinte et lui imposer une échéance et un usage unique. | agent |
| 14 | Majeur | `routes/compte.js:30` | Un membre connecté peut modifier le profil d’un autre membre | Utiliser req.session.membre.id comme cible de la mise à jour. Si la route conserve le paramètre :id, refuser toute discordance avec l’identité authentifiée. | agent |
| 15 | Majeur | `server.js:14` | Le serveur utilise un secret de session codé en dur si la configuration manque | Supprimer la valeur de repli et interrompre le démarrage si SESSION_SECRET est absent ou vide. | agent |
| 16 | Mineur | `server.js:16` | Les visites anonymes créent des sessions dans le stockage mémoire du serveur | Configurer saveUninitialized à false et utiliser en production un stockage de sessions avec expiration et capacité bornée. | agent |
| 17 | Majeur | `server.js:17` | Cookie de session lisible par JavaScript et transmissible en HTTP | Activer httpOnly et secure en production et servir l’application en HTTPS. Si un proxy termine TLS, configurer Express pour reconnaître ce proxy. | agent |
| 18 | Critique | `views/trajet.ejs:22` | XSS stockée dans le texte des commentaires | Remplacer <%- c.texte %> par <%= c.texte %> pour échapper aussi les commentaires déjà enregistrés. | agent |
| 19 | Mineur | `routes/compte.js:12` | Les identifiants de connexion sont utilisés sans validation serveur | Avant le hachage, exiger un courriel de format et de longueur valides ainsi qu’un mot de passe de type chaîne et de longueur bornée. Renvoyer 400 pour une entrée mal formée. | agent |
| 20 | Mineur | `routes/compte.js:30` | Le prénom et le téléphone sont enregistrés sans validation | Avant l’UPDATE, vérifier que les deux champs sont des chaînes de longueur bornée et que le téléphone respecte le format accepté. | agent |
| 21 | Mineur | `routes/trajets.js:46` | Un commentaire peut être enregistré pour un trajet inexistant avec des champs non validés | Exiger un identifiant entier positif et un trajet existant, puis vérifier que l’auteur et le texte sont des chaînes non vides de longueur bornée avant l’insertion. | agent |

## Green IT (21)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Critique | `public/img/campus.png` | Fichier média lourd : 3 Mo | Compresser et redimensionner à la taille d'affichage ; convertir en WebP/AVIF (images) ou WebM/H.265 (vidéo) ; charger en lazy-loading. | pré-scan |
| 2 | Majeur | `views/index.ejs:4` | La bannière d’accueil utilise un PNG de 3 Mo à toutes les largeurs d’écran | Encoder la photo du campus en WebP ou AVIF à plusieurs largeurs et renseigner srcset et sizes pour que le navigateur télécharge la variante adaptée. | agent |
| 3 | Majeur | `package.json:15` | Librairie lourde ou superflue : moment | Créer un formateur Intl.DateTimeFormat réutilisable hors de la boucle, reproduire le format d’affichage voulu et retirer Moment des dépendances. | agent + pré-scan |
| 4 | Majeur | `public/img/avatars/membre-1.png` | Fichier média lourd : 1 Mo | Compresser et redimensionner à la taille d'affichage ; convertir en WebP/AVIF (images) ou WebM/H.265 (vidéo) ; charger en lazy-loading. | pré-scan |
| 5 | Majeur | `public/img/avatars/membre-2.png` | Fichier média lourd : 1 Mo | Compresser et redimensionner à la taille d'affichage ; convertir en WebP/AVIF (images) ou WebM/H.265 (vidéo) ; charger en lazy-loading. | pré-scan |
| 6 | Majeur | `public/img/avatars/membre-3.png` | Fichier média lourd : 840 Ko | Compresser et redimensionner à la taille d'affichage ; convertir en WebP/AVIF (images) ou WebM/H.265 (vidéo) ; charger en lazy-loading. | pré-scan |
| 7 | Majeur | `public/js/carte.js:7` | Chaque fiche ouverte interroge le serveur et SQLite toutes les deux secondes | Conserver le nombre de places déjà rendu dans le HTML et transmettre les changements aux fiches ouvertes par événements serveur (SSE) lorsqu’une réservation modifie la disponibilité. | agent |
| 8 | Majeur | `routes/trajets.js:17` | La recherche lit tous les trajets correspondants avant de filtrer en mémoire | Traduire les deux filtres du formulaire en prédicats SQL, sélectionner les colonnes affichées et paginer côté serveur avec un ordre stable sur la date et l’identifiant. | agent |
| 9 | Majeur | `routes/trajets.js:26` | Chaque trajet déclenche un géocodage séquentiel dont le résultat est inutilisé | Supprimer le calcul de trajet.position et la fonction coordonnees. La vue index n’utilise pas cette valeur. Retirer également Axios de package.json une fois cet unique appel supprimé. | agent |
| 10 | Mineur | `routes/trajets.js:38` | La fiche charge et rend tous les commentaires du trajet sans limite | Sélectionner uniquement les champs nécessaires et servir les commentaires par pages de taille bornée, avec l’identifiant comme curseur. | agent |
| 11 | Majeur | `views/index.ejs:25` | La liste charge des avatars de 840 Ko à 1 Mo pour un affichage de 48 × 48 px | Générer des vignettes WebP de 48 et 96 px, les proposer via srcset pour les densités 1x et 2x, et ajouter loading="lazy" aux avatars hors écran. | agent |
| 12 | Majeur | `views/partials/entete.ejs:8` | Font Awesome charge sa feuille complète non minifiée pour deux icônes | Remplacer les pictogrammes voiture et utilisateur par deux SVG intégrés aux liens, puis supprimer la feuille all.css et le chargement de la police associée. | agent |
| 13 | Majeur | `views/partials/entete.ejs:10` | Toutes les pages chargent Leaflet pour initialiser une carte masquée | Retirer le script et la feuille de style Leaflet de l’en-tête, le conteneur carte-fond et son initialisation dans carte.js. La carte visible sur la fiche utilise une iframe indépendante. | agent |
| 14 | Majeur | `views/trajet.ejs:4` | La fiche trajet sert aussi les avatars PNG d’origine de 840 Ko à 1 Mo | Définir la taille d’affichage de l’avatar sur la fiche et servir des variantes WebP ou AVIF dimensionnées pour cet emplacement. | agent |
| 15 | Mineur | `public/js/carte.js:12` | Les quatre indicateurs de places sont réécrits même quand la disponibilité est identique | Mémoriser les éléments et la disponibilité affichée, puis modifier uniquement les indicateurs qui changent d’état. | agent |
| 16 | Mineur | `public/js/carte.js:18` | La réservation recharge toute la fiche, même quand le serveur répond en erreur HTTP | Vérifier le statut de la réponse, afficher l’erreur en cas d’échec et mettre à jour uniquement la disponibilité après une réservation réussie. | agent |
| 17 | Mineur | `routes/compte.js:12` | La connexion lit toutes les colonnes du membre et conserve la ligne entière en session | Sélectionner uniquement l’identifiant du membre et conserver cet identifiant en session pour les contrôles de connexion du lot. | agent |
| 18 | Mineur | `server.js:12` | Les ressources statiques sont servies sans durée de fraîcheur positive | Versionner les URL des images, du CSS et du JavaScript, puis définir un maxAge long pour ces fichiers afin d’éviter leur revalidation à chaque nouvelle consultation. | agent |
| 19 | Mineur | `server.js:15` | Les sessions existantes sont réenregistrées même sans modification | Configurer resave à false pour éviter les écritures de session lors des simples consultations. | agent |
| 20 | Mineur | `server.js:16` | Une session est créée et stockée dès la première consultation anonyme | Configurer saveUninitialized à false pour différer le stockage de la session et l’envoi du cookie jusqu’à la première écriture, ici lors de la connexion. | agent |
| 21 | Mineur | `views/trajet.ejs:16` | La carte OpenStreetMap embarquée se charge immédiatement à chaque ouverture de fiche | Afficher un bouton « Afficher la carte » et créer l’iframe lors de son activation pour réserver le chargement du document tiers et des tuiles aux visiteurs qui consultent la carte. | agent |


## Comparaison avec l'audit précédent

- **Précédent** : 2026-12-04 13:09, agents `codex/gpt-6.2-sol`, vérificateur `claude/claude-opus-5-5`, commit `b2d17d7`
- **Actuel** : 2026-12-04 14:39, agents `codex/gpt-6.2-astra`, vérificateur `claude/claude-opus-5-5`, commit `b2d17d7`

Le code audité est **identique** : aucune régression n'est possible. Les écarts mesurent la variabilité et la couverture des moteurs : un constat nouveau est une **nouvelle découverte**, un constat absent n'a **pas été retrouvé** (oubli du modèle ou faux positif écarté cette fois-ci).

| Axe | Précédent | Actuel | Écart |
|---|---:|---:|---:|
| Accessibilité | 14 | 16 | +2 |
| Sécurité | 23 | 21 | -2 |
| Green IT | 17 | 21 | +4 |
| **Total** | **54** | **58** | **+4** |

45 constat(s) retrouvé(s) dans les deux audits, 4 avec une sévérité réévaluée ; 0 régression(s) possible(s), 13 nouvelle(s) découverte(s), 0 probablement corrigé(s), 9 non retrouvé(s).

### Nouvelles découvertes (13)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| Accessibilité | mineur | `views/index.ejs:29` | Les liens « Voir » sont indiscernables dans la liste des liens |
| Accessibilité | mineur | `views/trajet.ejs:14` | L’action « Réserver » est annoncée comme un lien alors qu’elle déclenche une commande |
| Accessibilité | mineur | `views/trajet.ejs:28` | La finalité du champ « Votre prénom » n’est pas déclarée pour le remplissage automatique (RGAA 11.13) |
| Sécurité | majeur | `routes/compte.js:16` | L’identifiant de session est conservé après authentification |
| Sécurité | mineur | `routes/compte.js:30` | Le prénom et le téléphone sont enregistrés sans validation |
| Sécurité | mineur | `routes/trajets.js:46` | Un commentaire peut être enregistré pour un trajet inexistant avec des champs non validés |
| Sécurité | mineur | `server.js:16` | Les visites anonymes créent des sessions dans le stockage mémoire du serveur |
| Green IT | majeur | `views/partials/entete.ejs:10` | Toutes les pages chargent Leaflet pour initialiser une carte masquée |
| Green IT | mineur | `public/js/carte.js:12` | Les quatre indicateurs de places sont réécrits même quand la disponibilité est identique |
| Green IT | mineur | `public/js/carte.js:18` | La réservation recharge toute la fiche, même quand le serveur répond en erreur HTTP |
| Green IT | mineur | `routes/compte.js:12` | La connexion lit toutes les colonnes du membre et conserve la ligne entière en session |
| Green IT | mineur | `server.js:12` | Les ressources statiques sont servies sans durée de fraîcheur positive |
| Green IT | mineur | `server.js:16` | Une session est créée et stockée dès la première consultation anonyme |

### Non retrouvés par ce passage (9)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| Accessibilité | majeur | `views/trajet.ejs:4` | Image sans attribut alt |
| Sécurité | majeur | `routes/compte.js:11` | Tentatives de connexion sans limitation dans l’application |
| Sécurité | majeur | `routes/compte.js:27` | Modification de profil par POST sans protection CSRF explicite |
| Sécurité | mineur | `package.json:14` | Express-session 1.17.0 impose une version vulnérable de cookie |
| Sécurité | mineur | `routes/trajets.js:46` | Publication de commentaires sans validation de l’identifiant, de l’auteur ni du texte |
| Sécurité | mineur | `routes/trajets.js:52` | Identifiant du trajet non validé sur l’API de disponibilité |
| Sécurité | mineur | `views/partials/entete.ejs:10` | Script Leaflet chargé depuis un CDN sans vérification d’intégrité |
| Green IT | majeur | `public/js/carte.js:2` | Leaflet et sa couche de tuiles sont initialisés pour une carte masquée |
| Green IT | mineur | `server.js:12` | Express ne configure aucune compression des réponses textuelles |

### Sévérité réévaluée (4)

| Axe | Avant | Après | Emplacement | Constat |
|---|---|---|---|---|
| Sécurité | majeur | critique | `.env:2` | Secret de signature des sessions divulgué dans le dépôt |
| Sécurité | majeur | critique | `routes/compte.js:22` | Jeton de réinitialisation court généré avec Math.random |
| Sécurité | majeur | critique | `views/trajet.ejs:22` | XSS stockée dans le texte des commentaires |
| Green IT | mineur | majeur | `package.json:15` | Librairie lourde ou superflue : moment |

<sub>Rapprochement automatique (`auditor/compare.py`) : même axe et même fichier, puis même règle ou titre et ligne proches. Une reformulation importante peut apparaître à la fois en nouvelle découverte et en non retrouvé.</sub>

## Vérifications complémentaires

[Comparaison du passage Qwen local](relecture-locale.md) · [Deux passages du pré-scan](verification-statique.md)

[Comparaison après modification des prompts](relecture-prompts.md)
