# Rapport d'audit : `/tmp/claude-1000/s/584211717149/scratchpad/audit-agents`

- **Date** : 2026-12-04 14:56
- **Moteur** : agents `claude/claude-opus-5-5`, vérificateur `claude/claude-opus-5-5`
- **Fichiers analysés** : 66 (65 fichiers texte)
- **Durée** : 3.4 min
- **Constats** : 41

## Synthèse

| Axe | Critique | Majeur | Mineur | Total |
|---|---|---|---|---|
| Accessibilité | 0 | 8 | 1 | **9** |
| Sécurité | 8 | 17 | 1 | **26** |
| Green IT | 0 | 1 | 5 | **6** |
| **Total** | 8 | 26 | 7 | **41** |

> Source : *agent* = trouvé par l'agent LLM de l'axe puis contre-vérifié sur le code par l'agent vérificateur, *pré-scan* = règle déterministe, *agent + pré-scan* = confirmé par les deux.

### À corriger en priorité

1. **Identifiants dans une URL de connexion** (Sécurité) : `docs/index.html:51`
1. **Injection SQL : requête construite par concaténation / f-string** (Sécurité) : `docs/index.html:51`
1. **Identifiants dans une URL de connexion** (Sécurité) : `tests/test_agents.py:69`
1. **Injection SQL : requête construite par concaténation / f-string** (Sécurité) : `tests/test_static_checks.py:25`
1. **Injection SQL : requête construite par concaténation / f-string** (Sécurité) : `tests/test_static_checks.py:26`
1. **Injection SQL : requête construite par concaténation / f-string** (Sécurité) : `tests/test_static_checks.py:27`
1. **Injection SQL : requête construite par concaténation / f-string** (Sécurité) : `tests/test_static_checks.py:34`
1. **Claude CLI lancé (-p, mode non interactif) avec la copie du dépôt audité comme répertoire de travail : un .claude/settings.json piégé (hooks, permissions) ou un CLAUDE.md de ce dépôt est chargé et peut exécuter des commandes sur la machine** (Sécurité) : `auditor/backends.py:80`

## Accessibilité (9)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Majeur | `docs/index.html:31` | La bordure des champs et des boutons d'onglet a un contraste d'environ 1,3:1, sous le minimum de 3:1 (RGAA 3.3) | Les champs select/input (ligne 31) et les boutons .tabs (ligne 20) ont une bordure en var(--line) #e3e2dc sur fond #fff. Utiliser une couleur de bordure à au moins 3:1, par exemple border:1px solid #8a8a84 en clair (#77776f en sombre sur #1e1e1c). | agent |
| 2 | Majeur | `docs/index.html:51` | Champ <input> sans label associé | Ajouter <label for="id">…</label> (le placeholder ne suffit pas). | pré-scan |
| 3 | Majeur | `docs/index.html:51` | Focus clavier masqué (outline: none) | Conserver un indicateur de focus visible (:focus-visible avec outline contrasté). | pré-scan |
| 4 | Majeur | `docs/index.html:60` | Le focus clavier est perdu quand on change d'onglet (RGAA 7.1 / 12.8) | Un clic sur un onglet appelle render(), qui reconstruit #tabs par innerHTML et détruit le bouton qui avait le focus. Le focus retombe alors sur <body>. Après render(), le remettre sur l'onglet actif : document.querySelector('#tabs button[data-i="'+current+'"]').focus(). Autre solution : ne mettre à jour que aria-selected au lieu de régénérer la liste. | agent |
| 5 | Majeur | `docs/index.html:92` | Champ <select> sans label associé | Ajouter <label for="id">…</label> (le placeholder ne suffit pas). | pré-scan |
| 6 | Majeur | `docs/index.html:93` | Champ <select> sans label associé | Ajouter <label for="id">…</label> (le placeholder ne suffit pas). | pré-scan |
| 7 | Majeur | `docs/index.html:94` | Champ <input> sans label associé | Ajouter <label for="id">…</label> (le placeholder ne suffit pas). | pré-scan |
| 8 | Mineur | `docs/index.html:42` | Pas de lien d'évitement vers le contenu principal (RGAA 12.7) | Ajouter en tout début de <body> : <a class="sr-only" href="#main">Aller au contenu</a>, rendu visible au focus. Ajouter aussi tabindex="-1" sur <main id="main">. | agent |
| 9 | Majeur | `docs/index.html:47` | Le motif d'onglets ARIA est incomplet (RGAA 7.1) | Les <li> placés entre role="tablist" et role="tab" cassent la structure attendue : ajouter role="presentation" sur chaque <li>. Mettre role="tabpanel" et aria-labelledby sur <main id="main">, et aria-controls="main" sur chaque onglet. Gérer les flèches gauche/droite avec un tabindex mobile (tabindex="-1" sur les onglets inactifs). Si ce comportement n'est pas voulu, retirer plutôt role="tablist", role="tab" et aria-selected et utiliser aria-current="page". | agent |

