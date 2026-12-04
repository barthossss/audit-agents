# Traitement des 41 constats de l’auto-audit

Les numéros ci-dessous suivent l’ordre des entrées dans le [JSON historique](findings.json). Le rapport décrit le commit audité. Cette page suit les corrections ultérieures.

| Constats | Conclusion et action |
|---|---|
| 1, 4, 8, 9 | Contraste des bordures renforcé, lien d’évitement et sélecteur de dépôt constitué de boutons à état pressé. Le bouton actif conserve le focus. |
| 2, 3 | Ces motifs figuraient dans les données du rapport embarquées dans la page. Les chevrons des données sont désormais encodés en JSON avant insertion dans le script. |
| 5–7 | Les contrôles étaient déjà imbriqués dans des labels. Chaque label désigne aussi son contrôle par son identifiant. |
| 10, 11, 26 | Le pré-scan a lu les descriptions des constats embarqués dans le dashboard comme du code. Ces descriptions ne sont ni exécutées ni utilisées pour ouvrir une connexion. |
| 12–16, 32–36 | Données des tests du détecteur et du masquage. Les exemples positifs et négatifs restent nécessaires aux assertions. |
| 17, 18 | Chaque lot est copié dans un répertoire neuf sous des noms de texte attribués par l’auditeur. Les agents reçoivent la correspondance avec les chemins originaux. Seuls la configuration et les skills fournis par l’auditeur y sont installés. OpenCode utilise une liste de lectures autorisées et Claude une liste explicite d’outils. |
| 19–21 | Les correspondances sont les définitions de règles et leurs messages dans le pré-scan. |
| 22–25, 27–30 | Le rendu HTML est centralisé dans le modèle du dashboard. Les champs variables de sévérité, ligne et historique sont échappés ou convertis en nombres. Les données JSON embarquées encodent les chevrons. |
| 31 | Le marqueur de dédoublonnage des issues utilise SHA-256. Les anciennes issues restent identifiables par leur préfixe et leurs métadonnées. |
| 37–39 | Lecture limitée à 4 Kio pour reconnaître le texte, index des fins de ligne partagé entre les recherches d’un même fichier et une seule résolution du remote par chargement du dashboard. |
| 40 | Une requête GraphQL paginée récupère les noms et identifiants des collaborateurs. Le fichier est remplacé après succès. |
| 41 | Le répertoire de chaque pré-scan de test est supprimé à la sortie du contexte, y compris en cas d’exception. |

Le [pré-scan après correction](controle-statique.json) du commit `b241db2` relève 24 signaux sur les fichiers suivis, hors dossiers benchmark et results, avec OSV hors ligne. Ce total inclut les exemples de tests et les motifs des détecteurs.
