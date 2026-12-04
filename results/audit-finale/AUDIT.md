# Rapport d'audit : `https://github.com/RoxaneGall/audit-finale.git`

- **Date** : 2026-12-04 13:09
- **Moteur** : agents `codex`, vérificateur `claude`
- **Fichiers analysés** : 20 (15 fichiers texte)
- **Durée** : 3.4 min
- **Constats** : 54

## Synthèse

| Axe | Critique | Majeur | Mineur | Total |
|---|---|---|---|---|
| Accessibilité | 0 | 13 | 1 | **14** |
| Sécurité | 6 | 12 | 5 | **23** |
| Green IT | 1 | 11 | 5 | **17** |
| **Total** | 7 | 36 | 11 | **54** |

> Source : *agent* = trouvé par l'agent LLM de l'axe puis contre-vérifié sur le code par l'agent vérificateur, *pré-scan* = règle déterministe, *agent + pré-scan* = confirmé par les deux.

### À corriger en priorité

1. **Fichier .env commité dans le dépôt** (Sécurité) : `.env:1`
1. **Dépendance vulnérable : ejs 3.1.6 (2 vulnérabilité(s) connue(s), gravité max critical : CVE-2022-29078, CVE-2024-33883)** (Sécurité) : `package.json:12`
1. **Injection SQL : requête construite par concaténation / f-string** (Sécurité) : `routes/trajets.js:18`
1. **Utilisation de eval()** (Sécurité) : `routes/trajets.js:23`
1. **La publication statique de la racine expose la base SQLite après sa création** (Sécurité) : `server.js:12`
1. **Mots de passe hachés avec SHA-1 sans sel** (Sécurité) : `routes/compte.js:8`
1. **Fichier média lourd : 3 Mo** (Green IT) : `public/img/campus.png`

## Accessibilité (14)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Majeur | `public/css/style.css:45` | Contraste insuffisant des détails de trajet sur fond blanc (2,38:1, RGAA 3.2) | Remplacer #a8a8a8 par #595959 pour obtenir 7,00:1 sur fond blanc. | agent |
| 2 | Majeur | `public/css/style.css:65` | Contraste insuffisant #fff sur #8bc34a (2.10:1 < 4.5:1) pour « .bouton » | Remplacer le blanc par #222 pour obtenir 7,58:1 sur le fond #8bc34a. | agent + pré-scan |
| 3 | Majeur | `public/css/style.css:76` | Focus clavier masqué (outline: none) | Conserver un indicateur de focus visible (:focus-visible avec outline contrasté). | agent + pré-scan |
| 4 | Majeur | `views/index.ejs:9` | Champ <input> sans label associé | Ajouter id="ville" au champ et insérer <label for="ville">Ville de départ</label>. | agent + pré-scan |
| 5 | Majeur | `views/index.ejs:10` | Champ <select> sans label associé | Ajouter id="filtre" au select et insérer <label for="filtre">Filtrer les trajets</label>. | agent + pré-scan |
| 6 | Majeur | `views/index.ejs:19` | Erreur signalée uniquement par une barre rouge (RGAA 3.1) | Afficher dans le paragraphe un message textuel qui explique l’erreur et retirer la hauteur fixe de 4 px définie pour .message-erreur. | agent |
| 7 | Majeur | `views/index.ejs:25` | Image sans attribut alt | Ajouter alt="" à l’avatar, puisque le prénom du conducteur figure dans le texte adjacent. | agent + pré-scan |
| 8 | Majeur | `views/partials/entete.ejs:2` | Langue de la page non déclarée (<html> sans lang) | Ajouter lang="fr" (ou la langue du contenu) sur <html>. | agent + pré-scan |
| 9 | Majeur | `views/partials/entete.ejs:16` | Lien d’accueil à icône seule sans nom accessible (RGAA 6.2) | Ajouter aria-label="Mon compte" au lien et aria-hidden="true" à l’icône. | agent |
| 10 | Majeur | `views/trajet.ejs:4` | Image sans attribut alt | Ajouter un alt descriptif (alt="" si purement décorative). | pré-scan |
| 11 | Majeur | `views/trajet.ejs:10` | Disponibilité des places indiquée uniquement par la couleur (RGAA 3.1) | Afficher le nombre de places libres en texte et ajouter un symbole distinct à chaque état, accompagné d’une légende visible. | agent |
| 12 | Majeur | `views/trajet.ejs:16` | Cadre de la carte sans titre (RGAA 2.1) | Ajouter title="Carte du secteur du trajet" à l’iframe. | agent |
| 13 | Mineur | `views/index.ejs:27` | Hiérarchie de titres : saut de h1 à h3 | Utiliser un h2 pour chaque intitulé de trajet. | agent + pré-scan |
| 14 | Majeur | `views/partials/entete.ejs:6` | Titre de page identique pour l’accueil et la fiche trajet (RGAA 8.6) | Passer un titre au partial depuis chaque vue et l’afficher avec <%= titrePage %>, en incluant le départ et l’arrivée dans le titre de la fiche trajet. | agent |

