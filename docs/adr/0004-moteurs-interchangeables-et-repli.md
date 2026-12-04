# ADR 0004 : Moteurs interchangeables avec repli automatique sur un modèle local

- **Statut** : acceptée
- **Date** : 2026-12-04

## Contexte
Le livrable est le dernier commit avant 17h00, sans démonstration : un audit interrompu par un quota épuisé, une panne
réseau ou une session expirée coûte un rapport. Les moteurs cloud sont meilleurs (ADR 0005), les modèles locaux sont
toujours disponibles.

## Décision
`auditor/backends.py` expose une seule fonction `run(model, prompt, …)` pour trois moteurs :
- `ollama/<modèle>` via le harness OpenCode (guide du hackathon) ;
- `codex[/<modèle>]` via `codex exec --sandbox read-only` ;
- `claude[/<modèle>]` via `claude -p` avec les seuls outils Read, Glob, Grep et Skill.

Si un moteur cloud échoue (sortie anormale, ou réponse sans JSON qui mentionne un quota, l'authentification ou le
réseau), l'appel est rejoué sur `AUDIT_FALLBACK_MODEL` (`ollama/qwen3.5:4b` par défaut) et le repli est journalisé.

## Alternatives écartées
- **Un seul moteur cloud** : meilleure qualité, mais point de défaillance unique le jour J.
- **Appels HTTP directs aux API** : demandent des clés d'API facturées ; les CLI réutilisent les abonnements existants
  et fournissent déjà les outils de lecture de fichiers.
- **Déclencher le repli sur le mot « rate limit »** : un audit de sécurité en parle légitimement ; le repli n'a lieu
  que si la réponse ne contient pas de JSON exploitable.

## Conséquences
- L'audit va toujours au bout, éventuellement avec une qualité moindre, signalée dans les logs.
- Les CLI sont lancées sans entrée standard (`stdin=DEVNULL`) : Codex attendait sinon une saisie et dépassait le délai.
- Le benchmark utilise les mêmes moteurs, sans repli, pour mesurer chaque moteur honnêtement.