## Sécurité (26)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Critique | `docs/index.html:51` | Identifiants dans une URL de connexion | Retirer le secret du code, le révoquer/faire tourner, le lire depuis une variable d'environnement ou un coffre (Vault). | pré-scan |
| 2 | Critique | `docs/index.html:51` | Injection SQL : requête construite par concaténation / f-string | Utiliser des requêtes paramétrées (placeholders ? / %s) ou un ORM. | pré-scan |
| 3 | Critique | `tests/test_agents.py:69` | Identifiants dans une URL de connexion | Retirer le secret du code, le révoquer/faire tourner, le lire depuis une variable d'environnement ou un coffre (Vault). | pré-scan |
| 4 | Critique | `tests/test_static_checks.py:25` | Injection SQL : requête construite par concaténation / f-string | Utiliser des requêtes paramétrées (placeholders ? / %s) ou un ORM. | pré-scan |
| 5 | Critique | `tests/test_static_checks.py:26` | Injection SQL : requête construite par concaténation / f-string | Utiliser des requêtes paramétrées (placeholders ? / %s) ou un ORM. | pré-scan |
| 6 | Critique | `tests/test_static_checks.py:27` | Injection SQL : requête construite par concaténation / f-string | Utiliser des requêtes paramétrées (placeholders ? / %s) ou un ORM. | pré-scan |
| 7 | Critique | `tests/test_static_checks.py:34` | Injection SQL : requête construite par concaténation / f-string | Utiliser des requêtes paramétrées (placeholders ? / %s) ou un ORM. | pré-scan |
| 8 | Critique | `auditor/backends.py:80` | Claude CLI lancé (-p, mode non interactif) avec la copie du dépôt audité comme répertoire de travail : un .claude/settings.json piégé (hooks, permissions) ou un CLAUDE.md de ce dépôt est chargé et peut exécuter des commandes sur la machine | Avant l'appel, supprimer de la copie de travail .claude/settings*.json et les hooks éventuels (ne recopier que les skills de l'outil), ou passer --setting-sources user avec un fichier --settings dédié qui interdit les hooks. Lancer l'audit dans un conteneur ou un bac à sable. | agent |
| 9 | Majeur | `auditor/backends.py:105` | Agent OpenCode lancé avec --auto (outils approuvés automatiquement, bash compris) dans le dépôt audité non fiable : une injection de prompt peut exécuter des commandes ; le dossier .opencode/ du dépôt (plugins, agents) n'est pas supprimé | Ajouter au opencode.json copié dans le dossier de travail un bloc "permission" qui refuse bash, edit, write et webfetch ("deny"), et ne garder que read/glob/grep. Avant de lancer l'agent, supprimer le dossier .opencode/ de la copie de travail (audit.py ne remplace aujourd'hui que opencode.json). | agent |
| 10 | Majeur | `auditor/static_checks.py:52` | Utilisation de eval() | Supprimer eval ; parser explicitement la donnée. | pré-scan |
| 11 | Majeur | `auditor/static_checks.py:57` | XSS potentielle : injection HTML non échappée | Utiliser textContent / createElement, ou échapper/assainir (DOMPurify). | pré-scan |
| 12 | Majeur | `auditor/static_checks.py:60` | Vérification TLS désactivée | Réactiver la vérification des certificats. | pré-scan |
| 13 | Majeur | `dashboard.py:98` | XSS potentielle : injection HTML non échappée | Utiliser textContent / createElement, ou échapper/assainir (DOMPurify). | pré-scan |
| 14 | Majeur | `dashboard.py:111` | XSS potentielle : injection HTML non échappée | Utiliser textContent / createElement, ou échapper/assainir (DOMPurify). | pré-scan |
| 15 | Majeur | `dashboard.py:116` | XSS potentielle : injection HTML non échappée | Utiliser textContent / createElement, ou échapper/assainir (DOMPurify). | pré-scan |
| 16 | Majeur | `dashboard.py:146` | XSS potentielle : injection HTML non échappée | Utiliser textContent / createElement, ou échapper/assainir (DOMPurify). | pré-scan |
| 17 | Majeur | `docs/index.html:51` | Utilisation de eval() | Supprimer eval ; parser explicitement la donnée. | pré-scan |
| 18 | Majeur | `docs/index.html:59` | XSS potentielle : injection HTML non échappée | Utiliser textContent / createElement, ou échapper/assainir (DOMPurify). | pré-scan |
| 19 | Majeur | `docs/index.html:72` | XSS potentielle : injection HTML non échappée | Utiliser textContent / createElement, ou échapper/assainir (DOMPurify). | pré-scan |
| 20 | Majeur | `docs/index.html:77` | XSS potentielle : injection HTML non échappée | Utiliser textContent / createElement, ou échapper/assainir (DOMPurify). | pré-scan |
| 21 | Majeur | `docs/index.html:107` | XSS potentielle : injection HTML non échappée | Utiliser textContent / createElement, ou échapper/assainir (DOMPurify). | pré-scan |
| 22 | Majeur | `fix.py:49` | Algorithme de hash faible (MD5/SHA1) | Utiliser bcrypt / argon2 / scrypt pour les mots de passe, SHA-256+ sinon. | pré-scan |
| 23 | Majeur | `tests/test_agents.py:85` | Utilisation de eval() | Supprimer eval ; parser explicitement la donnée. | pré-scan |
| 24 | Majeur | `tests/test_static_checks.py:39` | XSS potentielle : injection HTML non échappée | Utiliser textContent / createElement, ou échapper/assainir (DOMPurify). | pré-scan |
| 25 | Majeur | `tests/test_static_checks.py:44` | XSS potentielle : injection HTML non échappée | Utiliser textContent / createElement, ou échapper/assainir (DOMPurify). | pré-scan |
| 26 | Mineur | `tests/test_static_checks.py:77` | Jeton d'authentification à durée de vie longue | Réduire la durée (ex. 15 min à 1 h) et utiliser un jeton de rafraîchissement révocable. | pré-scan |

## Green IT (6)

| # | Sévérité | Emplacement | Problème | Correction proposée | Source |
|---|---|---|---|---|---|
| 1 | Majeur | `tests/test_static_checks.py:118` | Polling toutes les 2000 ms (setInterval) | Espacer fortement, ou passer à des événements / WebSocket / SSE. | pré-scan |
| 2 | Mineur | `auditor/inventory.py:56` | Chaque fichier texte est lu en entier (jusqu'à 400 Ko) pour n'en examiner que les 4 premiers Ko, et cela pour tout le dépôt | Lire seulement le début du fichier : `with p.open('rb') as fh: chunk = fh.read(4096)` au lieu de `p.read_bytes()[:4096]` | agent |
| 3 | Mineur | `auditor/static_checks.py:20` | line_of() recompte les sauts de ligne depuis le début du fichier à chaque correspondance (coût quadratique sur les gros fichiers) | Calculer une seule fois par fichier les positions des sauts de ligne (liste d'offsets), puis retrouver le numéro de ligne avec bisect.bisect_right(offsets, pos) + 1. Ou bien parcourir les correspondances dans l'ordre en ne comptant que les sauts de ligne depuis la correspondance précédente. | agent |
| 4 | Mineur | `dashboard.py:35` | repo_url() est appelée deux fois par dépôt dans la boucle de load(), ce qui lance à chaque fois un sous-processus `git remote get-url origin` dont le résultat est toujours le même | Calculer l'URL une seule fois avant la boucle (`base = repo_url()`), puis écrire `"report": f"{base}/blob/main/results/{d.name}/AUDIT.md" if base else f"../results/{d.name}/AUDIT.md"`. On peut aussi décorer repo_url avec `functools.lru_cache`. | agent |
| 5 | Mineur | `hooks/sync-coauthors.sh:10` | Un appel API GitHub par collaborateur dans une boucle (N+1 requêtes réseau) | Récupérer login, id et nom en une seule requête GraphQL (gh api graphql, repository.collaborators { nodes { login databaseId name } }) au lieu d'appeler users/$login pour chaque collaborateur | agent |
| 6 | Mineur | `tests/helpers.py:9` | Dossiers temporaires créés à chaque test et jamais supprimés (dont un PNG factice de 400 Ko), qui s'accumulent dans /tmp | Utiliser tempfile.TemporaryDirectory() ou enregistrer shutil.rmtree(root) via addCleanup dans les tests appelants pour supprimer le dépôt temporaire après chaque scan | agent |


## Comparaison avec l'audit précédent

- **Précédent** : 2026-12-04 13:19, agents `codex/gpt-6.2-sol`, vérificateur `claude/claude-opus-5-5`, commit `a9e0c11`
- **Actuel** : 2026-12-04 14:56, agents `claude/claude-opus-5-5`, vérificateur `claude/claude-opus-5-5`, commit `fa6091e`

Le code audité a changé (17 fichier(s) modifié(s)) : un constat nouveau dans un fichier modifié est une **régression possible**, un constat disparu d'un fichier modifié est **probablement corrigé**. Ailleurs, les écarts viennent du moteur.

| Axe | Précédent | Actuel | Écart |
|---|---:|---:|---:|
| Accessibilité | 10 | 9 | -1 |
| Sécurité | 29 | 26 | -3 |
| Green IT | 6 | 6 | +0 |
| **Total** | **45** | **41** | **-4** |

30 constat(s) retrouvé(s) dans les deux audits, 0 avec une sévérité réévaluée ; 7 régression(s) possible(s), 4 nouvelle(s) découverte(s), 9 probablement corrigé(s), 6 non retrouvé(s).

### Régressions possibles (7)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| Accessibilité | majeur | `docs/index.html:47` | Le motif d'onglets ARIA est incomplet (RGAA 7.1) |
| Accessibilité | mineur | `docs/index.html:42` | Pas de lien d'évitement vers le contenu principal (RGAA 12.7) |
| Sécurité | critique | `auditor/backends.py:80` | Claude CLI lancé (-p, mode non interactif) avec la copie du dépôt audité comme répertoire de travail : un .claude/settings.json piégé (hooks, permissions) ou un CLAUDE.md de ce dépôt est chargé et peut exécuter des commandes sur la machine |
| Sécurité | critique | `docs/index.html:51` | Identifiants dans une URL de connexion |
| Sécurité | critique | `docs/index.html:51` | Injection SQL : requête construite par concaténation / f-string |
| Sécurité | majeur | `auditor/backends.py:105` | Agent OpenCode lancé avec --auto (outils approuvés automatiquement, bash compris) dans le dépôt audité non fiable : une injection de prompt peut exécuter des commandes ; le dossier .opencode/ du dépôt (plugins, agents) n'est pas supprimé |
| Green IT | mineur | `auditor/static_checks.py:20` | line_of() recompte les sauts de ligne depuis le début du fichier à chaque correspondance (coût quadratique sur les gros fichiers) |

### Nouvelles découvertes (4)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| Green IT | mineur | `auditor/inventory.py:56` | Chaque fichier texte est lu en entier (jusqu'à 400 Ko) pour n'en examiner que les 4 premiers Ko, et cela pour tout le dépôt |
| Green IT | mineur | `dashboard.py:35` | repo_url() est appelée deux fois par dépôt dans la boucle de load(), ce qui lance à chaque fois un sous-processus `git remote get-url origin` dont le résultat est toujours le même |
| Green IT | mineur | `hooks/sync-coauthors.sh:10` | Un appel API GitHub par collaborateur dans une boucle (N+1 requêtes réseau) |
| Green IT | mineur | `tests/helpers.py:9` | Dossiers temporaires créés à chaque test et jamais supprimés (dont un PNG factice de 400 Ko), qui s'accumulent dans /tmp |

### Probablement corrigés (9)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| Accessibilité | majeur | `docs/index.html:59` | Compteur de l’onglet sélectionné sous 4,5:1 dans les deux thèmes (RGAA 3.2) |
| Accessibilité | majeur | `docs/index.html:59` | Onglets sans navigation par flèches ni association au panneau (RGAA 7.1 et 7.3) |
| Accessibilité | mineur | `docs/index.html:83` | Répartition des sévérités par axe identifiable visuellement par la couleur seule (RGAA 3.1) |
| Sécurité | majeur | `audit.py:95` | La copie des compétences suit les liens symboliques du dépôt audité |
| Sécurité | majeur | `auditor/static_checks.py:103` | Un manifeste JSON de structure inattendue peut interrompre l’audit |
| Sécurité | mineur | `audit.py:72` | Nom de dépôt non contrôlé dans les chemins de travail et de sortie |
| Sécurité | mineur | `audit.py:73` | L’URL Git est journalisée avec ses éventuels identifiants |
| Green IT | majeur | `audit.py:153` | Le rapport cumulé est recalculé et réécrit après chaque lot |
| Green IT | mineur | `docs/index.html:51` | Le HTML embarque plus de 12 Ko de textes de vérification jamais affichés |

### Non retrouvés par ce passage (6)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| Sécurité | majeur | `auditor/redact.py:15` | Le masque ignore les mots de passe entre guillemets qui contiennent des espaces |
| Sécurité | majeur | `dashboard.py:124` | XSS persistante via les totaux de l’historique |
| Sécurité | majeur | `fix.py:116` | Le dépôt parent du fork n’est pas vérifié avant publication |
| Green IT | majeur | `auditor/merge.py:81` | Comparaisons quadratiques lors du dédoublonnage des constats |
| Green IT | majeur | `fix.py:199` | La vérification clone le fork même sans PR d’audit ouverte |
| Green IT | mineur | `auditor/osv.py:70` | Téléchargements répétés d’un même avis OSV sur défaut de cache |

<sub>Rapprochement automatique (`auditor/compare.py`) : même axe et même fichier, puis même règle ou titre et ligne proches. Une reformulation importante peut apparaître à la fois en nouvelle découverte et en non retrouvé.</sub>

[Suivi des corrections des 41 constats](SUIVI.md)