## Sécurité (23)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Critique | `.env:1` | Fichier .env commité dans le dépôt | Retirer le fichier du dépôt (git rm --cached), l'ajouter au .gitignore et faire tourner les secrets. | pré-scan |
| 2 | Critique | `package.json:12` | Dépendance vulnérable : ejs 3.1.6 (2 vulnérabilité(s) connue(s), gravité max critical : CVE-2022-29078, CVE-2024-33883) | Installer une version maintenue qui inclut les correctifs de la 3.1.10 et vérifier que les options de rendu restent contrôlées par le serveur. [Correctifs EJS jusqu’à la 3.1.10](https://github.com/mde/ejs/compare/v3.1.6...v3.1.10) | agent + pré-scan |
| 3 | Critique | `routes/trajets.js:18` | Injection SQL : requête construite par concaténation / f-string | Valider que ville est une chaîne de longueur bornée, utiliser WHERE t.depart LIKE ? et lier le motif %ville% comme paramètre SQLite. | agent + pré-scan |
| 4 | Critique | `routes/trajets.js:23` | Utilisation de eval() | Supprimer eval, remplacer les expressions du formulaire par des identifiants de filtre et associer chaque identifiant autorisé à un prédicat défini côté serveur. Rejeter les identifiants inconnus. | agent + pré-scan |
| 5 | Critique | `server.js:12` | La publication statique de la racine expose la base SQLite après sa création | Monter express.static sur le seul dossier public sous /public et stocker la base SQLite hors de tout répertoire servi. | agent |
| 6 | Majeur | `.env:2` | Secret de session et clé de géocodage versionnés dans .env | Renouveler les deux valeurs, invalider les sessions existantes, retirer .env du suivi Git, l’ajouter à .gitignore et injecter les nouvelles valeurs depuis un gestionnaire de secrets. | agent |
| 7 | Majeur | `package.json:10` | Dépendance vulnérable : axios 0.27.2 (24 vulnérabilité(s) connue(s), gravité max high : CVE-2023-45857, CVE-2025-27152, CVE-2025-62718, CVE-2026-101902) | Migrer vers une version maintenue et corrigée d’Axios, puis vérifier les dépendances résolues. [Avis Axios](https://github.com/axios/axios/security/advisories/GHSA-jr5f-v2jv-69x6) | agent + pré-scan |
| 8 | Majeur | `package.json:13` | Dépendance vulnérable : express 4.17.1 (2 vulnérabilité(s) connue(s), gravité max moderate : CVE-2024-29041, CVE-2024-43796) | Mettre à jour vers une version maintenue d’Express intégrant les correctifs de sécurité et tester les redirections. [Avis Express](https://github.com/expressjs/express/security/advisories/GHSA-rv95-896h-c2vc) | agent + pré-scan |
| 9 | Mineur | `package.json:14` | Express-session 1.17.0 impose une version vulnérable de cookie | Mettre à jour express-session vers une version maintenue et vérifier que cookie est résolu en version 0.7.2 ou ultérieure. [Historique express-session](https://github.com/expressjs/session/blob/master/HISTORY.md) | agent |
| 10 | Majeur | `package.json:15` | Dépendance vulnérable : moment 2.29.3 (2 vulnérabilité(s) connue(s), gravité max high : CVE-2022-31129, CVE-2026-17495) | Installer une version intégrant le correctif de la 2.29.4 et borner la longueur des dates textuelles avant leur analyse. [Avis Moment](https://github.com/advisories/GHSA-wc69-rhjr-hc9g) | agent + pré-scan |
| 11 | Majeur | `package.json:16` | Dépendance vulnérable : sqlite3 5.0.2 (2 vulnérabilité(s) connue(s), gravité max high : CVE-2022-21227, CVE-2022-43441) | Installer une version corrigée de sqlite3 et vérifier le type des entrées avant leur liaison aux requêtes. [Avis CVE-2022-21227](https://github.com/advisories/GHSA-9qrh-qjmc-5w2p) | agent + pré-scan |
| 12 | Critique | `routes/compte.js:8` | Mots de passe hachés avec SHA-1 sans sel | Rechercher le membre par e-mail, vérifier le mot de passe avec Argon2id et remplacer chaque ancien hash SHA-1 après une connexion réussie. Utiliser Argon2id pour tous les nouveaux mots de passe. | agent |
| 13 | Majeur | `routes/compte.js:11` | Tentatives de connexion sans limitation dans l’application | Limiter les tentatives par compte et par adresse IP avant le calcul du hachage, avec des délais progressifs et une expiration des compteurs. | agent |
| 14 | Majeur | `routes/compte.js:22` | Jeton de réinitialisation généré avec Math.random et stocké en clair | Générer le jeton avec crypto.randomBytes(32), stocker uniquement son empreinte cryptographique avec une expiration courte et le rendre à usage unique. | agent |
| 15 | Majeur | `routes/compte.js:27` | Modification de profil par POST sans protection CSRF explicite | Exiger un jeton CSRF lié à la session pour cette route et le vérifier avant toute modification. Définir aussi un attribut SameSite adapté sur le cookie. | agent |
| 16 | Majeur | `routes/compte.js:30` | IDOR permettant à un membre connecté de modifier le profil d’un autre membre | Utiliser l’identifiant du membre issu de la session pour la mise à jour et supprimer l’identifiant de la route, ou rejeter toute discordance avant la requête SQL. | agent |
| 17 | Majeur | `server.js:14` | Secret de signature de session prévisible codé en dur comme valeur de secours | Supprimer la valeur de secours, exiger un secret généré avec au moins 32 octets aléatoires et interrompre le démarrage si le secret est absent. | agent |
| 18 | Majeur | `server.js:17` | Cookie de session accessible à JavaScript et transmissible sur HTTP | En production, imposer HTTPS et définir secure: true et httpOnly: true. En cas de terminaison TLS par un proxy, configurer trust proxy pour ce proxy de confiance. | agent |
| 19 | Majeur | `views/trajet.ejs:22` | XSS stockée dans le texte des commentaires | Remplacer le rendu brut <%- c.texte %> par le rendu échappé <%= c.texte %>, ce qui protège aussi l’affichage des commentaires déjà enregistrés. | agent |
| 20 | Mineur | `routes/compte.js:12` | E-mail et mot de passe utilisés sans validation côté serveur | Exiger des chaînes de longueur bornée, valider le format de l’e-mail et rejeter par une réponse 400 les valeurs absentes, les tableaux et les objets avant le hachage et la requête. | agent |
| 21 | Mineur | `routes/trajets.js:46` | Publication de commentaires sans validation de l’identifiant, de l’auteur ni du texte | Exiger un identifiant décimal entier positif, confirmer l’existence du trajet et valider que l’auteur et le texte sont des chaînes non vides de longueur bornée avant l’insertion. | agent |
| 22 | Mineur | `routes/trajets.js:52` | Identifiant du trajet non validé sur l’API de disponibilité | Réutiliser la validation d’identifiant du trajet avant la requête et renvoyer une réponse 400 pour tout identifiant invalide. | agent |
| 23 | Mineur | `views/partials/entete.ejs:10` | Script Leaflet chargé depuis un CDN sans vérification d’intégrité | Ajouter une empreinte SRI correspondant exactement au fichier Leaflet épinglé et définir crossorigin="anonymous", ou servir le fichier vérifié localement. | agent |

## Green IT (17)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Critique | `public/img/campus.png` | Fichier média lourd : 3 Mo | Compresser et redimensionner à la taille d'affichage ; convertir en WebP/AVIF (images) ou WebM/H.265 (vidéo) ; charger en lazy-loading. | pré-scan |
| 2 | Majeur | `views/index.ejs:4` | Image d’accueil de 3 Mo chargée à chaque ouverture sans variante adaptée | Encoder la photo en WebP ou AVIF sous 200 Ko et fournir plusieurs largeurs avec srcset et sizes pour adapter le téléchargement à l’écran. | agent |
| 3 | Majeur | `public/img/avatars/membre-1.png` | Fichier média lourd : 1 Mo | Compresser et redimensionner à la taille d'affichage ; convertir en WebP/AVIF (images) ou WebM/H.265 (vidéo) ; charger en lazy-loading. | pré-scan |
| 4 | Majeur | `public/img/avatars/membre-2.png` | Fichier média lourd : 1 Mo | Compresser et redimensionner à la taille d'affichage ; convertir en WebP/AVIF (images) ou WebM/H.265 (vidéo) ; charger en lazy-loading. | pré-scan |
| 5 | Majeur | `public/img/avatars/membre-3.png` | Fichier média lourd : 840 Ko | Compresser et redimensionner à la taille d'affichage ; convertir en WebP/AVIF (images) ou WebM/H.265 (vidéo) ; charger en lazy-loading. | pré-scan |
| 6 | Majeur | `public/js/carte.js:2` | Leaflet et sa couche de tuiles sont initialisés pour une carte masquée | Retirer la carte de fond masquée, l’initialisation Leaflet et les imports Leaflet de l’en-tête partagé. Conserver la carte intégrée à la fiche trajet. | agent |
| 7 | Majeur | `public/js/carte.js:7` | Le nombre de places est redemandé toutes les deux secondes | Publier les changements de disponibilité via SSE après les modifications en base et mettre à jour l’affichage à réception d’un événement. | agent |
| 8 | Majeur | `routes/trajets.js:17` | La recherche charge tous les trajets et filtre les résultats en mémoire | Projeter uniquement les colonnes utilisées, appliquer les filtres en SQL et paginer avec une taille maximale et un ordre stable, par date puis par identifiant. | agent |
| 9 | Majeur | `routes/trajets.js:26` | Un géocodage externe séquentiel par trajet produit une position inutilisée | Supprimer l’appel et la fonction de géocodage puisque le rendu ne lit jamais position. Retirer également l’import et la dépendance axios, utilisés uniquement pour cet appel. | agent |
| 10 | Majeur | `views/index.ejs:25` | Avatars PNG de 840 Ko à 1 Mo pour un affichage de 48 pixels | Servir des miniatures WebP ou AVIF de 48 et 96 pixels via srcset, renseigner width et height et ajouter loading="lazy" aux avatars hors écran. | agent |
| 11 | Majeur | `views/trajet.ejs:4` | La fiche charge les avatars PNG originaux de 840 Ko à 1 Mo | Définir la taille d’affichage de l’avatar et servir une version WebP ou AVIF redimensionnée, avec une variante haute densité. | agent |
| 12 | Mineur | `package.json:15` | Librairie lourde ou superflue : moment | Réutiliser une instance d’Intl.DateTimeFormat avec formatToParts pour conserver le rendu existant, puis supprimer l’import et la dépendance Moment. | agent + pré-scan |
| 13 | Mineur | `routes/trajets.js:38` | La fiche récupère toutes les colonnes de tous les commentaires | Sélectionner uniquement auteur et texte, limiter la première page et charger les commentaires suivants par lots dans un ordre stable. | agent |
| 14 | Mineur | `server.js:12` | Express ne configure aucune compression des réponses textuelles | Activer la compression des réponses HTML, CSS, JavaScript et JSON au serveur HTTP, en amont du service des fichiers statiques et des routes. | agent |
| 15 | Mineur | `server.js:15` | Les sessions sont enregistrées même en l’absence de modification | Passer resave et saveUninitialized à false pour éviter de réenregistrer les sessions inchangées et de créer une session lors d’une consultation anonyme. | agent |
| 16 | Majeur | `views/partials/entete.ejs:8` | Feuille Font Awesome complète et non minifiée pour deux icônes | Remplacer les deux icônes par des SVG locaux et supprimer la feuille Font Awesome externe. | agent |
| 17 | Mineur | `views/trajet.ejs:16` | Carte OpenStreetMap intégrée chargée dès l’ouverture de la fiche | Ajouter loading="lazy" à l’iframe pour différer son chargement lorsqu’elle est hors écran, ou charger la carte à l’activation d’un bouton. | agent |

<sub>5 constat(s) écarté(s) par l'agent vérificateur (faux positifs, détail dans `raw/faux_positifs_ecartes.json`).</sub>

## Comparaison avec l’audit précédent

Référence `d99e093` (2026-12-04 10:33). Nouvel audit du 2026-12-04 13:09.

| Axe | Précédent | Actuel | Écart |
|---|---:|---:|---:|
| Accessibilité | 14 | 14 | +0 |
| Sécurité | 18 | 23 | +5 |
| Green IT | 19 | 17 | -2 |
| Total | 51 | 54 | +3 |

21 constats rapprochés, dont 0 avec une sévérité réévaluée.

Le rapprochement exige le même axe et le même fichier, avec un titre normalisé ou une règle identique et unique. Des reformulations peuvent apparaître dans les deux listes. Un écart peut provenir de la couverture, du modèle ou du pré-scan, qui inclut désormais OSV.dev. Une régression ou une correction exige une confirmation dans le code.

### Lecture des écarts

Le signalement du contrôle de dépendances pour EJS 3.1.6 apporte une évaluation OSV à un problème déjà cité dans le rapport précédent. Les constats sur le contraste des détails de trajet et le lien d’accueil à icône seule étaient également déjà signalés sous d’autres titres.

### Observés au dernier passage, sans correspondance (33)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| accessibility | majeur | `public/css/style.css:45` | Contraste insuffisant des détails de trajet sur fond blanc (2,38:1, RGAA 3.2) |
| accessibility | majeur | `views/partials/entete.ejs:16` | Lien d’accueil à icône seule sans nom accessible (RGAA 6.2) |
| accessibility | majeur | `views/partials/entete.ejs:6` | Titre de page identique pour l’accueil et la fiche trajet (RGAA 8.6) |
| security | critique | `package.json:12` | Dépendance vulnérable : ejs 3.1.6 (2 vulnérabilité(s) connue(s), gravité max critical : CVE-2022-29078, CVE-2024-33883) |
| security | critique | `server.js:12` | La publication statique de la racine expose la base SQLite après sa création |
| security | majeur | `.env:2` | Secret de session et clé de géocodage versionnés dans .env |
| security | majeur | `package.json:10` | Dépendance vulnérable : axios 0.27.2 (24 vulnérabilité(s) connue(s), gravité max high : CVE-2023-45857, CVE-2025-27152, CVE-2025-62718, CVE-2026-101902) |
| security | majeur | `package.json:13` | Dépendance vulnérable : express 4.17.1 (2 vulnérabilité(s) connue(s), gravité max moderate : CVE-2024-29041, CVE-2024-43796) |
| security | mineur | `package.json:14` | Express-session 1.17.0 impose une version vulnérable de cookie |
| security | majeur | `package.json:15` | Dépendance vulnérable : moment 2.29.3 (2 vulnérabilité(s) connue(s), gravité max high : CVE-2022-31129, CVE-2026-17495) |
| security | majeur | `package.json:16` | Dépendance vulnérable : sqlite3 5.0.2 (2 vulnérabilité(s) connue(s), gravité max high : CVE-2022-21227, CVE-2022-43441) |
| security | critique | `routes/compte.js:8` | Mots de passe hachés avec SHA-1 sans sel |
| security | majeur | `routes/compte.js:11` | Tentatives de connexion sans limitation dans l’application |
| security | majeur | `routes/compte.js:22` | Jeton de réinitialisation généré avec Math.random et stocké en clair |
| security | majeur | `routes/compte.js:27` | Modification de profil par POST sans protection CSRF explicite |
| security | majeur | `routes/compte.js:30` | IDOR permettant à un membre connecté de modifier le profil d’un autre membre |
| security | majeur | `server.js:14` | Secret de signature de session prévisible codé en dur comme valeur de secours |
| security | majeur | `server.js:17` | Cookie de session accessible à JavaScript et transmissible sur HTTP |
| security | majeur | `views/trajet.ejs:22` | XSS stockée dans le texte des commentaires |
| security | mineur | `routes/compte.js:12` | E-mail et mot de passe utilisés sans validation côté serveur |
| security | mineur | `routes/trajets.js:46` | Publication de commentaires sans validation de l’identifiant, de l’auteur ni du texte |
| security | mineur | `routes/trajets.js:52` | Identifiant du trajet non validé sur l’API de disponibilité |
| greenit | majeur | `views/index.ejs:4` | Image d’accueil de 3 Mo chargée à chaque ouverture sans variante adaptée |
| greenit | majeur | `public/js/carte.js:2` | Leaflet et sa couche de tuiles sont initialisés pour une carte masquée |
| greenit | majeur | `public/js/carte.js:7` | Le nombre de places est redemandé toutes les deux secondes |
| greenit | majeur | `routes/trajets.js:17` | La recherche charge tous les trajets et filtre les résultats en mémoire |
| greenit | majeur | `routes/trajets.js:26` | Un géocodage externe séquentiel par trajet produit une position inutilisée |
| greenit | majeur | `views/index.ejs:25` | Avatars PNG de 840 Ko à 1 Mo pour un affichage de 48 pixels |
| greenit | mineur | `routes/trajets.js:38` | La fiche récupère toutes les colonnes de tous les commentaires |
| greenit | mineur | `server.js:12` | Express ne configure aucune compression des réponses textuelles |
| greenit | mineur | `server.js:15` | Les sessions sont enregistrées même en l’absence de modification |
| greenit | majeur | `views/partials/entete.ejs:8` | Feuille Font Awesome complète et non minifiée pour deux icônes |
| greenit | mineur | `views/trajet.ejs:16` | Carte OpenStreetMap intégrée chargée dès l’ouverture de la fiche |

### Non retrouvés au dernier passage (30)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| accessibility | majeur | `public/css/style.css:45` | Contraste insuffisant des détails de trajet : #a8a8a8 sur blanc, 2,38:1 (RGAA 3.2) |
| accessibility | majeur | `views/partials/entete.ejs:16` | Lien de navigation vers l’accueil sans nom accessible (RGAA 6.2) |
| accessibility | majeur | `views/partials/entete.ejs:6` | Titre de document identique sur l’accueil et la fiche trajet (RGAA 8.6) |
| security | critique | `server.js:12` | La racine statique expose le fichier SQLite avant toute authentification |
| security | majeur | `package.json:10` | Dépendance vulnérable : axios 0.27.2 (CSRF / SSRF (CVE-2023-45857)) |
| security | majeur | `package.json:12` | EJS 3.1.6 vulnérable si les options de rendu sont contrôlables (CVE-2022-29078) |
| security | majeur | `package.json:13` | Dépendance vulnérable : express 4.17.1 (plusieurs CVE (open redirect CVE-2024-29041)) |
| security | mineur | `package.json:14` | express-session 1.17.0 embarque une version vulnérable de on-headers (CVE-2025-7339) |
| security | majeur | `package.json:15` | Dépendance vulnérable : moment 2.29.3 (ReDoS (CVE-2022-31129), projet en maintenance) |
| security | majeur | `package.json:16` | sqlite3 5.0.2 affecté par un déni de service dans la liaison native de paramètres (CVE-2022-43441) |
| security | critique | `routes/compte.js:8` | Mots de passe vérifiés avec SHA-1 sans sel |
| security | majeur | `routes/compte.js:22` | Jeton de réinitialisation généré avec Math.random |
| security | critique | `routes/compte.js:30` | Modification du profil d’un autre membre via l’identifiant d’URL |
| security | majeur | `server.js:14` | Secret de signature de session prévisible en cas de configuration manquante |
| security | majeur | `server.js:17` | Cookie de session sans Secure ni HttpOnly |
| security | critique | `views/trajet.ejs:22` | XSS persistante dans le texte des commentaires |
| security | mineur | `routes/trajets.js:46` | Auteur et texte des commentaires enregistrés sans validation |
| greenit | majeur | `views/index.ejs:4` | Bannière d’accueil de 3 Mo servie en PNG à toutes les tailles d’écran |
| greenit | majeur | `public/js/carte.js:7` | Chaque fiche interroge le serveur toutes les deux secondes pour connaître les places |
| greenit | majeur | `routes/trajets.js:17` | La recherche charge tous les trajets correspondants sans pagination côté serveur |
| greenit | majeur | `routes/trajets.js:26` | Un géocodage externe est exécuté par trajet alors que sa réponse n’est pas affichée |
| greenit | mineur | `routes/trajets.js:38` | La fiche récupère tous les commentaires avec SELECT * sans limite |
| greenit | majeur | `views/index.ejs:25` | Avatars de 840 Ko à 1 Mo chargés dès l’ouverture pour un affichage de 48 × 48 px |
| greenit | majeur | `views/partials/entete.ejs:10` | Leaflet est chargé sur toutes les pages pour une carte masquée |
| greenit | mineur | `public/js/carte.js:12` | Les quatre indicateurs de places sont réécrits à chaque réponse |
| greenit | mineur | `public/js/carte.js:18` | Le clic sur Réserver recharge toute la fiche à la réception de toute réponse HTTP |
| greenit | mineur | `server.js:12` | Les ressources statiques sont servies sans durée de fraîcheur explicite |
| greenit | mineur | `server.js:15` | Les sessions sont sauvegardées à chaque requête même sans modification |
| greenit | mineur | `views/partials/entete.ejs:8` | Font Awesome est chargé en version complète et non minifiée pour deux icônes |
| greenit | mineur | `views/trajet.ejs:16` | La carte OpenStreetMap intégrée est chargée dès l’ouverture de la fiche |

### Contrôle ciblé

Le constat de pré-scan « Image sans attribut alt » à `views/trajet.ejs:4` est infirmé par le contrôle ciblé : l’attribut `alt=""` est présent. Les totaux ci-dessus enregistrent la sortie de l’audit d’origine. [Mesures ciblées](../../benchmark/PRECISION.md).
