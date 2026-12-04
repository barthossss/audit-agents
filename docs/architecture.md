# Architecture

Ce document détaille le fonctionnement interne. Pour la vue d'ensemble, voir le [README](../README.md).

## 1. Déroulé d'un audit

```mermaid
sequenceDiagram
    autonumber
    actor U as Utilisateur
    participant A as audit.py
    participant P as Pré-scan
    participant G as Agent d'axe (×3)
    participant V as Agent vérificateur
    participant R as Rapport

    U->>A: python3 audit.py <dépôt> --model codex --verifier claude
    A->>A: clone (3 essais) ou copie dans un dossier temporaire
    A->>A: inventaire, fichiers par axe, lots de ~40 Ko
    A->>P: règles déterministes sur tous les fichiers
    P-->>A: constats exacts (fichier:ligne)
    A->>R: premier AUDIT.md (pré-scan seul)
    loop pour chaque axe, puis chaque lot
        A->>G: prompt d'axe + liste des fichiers + indices du pré-scan
        G->>G: lit les fichiers lui-même (Read, Glob, Grep)
        G-->>A: tableau JSON de constats
        A->>R: AUDIT.md réécrit (résultat partiel toujours disponible)
    end
    A->>A: fusion : fichiers hallucinés écartés, doublons fusionnés
    loop pour chaque constat venu d'un agent seul
        A->>V: constat + extrait du code cité
        V-->>A: confirmé (sévérité ajustée) ou faux positif (raison)
    end
    A->>R: AUDIT.md + findings.json + findings.sarif + history.jsonl (secrets masqués)
```

Les agents ne reçoivent que **la liste des fichiers** : ce sont eux qui les lisent, comme le demande le sujet.
Ils travaillent sur une copie, avec des outils en lecture seule.

## 2. Fusion et vérification d'un constat

```mermaid
flowchart TD
    C["Constat d'un agent<br/>fichier, ligne, titre, correction"] --> F{"Le fichier<br/>existe ?"}
    F -- non --> H["Écarté : hallucination"]
    F -- oui --> L{"Ligne dans<br/>le fichier ?"}
    L -- non --> L2["Ligne retirée,<br/>constat gardé"] --> D
    L -- oui --> D{"Même problème que<br/>le pré-scan ?<br/>même axe, même fichier,<br/>lignes proches"}
    D -- oui --> M["Fusionné :<br/>source agent + pré-scan,<br/>ligne exacte du pré-scan"]
    D -- non --> V{"Agent vérificateur :<br/>relit le code cité"}
    V -- "faux positif<br/>(donnée validée, liste blanche,<br/>fichier d'exemple, hors axe…)" --> X["Écarté, tracé dans<br/>raw/faux_positifs_ecartes.json"]
    V -- confirmé --> K["Gardé,<br/>sévérité éventuellement ajustée"]
```

Les constats du pré-scan ne passent pas par le vérificateur : ce sont des motifs exacts. Quand un agent et le
pré-scan trouvent la même chose, le constat est marqué *agent + pré-scan* : c'est le niveau de confiance le plus haut.

## 3. Moteurs et repli automatique

```mermaid
stateDiagram-v2
    [*] --> Cloud: --model codex ou claude
    [*] --> Local: --model ollama/...
    Cloud --> Réponse: réponse JSON exploitable
    Cloud --> Local: quota, réseau, authentification, timeout
    Local --> Réponse: OpenCode + Ollama
    Réponse --> [*]
```

| Moteur | Outil | Droits | Usage |
|---|---|---|---|
| `ollama/<modèle>` | OpenCode + Ollama (contexte 64k, cache KV q8_0) | copie temporaire | hors ligne, gratuit, secours |
| `codex[/<modèle>]` | `codex exec --sandbox read-only` | lecture seule | agents d'axe des rapports livrés |
| `claude[/<modèle>]` | `claude -p --allowedTools Read,Glob,Grep,Skill` | lecture seule | vérificateur des rapports livrés |

Le repli (`AUDIT_FALLBACK_MODEL`, `ollama/qwen3.5:4b` par défaut) se déclenche sur une sortie anormale, ou sur une
réponse sans JSON qui mentionne un quota, un problème d'authentification ou de réseau. Une réponse qui parle
légitimement de *rate limiting* (fréquent en audit de sécurité) ne déclenche pas le repli.

