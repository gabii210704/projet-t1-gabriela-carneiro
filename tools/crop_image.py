# Recadre automatiquement une image sur son contenu (enlève les marges blanches et les petits textes isolés).
# Usage : Blender -b --python tools/crop_image.py -- <entrée> <sortie>
import bpy, sys, numpy as np

src, dst = sys.argv[sys.argv.index('--') + 1:][:2]
im = bpy.data.images.load(src)
w, h = im.size
px = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)
ink = (px[..., :3].min(axis=2) < 0.93)                 # pixels non blancs
cols = np.where(ink.mean(axis=0) > 0.5)[0]             # colonnes majoritairement remplies (= l'affiche)
rows = np.where(ink[:, cols.min():cols.max() + 1].mean(axis=1) > 0.5)[0]
x0, x1, y0, y1 = cols.min(), cols.max() + 1, rows.min(), rows.max() + 1
crop = px[y0:y1, x0:x1].copy()
out = bpy.data.images.new('crop', x1 - x0, y1 - y0)
out.pixels.foreach_set(crop.ravel())
out.filepath_raw = dst; out.file_format = 'JPEG'
bpy.context.scene.render.image_settings.quality = 94
out.save()
print('CROPPED', (x0, y0, x1, y1), '->', dst)
