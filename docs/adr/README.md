# Décisions d'architecture (ADR)

Chaque choix structurant du projet, avec son contexte, les alternatives écartées et ses conséquences.

| ADR | Décision | Statut |
|---|---|---|
| [0001](0001-consigner-les-decisions.md) | Consigner les décisions d'architecture | acceptée |
| [0002](0002-un-agent-par-axe.md) | Un agent spécialisé par axe d'audit | acceptée |
| [0003](0003-pre-scan-deterministe.md) | Un pré-scan déterministe avant les agents | acceptée |
| [0004](0004-moteurs-interchangeables-et-repli.md) | Moteurs interchangeables avec repli automatique sur un modèle local | acceptée |
| [0005](0005-codex-audite-claude-verifie.md) | Codex audite, Claude vérifie | acceptée |
| [0006](0006-stack-locale-ollama-opencode.md) | Stack locale Ollama + OpenCode, modèle choisi par benchmark | acceptée |
| [0007](0007-agents-en-lecture-seule.md) | Des agents qui lisent eux-mêmes le code, en lecture seule | acceptée |
| [0008](0008-python-bibliotheque-standard.md) | Python, bibliothèque standard uniquement | acceptée |
| [0009](0009-budget-de-temps-et-rapport-incremental.md) | Budget de temps et rapport incrémental | acceptée |
| [0010](0010-masquage-des-secrets.md) | Masquer les secrets dans tout ce qui est écrit | acceptée |
| [0011](0011-correctifs-sur-fork-issues-et-pr.md) | Des constats aux correctifs, sur un fork : issues et pull requests | acceptée |
| [0012](0012-tableau-de-bord-statique-et-historique.md) | Un tableau de bord statique et un historique des audits | acceptée |
| [0013](0013-skills-accessibilite.md) | L'expertise accessibilité en skills | acceptée |
| [0014](0014-vulnerabilites-via-osv.md) | Vulnérabilités des dépendances via OSV.dev | acceptée, complète 0003 |
| [0015](0015-verification-automatique-des-correctifs.md) | Vérification automatique des correctifs avant relecture | acceptée, complète 0011 |
| [0016](0016-comparaison-des-audits-et-modeles-traces.md) | Comparer chaque audit au précédent et tracer le modèle exact | acceptée, complète 0012 |

Nouvel ADR : copier le format d'un ADR existant, numéro suivant, et l'ajouter à ce tableau.