## 4. De l'audit aux correctifs : `fix.py`

```mermaid
flowchart LR
    J["findings.json"] --> FK["Fork sur le compte<br/>de l'utilisateur<br/>(vérifié : jamais l'original)"]
    FK --> IS["Une issue par constat<br/>critique / majeur<br/>labels axe + sévérité"]
    IS --> B1["branche audit/accessibilite"]
    IS --> B2["branche audit/securite"]
    IS --> B3["branche audit/green-it"]
    B1 & B2 & B3 --> AG["Agent de correction<br/>(Codex, bac à sable limité au clone)"]
    AG --> CK{"Vérification automatique<br/>syntaxe des fichiers modifiés<br/>pré-scan avant / après"}
    CK --> PR["Une PR par axe<br/>« Closes #n »<br/>compte rendu de l'agent<br/>+ résultat de la vérification"]
```

- Les issues sont **idempotentes** : un marqueur caché dans le corps évite de les recréer à chaque exécution.
- Les PR visent **explicitement le fork** (`gh pr create --repo <fork>`). Par défaut, `gh` viserait le dépôt d'origine.
- Les fichiers binaires (images) ne sont jamais modifiés par l'agent : seul le code qui les charge peut l'être.
- Chaque PR porte l'avertissement « à relire et tester avant fusion », et le résultat de la vérification automatique :
  constats résolus, restants et introduits ([ADR 0015](adr/0015-verification-automatique-des-correctifs.md)).
  `python3 fix.py results/<dépôt> --check-prs` la relance sur les PR existantes.

## 5. Le pré-scan déterministe

Des règles courtes et vérifiables, comme le recommande le sujet, appliquées en moins d'une seconde :

| Axe | Exemples de règles |
|---|---|
| Accessibilité | `<html>` sans `lang`, page sans `<title>`, `<img>` sans `alt`, saut de niveau de titre, `div` cliquable, champ sans `label`, `outline: none`, **ratio de contraste WCAG calculé**, média en `autoplay` |
| Sécurité | secrets (AWS, Stripe, GitHub, Slack, clés privées, URL avec identifiants), `.env` commité, injection SQL par concaténation, `os.system` / `exec`, `pickle`, MD5/SHA1, `debug=True`, `innerHTML` avec donnée dynamique, CORS `*`, TLS désactivé, mot de passe en commentaire, jeton à durée de vie longue, dépendances vulnérables (OSV.dev, table de CVE hors ligne) |
| Green IT | médias > 200 Ko, vidéo en `autoplay`/`loop`, plus de 2 familles de polices tierces, polling < 5 s, requête dans une boucle, `innerHTML +=` dans une boucle, librairies lourdes (moment, jQuery, lodash, aws-sdk…) |

## 6. Skills d'expertise

[`.claude/skills/`](../.claude/skills/) est copié dans le dossier de travail de chaque agent :

| Skill | Contenu |
|---|---|
| `audit-accessibilite` | méthode (reconstituer les pages à partir des partials), checklist RGAA 4.1 condensée par thème, barème de sévérité, format de sortie, tableau des faux positifs fréquents |
| `contraste-wcag` | script de calcul du ratio de contraste (hex, rgb/rgba, noms CSS, transparence) avec les seuils 4,5:1, 3:1 et focus |

## 7. Données produites

```mermaid
erDiagram
    AUDIT ||--o{ FINDING : contient
    AUDIT ||--o{ HISTORY : "ajoute une ligne"
    FINDING ||--o| ISSUE : "devient (fix.py)"
    ISSUE }o--|| PULL_REQUEST : "fermée par"
    FINDING {
        string axis "accessibility | security | greenit"
        string severity "critique | majeur | mineur"
        string file
        int line
        string title
        string fix
        list sources "llm, static"
    }
    HISTORY {
        string date
        string model
        int total
        object counts "par axe et sévérité"
    }
```

`history.jsonl` garde une ligne par audit : relancer l'audit après la fusion des PR montre l'évolution du dépôt
dans le tableau de bord. C'est ce qui permet d'utiliser l'outil dans la durée, au-delà d'un audit ponctuel.
