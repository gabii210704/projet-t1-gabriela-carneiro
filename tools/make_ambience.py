# Découpe un extrait bouclable de la musique d'ambiance (fondu enchaîné fin → début) puis encode en AAC.
# Usage : python tools/make_ambience.py source.mp3 web/audio/ambiance.mp4 [début_s] [durée_s]   (actuel : début 168 = 2:48)
# Demande PyAV + numpy (pip install av numpy) ; l'encodage AAC se fait avec afconvert (macOS).
import sys, subprocess, tempfile, wave, os
import av, numpy as np
src, out = sys.argv[1], sys.argv[2]
start = float(sys.argv[3]) if len(sys.argv) > 3 else 120.0
dur = float(sys.argv[4]) if len(sys.argv) > 4 else 480.0
XF = 8.0  # fondu enchaîné pour une boucle sans coupure
c = av.open(src); st = c.streams.audio[0]
rs = av.AudioResampler(format='s16', layout='stereo', rate=44100)
start -= XF   # on décode aussi les XF secondes avant le début (pour la boucle)
c.seek(int(start * av.time_base))
chunks, got, need = [], 0, int((dur + XF) * 44100)
for fr in c.decode(st):
    if fr.time is not None and fr.time < start - 0.05: continue
    for r in rs.resample(fr):
        a = r.to_ndarray().reshape(-1, 2); chunks.append(a); got += len(a)
    if got >= need: break
x = np.concatenate(chunks)[:need].astype(np.float32)
n = int(XF * 44100); pre = x[:n]; body = x[n:].copy()   # le morceau commence EXACTEMENT à « début »
t = np.linspace(0, 1, n)[:, None]
body[-n:] = body[-n:] * np.sqrt(1 - t) + pre * np.sqrt(t)   # la fin rejoint en fondu ce qui précède le début : boucle sans coupure
body = np.clip(body, -32768, 32767).astype(np.int16)
tmp = tempfile.mktemp(suffix='.wav')
with wave.open(tmp, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100); w.writeframes(body.tobytes())
subprocess.run(['afconvert', '-f', 'mp4f', '-d', 'aac', '-b', '64000', tmp, out], check=True)
os.remove(tmp); print(out, os.path.getsize(out) // 1024, 'Ko')
