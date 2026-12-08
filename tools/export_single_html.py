# Exporte tout le web-documentaire en UN SEUL fichier HTML autonome (modèle 3D, images et PDF inclus).
# Usage : python3 tools/export_single_html.py [sortie.html]
# Seules les bibliothèques (three.js) et les polices viennent encore d'Internet.
import base64, re, sys, pathlib, mimetypes
root = pathlib.Path(__file__).resolve().parent.parent / 'web'
out = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else root.parent / 'Pas_si_Normal.html')
s = (root / 'index.html').read_text(encoding='utf-8')

def data_uri(p):
    mt = 'audio/mp4' if p.suffix in ('.m4a', '.mp4') else (mimetypes.guess_type(p.name)[0] or 'application/octet-stream')
    return f'data:{mt};base64,' + base64.b64encode(p.read_bytes()).decode()

# images : chaque « img/xxx » connu devient une data URI
def sub_img(m):
    p = root / 'img' / m.group(1)
    return data_uri(p) if p.exists() else m.group(0)
s, n_img = re.subn(r'img/([A-Za-z0-9_.-]+\.(?:jpg|jpeg|png))', sub_img, s)

# modèle 3D (room.txt, déjà en base64) + PDF : intégrés puis servis en blob: (le XHR et l'ouverture du PDF marchent ainsi en local)
room = (root / 'room.txt').read_text().replace('\n', '')
pdf = base64.b64encode((root / 'docs' / 'rapport_hce_2026.pdf').read_bytes()).decode()
voices = [data_uri(p) for p in sorted((root / 'audio').glob('voix_*.mp4'))]
music = data_uri(root / 'audio' / 'ambiance.mp4') if (root / 'audio' / 'ambiance.mp4').exists() else ''
boot = ('<script>\nvar VOICES = ' + repr(voices).replace("'", '"') + ';\n(function(){\n'
        f'  var ROOM = "{room}";\n'
        '  window.ROOM_URL = URL.createObjectURL(new Blob([ROOM], { type: "text/plain" }));\n'
        f'  var PDF = "{pdf}";\n'
        '  var b = atob(PDF), u = new Uint8Array(b.length); for (var i = 0; i < b.length; i++) u[i] = b.charCodeAt(i);\n'
        '  window.PDF_URL = URL.createObjectURL(new Blob([u], { type: "application/pdf" }));\n'
        '  window.VOICE_URLS = VOICES;\n'
        f'  window.MUSIC_URL = "{music}" || undefined;\n'
        '})();\n</script>\n')
assert "xhr.open('GET', 'room.txt');" in s
s = s.replace("xhr.open('GET', 'room.txt');", "xhr.open('GET', window.ROOM_URL);")
n_pdf = s.count("'docs/rapport_hce_2026.pdf'")
s = s.replace("'docs/rapport_hce_2026.pdf'", 'window.PDF_URL')
s = s.replace('<script type="importmap">', boot + '<script type="importmap">', 1)
out.write_text(s, encoding='utf-8')
print(f'{out}  ({out.stat().st_size / 1e6:.1f} Mo, {n_img} images, {n_pdf} liens PDF)')
