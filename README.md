# Pas si Normal… — la chambre de Gabriela

Web-documentaire réalisé dans le cadre de mon projet de fin d'études (PFE).
Il suit le fil de mes recherches sur les violences faites aux femmes en France à travers les objets d'une chambre en 3D.

## Organisation

- `web/` : le site (index.html, modèle 3D `room.txt`, images, PDF). C’est ce dossier qui est mis en ligne (Vercel : `vercel.json`, Netlify : `netlify.toml`).
- `tools/` : scripts (Blender, export en fichier HTML unique, préparation des images).
- `source/`, `textures/`, `sources_img/` : fichiers d'origine.

## Fichier HTML unique

`python3 tools/export_single_html.py` crée `Pas_si_Normal.html` (tout intégré, ~20 Mo).
