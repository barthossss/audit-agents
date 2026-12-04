# Rapport d'audit : `https://github.com/RoxaneGall/audit-finale.git`

- **Date** : 2026-12-04 10:33
- **Moteur** : agents `codex`, vérificateur `claude`
- **Fichiers analysés** : 20 (15 fichiers texte)
- **Durée** : 5.3 min
- **Constats** : 51

## Synthèse

| Axe | Critique | Majeur | Mineur | Total |
|---|---|---|---|---|
| Accessibilité | 0 | 13 | 1 | **14** |
| Sécurité | 7 | 8 | 3 | **18** |
| Green IT | 1 | 10 | 8 | **19** |
| **Total** | 8 | 31 | 12 | **51** |

> Source : *agent* = trouvé par l'agent LLM de l'axe puis contre-vérifié sur le code par l'agent vérificateur, *pré-scan* = règle déterministe, *agent + pré-scan* = confirmé par les deux.

### À corriger en priorité

1. **Fichier .env commité dans le dépôt** (Sécurité) : `.env:1`
1. **Injection SQL : requête construite par concaténation / f-string** (Sécurité) : `routes/trajets.js:17`
1. **Utilisation de eval()** (Sécurité) : `routes/trajets.js:23`
1. **La racine statique expose le fichier SQLite avant toute authentification** (Sécurité) : `server.js:12`
1. **Mots de passe vérifiés avec SHA-1 sans sel** (Sécurité) : `routes/compte.js:8`
1. **Modification du profil d’un autre membre via l’identifiant d’URL** (Sécurité) : `routes/compte.js:30`
1. **XSS persistante dans le texte des commentaires** (Sécurité) : `views/trajet.ejs:22`
1. **Fichier média lourd : 3 Mo** (Green IT) : `public/img/campus.png`

## Accessibilité (14)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Majeur | `public/css/style.css:45` | Contraste insuffisant des détails de trajet : #a8a8a8 sur blanc, 2,38:1 (RGAA 3.2) | Utiliser #666 pour le texte de .details afin d’obtenir un contraste de 5,74:1 sur fond blanc. | agent |
| 2 | Majeur | `public/css/style.css:65` | Contraste insuffisant #fff sur #8bc34a (2.10:1 < 4.5:1) pour « .bouton » | Utiliser #222 pour le texte de .bouton afin d’obtenir un contraste de 7,58:1 sur le fond vert existant. | agent + pré-scan |
| 3 | Majeur | `public/css/style.css:76` | Focus clavier masqué (outline: none) | Conserver un indicateur de focus visible (:focus-visible avec outline contrasté). | agent + pré-scan |
| 4 | Majeur | `views/index.ejs:9` | Champ <input> sans label associé | Ajouter id="ville" au champ et <label for="ville">Ville de départ</label> avant celui-ci. | agent + pré-scan |
| 5 | Majeur | `views/index.ejs:10` | Champ <select> sans label associé | Ajouter id="filtre" au select et <label for="filtre">Filtrer les trajets</label> avant celui-ci. | agent + pré-scan |
| 6 | Majeur | `views/index.ejs:19` | Erreur signalée uniquement par une barre rouge (RGAA 3.1) | Afficher dans le paragraphe un message textuel qui explique l’erreur et, si possible, la correction attendue. Remplacer la hauteur fixe de 4 px par une hauteur adaptée au texte. | agent |
| 7 | Majeur | `views/index.ejs:25` | Image sans attribut alt | Ajouter alt="" à l’avatar décoratif, puisque le prénom du conducteur figure juste à côté. | agent + pré-scan |
| 8 | Majeur | `views/partials/entete.ejs:2` | Langue de la page non déclarée (<html> sans lang) | Ajouter lang="fr" (ou la langue du contenu) sur <html>. | agent + pré-scan |
| 9 | Majeur | `views/partials/entete.ejs:16` | Lien de navigation vers l’accueil sans nom accessible (RGAA 6.2) | Ajouter aria-label="Mon compte" au lien et aria-hidden="true" à l’icône. | agent |
| 10 | Majeur | `views/trajet.ejs:4` | Image sans attribut alt | Ajouter un alt descriptif (alt="" si purement décorative). | pré-scan |
| 11 | Majeur | `views/trajet.ejs:10` | Disponibilité des places indiquée uniquement par la couleur (RGAA 3.1) | Afficher à côté des pastilles un texte visible donnant le nombre de places libres sur quatre, puis masquer les pastilles redondantes aux technologies d’assistance avec aria-hidden="true". | agent |
| 12 | Majeur | `views/trajet.ejs:16` | Cadre de la carte sans titre (RGAA 2.1) | Ajouter title="Carte du secteur du campus de Beaulieu" à l’iframe. | agent |
| 13 | Mineur | `views/index.ejs:27` | Hiérarchie de titres : saut de h1 à h3 | Utiliser un h2 pour chaque titre de trajet. | agent + pré-scan |
| 14 | Majeur | `views/partials/entete.ejs:6` | Titre de document identique sur l’accueil et la fiche trajet (RGAA 8.6) | Passer un titre au partial depuis chaque vue et l’afficher dans <title> avec l’interpolation EJS échappée. Utiliser par exemple « Rechercher un trajet \| Covoit’Campus » pour l’accueil et les villes de départ et d’arrivée pour la fiche. | agent |

