# Rapport d'audit : `https://github.com/RoxaneGall/audit-05-piscine.git`

- **Date** : 2026-12-04 13:08
- **Moteur** : agents `codex`, vérificateur `claude`
- **Fichiers analysés** : 19 (16 fichiers texte)
- **Durée** : 2.0 min
- **Constats** : 12

## Synthèse

| Axe | Critique | Majeur | Mineur | Total |
|---|---|---|---|---|
| Accessibilité | 1 | 1 | 0 | **2** |
| Sécurité | 0 | 5 | 2 | **7** |
| Green IT | 0 | 0 | 3 | **3** |
| **Total** | 1 | 6 | 5 | **12** |

> Source : *agent* = trouvé par l'agent LLM de l'axe puis contre-vérifié sur le code par l'agent vérificateur, *pré-scan* = règle déterministe, *agent + pré-scan* = confirmé par les deux.

### À corriger en priorité

1. **Image sans attribut alt** (Accessibilité) : `public/index.html:68`

## Accessibilité (2)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Critique | `public/index.html:68` | Image sans attribut alt | Ajouter alt="Plan d’accès à la piscine des Tilleuls" et relier l’image avec aria-describedby à un paragraphe décrivant la position relative de la piscine, du carrefour et de l’arrêt de bus. | agent + pré-scan |
| 2 | Majeur | `public/css/style.css:20` | Contraste insuffisant de l’indicateur de focus sur fond blanc (RGAA 3.3) | Utiliser #985c00 pour le contour de focus par défaut afin de passer de 2,01:1 à 5,43:1 sur fond blanc. Conserver #f2a900 pour .entete a:focus-visible, où son contraste sur le fond bleu atteint 4,31:1. | agent |

