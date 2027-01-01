# Chapitre 03 — Apprendre à construire en construisant

Choisir une image pour la couverture d’un programme. Dans ma tête, ce genre de truc tient sur une ligne.

Sur le téléphone, tu touches la couverture, tu choisis une image et tu la vois apparaître. Bon. Maintenant ferme l’appli et retourne sur ton programme depuis un navigateur.

Là, on va savoir ce qu’on a vraiment construit.

## Le téléphone sait où est la photo

Si mon téléphone connaît l’emplacement d’une image, il peut très bien me l’afficher. Ça donne tout de suite l’impression que le boulot est fait.

Sauf que le navigateur ouvert sur mon ordinateur n’a aucune idée de ce qu’il y a dans la galerie de mon téléphone. Il faut récupérer le contenu de l’image, l’envoyer au bon endroit, préciser son format, puis enregistrer de quoi la retrouver avec le programme.

Sur le web, on récupère directement les données du fichier choisi. Sur mobile, on peut se retrouver à manipuler le chemin d’un fichier local. Pour quelqu’un qui veut juste reconnaître son programme en ouvrant sa bibliothèque, cette différence n’a aucun intérêt. Pour moi, il a bien fallu que je la comprenne.

## Pourquoi Flutter et Firebase

Je suis parti sur Flutter pour travailler sur Android, iOS et le web avec une bonne partie du code en commun. Firebase me donnait de quoi gérer les comptes, les données, les fichiers, les fonctions côté serveur, l’hébergement et les notifications.

Quand tu te lances dans un projet indépendant, c’est assez génial de pouvoir arriver rapidement à un écran que tu peux toucher sur ton téléphone.

C’est aussi assez trompeur. Une fois que la photo s’affiche, j’ai encore tout un tas de questions.

- Qu’est-ce que je retrouve si je quitte l’écran avant la fin de l’envoi ?
- Si je change de couverture, est-ce que l’ancienne revient au prochain démarrage ?
- Et si je change de compte sur le même appareil, quelle image est-ce que je vois ?

Je commence à comprendre pourquoi une petite modification peut prendre autant de temps.

## Le truc que j’appréhende le plus

Refaire un écran dont je me sers déjà.

Sur le tableau de bord, je peux déplacer un bouton en quelques instants et trouver le résultat beaucoup plus propre. Puis je me rends compte que je dois vérifier tous les chemins qui arrivaient jusque-là. D’où je venais, ce que j’avais déjà commencé, où je retombe en revenant en arrière.

Sur l’écran de séance, j’ai encore moins envie de jouer avec ça. Tu peux être au beau milieu de tes séries quand tu découvres ce que j’ai oublié.

**Mon deuxième passage sur un écran m’en apprend souvent plus que le premier.** La première fois, je sais exactement ce que je viens de modifier et où regarder. La deuxième, j’essaie de retrouver mes affaires. Ça change complètement ma façon de tester.

**Tymike94**
