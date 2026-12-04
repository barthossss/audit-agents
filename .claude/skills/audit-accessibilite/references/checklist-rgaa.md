# Checklist RGAA 4.1 condensée (vérifiable dans le code)

Numéros = critères RGAA. Chaque ligne : ce qu'il faut chercher → ce qui est non conforme.

## 1. Images
- 1.1 `<img>`, `<input type="image">`, `<area>`, `<svg role="img">`, `<canvas>`, `role="img"` → **sans alternative** (`alt`, `aria-label`, `aria-labelledby`, `<title>` dans le SVG inline).
- 1.2 Image décorative → doit avoir `alt=""` (ou `aria-hidden="true"` / `role="presentation"`), sans `title`.
- 1.3 Image porteuse d'information → `alt` vide ou non pertinent (« image », nom de fichier, « logo » seul).
- 1.3 Image seule dans un lien ou un bouton → l'`alt` doit décrire la **destination / l'action**.
- 1.6 Image complexe (plan, graphique, schéma) → description détaillée attendue à proximité ou via `aria-describedby`.
- 1.8 Image texte (texte dans un PNG/JPG) → remplacer par du texte stylé.

## 3. Couleurs
- 3.1 Information donnée **uniquement** par la couleur (champ en erreur en rouge sans texte, légende par couleur).
- 3.2 Contraste texte/fond < 4,5:1 (< 3:1 pour gros texte). Résoudre les variables CSS (`var(--x)`) et l'héritage.
- 3.3 Contraste des composants d'interface et des indicateurs de focus < 3:1 avec leur fond adjacent.

## 4. Multimédia
- 4.1 / 4.3 Vidéo sans transcription ni sous-titres (`<track kind="captions">` absent).
- 4.10 Média en lecture automatique (`autoplay`) sans moyen de l'arrêter.
- 4.11 Lecteur média non contrôlable au clavier.

## 5. Tableaux
- 5.4 Tableau de données sans `<caption>` (ou titre associé).
- 5.6 / 5.7 En-têtes non déclarés (`<th>` sans `scope`, ou cellules d'en-tête en `<td>`).
- 5.8 Tableau de mise en forme utilisant `<th>`, `<caption>`, `summary`.

## 6. Liens
- 6.1 Lien non explicite hors contexte (« cliquez ici », « en savoir plus », « lire la suite » sans complément accessible).
- 6.2 Lien sans intitulé (lien vide, lien-image sans `alt`, lien-icône sans `aria-label`).
- Lien ouvrant une nouvelle fenêtre (`target="_blank"`) sans avertissement (bonne pratique, mineur).

## 7. Scripts
- 7.1 Composant interactif non natif (`div`/`span` avec `onclick`, `@click`, `addEventListener('click')`) sans `role`, sans `tabindex="0"`, sans gestion `Enter`/`Espace`.
- 7.1 Bouton sans nom accessible (icône seule, `<button></button>`).
- 7.3 Fonction utilisable uniquement à la souris (`onmouseover`, `hover`, drag & drop sans alternative).
- 7.5 Message de statut dynamique (résultat, erreur, chargement) sans `role="status"`, `aria-live` ou `role="alert"`.

## 8. Éléments obligatoires
- 8.1 / 8.2 Doctype absent, HTML invalide gênant (balises mal imbriquées, `id` dupliqués référencés par `for` / `aria-*`).
- 8.3 / 8.4 `<html>` sans `lang`, ou `lang` incorrect.
- 8.5 / 8.6 Page sans `<title>`, ou `<title>` non pertinent / identique sur toutes les pages.
- 8.7 Changement de langue dans le contenu non indiqué (`lang` sur l'élément).
- 8.9 Balises utilisées uniquement pour la présentation (`<br>` répétés, `<b>`/`<i>` pour structurer).

## 9. Structuration
- 9.1 Pas de `<h1>`, ou hiérarchie qui saute un niveau (h1 → h3), ou titres simulés (`<div class="title">`).
- 9.2 Structure de page absente : pas de `<main>`, `<header>`, `<nav>`, `<footer>` (ou rôles équivalents).
- 9.3 Liste visuelle non balisée en `<ul>`/`<ol>`/`<dl>`.

## 10. Présentation
- 10.4 Texte non agrandissable : tailles en `px` figées avec `maximum-scale=1` / `user-scalable=no` dans le viewport.
- 10.7 Focus non visible : `outline: none` / `outline: 0` sans style `:focus` / `:focus-visible` de remplacement.
- 10.11 Contenu qui nécessite un défilement horizontal à 320 px (largeurs fixes larges).
- 10.12 Espacements du texte bloqués (`!important` sur `line-height`, `letter-spacing`).
- 10.14 Contenu visible seulement au survol, non accessible au clavier.

## 11. Formulaires
- 11.1 Champ (`input`, `select`, `textarea`) sans étiquette : pas de `<label for>` correspondant à un `id`, pas d'`aria-label` / `aria-labelledby`. **Le `placeholder` n'est pas une étiquette.**
- 11.2 Étiquette non pertinente (« champ 1 », vide).
- 11.5 / 11.6 Groupe de champs liés (boutons radio, adresse) sans `<fieldset>` + `<legend>`.
- 11.10 Champ obligatoire ou format attendu non indiqué (`required` sans mention visible, erreur sans message texte).
- 11.10 Message d'erreur non associé au champ (`aria-describedby`, `aria-invalid`).
- 11.13 Finalité du champ non indiquée pour les données personnelles (`autocomplete="email"`, `name`, `tel`…).

## 12. Navigation
- 12.6 / 12.7 Pas de lien d'évitement vers le contenu principal ni de zones de régions.
- 12.8 Ordre de tabulation incohérent (`tabindex` positif).
- 12.9 Piège au clavier (modale sans gestion du focus ni fermeture `Échap`).
- 12.11 Contenu additionnel (menu déroulant, modale) inaccessible au clavier.

## 13. Consultation
- 13.1 Limite de temps ou rafraîchissement automatique (`<meta http-equiv="refresh">`, redirection temporisée) non contrôlable.
- 13.8 Contenu en mouvement ou clignotant sans moyen de l'arrêter ; animations ignorant `prefers-reduced-motion`.
