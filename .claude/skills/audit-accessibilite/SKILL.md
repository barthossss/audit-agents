---
name: audit-accessibilite
description: Audit d'accessibilité d'un dépôt web selon le RGAA 4.1 et les WCAG 2.2 (HTML, templates EJS/JSX/Vue/PHP, CSS, JS du DOM). À utiliser pour auditer l'accessibilité d'un site ou d'une application, relire un template, vérifier des images, formulaires, titres, contrastes, navigation clavier, ARIA ou médias, et produire des constats avec critère, sévérité, fichier:ligne et correction.
---

# Audit d'accessibilité (RGAA 4.1 / WCAG 2.2)

Objectif : des constats **vrais, localisés et actionnables**. Un faux positif coûte plus cher qu'un oubli.

## Méthode

1. **Inventaire** : liste les pages (`*.html`), templates (`*.ejs`, `*.jsx`, `*.tsx`, `*.vue`, `*.svelte`, `*.php`, `*.twig`…), partials/layouts, feuilles de style et scripts qui manipulent le DOM.
2. **Reconstitue chaque page** : un template inclut souvent un en-tête et un pied (`include`, `<%- include(...) %>`, layouts). Le `<html lang>`, le `<title>` ou un lien d'évitement peuvent être dans un partial : vérifie-le avant de signaler leur absence.
3. **Passe la checklist** de [references/checklist-rgaa.md](references/checklist-rgaa.md), thème par thème, fichier par fichier. Chaque règle est courte et vérifiable : applique-la littéralement.
4. **Contrastes** : pour chaque couple couleur de texte / couleur de fond (variables CSS résolues), calcule le ratio. Seuils : 4,5:1 texte normal, 3:1 gros texte (≥ 24 px, ou ≥ 18,66 px gras), 3:1 composants d'interface et indicateur de focus. Si tu peux exécuter du code : `python3 .claude/skills/contraste-wcag/scripts/contraste.py "#777" "#fff"`.
5. **Élimine les faux positifs** avec [references/faux-positifs.md](references/faux-positifs.md) avant d'écrire le moindre constat.
6. **Rédige** les constats au format ci-dessous.

## Sévérité

- **critique** : bloque l'accès à un contenu ou à une fonction (formulaire impossible à soumettre au clavier, image porteuse d'information sans alternative, piège au clavier, CAPTCHA sans alternative).
- **majeur** : gêne forte pour un groupe d'utilisateurs (contraste insuffisant, champ sans étiquette, focus invisible, bouton sans nom accessible, langue absente).
- **mineur** : gêne faible ou bonne pratique (hiérarchie de titres, `title` peu explicite, lien ouvrant une nouvelle fenêtre sans avertissement).

## Format de sortie

Un tableau JSON, un objet par problème **observé dans le code** :

```json
[{"file": "views/index.ejs", "line": 12, "severity": "majeur",
  "title": "Champ « email » sans étiquette (RGAA 11.1)",
  "fix": "Ajouter <label for=\"email\">Adresse e-mail</label> (le placeholder ne suffit pas)"}]
```

- Cite le critère RGAA entre parenthèses dans `title` quand il est clair.
- `line` = la ligne de l'élément fautif. Un problème répété dans un même fichier : un constat par occurrence significative, ou un seul constat qui liste les lignes.
- `fix` = la correction concrète (code ou attribut à ajouter), pas un conseil générique.
- Aucun problème trouvé sur un fichier bien fait : n'invente rien.
