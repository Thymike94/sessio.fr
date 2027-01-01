# Publier dans le carnet de Sessio

Les pages HTML sont livrées toutes prêtes. Aucun service de rendu Markdown, compte ou script de mesure n’est nécessaire pour lire un article. Les contrôles et la génération se font en local avec Python 3.10+ et Pandoc.

## Préparer un article

1. Choisir une question précise, un exemple reproductible et la réponse utile dès l’introduction. Vérifier les intitulés dans l’app et signaler les prérequis MAX. Distinguer une anecdote vécue d’un exemple fictif.
2. Ajouter un fichier Markdown UTF-8 dans `blog/articles/`. Conserver définitivement son nom sans extension comme identifiant d’URL. Utiliser un unique titre de niveau 1, puis des titres de niveau 2 pour le sommaire. Lier les guides pertinents avec leurs adresses absolues depuis la racine.
3. Insérer la fiche dans `blog/articles/manifest.json` à la position voulue. Reprendre le titre à l’identique. Écrire un extrait spécifique à la page. Pour le journal, suivre le format `Chapitre 14 — Titre` et le nom de fichier `chapitre-14-titre.md`. Classer les chapitres du plus récent au plus ancien. Les dates suivent le format AAAA-MM-JJ. Pour une révision, conserver la date de parution et mettre à jour uniquement `updated` de la page concernée.
4. Choisir une capture pertinente parmi les entrées de `IMAGES` dans le générateur. Un titre plus court pour les moteurs de recherche peut être défini dans `TITLES`. Vérifier les titres de la navigation du journal et les liens suggérés entre guides.
5. Depuis la racine du dépôt, régénérer et contrôler les pages.

```sh
python3 scripts/publish_blog.py
python3 tests/editorial.py
python3 tests/assetlinks.py
```

Enregistrer ensemble les sources et les pages générées. L’ancien lien `article.html?slug=...` est résolu uniquement à partir du manifeste. Une page de secours propose la liste des chapitres même si JavaScript est désactivé.

## Continuité

Privilégier les questions que les lecteurs posent réellement. Une suite logique au guide sur les charges serait un exemple de séance modifiée quand deux machines sont occupées. Pour le journal, attendre les premiers retours de la V2 avant d’écrire le chapitre 14.

Une fois la version en ligne, contrôler les liens vers l’application, les conditions MAX et les pages de confidentialité depuis les stores. Dans Search Console, soumettre `https://sessio.fr/sitemap.xml` et inspecter quelques pages représentatives. Comparer ensuite les requêtes, impressions et clics par page sur des périodes de même durée. En cas de chevauchement, enrichir le guide existant en premier. Les téléchargements et achats se vérifient dans chaque console de distribution.
