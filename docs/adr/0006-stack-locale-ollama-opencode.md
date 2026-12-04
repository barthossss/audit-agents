# ADR 0006 : Stack locale Ollama + OpenCode, modèle choisi par benchmark

- **Statut** : acceptée
- **Date** : 2026-12-04

## Contexte
Le guide du hackathon propose Ollama et le harness OpenCode. Le poste de développement a une RTX 3060 6 Go et 16 Go de
RAM, et a subi une coupure sur batterie sous forte charge GPU. Le choix du modèle local devait être mesuré, pas supposé.

## Décision
- Ollama en service utilisateur : contexte 64k, cache KV `q8_0`, flash attention, un seul modèle chargé, `KEEP_ALIVE=10m`.
- Modèle par défaut et de secours : **`qwen3.5:4b`** (86 % de rappel, 2,1 min). `ornith:9b` (98 %, 8,3 min) est
  disponible avec `--model` quand le temps le permet.
- Un benchmark reproductible (`benchmark/`) : un dépôt piégé de 30 problèmes et une vérité terrain séparée.

## Alternatives écartées
- **Modèle « non censuré »** (`qwen3.5-rana:9b`) : 78 % de rappel, et aucun modèle standard n'a refusé d'auditer la
  sécurité ; pas d'intérêt.
- **`mimo-v2.6:9b`** : 54 %, délais dépassés sur l'axe accessibilité.
- **Modèles plus gros** : ne tiennent pas dans 6 Go de VRAM avec 64k de contexte.

## Conséquences
- L'outil fonctionne hors ligne et gratuitement, avec une qualité moindre sur la logique métier.
- Sur batterie, l'audit avertit et les outils basculent sur le modèle 4b ; l'audit empêche la mise en veille.
