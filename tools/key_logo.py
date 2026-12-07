# Détoure un logo coloré (garde les pixels saturés, le fond blanc/gris devient transparent) et l'éclaircit en une teinte unie.
# Usage : Blender -b --python tools/key_logo.py -- <entrée> <sortie.png>
import bpy, sys, numpy as np
src, dst = sys.argv[sys.argv.index('--') + 1:][:2]
im = bpy.data.images.load(src); w, h = im.size
px = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)
rgb = px[..., :3]; mx = rgb.max(2); mn = rgb.min(2); sat = np.where(mx > 0, (mx - mn) / np.maximum(mx, 1e-6), 0)
k = np.clip((sat - 0.18) / 0.2, 0, 1); a = k * k * (3 - 2 * k)
out = np.zeros_like(px); out[..., 0], out[..., 1], out[..., 2] = 0.78, 0.62, 0.86   # lilas clair uniforme
out[..., 3] = a
o = bpy.data.images.new('logo', w, h, alpha=True); o.pixels.foreach_set(out.ravel())
o.filepath_raw = dst; o.file_format = 'PNG'; o.save(); print('KEYED', dst, w, h, float(a.mean()))
