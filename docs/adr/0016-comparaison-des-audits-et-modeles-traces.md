# ADR 0016 : Comparer chaque audit au précédent et tracer le modèle exact

- **Statut** : acceptée, complète l'[ADR 0012](0012-tableau-de-bord-statique-et-historique.md)
- **Date** : 2026-12-04

## Contexte
Un dépôt est audité plusieurs fois : après des correctifs, ou avec un autre moteur. Le nombre total de constats ne
dit pas si un problème est **nouveau**, s'il a **disparu** ou s'il a seulement été **reformulé**. Deux passages sur
le même code donnent aussi des listes différentes (variabilité des LLM). Enfin, `--model codex` ou `--model claude`
ne disent pas quel modèle a répondu : le défaut de chaque CLI change avec sa configuration et ses versions.

## Décision
1. **Comparaison automatique** (`auditor/compare.py`), écrite à la fin de `AUDIT.md` et résumée dans
   `findings.json` et `history.jsonl`. Chaque constat précédent est apparié à au plus un constat actuel : même axe et
   même fichier, puis même règle du pré-scan, ou titre proche (mots communs) et ligne voisine.
2. **Le commit audité est enregistré.** Le classement des écarts en dépend :
   - code identique : un constat nouveau est une *nouvelle découverte*, un absent est *non retrouvé* (oubli du modèle
     ou faux positif écarté) ; **aucune régression n'est possible** ;
   - code modifié : un constat nouveau dans un fichier modifié est une *régression possible*, un constat disparu d'un
     fichier modifié est *probablement corrigé* ;
   - commit précédent inconnu (anciens rapports) : il est déduit des dates si le commit actuel est antérieur au
     précédent audit, sinon la comparaison le signale comme indéterminé.
3. **Le modèle exact est tracé** : `codex/gpt-6.2-astra`, `claude/claude-opus-5-5`, lus dans l'en-tête de session de
   Codex et dans `modelUsage` de la sortie JSON de Claude Code.
   Si des appels ont été rejoués sur le modèle de repli (quota atteint), le rapport l'écrit avec leur nombre :
   `codex/gpt-6.2-astra (repli sur ollama/qwen3.5:4b pour 9 appel(s))`. Le cas s'est produit le 4 décembre : le
   quota Codex épuisé en cours d'auto-audit avait fait traiter le Green IT par le modèle local, sans que l'en-tête
   du rapport le dise.

## Alternatives écartées
- **Comparer des empreintes exactes** (fichier, ligne, titre) : une reformulation ou un décalage d'une ligne aurait
  compté comme une disparition et une découverte.
- **Faire comparer par un LLM** : plus juste sur les reformulations, mais non reproductible et coûteux, alors que la
  comparaison doit être fiable pour juger une régression.

## Conséquences
- Le rapport distingue ce qui relève du code (régression, correction) de ce qui relève du moteur (découverte,
  oubli). La section indique la règle de rapprochement : une reformulation importante peut apparaître des deux côtés.
- L'historique permet de comparer les moteurs sur un même code (Sol et Astra pour Codex, ou Codex et Claude).
