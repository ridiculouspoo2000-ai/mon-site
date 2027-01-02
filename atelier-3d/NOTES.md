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
