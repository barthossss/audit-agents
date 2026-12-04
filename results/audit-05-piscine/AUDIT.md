# Rapport d'audit : `https://github.com/RoxaneGall/audit-05-piscine.git`

- **Date** : 2026-12-04 10:36
- **Moteur** : agents `codex`, vérificateur `claude`
- **Fichiers analysés** : 19 (16 fichiers texte)
- **Durée** : 3.1 min
- **Constats** : 16

## Synthèse

| Axe | Critique | Majeur | Mineur | Total |
|---|---|---|---|---|
| Accessibilité | 1 | 1 | 0 | **2** |
| Sécurité | 0 | 6 | 3 | **9** |
| Green IT | 0 | 0 | 5 | **5** |
| **Total** | 1 | 7 | 8 | **16** |

> Source : *agent* = trouvé par l'agent LLM de l'axe puis contre-vérifié sur le code par l'agent vérificateur, *pré-scan* = règle déterministe, *agent + pré-scan* = confirmé par les deux.

### À corriger en priorité

1. **Image sans attribut alt** (Accessibilité) : `public/index.html:68`

## Accessibilité (2)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Critique | `public/index.html:68` | Image sans attribut alt | Ajouter alt="Plan d’accès à la piscine des Tilleuls" et décrire à proximité la position de l’arrêt et de la piscine par rapport au carrefour représenté sur le plan. | agent + pré-scan |
| 2 | Majeur | `public/css/style.css:20` | Contraste insuffisant de l’indicateur de focus sur fond blanc (RGAA 3.3) | Utiliser #946000 pour le contour sur fond blanc afin de passer de 2,01:1 à 5,34:1. Définir .entete :focus-visible { outline-color: #f2a900; } pour conserver un contraste de 4,31:1 sur le fond bleu de l’en-tête. | agent |

## Sécurité (9)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Majeur | `package.json:19` | Express 4.21.2 embarque un parseur de corps vulnérable au déni de service | Mettre à jour Express et vérifier que la version résolue de body-parser est au moins 1.20.9 sur la branche 1.x ou 2.4.0 sur la branche 2.x. Désactiver inflate sur express.json si les corps compressés sont inutiles. [Avis CVE-2026-111181](https://github.com/expressjs/body-parser/security/advisories/GHSA-27r3-jxmh-p828) | agent |
| 2 | Majeur | `scripts/initialiser.js:1` | Mot de passe (compte de démo / par défaut) écrit dans un commentaire | Supprimer le mot de passe du code, forcer sa création/changement au premier lancement. | pré-scan |
| 3 | Majeur | `scripts/initialiser.js:13` | Compte de démonstration installé par défaut | Réserver la création du compte de démonstration à une commande de développement distincte, générer un mot de passe unique à chaque création et supprimer le compte des bases déployées. | agent |
| 4 | Majeur | `src/routes/auth.js:20` | Jeton d'authentification à durée de vie longue | Limiter les jetons d’accès à 15 minutes. Si une session longue est nécessaire, utiliser des jetons de renouvellement rotatifs et révocables côté serveur. | agent + pré-scan |
| 5 | Majeur | `src/routes/creneaux.js:27` | Un compte peut épuiser les places en réservant plusieurs fois le même créneau | Imposer une contrainte UNIQUE sur le couple creneau_id et nageur_id après traitement des doublons existants. Renvoyer 409 pour une réservation répétée et préserver l’annulation du décrément en cas d’échec. | agent |
| 6 | Majeur | `src/server.js:9` | La configuration accepte un secret JWT faible ou la valeur d’exemple | Exiger une clé HS256 générée aléatoirement d’au moins 32 octets, fournie par le gestionnaire de secrets. Contrôler sa longueur après décodage et rejeter explicitement la valeur d’exemple. | agent |
| 7 | Mineur | `src/server.js:34` | Le corps d’une requête de connexion malformée peut être journalisé | Journaliser uniquement des champs sélectionnés comme le type d’erreur et l’identifiant de requête. Exclure le corps, les en-têtes d’authentification et les messages du parseur susceptibles de reproduire la saisie. | agent |
| 8 | Mineur | `src/routes/creneaux.js:10` | La liste des tris accepte des propriétés héritées | Exiger une chaîne et vérifier la clé avec Object.hasOwn(TRI, tri) avant de lire la colonne interpolée. Utiliser debut par défaut en l’absence de paramètre et renvoyer 400 pour une valeur invalide. | agent |
| 9 | Mineur | `src/routes/creneaux.js:27` | La réservation accepte les créneaux déjà commencés | Ajouter à la mise à jour transactionnelle la condition de date utilisée par la liste publique pour refuser les réservations après le début du créneau. | agent |

## Green IT (5)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Mineur | `public/index.html:7` | CSS et JavaScript servis sans minification | Minifier style.css et app.js lors de la préparation du déploiement et servir les versions minifiées avec la compression HTTP déjà activée. | agent |
| 2 | Mineur | `public/index.html:68` | Plan d’accès chargé dès l’ouverture de la page | Ajouter loading="lazy" au plan situé en bas de page pour différer sa requête jusqu’à ce qu’il approche de la zone visible. | agent |
| 3 | Mineur | `public/js/app.js:28` | Date formatée deux fois par créneau | Créer le formateur Intl.DateTimeFormat une seule fois et réutiliser la date formatée dans le texte visible et le libellé du bouton. | agent |
| 4 | Mineur | `public/js/app.js:35` | Insertion dans le DOM à chaque itération | Construire les éléments de liste dans un DocumentFragment, puis appeler liste.replaceChildren(fragment) une seule fois après la boucle. | agent |
| 5 | Mineur | `src/routes/creneaux.js:14` | Filtrage et tri par date sans index | Ajouter un index SQLite sur creneaux(debut) pour accélérer le filtre sur les créneaux à venir et le tri par défaut, puis vérifier son utilisation avec EXPLAIN QUERY PLAN. | agent |

<sub>2 constat(s) écarté(s) par l'agent vérificateur (faux positifs, détail dans `raw/faux_positifs_ecartes.json`).</sub>
