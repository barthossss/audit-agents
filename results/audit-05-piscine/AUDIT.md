# Rapport d'audit : `https://github.com/RoxaneGall/audit-05-piscine.git`

- **Date** : 2026-12-04 14:38
- **Moteur** : agents `codex/gpt-6.2-astra`, vérificateur `claude/claude-opus-5-5`
- **Fichiers analysés** : 19 (16 fichiers texte)
- **Durée** : 1.9 min
- **Constats** : 17

## Synthèse

| Axe | Critique | Majeur | Mineur | Total |
|---|---|---|---|---|
| Accessibilité | 1 | 1 | 0 | **2** |
| Sécurité | 0 | 5 | 3 | **8** |
| Green IT | 0 | 0 | 7 | **7** |
| **Total** | 1 | 6 | 10 | **17** |

> Source : *agent* = trouvé par l'agent LLM de l'axe puis contre-vérifié sur le code par l'agent vérificateur, *pré-scan* = règle déterministe, *agent + pré-scan* = confirmé par les deux.

### À corriger en priorité

1. **Image sans attribut alt** (Accessibilité) : `public/index.html:68`

## Accessibilité (2)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Critique | `public/index.html:68` | Image sans attribut alt | Ajouter #acces img { max-width: 100%; height: auto; } dans public/css/style.css pour adapter le plan à la largeur disponible tout en conservant ses proportions. | agent + pré-scan |
| 2 | Majeur | `public/css/style.css:20` | Contraste du contour de focus de 2,01:1 sur fond blanc, inférieur au minimum de 3:1 (RGAA 3.3) | Utiliser outline: 3px solid var(--bleu) sur fond blanc et ajouter .entete a:focus-visible { outline-color: #fff; } pour les liens sur fond bleu. Le contraste atteint 8,66:1 dans les deux cas. | agent |

## Sécurité (8)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Majeur | `package.json:18` | Dépendance vulnérable : compression 1.7.5 (1 vulnérabilité(s) connue(s), gravité max high : CVE-2026-87776) | Mettre compression à jour vers la version 1.8.2 ou ultérieure. [Avis de sécurité Express](https://expressjs.com/en/blog/2026-09-30-security-releases/) | agent + pré-scan |
| 2 | Majeur | `scripts/initialiser.js:1` | Mot de passe (compte de démo / par défaut) écrit dans un commentaire | Retirer le mot de passe du commentaire, réserver la création du compte au développement et générer un mot de passe propre à chaque initialisation. | agent + pré-scan |
| 3 | Mineur | `src/routes/auth.js:18` | Le temps de réponse de la connexion permet de distinguer les adresses inscrites | Exécuter bcrypt.compare à chaque tentative avec le hash du compte ou, si le compte est absent, un hash factice précalculé de même coût. Exiger ensuite à la fois un compte existant et une comparaison réussie. | agent |
| 4 | Majeur | `src/routes/auth.js:20` | Jeton d'authentification à durée de vie longue | Réduire expiresIn à 15 minutes. Si une session longue est nécessaire, utiliser un jeton de renouvellement révocable avec rotation. | agent + pré-scan |
| 5 | Majeur | `src/routes/creneaux.js:27` | Un seul nageur peut épuiser les places en réservant plusieurs fois le même créneau | Ajouter une contrainte UNIQUE sur (creneau_id, nageur_id) après traitement des doublons existants. En cas de doublon, annuler toute la transaction pour préserver le compteur et renvoyer HTTP 409. | agent |
| 6 | Majeur | `src/server.js:9` | Le serveur accepte la valeur publique de JWT_SECRET fournie dans le modèle .env.example | Refuser le démarrage si JWT_SECRET correspond à la valeur d’exemple. Provisionner une clé HS256 générée à partir d’au moins 32 octets aléatoires. | agent |
| 7 | Mineur | `src/routes/creneaux.js:10` | Le tri accepte des propriétés héritées qui rendent la requête SQL invalide | Vérifier que tri est une chaîne et que Object.hasOwn(TRI, tri) est vrai avant de lire TRI[tri]. Utiliser la colonne debut par défaut. | agent |
| 8 | Mineur | `src/routes/creneaux.js:11` | La pagination accepte des valeurs partielles ou trop grandes pour produire un OFFSET valide | Utiliser zéro si page est absente. Sinon, exiger une chaîne de chiffres décimaux et rejeter par HTTP 400 toute valeur dépassant le plafond de pagination avant de calculer OFFSET. | agent |

## Green IT (7)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Mineur | `public/index.html:7` | La feuille de style et le script sont servis sans minification | Générer des versions minifiées de style.css et app.js lors de la préparation du déploiement, puis les référencer dans les pages qui les utilisent. Conserver la compression HTTP déjà activée. | agent |
| 2 | Mineur | `public/index.html:68` | Le plan d’accès en fin de page est chargé immédiatement | Ajouter loading="lazy" à l’image du plan pour que le navigateur puisse différer la requête lorsque la section Accès est hors écran. | agent |
| 3 | Mineur | `public/js/app.js:4` | Le formateur de date est recréé deux fois par créneau | Créer une seule instance d’Intl.DateTimeFormat en dehors de formaterHeure. Dans la boucle, formater c.debut une fois et réutiliser le résultat pour le texte et l’attribut aria-label. | agent |
| 4 | Mineur | `public/js/app.js:35` | Chaque créneau est inséré séparément dans la liste affichée | Assembler les éléments li dans un DocumentFragment, puis appeler liste.replaceChildren(fragment) après la boucle pour remplacer la liste en une seule opération. | agent |
| 5 | Mineur | `public/js/app.js:58` | L’affluence continue d’être interrogée lorsque l’onglet est masqué | Suspendre le minuteur lorsque document.hidden est vrai. Au retour sur l’onglet, actualiser l’affluence si la dernière lecture date d’au moins une minute, puis reprendre la cadence existante. | agent |
| 6 | Mineur | `src/routes/creneaux.js:14` | Le filtre et le tri chronologique par défaut ne disposent pas d’index sur debut | Ajouter CREATE INDEX IF NOT EXISTS idx_creneaux_debut ON creneaux(debut) au schéma SQLite. Pour le tri par date, SQLite pourra atteindre le premier créneau à venir et lire les suivants dans l’ordre demandé. | agent |
| 7 | Mineur | `src/routes/creneaux.js:21` | La même requête SQL d’affluence est préparée à chaque appel | Préparer le SELECT une fois au niveau du module et appeler uniquement .get() dans le gestionnaire de la route. | agent |


## Comparaison avec l'audit précédent

- **Précédent** : 2026-12-04 13:08, agents `codex/gpt-6.2-sol`, vérificateur `claude/claude-opus-5-5`, commit `27b258a`
- **Actuel** : 2026-12-04 14:38, agents `codex/gpt-6.2-astra`, vérificateur `claude/claude-opus-5-5`, commit `27b258a`

Le code audité est **identique** : aucune régression n'est possible. Les écarts mesurent la variabilité et la couverture des moteurs : un constat nouveau est une **nouvelle découverte**, un constat absent n'a **pas été retrouvé** (oubli du modèle ou faux positif écarté cette fois-ci).

| Axe | Précédent | Actuel | Écart |
|---|---:|---:|---:|
| Accessibilité | 2 | 2 | +0 |
| Sécurité | 7 | 8 | +1 |
| Green IT | 3 | 7 | +4 |
| **Total** | **12** | **17** | **+5** |

11 constat(s) retrouvé(s) dans les deux audits, 0 avec une sévérité réévaluée ; 0 régression(s) possible(s), 6 nouvelle(s) découverte(s), 0 probablement corrigé(s), 1 non retrouvé(s).

### Nouvelles découvertes (6)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| Sécurité | mineur | `src/routes/auth.js:18` | Le temps de réponse de la connexion permet de distinguer les adresses inscrites |
| Sécurité | mineur | `src/routes/creneaux.js:11` | La pagination accepte des valeurs partielles ou trop grandes pour produire un OFFSET valide |
| Green IT | mineur | `public/index.html:7` | La feuille de style et le script sont servis sans minification |
| Green IT | mineur | `public/js/app.js:58` | L’affluence continue d’être interrogée lorsque l’onglet est masqué |
| Green IT | mineur | `src/routes/creneaux.js:14` | Le filtre et le tri chronologique par défaut ne disposent pas d’index sur debut |
| Green IT | mineur | `src/routes/creneaux.js:21` | La même requête SQL d’affluence est préparée à chaque appel |

### Non retrouvés par ce passage (1)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| Sécurité | mineur | `package.json:19` | Express 4.21.2 embarque path-to-regexp 0.1.12, affecté par CVE-2026-4867 |

<sub>Rapprochement automatique (`auditor/compare.py`) : même axe et même fichier, puis même règle ou titre et ligne proches. Une reformulation importante peut apparaître à la fois en nouvelle découverte et en non retrouvé.</sub>

## Vérifications complémentaires

[Comparaison du passage Qwen local](relecture-locale.md) · [Deux passages du pré-scan](verification-statique.md)

[Comparaison après modification des prompts](relecture-prompts.md)
