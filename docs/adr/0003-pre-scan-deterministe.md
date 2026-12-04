# ADR 0003 : Un pré-scan déterministe avant les agents

- **Statut** : acceptée, complétée par l'[ADR 0014](0014-vulnerabilites-via-osv.md)
- **Date** : 2026-12-04

## Contexte
Une partie des problèmes recherchés sont des motifs exacts : clé AWS, `.env` commité, `outline: none`, image de 3 Mo,
dépendance listée dans une CVE connue. Un LLM peut les rater, se tromper de ligne ou ne pas pouvoir les voir du tout
(taille d'un fichier binaire). Le sujet recommande des règles courtes et vérifiables.

## Décision
`auditor/static_checks.py` applique une quarantaine de règles par expressions régulières et calculs (ratio de contraste
WCAG, taille des médias, table de CVE) en moins d'une seconde. Ses constats :
1. figurent directement dans le rapport, avec la ligne exacte ;
2. sont transmis aux agents comme indices, pour qu'ils se concentrent sur ce qu'une règle ne voit pas (logique métier,
   flux de données, contexte) ;
3. ne passent pas par l'agent vérificateur (ADR 0005), puisqu'ils sont exacts par construction.

## Alternatives écartées
- **Tout confier au LLM** : `qwen3.5:4b` seul trouve 86 % du benchmark ; le pré-scan seul en trouve 29 sur 30 ; le
  seul raté (boucle imbriquée quadratique) demande du raisonnement, d'où les agents.
- **Outils externes (Semgrep, axe-core, Lighthouse)** : plus complets, mais dépendances lourdes (navigateur, Node) et
  installation risquée le jour J (ADR 0008).

## Conséquences
- `--static-only` donne un rapport sans aucun LLM : mode de secours garanti.
- Les règles produisent des faux positifs sur du code inhabituel : elles ont été resserrées sur les cas observés (par
  exemple `innerHTML` avec une chaîne constante n'est plus signalé).
- La table de CVE est statique : elle doit être tenue à jour (voir la feuille de route).
