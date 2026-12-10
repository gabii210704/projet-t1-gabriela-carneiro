# Le web-documentaire (partie à ajouter au dossier Figma, après « 12. Le design d'espace »)

Numérotation : la partie continue celle des recherches (13, 14, 15) ; « Sources » devient « 16. Sources ».

---

# Le web-documentaire

## 13. Pourquoi ce sujet ?

J'ai choisi de m'intéresser aux violences faites aux femmes pour des raisons à la fois personnelles et professionnelles. Ce sujet me touche particulièrement, car je suis une jeune femme, et il soulève des questions qui méritent d'être davantage mises en lumière.

Au départ, je voulais parler du 8 mars, la Journée internationale des droits des femmes. En avançant dans mes recherches, je me suis rendu compte que derrière cette journée se cachaient de nombreuses violences, souvent invisibles ou banalisées, que l'on finit parfois par considérer comme « normales ».

C'est de là qu'est né le titre de mon projet : **Pas si Normal…** Mon objectif est de montrer que ces violences ne sont jamais normales, et de donner aux visiteurs les clés pour les reconnaître, en parler et agir.

## 14. Pourquoi une chambre ?

J'ai choisi de représenter ce sujet à travers une chambre, en référence à **Virginia Woolf** et à son essai ***Une chambre à soi*** (1929), qui défend le droit des femmes à avoir un espace personnel et indépendant.

J'ai aussi voulu créer une chambre en pensant à ma cible, les jeunes, plutôt lycéens, afin qu'ils puissent mieux se plonger dans l'histoire : c'est un lieu intime et familier, dans lequel ils passent beaucoup de temps.

Mais la chambre est aussi un espace privé où peuvent se cacher des violences souvent invisibles et banalisées.

Dans mon web-documentaire, chaque objet de la chambre (une affiche, un livre, un téléphone, une tablette…) devient un élément de mes recherches. Le visiteur les découvre un par un, comme s'il explorait la chambre d'une jeune fille qui commence à s'intéresser au féminisme.

## 15. La conception

### 15.1. Ma première idée

*[croquis 1]*

Ma première idée était de présenter mes recherches sous forme d'objets en volume, comme des boîtes, reliés entre eux par des flèches pour former un parcours. Chaque boîte contenait un support : une vidéo, un texte, une image, un ordinateur ou une affiche.

Cette idée posait déjà les bases du projet : un parcours guidé, où l'on découvre les éléments les uns après les autres. Mais ces objets restaient isolés et il manquait un univers dans lequel le visiteur puisse se projeter.

### 15.2. Ma deuxième idée : la chambre

*[croquis 2 et 3]*

J'ai donc réuni ces objets dans un lieu : une chambre. J'ai d'abord dessiné plusieurs plans pour organiser l'espace (le bureau, le lit, les rangements), puis une vue en 3D isométrique de la pièce, avec deux murs, pour voir la chambre en entier d'un seul regard.

J'ai aussi travaillé les détails qui racontent la personne qui vit là : le lit avec ses coussins, les affiches, les objets posés sur le bureau. Ces croquis ont servi de base à la chambre du site : une vue d'ensemble, un rideau qui cache le coin nuit, et des objets à découvrir un par un.

### 15.3. Du croquis au site : l'intelligence artificielle comme outil

Pour réaliser le site, j'ai utilisé l'intelligence artificielle **Claude** (Anthropic), dans sa version **Claude Code**, qui peut écrire du code et lancer des logiciels directement sur mon ordinateur. Je lui ai décrit ce que je voulais, étape par étape, et j'ai vérifié et corrigé le résultat à chaque fois.

Voici comment le site a été construit :

- **La chambre en 3D :** je suis partie d'un modèle 3D de chambre. Claude a piloté le logiciel **Blender** grâce à des scripts en Python : il a redressé la pièce, ajouté le lit derrière le rideau, découpé le rideau pour qu'il puisse s'ouvrir, créé de nouveaux objets (livres, vêtements, coussins…) et changé les couleurs selon ma direction artistique. La chambre est ensuite exportée dans un format lisible sur le web.
- **Le site :** il est codé en **HTML, CSS et JavaScript**, avec la bibliothèque **three.js**, qui permet d'afficher de la 3D dans un navigateur. C'est elle qui gère les lumières du soir, l'ouverture du rideau, la promenade dans la pièce, les gros plans sur les objets et les paillettes qui indiquent où cliquer.
- **Les contenus :** les textes sont construits à partir de mes sources (affiches, livres, rapports, vidéos, statistiques), et les vidéos se lisent directement dans le site, sur l'écran de l'ordinateur ou de la tablette.
- **Les vérifications :** après chaque modification, Claude prenait des captures d'écran automatiques du site pour contrôler le résultat avant de me le montrer.
- **La mise en ligne :** le projet est enregistré sur **GitHub** et publié automatiquement avec **Vercel**.

Mon rôle a été celui d'une directrice artistique : choisir le sujet, les sources et les textes, imaginer le parcours, décider de l'ambiance et corriger chaque détail. L'IA a été l'outil qui m'a permis de transformer mes idées et mes croquis en un site en 3D.

### 15.4. Les prompts utilisés

*(les deux pages de prompts déjà créées, titre renommé « 15.4. Les prompts utilisés pour réaliser le site »)*