## Sécurité (7)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Majeur | `package.json:18` | Dépendance vulnérable : compression 1.7.5 (1 vulnérabilité(s) connue(s), gravité max high : CVE-2026-87776) | Mettre compression à jour vers la version 1.8.2 ou ultérieure. [Avis du mainteneur](https://github.com/expressjs/compression/security/advisories/GHSA-vc2v-76pw-4v95) | agent + pré-scan |
| 2 | Majeur | `scripts/initialiser.js:1` | Mot de passe (compte de démo / par défaut) écrit dans un commentaire | Supprimer le mot de passe du code, forcer sa création/changement au premier lancement. | pré-scan |
| 3 | Majeur | `src/routes/auth.js:20` | Jeton d'authentification à durée de vie longue | Limiter la durée du jeton d'accès à 15 minutes. Si une session longue est requise, utiliser un jeton de renouvellement rotatif et révocable côté serveur. | agent + pré-scan |
| 4 | Majeur | `src/routes/creneaux.js:27` | Un même compte peut épuiser les places en réservant plusieurs fois le même créneau | Ajouter une contrainte UNIQUE sur le couple creneau_id et nageur_id après traitement des doublons existants. Rejeter les réservations répétées avec un statut 409 et conserver la transaction pour annuler le décrément si l'insertion échoue. | agent |
| 5 | Majeur | `src/server.js:9` | Une clé JWT faible ou laissée à la valeur d'exemple est acceptée | Exiger une clé générée par un générateur cryptographique et injectée via le gestionnaire de secrets. Au démarrage, refuser la valeur d'exemple et vérifier que la clé décodée contient au moins 32 octets. | agent |
| 6 | Mineur | `package.json:19` | Express 4.21.2 embarque path-to-regexp 0.1.12, affecté par CVE-2026-4867 | Mettre Express à jour vers une version qui embarque path-to-regexp 0.1.13 ou une version corrigée ultérieure. Les routes du lot ne réunissent pas la condition de plusieurs paramètres dans un même segment. [Historique des versions Express](https://github.com/expressjs/express/blob/4.x/History.md) | agent |
| 7 | Mineur | `src/routes/creneaux.js:10` | La liste de tris accepte des propriétés héritées et peut provoquer une erreur SQL | Exiger que tri soit une chaîne et vérifier qu'elle est une propriété propre de TRI avec Object.hasOwn avant de l'utiliser. Répondre 400 aux valeurs invalides et conserver le tri par défaut si le paramètre est absent. | agent |

## Green IT (3)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Mineur | `public/index.html:68` | Plan d’accès chargé dès l’ouverture de la page | Ajouter loading="lazy" à l’image du plan pour différer son chargement jusqu’à l’approche de la section Accès. | agent |
| 2 | Mineur | `public/js/app.js:4` | Formateur de date recréé deux fois par créneau | Créer une seule instance d’Intl.DateTimeFormat au niveau du module et formater la date une seule fois par créneau pour réutiliser le résultat dans le texte et le libellé du bouton. | agent |
| 3 | Mineur | `public/js/app.js:35` | Insertion dans le DOM à chaque créneau | Construire les éléments de liste dans un DocumentFragment, puis appeler liste.replaceChildren(fragment) une seule fois après la boucle. | agent |

<sub>4 constat(s) écarté(s) par l'agent vérificateur (faux positifs, détail dans `raw/faux_positifs_ecartes.json`).</sub>

## Comparaison avec l’audit précédent

Référence `d99e093` (2026-12-04 10:36). Nouvel audit du 2026-12-04 13:08.

| Axe | Précédent | Actuel | Écart |
|---|---:|---:|---:|
| Accessibilité | 2 | 2 | +0 |
| Sécurité | 9 | 7 | -2 |
| Green IT | 5 | 3 | -2 |
| Total | 16 | 12 | -4 |

5 constats rapprochés, dont 0 avec une sévérité réévaluée.

Le rapprochement exige le même axe et le même fichier, avec un titre normalisé ou une règle identique et unique. Des reformulations peuvent apparaître dans les deux listes. Un écart peut provenir de la couverture, du modèle ou du pré-scan, qui inclut désormais OSV.dev. Une régression ou une correction exige une confirmation dans le code.

### Lecture des écarts

Le dernier passage signale `compression 1.7.5` dans le manifeste. Ce constat est absent du rapport précédent. Les réservations répétées et l’acceptation d’une clé JWT faible étaient déjà signalées sous d’autres titres.

### Observés au dernier passage, sans correspondance (7)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| security | majeur | `package.json:18` | Dépendance vulnérable : compression 1.7.5 (1 vulnérabilité(s) connue(s), gravité max high : CVE-2026-87776) |
| security | majeur | `src/routes/creneaux.js:27` | Un même compte peut épuiser les places en réservant plusieurs fois le même créneau |
| security | majeur | `src/server.js:9` | Une clé JWT faible ou laissée à la valeur d'exemple est acceptée |
| security | mineur | `package.json:19` | Express 4.21.2 embarque path-to-regexp 0.1.12, affecté par CVE-2026-4867 |
| security | mineur | `src/routes/creneaux.js:10` | La liste de tris accepte des propriétés héritées et peut provoquer une erreur SQL |
| greenit | mineur | `public/js/app.js:4` | Formateur de date recréé deux fois par créneau |
| greenit | mineur | `public/js/app.js:35` | Insertion dans le DOM à chaque créneau |

### Non retrouvés au dernier passage (11)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| security | majeur | `package.json:19` | Express 4.21.2 embarque un parseur de corps vulnérable au déni de service |
| security | majeur | `scripts/initialiser.js:13` | Compte de démonstration installé par défaut |
| security | majeur | `src/routes/creneaux.js:27` | Un compte peut épuiser les places en réservant plusieurs fois le même créneau |
| security | majeur | `src/server.js:9` | La configuration accepte un secret JWT faible ou la valeur d’exemple |
| security | mineur | `src/server.js:34` | Le corps d’une requête de connexion malformée peut être journalisé |
| security | mineur | `src/routes/creneaux.js:10` | La liste des tris accepte des propriétés héritées |
| security | mineur | `src/routes/creneaux.js:27` | La réservation accepte les créneaux déjà commencés |
| greenit | mineur | `public/index.html:7` | CSS et JavaScript servis sans minification |
| greenit | mineur | `public/js/app.js:28` | Date formatée deux fois par créneau |
| greenit | mineur | `public/js/app.js:35` | Insertion dans le DOM à chaque itération |
| greenit | mineur | `src/routes/creneaux.js:14` | Filtrage et tri par date sans index |

### Contrôle ciblé

Les trois passages Codex retrouvent l’image sans attribut `alt` à `public/index.html:68`. Les deux modèles locaux la manquent dans les conditions du test. [Mesures ciblées](../../benchmark/PRECISION.md).
