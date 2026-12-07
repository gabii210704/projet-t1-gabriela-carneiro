# Viewer web — chambre isométrique

`index.html` charge `room.txt` (= `room.glb` encodé en base64). `room.glb` est généré par `../tools/build_scene.py`.

## Lancer

Le navigateur bloque le chargement du `.glb` en `file://`, il faut un petit serveur local :

```sh
cd web
python3 -m http.server 8765
```

Puis ouvrir http://localhost:8765

## Commandes

- Glisser : tourner autour de la pièce (l'angle isométrique est verrouillé)
- Molette / pincement : zoom
- ⟲ / ⟳ : quart de tour animé
- Clic sur le rideau (ou bouton) : ouvre/ferme le coin nuit
- Jour : bascule soir / jour
- `#ouvert` / `#jour` dans l'URL : état de départ

## Régénérer la scène

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b --python tools/build_scene.py -- source/рум1.fbx web/room.glb
base64 -i web/room.glb -o web/room.txt
```
