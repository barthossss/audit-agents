# Audit Agents

**Lauréat du hackathon Epitech × onepoint 2026.**

Workflow multi-agents pour évaluer l’accessibilité, la sécurité et l’écoconception d’un dépôt, produire des constats vérifiables et suivre leur correction.

L’équipe Bartdimsash a remporté la première place. [Voir les résultats officiels](https://salmon-bush-09b4a7103.8.azurestaticapps.net/resultats.html).

Né du hackathon Epitech × onepoint, le projet continue comme outil réutilisable de revue et de suivi de qualité logicielle. Il combine règles déterministes et agents LLM, conserve les rapports en Markdown, JSON et SARIF, et peut relier les constats aux issues et pull requests d’un fork.

![Page officielle des résultats du hackathon Epitech × onepoint, avec Bartdimsash à la première place](https://raw.githubusercontent.com/barthossss/audit-agents/main/docs/images/resultats-hackathon.png)

*Capture de la page officielle des résultats, consultée le 4 décembre 2026.*

## Audits de référence

| Projet évalué | Rapport archivé | Résultat structuré | Accès au miroir privé |
|---|---|---|---|
| [`audit-finale`](https://github.com/RoxaneGall/audit-finale) (dépôt de référence) | [**AUDIT.md**](results/audit-finale/AUDIT.md) · 58 constats | [findings.json](results/audit-finale/findings.json) | [Issues et PR](https://github.com/barthossss/audit-finale) (connexion requise) |
| [`audit-05-piscine`](https://github.com/RoxaneGall/audit-05-piscine) | [**AUDIT.md**](results/audit-05-piscine/AUDIT.md) · 17 constats | [findings.json](results/audit-05-piscine/findings.json) | [Issues et PR](https://github.com/barthossss/audit-05-piscine) (connexion requise) |

La relecture locale avec les nouveaux prompts détaille les écarts entre passages et la consommation des agents pour [Finale](results/audit-finale/relecture-prompts.md) et [Piscine](results/audit-05-piscine/relecture-prompts.md). Le [suivi de l’auto-audit](results/audit-agents/SUIVI.md) inclut le contrôle statique après correction.

Rapports livrés : agents **Codex `gpt-6.2-astra`**, vérificateur **Claude `claude-opus-5-5`** (les plus gros modèles
disponibles ; le modèle exact est écrit dans chaque rapport). Chaque rapport se termine par une **comparaison automatique
avec l'audit précédent** (agents `gpt-6.2-sol`, même code), [ADR 0016](docs/adr/0016-comparaison-des-audits-et-modeles-traces.md) :

| Dépôt | Précédent (Sol) | Actuel (Astra) | Retrouvés | Nouvelles découvertes | Non retrouvés | Sévérité réévaluée | Régressions |
|---|---:|---:|---:|---:|---:|---:|---:|
| `audit-finale` | 54 | 58 | 45 | 13 | 9 | 4 | 0 (code identique) |
| `audit-05-piscine` | 12 | 17 | 11 | 6 | 1 | 0 | 0 (code identique) |

Le code des deux dépôts n'a pas changé depuis le 22 novembre : les écarts viennent du modèle, pas d'une régression.
Astra apporte surtout des constats Green IT et accessibilité plus fins (sessions créées pour les visiteurs anonymes,
interrogation continue d'un onglet masqué, autocomplétion RGAA 11.13), et réévalue 3 failles de sécurité en critique
(XSS stockée, jeton de réinitialisation prévisible, secret de session versionné). Les 9 constats non retrouvés
sur `audit-finale` (CSRF, limitation des tentatives de connexion, SRI…) restent valides : deux passages se complètent.
Un contrôle ciblé a révélé un faux positif du pré-scan (`<img src="<%= … %>" alt="">` : le `%>` du gabarit coupait
la balise) : la règle ignore désormais les expressions de gabarit, avec un test.

Chaque constat indique : **axe**, **sévérité** (critique / majeur / mineur), **fichier:ligne**, **correction proposée**
et **source** (agent LLM contre-vérifié et/ou règle déterministe). Tous les rapports : [`results/`](results/README.md).
Vue d'ensemble interactive : [**tableau de bord en ligne**](https://barthossss.github.io/audit-agents/) (GitHub Pages, généré par `dashboard.py` dans `docs/index.html`).
Les constats existent aussi au format **SARIF** (`findings.sarif`), lu par GitHub Code Scanning : voir les alertes sur
[audit-finale](https://github.com/barthossss/audit-finale/security/code-scanning) et
[audit-05-piscine](https://github.com/barthossss/audit-05-piscine/security/code-scanning).

## En un schéma

```mermaid
flowchart LR
    R[("Dépôt cible<br/>dossier ou URL git")] --> I["1 · Inventaire<br/>fichiers par axe, lots"]
    I --> S["2 · Pré-scan déterministe<br/>~40 règles vérifiables"]
    S -- indices --> A1["Agent<br/>accessibilité"]
    S -- indices --> A2["Agent<br/>sécurité"]
    S -- indices --> A3["Agent<br/>Green IT"]
    K[["Skills RGAA / WCAG<br/>checklist, faux positifs, contraste"]] -.-> A1
    A1 & A2 & A3 --> M["3 · Fusion<br/>anti-hallucination, dédoublonnage"]
    S --> M
    M --> V{"4 · Agent vérificateur<br/>relit le code cité"}
    V -- faux positif --> X[("écarté, tracé<br/>dans raw/")]
    V -- confirmé --> O["5 · AUDIT.md<br/>findings.json"]
    O --> D["Tableau de bord<br/>docs/index.html"]
    O --> F["6 · fix.py<br/>issues + PR sur un fork"]
```

**Pourquoi cette architecture**

| Choix | Raison |
|---|---|
| **Un agent par axe**, avec une checklist courte | Un modèle suit bien une règle précise (« chaque `<img>` a un `alt` ») et mal une consigne vague (« audite l'accessibilité »). |
| **Pré-scan déterministe** avant les agents | Il ne rate jamais un motif connu (clé AWS, `outline: none`, image de 3 Mo), donne la ligne exacte et sert d'indice aux agents, qui se concentrent sur le raisonnement (logique métier, flux de données, contexte). |
| **Agent vérificateur** d'une autre famille de modèle | Les agents sur-signalent. Un second modèle relit le code cité et écarte les faux positifs : sur `audit-05-piscine`, un code volontairement bien écrit, c'est ce qui sépare un rapport crédible d'une liste d'alertes. |
| **Moteurs interchangeables** avec repli automatique | Codex et Claude pour la qualité ; si un quota ou le réseau tombe, l'appel est rejoué sur un modèle local (Ollama). L'audit va toujours au bout. |
| **Skills** d'expertise (`.claude/skills/`) | Référentiel RGAA condensé, guide des faux positifs et calculateur de contraste WCAG, chargés par l'agent accessibilité. |

Détails et diagrammes : [**docs/architecture.md**](docs/architecture.md). Chaque choix est justifié dans un
[**ADR**](docs/adr/README.md) (contexte, alternatives écartées, conséquences).

## Démarrage rapide

```bash
./preflight.sh                                              # vérifie toute la chaîne (Ollama, modèles, GitHub…)
python3 audit.py https://github.com/org/repo.git            # audit local (Ollama, hors ligne, gratuit)
python3 audit.py ../repo --model codex/gpt-6.2-astra --verifier claude/claude-opus-5-5   # rapports livrés
python3 dashboard.py                                        # régénère docs/index.html
python3 fix.py results/repo                                 # fork + issues + PR de correctifs
python3 -m unittest discover -s tests -t .                  # 41 tests unitaires, < 1 s
```

Python 3.10+, **aucune dépendance Python** (bibliothèque standard, voir `requirements.txt`) ; `--static-only` marche avec Python seul. Moteurs : [Ollama](https://ollama.com) +
[OpenCode](https://opencode.ai) en local, et optionnellement les CLI [Codex](https://github.com/openai/codex) et
[Claude Code](https://claude.com/claude-code).

<details>
<summary>Toutes les options</summary>

```bash
python3 audit.py <dossier|url> [--model M] [--verifier M] [--axes accessibility,security,greenit]
                               [--budget MINUTES] [--batch-kb 40] [--timeout 900] [--static-only] [--no-verify]
#   M = ollama/<modèle> | codex[/<modèle>] | claude[/<modèle>]
#   --budget      : rapport garanti dans le temps imparti (chaque axe a au moins un lot audité par son agent)
#   --static-only : pré-scan seul, < 1 s, sans LLM (secours)

python3 fix.py results/<dépôt> [--min-severity majeur] [--engine codex|claude] [--issues-only] [--dry-run]
python3 fix.py results/<dépôt> --check-prs   # vérifie les PR de correctifs existantes et commente le résultat
```

Installation de la stack locale (guide du hackathon) :

```bash
ollama pull qwen3.5:4b
export OLLAMA_CONTEXT_LENGTH=65536 OLLAMA_KV_CACHE_TYPE=q8_0 OLLAMA_FLASH_ATTENTION=1
export OLLAMA_KEEP_ALIVE=10m OLLAMA_MAX_LOADED_MODELS=1 OLLAMA_NUM_PARALLEL=1
ollama serve
./hooks/install.sh   # hook pre-commit : bloque secrets en clair et fichiers trop gros
```
</details>

## Choix des modèles : mesuré, pas supposé

**1. Benchmark sur un dépôt piégé.** [`benchmark/`](benchmark/) contient 30 problèmes plantés ; la vérité terrain
(`ground_truth.json`) est hors du dépôt audité. Chaque moteur l'a audité 3 fois par axe, avec le même prompt et sans repli
(modèles locaux sur RTX 3060 Laptop 6 Go, 16 Go RAM) :

| Moteur | Type | A11y | Sécu | Green | **Rappel** | Bruit¹ | Temps / audit |
|---|---|---|---|---|---|---|---|
| **Claude** (Claude Code) | cloud | 100 % | 100 % | 100 % | **100 %** | 3,7 | **1,4 min** |
| ornith:9b | local | 96 % | 97 % | 100 % | **98 %** | 3,2 | 8,3 min |
| **Codex** (Codex CLI) | cloud | 100 % | 92 % | 100 % | **97 %** | **1,3** | 2,1 min |
| qwen3.5:9b | local | 93 % | 92 % | 100 % | **94 %** | 2,4 | 8,6 min |
| qwen3.5:4b | local | 78 % | 94 % | 81 % | **86 %** | 1,9 | 2,1 min |
| qwen3.5-rana:9b (« non censuré ») | local | 83 % | 83 % | 67 % | **78 %** | 0,0 | 5,1 min |
| mimo-v2.6:9b | local | timeout | 100 % | 100 % | **54 %** | 2,2 | 32 min |

<sub>¹ constats par run qui ne correspondent à aucun problème planté (faux positifs ou problèmes réels non prévus).
Détail et problèmes ratés par moteur : [benchmark/RESULTS.md](benchmark/RESULTS.md).</sub>

**2. Comparaison sur un vrai dépôt** (`audit-05-piscine`, code volontairement soigné, avec des failles logiques subtiles) :

| Moteur | Durée | Constats retenus | Observation |
|---|---|---|---|
| **Codex (agents) + Claude (vérificateur)** | **2,7 min** | 15 | trouve la réservation multiple d'un même créneau, la clé JWT d'exemple acceptée, le contraste du focus (2,01:1) |
| ornith:9b local | 11,6 min | 8 | constats classés sur le mauvais axe |
| qwen3.5:4b local | 1,0 min | 3 | justes, mais rate la logique métier |

**Enseignements**
- **Claude a le meilleur rappel, Codex le moins de bruit** : d'où la configuration livrée, *Codex audite, Claude vérifie*. Deux familles de modèles différentes se contre-vérifient.
- Le pré-scan seul trouve 29 des 30 problèmes plantés ; le seul raté (une boucle imbriquée quadratique) demande du raisonnement : c'est le rôle des agents, comme la logique métier, où les modèles locaux sont faibles.
- Le rappel ne suffit pas : sur un code propre, **la précision devient le vrai critère**, d'où l'agent vérificateur.
- Le modèle « non censuré » n'apporte rien : aucun modèle n'a refusé d'auditer la sécurité.
- Un seul objet JSON mal formé faisait perdre tout un lot : extraction tolérante dans `auditor/agents.py`.

## Robustesse

| Risque | Parade |
|---|---|
| Quota cloud épuisé, réseau coupé | repli automatique sur le modèle local, signalé dans les logs |
| Audit trop long | `--budget N` : temps réparti entre axes et vérificateur, rapport toujours écrit |
| Plantage, Ctrl-C, coupure batterie | rapport réécrit après chaque lot ; audit protégé de la mise en veille |
| Faux positif | agent vérificateur + guide des faux positifs dans les prompts et skills |
| Constat halluciné | écarté si le fichier n'existe pas ; ligne ignorée si hors limites |
| Secret recopié dans les sorties | tout est masqué (`auditor/redact.py`), le hook `pre-commit` bloque le reste |
| Agent qui modifie le dépôt audité | lecture seule : copie temporaire, outils Read/Glob/Grep, bac à sable `read-only` |
| Écriture sur le dépôt d'un tiers | `fix.py` n'écrit que sur **votre fork** et refuse sinon |

Le [benchmark ciblé](benchmark/PRECISION.md) compare la précision, le rappel, la durée et les jetons de deux modèles locaux et de Codex sur trois corpus.

## Audit du projet

Claude Opus 5.5 a relevé 41 constats dans le projet, dont 8 classés critiques. Le [rapport d’auto-audit](results/audit-agents/AUDIT.md) donne leur emplacement et la correction proposée.

Le tableau de bord relie chaque dépôt évalué à son miroir public, à ses issues et à son GitHub Project. Le rapport de chaque dépôt inclut aussi une [vérification du pré-scan sur piscine](results/audit-05-piscine/verification-statique.md) ou [sur finale](results/audit-finale/verification-statique.md). Pour les prochains audits avec agents, le vérificateur demande par défaut deux rejets avant d’écarter un constat.

- Corrigés à la suite de cet audit : nom de dépôt `..` dans une URL qui pouvait faire supprimer le dossier parent
  (`audit.py`), URL du remote affichée avec un éventuel jeton (`preflight.sh`).
- Les autres constats (robustesse du masquage des secrets, cache OSV sans expiration…) sont à traiter.

## Limites connues

- **Les correctifs ne sont pas exécutés.** Chaque PR est vérifiée automatiquement (syntaxe des fichiers modifiés,
  pré-scan avant/après, [ADR 0015](docs/adr/0015-verification-automatique-des-correctifs.md)), mais les tests du dépôt
  audité ne sont pas lancés : une relecture humaine reste nécessaire ([#28](https://github.com/barthossss/audit-agents/issues/28)).
- **Les constats d'agents ne sont vérifiés que par un autre agent.** Le vérificateur réduit les faux positifs sans les
  supprimer ; chaque constat indique sa source pour que le lecteur sache quel niveau de confiance lui accorder.
- **Accessibilité statique seulement** : les problèmes visibles uniquement au rendu (ordre de focus réel, contenu
  injecté en JavaScript) demandent un navigateur ([#15](https://github.com/barthossss/audit-agents/issues/15)).
- **Dépendances** : OSV.dev est interrogé avec la version minimale déclarée (`^4.17.1` → 4.17.1), pas la version
  installée ([ADR 0014](docs/adr/0014-vulnerabilites-via-osv.md)).

## Gestion du projet

Le développement est suivi sur le [**GitHub Project**](https://github.com/users/barthossss/projects/4) : chaque
fonctionnalité a son issue, livrée par une pull request qui la ferme. Les issues ouvertes forment la
[feuille de route](https://github.com/barthossss/audit-agents/issues?q=is%3Aissue+is%3Aopen+label%3Aroadmap).
Chaque commit crédite l'équipe (`Co-authored-by`, hook `hooks/prepare-commit-msg`).

## Organisation du dépôt

```
audit.py                 point d'entrée : audit d'un dépôt
fix.py                   point d'entrée : issues + PR de correction sur un fork
dashboard.py             point d'entrée : tableau de bord HTML
preflight.sh             vérification de l'environnement
agents/                  prompt de chaque agent d'axe
auditor/                 le moteur
  inventory.py             parcours du dépôt, fichiers par axe, découpage en lots
  static_checks.py         pré-scan déterministe
  osv.py                   vulnérabilités des dépendances (OSV.dev)
  agents.py                agents d'axe, extraction tolérante du JSON
  backends.py              moteurs (Ollama/OpenCode, Codex, Claude) et repli
  merge.py                 validation, normalisation, dédoublonnage
  verify.py                agent vérificateur
  report.py                AUDIT.md, findings.json, historique
  sarif.py                 export SARIF (GitHub Code Scanning)
  checkfix.py              vérification automatique des branches de correctifs
  redact.py                masquage des secrets
.claude/skills/          skills d'accessibilité (RGAA, faux positifs, contraste WCAG)
results/<dépôt>/         AUDIT.md, findings.json, findings.sarif, history.jsonl, issues.json, raw/ (prompts et réponses)
docs/                    architecture.md, adr/ (décisions), index.html (tableau de bord)
benchmark/               dépôt piégé, vérité terrain, banc de mesure des modèles
tests/                   tests unitaires (pré-scan, fusion, extraction, vérificateur, masquage)
hooks/                   hooks git : pre-commit (secrets), prepare-commit-msg (co-auteurs de l'équipe)
AGENTS.md                contexte pour les assistants de code (Claude Code, Codex, OpenCode)
```
