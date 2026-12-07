# Recolore le logo détouré (garde la transparence) : Blender -b --python tools/recolor_logo.py -- <entrée> <sortie> <r> <g> <b>
import bpy, sys, numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
src, dst, col = a[0], a[1], [float(x) for x in a[2:5]]
im = bpy.data.images.load(src); w, h = im.size
px = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(px); px = px.reshape(h, w, 4)
px[..., 0], px[..., 1], px[..., 2] = col
out = bpy.data.images.new('o', w, h, alpha=True); out.pixels.foreach_set(px.ravel())
out.filepath_raw = dst; out.file_format = 'PNG'; out.save(); print('RECOLOR', dst)
