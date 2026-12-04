# Faux positifs fréquents : à vérifier AVANT de signaler

| On croit voir… | Mais ce n'est PAS un problème si… |
|---|---|
| `<img>` sans `alt` | l'image a `aria-label`, `aria-labelledby`, `role="presentation"` ou `aria-hidden="true"` ; ou c'est un `<svg>` inline avec `<title>` |
| `alt=""` | l'image est **décorative** (séparateur, fond, icône doublée d'un texte) : c'est la bonne pratique |
| Page sans `lang` ou sans `<title>` | ils sont dans un partial / layout inclus (`include('partials/entete')`, `extends`) |
| Pas de `<h1>` dans un template | le `<h1>` est dans le layout ou le template est un fragment inclus ailleurs |
| Champ sans `<label>` | il a `aria-label` / `aria-labelledby`, ou il est englobé par `<label>…<input></label>`, ou `type="hidden"`/`submit`/`button` |
| Bouton sans texte | il a `aria-label`, ou un texte masqué visuellement (`.sr-only`, `.visually-hidden`) |
| `outline: none` | un style `:focus-visible` ou `:focus` de remplacement existe (outline, box-shadow, border) |
| Lien d'évitement en `left: -9999px` | il réapparaît au `:focus` : c'est la technique standard |
| `.sr-only` / `clip: rect(0 0 0 0)` | c'est du texte réservé aux lecteurs d'écran : bonne pratique |
| `target="_blank"` | un texte (même masqué) signale « nouvelle fenêtre » |
| `<div>` cliquable | l'écouteur est sur un `<button>` / `<a href>` natif créé en JS (`createElement("button")`) |
| `innerHTML = ""` | vider un conteneur n'est pas un problème d'accessibilité |
| Contraste « faible » | tu n'as pas résolu la vraie couleur (variable CSS, héritage, fond parent) : calcule avant d'affirmer |
| `tabindex="-1"` | il sert à rendre focalisable par script (cible d'un lien d'évitement, modale) : légitime |
| `<table>` sans `<caption>` visible | la `<caption>` existe avec une classe `.sr-only` |
