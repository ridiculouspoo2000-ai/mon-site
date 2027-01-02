# Graphismes 3D des Hautes Herbes : notes de travail

Branche `graphismes-3d`. Rien n'est fusionné dans `main`, rien n'est publié.

## Décisions prises pendant la nuit (option la plus prudente)
- Vue à hauteur d'adulte : le joueur est la caméra. « Vous » n'est donc plus dessiné dans ces trois scènes ; son visage reste dans la barre du haut.
- La feuille de Noé (mardi, 14 h) n'est vue que de dos : son contenu n'est jamais montré.
- Personnages modelés directement habillés ; enfants toujours couverts, au dortoir sous la couette.
- Mouvements légers par calques et bandes d'images, sans WebGL, pour ne pas surcharger les téléphones.
- Chaque message de commit porte [skip netlify] pour ne lancer aucune construction sur Netlify.

## Refaire une scène
`pip install bpy==5.2.6 scikit-image`, puis `python3 portail.py apercu rendus` (aperçu) ou `python3 portail.py plans rendus/portail` (tous les plans).

## État au 2 janvier 2027, fin de nuit
- Trois scènes terminées en basse qualité (1600 x 1000), trois passages chacune : portail (553 Ko), salle (165 Ko), nuitée (259 Ko).
- Écrans concernés : intro, theo, theo2, nuit1, nuit2, nuit3, kn. Réglages dans `jeu/ecrans.json`.
- Assemblage : `python3 integre.py <dossier des plans> portail,salle,nuit`. Version d'essai : `python3 essai.py <sortie> <vignettes>`.
- Affiches cliquables : objets nommés `affiche:CLE`, zones calculées par `calques.export`.
- À faire après accord : très bonne qualité, autres scènes, essai sur de vrais iPhone et Android.
