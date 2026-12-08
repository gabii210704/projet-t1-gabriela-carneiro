# Enregistre la voix off de chaque élément (titre + texte de STEPS dans web/index.html) avec la voix macOS « Aurélie (Enhanced) ».
# Usage : python3 tools/make_voice.py            → web/audio/voix_01.mp4 … voix_18.mp4
import re, subprocess, os, sys, tempfile
VOICE, RATE = 'Aurélie (Enhanced)', 168
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = open(os.path.join(root, 'web/index.html'), encoding='utf-8').read()
block = html[html.index('const STEPS = ['):]; block = block[:block.index('\n];')]
steps = re.split(r"\n  \{ item: '", block)[1:]
def strs(s): return [m.replace("\\'", "'").removeprefix('• ') for m in re.findall(r"'((?:[^'\\]|\\.)*)'", s)]
out = os.path.join(root, 'web/audio'); os.makedirs(out, exist_ok=True)
only = set(int(a) for a in sys.argv[1:])
for n, st in enumerate(steps, 1):
    if only and n not in only: continue
    title = strs(re.search(r"title: ((?:'(?:[^'\\]|\\.)*'\s*\+?\s*)+)", st).group(1))
    body = strs(re.search(r"body: \[(.*?)\]", st, re.S).group(1))
    title = re.sub(r'^\d+\.\s*', '', ''.join(title))
    text = '[[slnc 250]]' + title + ' [[slnc 650]] ' + ' [[slnc 550]] '.join(body)
    aiff = os.path.join(tempfile.gettempdir(), f'voix_{n:02d}.aiff'); m4a = os.path.join(out, f'voix_{n:02d}.mp4')
    subprocess.run(['say', '-v', VOICE, '-r', str(RATE), '-o', aiff, text], check=True)
    subprocess.run(['afconvert', '-f', 'mp4f', '-d', 'aac', '-b', '64000', '-c', '1', aiff, m4a], check=True)
    os.remove(aiff); print(n, round(os.path.getsize(m4a) / 1024), 'Ko', title[:50])
