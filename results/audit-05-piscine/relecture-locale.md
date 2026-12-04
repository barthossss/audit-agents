# Relecture locale avec Qwen 3.5 4B

Trois agents et un vérificateur locaux ont relu le commit `27b258a3daf1f6840b40080934cf1983cc44e8e6` en 87 secondes, avec OSV hors ligne. OpenCode a enregistré 52970 jetons d’entrée, 2769 de sortie et 48981 lus en cache pour les trois agents. Les appels directs du vérificateur à Ollama sont hors compteur.

## Comparaison avec l'audit précédent

- **Précédent** : 2026-12-04 14:38, agents `codex/gpt-6.2-astra`, vérificateur `claude/claude-opus-5-5`, commit `27b258a`
- **Actuel** : 2026-12-04 15:21, agents `ollama/qwen3.5:4b`, vérificateur `ollama/qwen3.5:4b`, commit `27b258a`

Le code audité est **identique** : aucune régression n'est possible. Les écarts mesurent la variabilité et la couverture des moteurs : un constat nouveau est une **nouvelle découverte**, un constat absent n'a **pas été retrouvé** (oubli du modèle ou faux positif écarté cette fois-ci).

| Axe | Précédent | Actuel | Écart |
|---|---:|---:|---:|
| Accessibilité | 2 | 1 | -1 |
| Sécurité | 8 | 2 | -6 |
| Green IT | 7 | 0 | -7 |
| **Total** | **17** | **3** | **-14** |

3 constat(s) retrouvé(s) dans les deux audits, 1 avec une sévérité réévaluée ; 0 régression(s) possible(s), 0 nouvelle(s) découverte(s), 0 probablement corrigé(s), 14 non retrouvé(s).

### Non retrouvés par ce passage (14)

| Axe | Sévérité | Emplacement | Constat |
|---|---|---|---|
| Accessibilité | majeur | `public/css/style.css:20` | Contraste du contour de focus de 2,01:1 sur fond blanc, inférieur au minimum de 3:1 (RGAA 3.3) |
| Sécurité | majeur | `package.json:18` | Dépendance vulnérable : compression 1.7.5 (1 vulnérabilité(s) connue(s), gravité max high : CVE-2026-87776) |
| Sécurité | majeur | `src/routes/creneaux.js:27` | Un seul nageur peut épuiser les places en réservant plusieurs fois le même créneau |
| Sécurité | majeur | `src/server.js:9` | Le serveur accepte la valeur publique de JWT_SECRET fournie dans le modèle .env.example |
| Sécurité | mineur | `src/routes/auth.js:18` | Le temps de réponse de la connexion permet de distinguer les adresses inscrites |
| Sécurité | mineur | `src/routes/creneaux.js:10` | Le tri accepte des propriétés héritées qui rendent la requête SQL invalide |
| Sécurité | mineur | `src/routes/creneaux.js:11` | La pagination accepte des valeurs partielles ou trop grandes pour produire un OFFSET valide |
| Green IT | mineur | `public/index.html:7` | La feuille de style et le script sont servis sans minification |
| Green IT | mineur | `public/index.html:68` | Le plan d’accès en fin de page est chargé immédiatement |
| Green IT | mineur | `public/js/app.js:4` | Le formateur de date est recréé deux fois par créneau |
| Green IT | mineur | `public/js/app.js:35` | Chaque créneau est inséré séparément dans la liste affichée |
| Green IT | mineur | `public/js/app.js:58` | L’affluence continue d’être interrogée lorsque l’onglet est masqué |
| Green IT | mineur | `src/routes/creneaux.js:14` | Le filtre et le tri chronologique par défaut ne disposent pas d’index sur debut |
| Green IT | mineur | `src/routes/creneaux.js:21` | La même requête SQL d’affluence est préparée à chaque appel |

### Sévérité réévaluée (1)

| Axe | Avant | Après | Emplacement | Constat |
|---|---|---|---|---|
| Accessibilité | critique | majeur | `public/index.html:68` | Image sans attribut alt |

<sub>Rapprochement automatique (`auditor/compare.py`) : même axe et même fichier, puis même règle ou titre et ligne proches. Une reformulation importante peut apparaître à la fois en nouvelle découverte et en non retrouvé.</sub>

[Constats détaillés du passage Qwen (JSON)](relecture-locale.json)
