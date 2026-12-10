#!/bin/sh
# Prépare le dossier « site/ » (et site.zip) à mettre en ligne tel quel sur un hébergeur statique
# (Netlify, GitHub Pages, Vercel…). Contenu : la page, le modèle 3D et les images.
set -e
cd "$(dirname "$0")/.."
rm -rf site site.zip
mkdir -p site/img
cp web/index.html web/room.txt site/
cp -R web/img/. site/img/
mkdir -p site/docs && cp web/docs/* site/docs/
mkdir -p site/audio && cp web/audio/* site/audio/
(cd site && zip -qr ../site.zip .)
du -sh site site.zip
