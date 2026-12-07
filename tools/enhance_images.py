# Agrandit et accentue la netteté des images trop petites (texte des livres/affiches).
# Usage : Blender -b --python tools/enhance_images.py -- <entrée> <sortie> [<entrée> <sortie> ...]
# Ne recrée pas de détails absents : ça rend juste l'image plus lisible une fois agrandie à l'écran.
import bpy, sys, numpy as np

TARGET_W = 1400      # largeur visée (px)
SIGMA, AMOUNT = 1.3, 0.75

def gauss_kernel(sigma):
    r = int(3 * sigma + 0.5); x = np.arange(-r, r + 1)
    k = np.exp(-x * x / (2 * sigma * sigma)); return k / k.sum()

def blur(a, k):
    pad = len(k) // 2
    b = np.pad(a, ((pad, pad), (0, 0), (0, 0)), mode='edge')
    a = sum(k[i] * b[i:i + a.shape[0]] for i in range(len(k)))
    b = np.pad(a, ((0, 0), (pad, pad), (0, 0)), mode='edge')
    return sum(k[i] * b[:, i:i + a.shape[1]] for i in range(len(k)))

args = sys.argv[sys.argv.index('--') + 1:]
for src, dst in zip(args[::2], args[1::2]):
    im = bpy.data.images.load(src)
    w, h = im.size
    f = max(1.0, TARGET_W / w)
    if f > 1.0:
        im.scale(int(w * f), int(h * f))
    w, h = im.size
    px = np.empty(w * h * 4, dtype=np.float32); im.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    rgb = px[..., :3]
    sharp = np.clip(rgb + AMOUNT * (rgb - blur(rgb, gauss_kernel(SIGMA * f ** 0.5))), 0, 1)
    px[..., :3] = sharp
    out = bpy.data.images.new('out', w, h)
    out.pixels.foreach_set(px.ravel())
    out.filepath_raw = dst; out.file_format = 'JPEG'
    bpy.context.scene.render.image_settings.quality = 92
    out.save()
    print('ENHANCED', src, '->', dst, w, 'x', h)
