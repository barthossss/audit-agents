---
name: contraste-wcag
description: Calcule le ratio de contraste WCAG 2.2 entre deux couleurs (hex, rgb(), noms CSS) et dit si les seuils sont atteints (4,5:1 texte normal, 3:1 gros texte, 3:1 composants et indicateurs de focus). À utiliser pour vérifier un contraste de texte, de bouton, de bordure ou de focus pendant un audit d'accessibilité, au lieu de l'estimer à l'œil.
---

# Contraste WCAG

Ne jamais estimer un contraste : le calculer.

```bash
python3 .claude/skills/contraste-wcag/scripts/contraste.py "#777777" "#ffffff"
python3 .claude/skills/contraste-wcag/scripts/contraste.py "rgb(242,169,0)" white --focus
```

- 1er argument : couleur du texte (ou de l'indicateur de focus, de la bordure du composant).
- 2e argument : couleur du fond **effectif** (résous `var(--x)`, l'héritage et le fond du parent).
- `--focus` : applique le seuil 3:1 des composants d'interface / indicateurs de focus (WCAG 1.4.11, 2.4.13 ; RGAA 3.3).
- Sortie : le ratio et le verdict pour chaque seuil. Code retour 1 si le seuil principal n'est pas atteint.

Seuils (WCAG 1.4.3 / RGAA 3.2) : texte normal 4,5:1 ; gros texte (≥ 24 px, ou ≥ 18,66 px en gras) 3:1.
Une couleur avec transparence (rgba, #RRGGBBAA) doit d'abord être composée sur son fond : le script le fait si on lui passe l'alpha.
