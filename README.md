# Site public de Sessio

Site statique en français. Pour le tester en local, exécuter `python3 -m http.server 8000` à la racine du dépôt puis ouvrir [la page d’accueil](http://127.0.0.1:8000/). Le blog charge ses chapitres Markdown en JavaScript.

## Liens publics

| Destination | Adresse à utiliser une fois le site publié |
| --- | --- |
| Site | https://sessio.fr/ |
| Ouverture mobile et boutiques | https://sessio.fr/app/ |
| Assistance | https://sessio.fr/contact/ |
| Politique de confidentialité | https://sessio.fr/confidentialite/ |
| Demande de suppression sans réinstallation | https://sessio.fr/suppression-compte/ |

Les consoles des boutiques gèrent leurs propres liens, déclarations de confidentialité et tarifs. Une modification de ce dépôt ne change pas ces paramètres. Vérifier la réception des demandes à l’adresse d’assistance et les modalités de conservation avant mise en ligne.

## Liens de campagne

Un lien tel que `https://sessio.fr/?utm_source=instagram&utm_medium=social&utm_campaign=demo` transmet les trois codes aux liens d’ouverture de l’app sur la même page. Utiliser uniquement des codes de campagne publics et communs à tous les destinataires. Ne jamais y inclure de coordonnées ou d’identifiants personnels.

Les paramètres ne sont ni stockés par le script du site, ni ajoutés aux adresses des boutiques. L’application déjà installée peut traiter un lien universel. Le passage par une boutique puis une nouvelle installation ne garantit aucune attribution. Les événements de clic de la page d’accueil restent locaux au navigateur en l’absence de collecteur.

## Repli des liens mobiles

Si l’application ne s’ouvre pas, les chemins `/app/programs/`, `/app/performance/`, `/app/history/`, `/app/pro/`, `/app/trial/` et `/app/goal/` proposent les boutiques. Le site ne tente pas de relancer automatiquement l’application. Le lien « Ouvrir Sessio » rejoint `/app/` avec les seuls trois codes de campagne valides.

L’adresse initiale parvient à l’hébergeur. Ne pas y inclure de secret. Sur les pages de repli, le navigateur ne transmet pas de référent et le script retire les autres paramètres et le fragment de la barre d’adresse. Pour afficher un objectif, rouvrir le lien d’origine une fois connecté dans l’application.

Pour contrôler ces pages localement avec Python, Playwright et Chromium installés, exécuter `python3 tests/app_links.py`. La variable facultative `CHROMIUM_EXECUTABLE` permet d’utiliser un Chromium existant. Les clics externes sont interceptés. Pour le contrôle manuel, ouvrir `/app/goal/?id=demo&utm_source=sessio&utm_medium=social&utm_campaign=demo` avec le serveur local. Vérifier la disparition de `id`, la conservation des trois codes vers `/app/` et leur absence sur les liens des boutiques.

## Vérification Android

Dans Play Console, la vérification du 31 décembre 2026 pour `https://sessio.fr/app` demande une empreinte publique supplémentaire commençant par `76:BE:D1`. Les deux empreintes déjà présentes sont conservées pour les versions antérieures. Confirmer quelles versions les utilisent avant tout retrait. Le test local vérifie le contenu de la branche avec `python3 tests/assetlinks.py`.

Après publication, contrôler que `https://sessio.fr/.well-known/assetlinks.json` répond directement en HTTPS avec un statut 200, le type JSON et les trois empreintes. Dans les détails de sessio.fr sous Liens profonds, demander un nouveau contrôle. Tester un lien depuis un message sur un appareil où Sessio vient de Google Play, puis sur un navigateur sans l’application. Une page de repli réussie ne valide pas l’ouverture native.