## Sécurité (18)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Critique | `.env:1` | Fichier .env commité dans le dépôt | Retirer .env des fichiers suivis, l’ajouter à .gitignore et injecter les secrets au déploiement. Faire tourner le secret de session, invalider les sessions existantes et révoquer la clé de géocodage si elle est active. | agent + pré-scan |
| 2 | Critique | `routes/trajets.js:17` | Injection SQL : requête construite par concaténation / f-string | Valider que ville est une chaîne de longueur bornée et utiliser WHERE t.depart LIKE ? avec le motif transmis comme paramètre à db.all. | agent + pré-scan |
| 3 | Critique | `routes/trajets.js:23` | Utilisation de eval() | Supprimer eval, remplacer les expressions du formulaire par des identifiants de filtre et associer chaque identifiant autorisé à un prédicat défini dans le code. Rejeter les valeurs inconnues. | agent + pré-scan |
| 4 | Critique | `server.js:12` | La racine statique expose le fichier SQLite avant toute authentification | Monter express.static uniquement sur le répertoire public avec le préfixe /public et placer la base SQLite hors de l’arborescence publique. | agent |
| 5 | Majeur | `package.json:10` | Dépendance vulnérable : axios 0.27.2 (CSRF / SSRF (CVE-2023-45857)) | Migrer vers une version maintenue et corrigée d’Axios, puis vérifier l’appel de géocodage et auditer les dépendances résolues. [Correctif Axios](https://github.com/axios/axios/pull/6028) | agent + pré-scan |
| 6 | Majeur | `package.json:12` | EJS 3.1.6 vulnérable si les options de rendu sont contrôlables (CVE-2022-29078) | Installer une version maintenue et corrigée d’EJS, au minimum 3.1.7 pour cette CVE. [Avis de sécurité](https://bugzilla.redhat.com/show_bug.cgi?id=2078757) | agent |
| 7 | Majeur | `package.json:13` | Dépendance vulnérable : express 4.17.1 (plusieurs CVE (open redirect CVE-2024-29041)) | Installer la dernière version corrigée de la branche Express 4 ou migrer vers une version maintenue. Le correctif de cette CVE figure dans Express 4.19.2. [Avis Express](https://github.com/expressjs/express/security/advisories/GHSA-rv95-896h-c2vc) | agent + pré-scan |
| 8 | Mineur | `package.json:14` | express-session 1.17.0 embarque une version vulnérable de on-headers (CVE-2025-7339) | Installer express-session 1.18.2 ou une version maintenue plus récente et vérifier que on-headers est résolu en version 1.1.0 ou supérieure. [Historique express-session](https://github.com/expressjs/session/blob/master/HISTORY.md) | agent |
| 9 | Majeur | `package.json:15` | Dépendance vulnérable : moment 2.29.3 (ReDoS (CVE-2022-31129), projet en maintenance) | Installer une version corrigée, au minimum 2.29.4, et borner la longueur des chaînes de date avant leur analyse. [Avis Moment](https://github.com/advisories/GHSA-wc69-rhjr-hc9g) | agent + pré-scan |
| 10 | Majeur | `package.json:16` | sqlite3 5.0.2 affecté par un déni de service dans la liaison native de paramètres (CVE-2022-43441) | Mettre à jour sqlite3 vers une version corrigée et valider les types des paramètres avant leur passage à la liaison SQLite. [Avis Ubuntu](https://ubuntu.com/security/notices/USN-9118-1) | agent |
| 11 | Critique | `routes/compte.js:8` | Mots de passe vérifiés avec SHA-1 sans sel | Rechercher le membre par e-mail puis vérifier le mot de passe avec Argon2id. Migrer les empreintes existantes après une connexion réussie ou imposer une réinitialisation. | agent |
| 12 | Majeur | `routes/compte.js:22` | Jeton de réinitialisation généré avec Math.random | Générer le jeton avec crypto.randomBytes(32), stocker uniquement son empreinte et prévoir une expiration avec invalidation après usage. | agent |
| 13 | Critique | `routes/compte.js:30` | Modification du profil d’un autre membre via l’identifiant d’URL | Utiliser l’identifiant du membre authentifié dans la clause WHERE. Si l’identifiant reste dans la route, vérifier qu’il correspond à celui de la session et refuser les autres valeurs. | agent |
| 14 | Majeur | `server.js:14` | Secret de signature de session prévisible en cas de configuration manquante | Supprimer la valeur de secours et refuser le démarrage si SESSION_SECRET est absent. Injecter un secret généré avec au moins 32 octets aléatoires. | agent |
| 15 | Majeur | `server.js:17` | Cookie de session sans Secure ni HttpOnly | Activer secure et httpOnly en production, servir l’application en HTTPS et configurer précisément trust proxy si un proxy termine TLS. | agent |
| 16 | Critique | `views/trajet.ejs:22` | XSS persistante dans le texte des commentaires | Afficher le texte avec la balise EJS échappée <%= c.texte %> afin de traiter aussi les commentaires déjà enregistrés comme du texte. | agent |
| 17 | Mineur | `routes/trajets.js:46` | Auteur et texte des commentaires enregistrés sans validation | Exiger des chaînes non vides et imposer des longueurs maximales distinctes pour auteur et texte avant l’insertion. Rejeter les corps invalides avec HTTP 400. | agent |
| 18 | Mineur | `views/partials/entete.ejs:10` | Script Leaflet chargé depuis un CDN sans vérification d’intégrité | Ajouter les attributs integrity et crossorigin avec l’empreinte officielle de l’artefact, ou servir une copie vérifiée de Leaflet depuis le répertoire public. | agent |

## Green IT (19)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Critique | `public/img/campus.png` | Fichier média lourd : 3 Mo | Compresser et redimensionner à la taille d'affichage ; convertir en WebP/AVIF (images) ou WebM/H.265 (vidéo) ; charger en lazy-loading. | pré-scan |
| 2 | Majeur | `views/index.ejs:4` | Bannière d’accueil de 3 Mo servie en PNG à toutes les tailles d’écran | Encoder la bannière en AVIF ou WebP, produire plusieurs largeurs et renseigner srcset et sizes pour adapter le téléchargement à la largeur d’affichage. | agent |
| 3 | Majeur | `public/img/avatars/membre-1.png` | Fichier média lourd : 1 Mo | Compresser et redimensionner à la taille d'affichage ; convertir en WebP/AVIF (images) ou WebM/H.265 (vidéo) ; charger en lazy-loading. | pré-scan |
| 4 | Majeur | `public/img/avatars/membre-2.png` | Fichier média lourd : 1 Mo | Compresser et redimensionner à la taille d'affichage ; convertir en WebP/AVIF (images) ou WebM/H.265 (vidéo) ; charger en lazy-loading. | pré-scan |
| 5 | Majeur | `public/img/avatars/membre-3.png` | Fichier média lourd : 840 Ko | Compresser et redimensionner à la taille d'affichage ; convertir en WebP/AVIF (images) ou WebM/H.265 (vidéo) ; charger en lazy-loading. | pré-scan |
| 6 | Majeur | `public/js/carte.js:7` | Chaque fiche interroge le serveur toutes les deux secondes pour connaître les places | Mettre à jour la disponibilité après une réservation et, si les modifications des autres utilisateurs doivent s’afficher en temps réel, utiliser des événements serveur déclenchés uniquement quand le nombre de places change. | agent |
| 7 | Majeur | `routes/trajets.js:17` | La recherche charge tous les trajets correspondants sans pagination côté serveur | Appliquer les filtres prédéfinis dans la requête SQL, sélectionner uniquement les colonnes utilisées et paginer avec une limite et un ordre stable sur la date et l’identifiant. | agent |
| 8 | Majeur | `routes/trajets.js:26` | Un géocodage externe est exécuté par trajet alors que sa réponse n’est pas affichée | Supprimer l’appel et l’affectation à trajet.position, puis retirer la fonction coordonnees, l’import axios et la dépendance axios devenue inutile. | agent |
| 9 | Mineur | `routes/trajets.js:38` | La fiche récupère tous les commentaires avec SELECT * sans limite | Sélectionner les champs affichés et ne charger qu’une page de commentaires à la fois, avec un ordre stable sur l’identifiant. | agent |
| 10 | Majeur | `views/index.ejs:25` | Avatars de 840 Ko à 1 Mo chargés dès l’ouverture pour un affichage de 48 × 48 px | Générer des variantes WebP de 48 et 96 px à partir des PNG de 700 × 700 px, puis utiliser srcset et loading="lazy" dans la liste. | agent |
| 11 | Majeur | `views/partials/entete.ejs:10` | Leaflet est chargé sur toutes les pages pour une carte masquée | Retirer le script et la feuille de style Leaflet de l’en-tête commun, puis supprimer le conteneur masqué et l’initialisation qui demande les tuiles OpenStreetMap. | agent |
| 12 | Majeur | `views/trajet.ejs:4` | La fiche charge les avatars PNG originaux de 840 Ko à 1 Mo | Définir la taille d’affichage du portrait et servir une variante WebP dimensionnée pour cette taille. | agent |
| 13 | Mineur | `package.json:15` | Librairie lourde ou superflue : moment | Utiliser un formateur Intl.DateTimeFormat réutilisable avec la locale française et conserver le rendu souhaité avec formatToParts, puis retirer moment des dépendances. | agent + pré-scan |
| 14 | Mineur | `public/js/carte.js:12` | Les quatre indicateurs de places sont réécrits à chaque réponse | Conserver les références des indicateurs et modifier uniquement ceux dont l’état change. | agent |
| 15 | Mineur | `public/js/carte.js:18` | Le clic sur Réserver recharge toute la fiche à la réception de toute réponse HTTP | Traiter le statut de la réponse et actualiser les indicateurs de disponibilité sur place après une réservation réussie. | agent |
| 16 | Mineur | `server.js:12` | Les ressources statiques sont servies sans durée de fraîcheur explicite | Versionner les URL des fichiers CSS, JavaScript et images, puis définir une durée de cache longue et immutable pour les ressources versionnées. | agent |
| 17 | Mineur | `server.js:15` | Les sessions sont sauvegardées à chaque requête même sans modification | Désactiver resave avec le stockage de session utilisé et désactiver saveUninitialized pour éviter de sauvegarder les sessions anonymes vides. | agent |
| 18 | Mineur | `views/partials/entete.ejs:8` | Font Awesome est chargé en version complète et non minifiée pour deux icônes | Remplacer les deux icônes par des SVG intégrés et supprimer la feuille de style externe. | agent |
| 19 | Mineur | `views/trajet.ejs:16` | La carte OpenStreetMap intégrée est chargée dès l’ouverture de la fiche | Afficher un bouton « Afficher la carte » et créer l’iframe à la demande. | agent |

<sub>5 constat(s) écarté(s) par l'agent vérificateur (faux positifs, détail dans `raw/faux_positifs_ecartes.json`).</sub>
