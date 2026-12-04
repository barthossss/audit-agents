# ADR 0007 : Des agents qui lisent eux-mêmes le code, en lecture seule

- **Statut** : acceptée
- **Date** : 2026-12-04

## Contexte
Le sujet attend un agent, pas un script qui colle du code dans un prompt. Mais un agent doté d'outils peut aussi
modifier ou exécuter le dépôt audité, qui n'est pas digne de confiance (il contient volontairement des failles et
pourrait contenir une injection de prompt).

## Décision
- Le dépôt est cloné ou copié dans un **dossier temporaire** ; l'original n'est jamais touché.
- Les agents reçoivent la **liste des fichiers** de leur lot et les lisent eux-mêmes (Read, Glob, Grep).
- Droits minimaux selon le moteur : `--sandbox read-only` pour Codex, `--allowedTools Read,Glob,Grep,Skill` et
  `--disallowedTools Edit,Write,Bash…` pour Claude, aucune configuration MCP.
- Seul `fix.py` (ADR 0011) écrit, et uniquement dans un clone du fork de l'utilisateur.

## Conséquences
- Une instruction cachée dans le dépôt audité ne peut ni modifier de fichier ni exécuter de commande.
- Les constats citant un fichier inexistant sont écartés comme hallucinations ; une ligne hors du fichier est retirée.
