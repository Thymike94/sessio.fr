# Chapitre 07 — Les galères techniques qui font grandir le projet

Il y a un mot dont je commence à me méfier en travaillant sur Sessio. C’est « presque ».

J’ai presque fini la connexion. Le paiement est presque bon. Pour l’iPhone, on y est presque.

Selon ce qu’il y a derrière, ça peut vouloir dire qu’il reste à déplacer un bouton ou à comprendre comment trois services différents sont censés se parler.

## Je pars d’un problème de connexion

Imagine que tu ouvres Sessio dans ton navigateur, que tu choisisses ton compte Google et qu’une fois revenu sur l’appli, tu te retrouves encore devant l’écran de connexion.

De ton côté, c’est vite vu. Tu voulais te connecter, tu es toujours dehors.

Du mien, il y a déjà plusieurs endroits à regarder. Est-ce que tu es parti de sessio.fr ou de la version web sur app.sessio.fr ? Est-ce que Firebase reconnaît le domaine ? Est-ce que Google te renvoie à la bonne adresse ? Et une fois revenu, est-ce que l’appli a bien récupéré ta session ?

À force de travailler sur les domaines et les redirections, je comprends mieux l’intérêt de savoir exactement à quelle étape ça s’arrête.

Avec Firebase, il faut aussi distinguer deux choses qui, sur le téléphone, peuvent donner le même écran vide. Est-ce que le compte a le droit de lire ses séances ? Et est-ce que la base de données sait les retrouver dans l’ordre demandé ? Selon le cas, je vais regarder les règles d’accès ou les index qui servent à classer les résultats.

## Le paiement qui a l’air de marcher

Autre exemple. Le formulaire de paiement s’ouvre, tu valides et tu reviens sur Sessio. Tout a l’air impeccable.

Maintenant, ferme l’appli et reconnecte-toi. Est-ce que tu as toujours accès à Pro ?

Pour Stripe, il y a notamment un message que le service de paiement envoie directement au serveur. Ça s’appelle un webhook. Il permet de recevoir des informations sur la transaction indépendamment de la page que tu as sous les yeux.

Avec les produits de test, les comptes de test et les différentes configurations de Google Play et de Stripe, j’ai intérêt à savoir dans quel environnement je suis en train de faire ma vérification. Pour le coup, je préfère avoir un doute pendant les essais qu’au moment où quelqu’un sort sa carte.

## Et là, il y a Apple

J’ai pu générer le fichier de l’application iOS, l’IPA. J’étais content d’en être arrivé là.

Il reste le compte développeur, les certificats, les informations dans App Store Connect et l’envoi à Apple avec les bons outils, dont Transporter. Tant que je n’ai pas été au bout de ce parcours, je garde le mot « presque ».

## Le renseignement qui m’aide le plus

Sur le souci du chrono de récupération, le détail décisif du retour, c’était ce que la personne faisait **pendant que le chrono tournait**. Elle passait sur autre chose sur son téléphone.

Si tu tombes sur un souci dans Sessio, indique-moi l’appareil, ce que tu faisais juste avant et ce que tu as retrouvé en revenant. Un exemple avec des données fictives me va très bien.

Ça peut paraître anodin de préciser qu’on a changé de musique. Pour reproduire un bug, ça peut faire toute la différence.

**Tymike94**
