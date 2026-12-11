# interior-isometric-type

## Notes du projet

<!-- Section maintenue par Claude et par toi : objectif, conventions, décisions, pièges connus. -->
- Objectif réel (2026-11-30) : WEB-DOCUMENTAIRE de PFE. Page d'accueil (présentation du projet + « comment ça marche »), puis parcours guidé : chaque élément de recherche scintille, un clic l'ouvre en gros plan avec un texte à droite et débloque le suivant ; navigation libre seulement à la fin. Éléments définis dans `STEPS` (index.html) + objets dans `story.items` (`buildStory()`). Parcours (2026-11-30), 2 thématiques (`THEMES`) : 8 mars & droits des femmes en France → 1 affiche « La femme doit voter » pliée sur le bureau (image dehors), 2 vidéo sur le PC (lien YouTube), 3 affiche CIDFF (img/cidff.jpg) roulée dans le tote bag ; Le féminisme → 4 « Histoire de France au féminin » par terre (s'ouvre ; le rideau s'ouvre tout seul pour les éléments du coin nuit), 5 « Olympe de Gouges » ouverte sur le lit (zoom + lien Les Colleuses). Chaque panneau : thématique en haut à droite, source sous le texte, numérotation PAR thématique (1/3…3/3 puis 1/2…2/2). Paillettes dorées montantes sans halo. Vidéo = vignette img/video.png (logo play) qui sort de l'écran du PC. Livres du coin nuit reconstruits en three.js (Blender `book_hdf` / `book_olympe_open` masqués). Lien des Colleuses affiché SOUS le livre (`objLinks`), pas dans le texte. Tote bag couché sur le pouf. Thématique 3 « L’égalité femmes-hommes » : 1 téléphone sur le bureau (galerie HTML `#phoneGal` calée sur l'écran 3D : img/egalite_cover.jpg + img/egalite_p1.jpg ; 2e page du livre jamais reçue), 2 balance dorée sur l'étagère basse → lien INSEE https://www.insee.fr/fr/statistiques/8996936, 3 ours en peluche sur le lit (fait, vidéo youtube BX-HDkroLrs). Gros plan : zoom ×1–6 + déplacement (molette/pincement/boutons `#zoomBox`, glisser) ; pas de contour/halo rose sur les éléments. Images trop petites : originaux dans `sources_img/`, versions agrandies + accentuées dans web/img via `tools/enhance_images.py` (Blender + numpy) — ça n'invente pas le texte illisible, il faut de meilleures sources. Thématique 4 « Le patriarcat » : 1 pub Van Heusen 1951 (img/vanheusen.jpg, recadrée par tools/crop_image.py) en boulette au sol à la place de `crumple1`, se défroisse (morph sphère→plan) ; 2 tablette au sol branchée au chargeur du coin nuit, écran façon TikTok → lien Le Monde ; 3 casque du bureau (objet `headphones` séparé dans build_scene.py, gadget cœur rendu au bureau, orientation auto `basis:'auto'`) → YouTube q-DjzP0hbVs. Téléphone : uniquement la couverture. Thématique 5 « Le sexisme » : 1 livre « Comprendre le sexisme » (Roxane de Pelet) dans le tote bag, recto/verso (bouton), 2 carnet du bureau qui s'ouvre sur les définitions manuscrites (police Caveat), 3 enveloppe « République française » sur le fauteuil → lettre/rapport HCE 2026. Thématique 6 « Les violences faites aux femmes » (nom choisi par Claude, à confirmer) : 1 dossier sur le bureau → guide PDF arretonslesviolences, 2 ruban orange épinglé sur le sweat du lit → page ONU 25 novembre, 3 sifflet sur le chevet gauche → dépliant harcèlement PDF. Mise à jour 2026-11-30 : meuble octogonal à gauche du bureau supprimé, poubelle à sa place avec la pub Van Heusen froissée dedans ; tablette = capture TikTok img/tiktok.png ; écouteurs + boîtier (RoundedBoxGeometry) remplacent le casque (jugé moche, `headphones` masqué) ; lettre posée sur l'assise du fauteuil (rayon lancé sous la lampe, `surfaceY(..., fromY)`) ; `restGlow` = lueur au repos (sifflet visible avant clic) ; zoom jusqu'à ×16 ; sous l'objet en gros plan : aide au clic + source. Retours suivants : lumières fixes `desk`/`shelf` éteintes (lueur jaune/blanche jugée gênante) ; source affichée UNE fois, sous l'objet (bas d'écran, discrète), plus dans le panneau ; aide au clic = petit texte « Cliquer… » (pas de pastille) ; téléphone sans défilement ; écouteurs : finalement AirPods SANS boîtier. Enveloppe kraft (moins lumineuse). Liens : plus aucun blocage (`mustClick` abandonné) ; tous les liens sont seulement mis en valeur (classe `invite`, halo doré qui pulse jusqu'au clic). Rideau : jamais ouvert automatiquement ; quand l'élément suivant est dans le coin nuit, les paillettes vont sur le rideau (`needCurtain`, `CURTAIN_SPOT`) et l'utilisateur clique dessus. Gros plan : glisser = rotation 360° (`spinFocus`), clic droit/2 doigts = déplacer, molette = zoom. Un objet cliqué ne brille plus. Aperçu d'étape : `#etapeN`. Accueil : style sobre (texte centré, Fraunces léger, petit, fond étoilé discret), d'après une référence National Geographic fournie. Féminisme 3/3 : post-it « MON CORPS / MA VIE / MES CHOIX » au mur au-dessus du bureau (police Permanent Marker, feuille blanche pour les espaces) avec 4 liens (Les Colleuses / Osez le féminisme ! / #NousToutes / #MeToo metoomvmt.org, + phrase #MeToo ajoutée 2026-12-08) ; paramètres `utm_source` retirés des liens.
- 2026-12-07 : la PROMENADE est la vue principale (`startStory()` appelle `walkIn()`, sauf hash libre/ovzoom/demo) ; bouton `#walk` « Vue d’ensemble » qui clignote (`.blink`) à la fin du parcours. Accueil : plus de section « Comment ça marche », bouton « Explore ta chambre → » (ex « Explorer la chambre ») ; « Comment ça marche » = section sous l’accueil au scroll (seul bouton « Explorer la chambre → » `#start`, en bas de cette section) ET bouton « ? » (`#howBtn`, dialogue `#howDlg`) visible partout. Tous les liens d'un élément (`links` + `objLinks`) vont dans le panneau de droite, sous le texte ; sous l'objet ne restent que le bouton livre + la source. Patriarcat 1/3 = pub Spic & Span « Grand nettoyage ! » (img/spicspan.jpg, années 1950) au lieu de Van Heusen. Balance : cordes réunies au bout du fléau + posée par `surfaceY`. AirPods ×1,35. Publier le site : `export_single_html.py` → copier dans ~/Downloads/projet-t1-gabriela-carneiro/index.html → l'utilisatrice l'uploade sur GitHub (Netlify redéploie).
- Dépôt git (2026-12-07) : ce dossier = dépôt GitHub gabii210704/projet-t1-gabriela-carneiro (remote origin, branche main). L'utilisatrice pousse avec GitHub Desktop (pas d'identifiants en ligne de commande ici) ; Claude committe seulement. Hébergement automatique visé : Vercel (vercel.json → outputDirectory web) ; netlify.toml aussi présent. Fichiers générés ignorés (.gitignore).
- Barre de progression des chapitres à droite (`#prog`, `updateProgress()` appelé au démarrage et à chaque `stepDone`) : 6 thématiques, segment rempli du haut vers le bas selon les éléments faits, chapitre en cours en doré ; masquée en gros plan ; libellés cachés < 700 px.
- Bandeau du haut (`#hint`, `setHint`) supprimé complètement. Aide des commandes en promenade (`#help`, `showHelp()`) : 15 s max au début de la visite, puis seulement dans le « ? ».
- Logo (filigrane accueil, opacité .1) = img/logo_fem_orange.png, favicon = img/favicon_orange.png (même image, nom changé pour casser le cache), recoloré orange par tools/recolor_logo.py (Blender) depuis logo_fem.png.
- Essai « réalisme » (GTAO + halos RectAreaLight, 2026-12-07) ANNULÉ : trop lent chez l'utilisatrice. Ne pas remettre de post-traitement lourd.
- Objets retirés (2026-12-07) dans le viewer, `removeExtras()` : console du bureau (triangles des maillages node_0* coupés par `cutBox`), `heart_gadget`, baskets `sneaker_up`/`sneaker_down`.
- VOIX OFF (2026-12-07) : fichiers web/audio/voix_01…18.mp4 enregistrés avec la voix macOS « Aurélie (Enhanced) » par `python3 tools/make_voice.py [n…]` (lit titre sans numéro + body de STEPS ; à relancer si un texte change). `VOICE.play(i)` à l'ouverture (démarre 2 s après le clic), `VOICE.stop()` à la fermeture ; secours = speechSynthesis. Bouton « Couper le son » `#pVoice` dans chaque panneau + `#sndBtn` en haut (choix mémorisé). Export HTML unique : sons intégrés (window.VOICE_URLS) ; export_site.sh copie audio/. Bruitages abandonnés.
- 2026-12-08 (suite) : accueil = intro → « Je m'appelle Gabriela… pas si normal. » (#qui) → « Comment ça marche ? » (#comment) + bouton « Explore ta chambre » (sans flèche, 2026-12-10) en bas. Écouteurs (AirPods) SUPPRIMÉS du parcours (makeEarbuds plus appelé) ; Patriarcat = 2 éléments (pub Spic & Span, puis tablette TikTok + 2 INA en swipe, texte fusionné) → 17 éléments, voix voix_01…17. Peluche : `listen: true` → bouton doré lumineux `#listenBtn` posé sur la peluche, joue seulement le son de la vidéo (iframe YouTube invisible `#listenBox`) ; bouton « ▶ Voir toute la vidéo » dans le panneau (fenêtre).
- 2026-12-09 : accueil sans « à travers les grandes thématiques… », « …particulièrement, car je suis une jeune femme, … », « pas si normal. » plus petit et centré, phrase `.announce` en haut de « Comment ça marche ? ». Balance : « REVENU SALARIAL » sur une plaque dorée du pied (plus sur l'étiquette). Après « Passer le parcours », le fauteuil reste cliquable (`seatable`). Violences 1/3 : « …formes de violences faites aux femmes ? ». PIÈGE récurrent : en ajoutant un commentaire `//` au milieu d'une ligne JS, ne pas avaler la suite du code (vérifier `node --check`).
- 2026-12-09 (suite) : phrase d'accueil courte « Pour matérialiser mes recherches, je les ai intégrées au décor d’une chambre que nous allons explorer ensemble. » (#announce, texte du 2026-12-10, enfant direct de #intro) SEULE sur son propre écran (#announceSec .solo, plein écran centré + flèche ↓) entre « pas si normal. » et « Comment ça marche ? ». CIDFF 3/3 : paragraphe +115 % violences conjugales / +130 % violences sexuelles 2017-2025 (Miprof, SSMSI) + source « Chiffres de référence » arretonslesviolences. Désordre : vêtements froissés sur l'assise du fauteuil (`makeMess()`/`crumpled()` dans le viewer, formes en tas `blob`, hauteur fixe `flatY` — le drapé par rayons sur les coussins arrondis faisait des rayures/murs).
- 2026-12-10 : CIDFF 3/3 en gros plan = affiche SEULE puis infographie SEULE (bouton « Voir l’infographie / Voir l’affiche » #bookToggle dans #sideBtn, À DROITE de l'objet à mi-hauteur, ou clic sur l'objet ; plus d'aide texte sous le téléphone ; `it.swap`, `swapLabels`, size/offset interpolés). Titre du tableau en MeshBasicMaterial (comme les fiches). Flèche dorée #toTarget = bouton : clic → `goToTarget()` avance à ~1,1 m de l'élément (paillettes) en le regardant. Plus d'emojis dans « Comment ça marche ? ».
- Bouton haut gauche (2026-12-10) : ▶▶ (deux triangles) « Passer le parcours » + bulle #skipTip 10 s « Passer le parcours » (puis « Retourner au parcours »), DISCRÈTE (petit texte gris, non cliquable : ne pas inviter à passer) à l'entrée ; après l'avoir passé il devient ◀◀ « Retourner au parcours » (bulle pareille), qui reprend à `story.savedStep` (`skipOrBack`, `setSkipMode`, `skipIcon` en fonction — un const déclaré plus bas planterait startStory, TDZ). Masqué seulement à la fin normale du parcours. Après « passer », « Vue d’ensemble » ne s’illumine qu’1 MIN plus tard (`skipOrBack.blinkT`). Sans parcours (passé ou fini) : chaque OBJET ENTIER illuminé, lueur DORÉE (emissive FREE_GOLD, 0,95 ± 0,25, couleur d'origine restaurée via userData.em0) : bien visible sans éblouir ; un objet déjà ouvert ne brille plus (`story.seen`) ; petit rond doré qui pulse sur le rideau fermé (`story.curtainDot`, x 0,35, y 1,4) (`freeSparkles` règle emissiveIntensity ; paillettes partout puis point lumineux rejetés ; applyRestGlow remet tout à 0 au retour au parcours ; coin nuit seulement rideau ouvert, fiches du tableau seulement en promenade).
- Crédits (2026-12-10) : en gros plan, sous l'objet, ligne « **Titre** — auteur·e / chaîne / éditeur » (`CREDITS` par item + `creditEl`, classe `.credit` dans #objLinks). #objLinks est placé JUSTE SOUS l'objet d'après sa boîte englobante projetée (tous les objets ; suit le zoom ; jamais hors écran ; large : 54vw). Gros plan : objet à 54 % de la hauteur et remonté (vh·d·0,06) ; fiches du tableau ×0,8 ; la barre de zoom #zoomBox est passée EN HAUT À GAUCHE. Bouton « Voir l’infographie » qui brille (animation invite). Chaînes YouTube vérifiées via oEmbed : Ff1Rq6mi3Lg = France TV – ICI Pays de la Loire, BX-HDkroLrs = Brut, INA Société.
- CIDFF 3/3 (2026-12-09) : infographie « Caractéristiques des féminicides… en 2022 » (img/feminicides_2022.jpg, Lettre Observatoire Miprof mars 2024) affichée À CÔTÉ de l'affiche en gros plan (plan `info` dans makeRoll, apparaît quand l'affiche est déroulée) + paragraphe de contraste dans le texte.
- Sexisme (2026-12-09) : UN seul élément, le livre de Roxane de Pelet (définitions + conséquences HCE 2026 + bouton PDF du rapport). La lettre du HCE reste en décor sur le fauteuil. Parcours = 15 éléments, voix_01…15 (tableau = #etape13-15).
- Recul « Vue d’ensemble » : cible = la vue d'ensemble STABLE recalculée (view(0), T.isoC/isoO selon le rideau, azimut des contrôles, ov remis à 1) → plus de décalage à l'arrivée. Bouton « Passer le parcours » (#skipBtn) : rond comme les autres, icône ▶| seule, EN HAUT À GAUCHE : tout débloqué, navigation libre.
- Transitions (2026-12-08, final) : « Explore ta chambre » = fondu noir immédiat (#fade sans transition) → on ne voit jamais la vue d'ensemble avant d'entrer. « Vue d’ensemble » depuis la promenade = `fp.fly` : recul unique de 1,7 s, position ET point visé glissent vers la vue d'ensemble (centré), fov calculé, puis phrase de fin tout de suite.
- Zone de clic élargie : `nearItem()` (cadre écran de l'objet + 34 px) quand le rayon ne touche pas l'objet. Fin : plus de second zoom (cadrage final = vue d'ensemble normale). « Se promener » : champ de vision figé pendant `fp.entering` (sinon dézoom avant le fondu). Un seul trait sous le texte.
- Panneau (2026-12-08) : fond opaque jusqu'en bas, trait sous le texte, barre de défilement dorée toujours visible (::-webkit-scrollbar, pas scrollbar-width qui la désactive dans Chrome). CIDFF 3/3 : paragraphe sur le « devoir conjugal » (Code civil art. 215 « communauté de vie », CEDH H.W. c. France 23/01/2025) — ce n'est PAS dans la Constitution.
- Gras (décision finale 2026-12-09) : dans les textes des objets, TOUTES les dates (8 mars 1917, années), TOUS les chiffres/pourcentages et TOUS les noms importants (`KEY_NAMES` : personnes, organismes, œuvres, lieux, lois) sont en gras — pas d'autres mots. Accueil : « violences faites aux femmes en France », « Gabriela Carneiro », « il me touche particulièrement ».
- CIDFF 3/3 : TOUTES les dates de l'affiche (1791→2025). Rapport HCE : flèches ‹ › centrées, rangée plus basse (bottom 46 px), rapport ×1/1,22 à l'écran. En s'asseyant : petite descente (pos.y part de la hauteur debout, `fp.sitting`). Fin : on tourne la tête vers la PORTE puis on se relève. Vue d'ensemble : dézoom monotone (fov calculé pour que la hauteur vue s'élargisse régulièrement, `backH0`), puis cadrage final ov.zT 1,16 + décalage vers le haut, phrase affichée à l'arrivée.
- Sources du panneau : on n'affiche pas une source qui a déjà son bouton (vidéo, « Voir les données », PDF, site) ; bouton « Sources » masqué s'il ne reste rien. Fiches du tableau en MeshBasicMaterial (mat, pas brillant). TikTok : postMessage unMute/play (API du lecteur TikTok). Fin : tête tournée lentement (`fp.slowTurn`), relevé rapide (`fp.standUp`). Like ❤️ gros, en bas à droite de la photo.
- 2026-12-08 (tard) : musique = extrait à partir de 2:48 (`make_ambience.py … 168 480`, boucle fondue à la fin). Données : seulement 2025-2026 (étude morts violentes au sein du couple 2025 : 111 femmes, +4 %, 136 décès dont 82 % de femmes ; 285 000 victimes conjugales 2025 ; HCE 2026). « Mutilations » → « Violences sexistes ». Panneau : le texte défile dans sa zone, sources repliées dans un bouton « Sources (n) » (<details id=pSrc>), plus de source sous l'objet. Téléphone façon iPhone (Dynamic Island, barre d'état, coins arrondis) : clic = message → photo en grand → retour ; double-clic = like ❤️. Bouton « Appuie » sur le ventre de la peluche. Tablette : TikTok lancé tout seul (`autoplay`). Fin : assis on regarde vers le bureau, puis on se relève (2,2 s). « Vue d’ensemble » = recul (dézoom, fov lié à la distance) sans fondu.
- Icônes en haut à droite (2026-12-08) : 🔊 haut-parleur = musique d'ambiance (#musBtn), 🎙 micro = voix off (#sndBtn RETIRÉ le 2026-12-10, masqué en CSS ; reste #pVoice dans chaque fiche), engrenage = « Comment ça marche ? » (#howBtn), livre = sources. Musique préchargée dès l'accueil, fondu 0,5 s, volume 0,17. Aide promenade : « Pour avancer ou reculer : scroll… / Pour regarder de gauche à droite : clique, maintiens… ».
- 2026-12-08 (fin de soirée) : statistiques ≥ 2025 (étude nationale morts violentes au sein du couple 2024 publiée 2025 : 107 femmes, +11 %, 403 tentatives ; SSMSI 2024 : 272 382 victimes conjugales, 84 % femmes ; 2025 : ~285 000 ; HCE 2026 : 153 000 viols 2024, 93 %) — pas de chiffres plus anciens dans les textes. Tablette : vidéos dans l'ordre TikTok → INA 1976 viol → INA 1975, flèche ↑ en bas (glisser de bas en haut). Sources complètes aussi dans le panneau (#pSrc liste + vidéos). Rapport HCE : largeur = lettre, sort puis passe devant. Fiches du tableau : en gros plan, attachées à la scène + depthTest off (sinon cachées par le mur), taille ×0,62. Vue « assise » SEAT (1.25,1.32,−0.95) face à la PORTE (tableau visible à gauche) ; à la fin on se relève (fp.goal.y) puis balade libre. Fondus promenade/vue d'ensemble 0,6 s. Fond d'accueil éclairci. SpotLight sur le tableau.
- 2026-12-08 (nuit) : tableau = 3 zones dessinées sur canvas (`ZONES` : card_formes = photo FNVF img/v_fnvf.jpg au centre + 9 post-it violences + 9 post-it chiffres, fils rouges ; card_25nov = v_mirabal/v_orangez/v_manif/v_25novembre, fils orange ; card_aide = v_temoins (Région Nouvelle-Aquitaine 2022)/v_aide_urgence (CAF)/v_numeros (arretonslesviolences), fils roses), titre lisible en haut. Lettre HCE : 16 vraies pages (img/hce/pNN.jpg rendues par PDFKit `swift pdfpages.swift`), boutons ‹ › + clic = page suivante. Fin : phrase lettre par lettre APRÈS le clic sur « Vue d’ensemble » (`showEndMsg`). Lampadaire (Cube.009, matériaux свет2 + lamp_shade_top) rendu opaque en haut. Colleuses → lescolleuses.fr. Accueil : nouveau texte + « pas si normal. » orange #f27a24. Textes v3 plus longs.
- 2026-12-08 (soir) : tableau des violences façon enquête de police : vraies pièces (img/guide_cover.jpg, img/ruban.jpg, img/depliant.jpg = 1res pages des PDF via `qlmanage -t`), étiquettes « PIÈCE N° », en-tête tapé, notes manuscrites (chiffres du guide), fils rouges ; photos de femmes battues EN ATTENTE (à fournir par l'utilisatrice). Lettre HCE : la vraie couverture (img/hce_cover.jpg) sort de l'enveloppe. Fin : on reste en promenade, bouton « Vue d’ensemble » clignote fort (`walkBlink`), phrase sur une ligne (#endMsg hors de #ui, sinon décalée). Effet « étourdi » en s'asseyant (`#daze` flou + vignette, roulis caméra `dazeT0`). Logo accueil en haut à gauche, orange plein. Titres renumérotés automatiquement selon la position dans la thématique. Source sous l'objet sur fond flouté. Panneau : texte en haut. Pas de 2e ▶ sur la vignette du PC (`thumbPlay`).
- Fin du parcours (2026-12-08) : retour en vue d'ensemble, rideau ouvert, phrase « S’informer, c’est le début pour s’émanciper et agir. » (`#endMsg`, masquée en promenade/gros plan). Test : `#etape16-fin`. Tablette : vidéo suivante glisse de droite à gauche (`.pane.in-r`) + glisser le doigt vers la gauche = suivante.
- Tableau des violences (2026-12-08) : fenêtre de promenade décalée (z 0,5→1,7) ; liège + 3 fiches (`makeBoardCards`, items `card_formes`/`card_25nov`/`card_aide`, `board: true`, enfants de WALK_WALLS donc visibles seulement en promenade) sur le mur de droite (z −0,84→0,44). Parcours : paillettes sur le fauteuil (`needSeat`, `SEAT`, `seatHit` invisible) → clic → `sitDown()` (caméra face au tableau) → fiches. Les anciens objets dossier/ruban/sifflet restent en décor. Sexisme : livre + carnet fusionnés (1/2 livre, 2/2 lettre HCE) → 16 éléments, voix_01…16. Bouton peluche : fixe, s'illumine (`lightUp`), texte « Appuie ». Test : `#etape14-ovzoom1-assis`.
- Balance (2026-12-08) : penche côté « Hommes » (TILT −0,22, fléau `arm` + plateaux contre-tournés), étiquettes « Femmes −21,8 % de revenu salarial » / « Hommes » ; en gros plan part de l'équilibre, oscille et retombe + « tonk » Web Audio (`it.tick(f)` appelé à chaque image du gros plan). Téléphone : notification iMessage de Maina → clic → conversation + couverture (`notif: true`, `setChat`).
- VIDÉOS DANS LE SITE (2026-12-08) : plus aucune vidéo n'ouvre YouTube/TikTok. STEPS `videos: [{yt|tt, title, tw}]` ; `screen: true` = lecteur calé sur l'écran 3D (`#scrPlayer`, matrix3d projective depuis les 4 sommets de `it.plane`) : PC (vidéo 8 mars) et tablette (TikTok du Monde → bouton doré lumineux › → INA 1975 → INA 1976). Sinon fenêtre `#vModal` (peluche, écouteurs). `tw: true` = avertissement « Contenu sensible » avant lecture. Module `PLAYER` (setup/play/stop/place) ; la musique se tait (`MUSIC.hold`) et la voix s'arrête pendant une vidéo. YouTube refuse l'embed en file:// (erreur 153, pas de referrer) : tester sur le site en ligne.
- MUSIQUE D'AMBIANCE (2026-12-08) : web/audio/ambiance.mp4 = extrait bouclable de 8 min (fondu fin→début) de la BGM Zelda « Hebra Cherry Blossom » fournie, fabriqué par `tools/make_ambience.py` (PyAV + numpy, venv scratchpad stt). Module `MUSIC` : volume 0,13, baisse à 0,04 quand la voix off parle, démarre au clic d'entrée (`startStory`), bouton note `#musBtn` (choix mémorisé psn-music-off). Pas liée au PC (choix de l'utilisatrice). Export HTML unique : window.MUSIC_URL.
- Sources générales (2026-12-07) : bouton livre `#srcBtn` entre le son et le « ? » → fenêtre `#srcDlg` (4 sections, texte fourni tel quel, copie dans sources_img/sources.md ; « Nom – titre » : nom en gras).
- Titre de l'accueil : « Pas si Normal… » (N majuscule). Police unique : Google Sans Flex (sauf écriture manuscrite Caveat du carnet et marqueur des post-it). Téléphone : couverture en texture sur l'écran 3D (plus de calque HTML) pour que la rotation 360° marche.
- Accueil (2026-12-07) : texte = « … Il suit le fil de mes recherches sur les différentes formes de violences faites aux femmes en France à travers les grandes thématiques que j'ai abordées. » (plus de mention du premier trimestre) ; « Comment ça marche » centré verticalement, sans chiffres (moins « IA »), point 3 s'arrête à « librement » ; logo féministe (poing dans le symbole ♀, img/logo_fem.png détouré par tools/key_logo.py) en filigrane très léger.
- 2026-12-01 : #NousToutes → https://www.noustoutes.org ; rapport HCE = PDF local web/docs/rapport_hce_2026.pdf (publié dans l'artifact + copié par export_site.sh) ; guirlande du lit orange naturel et coussin carré du lit + pouf du pied de lit violets (recolorés dans le viewer, pas dans build_scene.py).
- Navigation vue d'ensemble (2026-12-01) : molette/pincement = zoom ×0.7–×7 vers le curseur (`ov`, `ovZoomBy`), glisser / 2 doigts / flèches-ZQSD = se déplacer (`ovPanBy`), clic droit = tourner, double-clic = recadrer ; ＋ au zoom max (mode libre) = entrer dans la chambre. Test : `#etape1-ovzoom4-gauche`.
- Titre d’onglet : « Pas si Normal · La chambre de Gabriela » (2026-12-08, avant : Tiana), favicon = img/logo_fem.png. Adresse souhaitée pour l'hébergement : projet-t1-gabriela-carneiro (l'URL de l'artifact claude.ai ne peut pas être renommée).
- Promenade « comme un jeu » (2026-12-01) : bouton `#walk` « 🚶 Se promener » dispo tout le temps (aussi pendant le parcours) → `walkIn()` téléporte (fondu `#fade`) à hauteur d'yeux (`WALK_START`, depuis 2026-12-08 près de la porte : pos 1.2,1.95,1.75), ZQSD/WASD/flèches marcher, Maj courir, glisser regarder, A/E monter-descendre, joystick tactile `#joy`, Échap/bouton = retour vue d'ensemble ; on peut cliquer les objets du parcours en marchant. Test : `#etape1-balade`.
- Immersion (2026-12-01) : Le parcours commence en vue d’ensemble ; la promenade est une option (bouton « Se promener », sans emoji). La maquette n'ayant que 2 murs, un groupe `WALK_WALLS` (mur droit avec fenêtre de nuit, mur de devant avec porte (cadres retirés), plafond, plinthes) n'est visible qu'en promenade (`fp.on`). Flèche dorée `#toTarget` vers l'élément à trouver quand il est hors champ ; joystick visible aussi à la souris. Hauteur des yeux en promenade : 1,95 (= femme de 1,65 m, maquette ≈ ×1,28). Tests : `#etape1-balade-tourne-yaw157`.
- Fichier HTML unique : `python3 tools/export_single_html.py` → `Pas_si_Normal.html` (~20 Mo) avec modèle 3D, images (data URI) et PDF (blob) intégrés ; three.js et polices restent en ligne.
- Mise en ligne (2026-12-01) : dossier ~/Downloads/projet-t1-gabriela-carneiro (index.html = Pas_si_Normal.html + README, dépôt git local, rien poussé). Plan : dépôt GitHub `projet-t1-gabriela-carneiro` (upload web), puis Netlify « Import from GitHub » avec le même nom de site. Pas de gh/netlify CLI sur la machine.
- Lien public sans logo Claude : `tools/export_site.sh` génère `site/` + `site.zip` (index.html, room.txt, img/) à déposer sur un hébergeur statique (Netlify Drop, GitHub Pages…). Aucun outil de déploiement installé sur la machine : c'est l'utilisatrice qui dépose le dossier. Ruban détouré par saturation. Lueur au repos (`restGlow`) seulement tant que l'objet est l'élément à découvrir (`restOf`). Placement des objets ajoutés : `surfaceY()` (rayon vertical) ; orientation auto : `autoFrame()`. Le module du parcours vit DANS index.html : l'éditer là (une copie de travail scratchpad n'est pas durable). Le gros plan doit suivre la caméra (`focusPose` recalculé à chaque image). Hash : `#libre` saute le parcours, `#demo` / `#demo-ouvre` pour les captures.
- Objectif initial : viewer 3D web isométrique de la chambre `source/рум1.fbx` (DA rose/kawaii), ambiance du soir éclairée par les lampes (inspiration lumière : rooms isométriques façon Three.js), rideau cliquable qui révèle un coin nuit avec lit.
- Pipeline : `tools/build_scene.py` (Blender headless) importe le FBX, retire la fenêtre (`Cube.001`), crée l'alcôve lit (groupe `ALCOVE`), le fond `CLOSED_BACK`, coupe le rideau en `curtain_L`/`curtain_R` (origines aux bords extérieurs pour l'animation en scale.x) et pose des repères `LIGHT_*` → `web/room.glb`.
  Commande : `/Applications/Blender.app/Contents/MacOS/Blender -b --python tools/build_scene.py -- source/рум1.fbx web/room.glb` puis `base64 -i web/room.glb -o web/room.txt`.
- `web/index.html` (Three.js 0.160 CDN) charge `room.txt` (GLB en base64) : les Artifacts claude.ai ne servent pas les .glb et bloquent les URI data:. Textures forcées via TextureLoader (<img>).
- Pièges Three 0.160 : pas de `scene.environmentIntensity` (régler `envMapIntensity` par matériau) ; GLTFLoader met `depthWrite=false` sur les matériaux BLEND → le remettre à true pour l'atlas `ОТ2` sinon meubles « troués ».
- DA (validée 2026-11-23) : chambre moderne de fille 15-20 ans, peu de rose sauf les lumières (LED roses). Murs blanc chaud, mur du lit sauge, bouclette crème, terracotta/lilas en accents. Accents validés : rose poudré, caramel, beige, sauge, terracotta (coussins, plaid, pouf, plante). Les atlas `ОТ2` (×0.28) et `jn2` (×0.45) sont désaturés dans `build_scene.py`. Pièce strictement rectangulaire (coque reconstruite, l'ancienne poutre/mur de `Cube` supprimés sauf le sol).
- Rideau fermé : le fond `closed_back` est rétroéclairé par une texture canvas en halos fondus (pas d'aplat émissif, jugé « rectangle moche »).
- Vue UNIQUE (décision 2026-11-23) : une seule caméra perspective ; `dive` 0→1 passe du quasi-iso (fov 8°) à hauteur d'yeux (fov 55°) via molette/pincement/boutons ±. Nuit uniquement (plus de mode jour). Hash : `#ouvert`, `#immersif`, `#immersif-ouvert`.
- Persona : fille 15-20 ans qui commence à s'intéresser au féminisme → éléments PETITS et discrets : stickers sur le PC (♀, « Mon corps mon choix », cœur violet), affiche « We Can Do It! » redessinée (canvas), BD « Histoire de France au féminin » et « Olympe de Gouges » (Catel & Bocquet) avec les images fournies dans `web/img/`.
- Mood (2026-11-23) : « un peu baddie » sans excès → bordeaux (#6b1f2d) à la place du marron, noir, cadres graphiques + 2 vinyles à la place du panneau de plantes. Pas de LED au-dessus du rideau ; LED bureau de y −1,45 à 1,19 (jusqu'à la commode). Lampadaire = SpotLight vers le fauteuil.
- Dans la chambre : déplacement libre (`fp` dans index.html) — glisser = regarder, molette/flèches = avancer, clic droit/2 doigts/ZQSD = se déplacer, A/E = monter/descendre, Échap/− = ressortir.
- Piège : les UV exportés en glTF ont l'origine en haut → toute texture appliquée à un décal doit avoir `flipY = false` (sinon images/textes à l'envers).
- Décals : quads `decal_<clé>` créés dans build_scene.py, texturés dans le viewer (DRAW = canvas, IMAGES = jpg). Tissus : `cloth()`/`garment()` = grille découpée par polygone + bord recalé sur le contour (sinon bords en escalier). Capture de contrôle : Chrome headless (`~/Desktop/Application/Google Chrome.app`) avec `--allow-file-access-from-files --use-angle=swiftshader`.
- Version publiée : https://claude.ai/artifact/2NFQvPdPKdug39FoSCoZqz (page = index.html sans le squelette html/head/body).

## Aperçu auto du projet

_Mis à jour : 2026-11-23 15:07_

**Arborescence (2 niveaux) :**
```
source
source/рум1.fbx
textures
textures/Без названия147_20260823142157.png
textures/Без названия147_20260823150459.png
textures/Без названия147_20260823150727.png
```

<!-- AUTO:START — section générée automatiquement, ne pas éditer à la main -->
## Aperçu auto du projet

_Mis à jour : 2026-12-10 16:25_

**Stack détectée :** HTML/CSS/JS statique

**Git :** branche `main`

**Arborescence (2 niveaux) :**
```
.gitignore
Nouvel-enregistrement-180.mp3
Pas_si_Normal.html
Pas_si_Normal.html.zip
Pas_si_Normal_retours_et_oral.pdf
README.md
ddddd.d
netlify.toml
partie_web_documentaire.md
prompts_selection.md
site
site.zip
site/audio
site/docs
site/img
site/index.html
site/room.txt
source
source/рум1.fbx
sources_img
sources_img/croquis_1_premiere_idee.jpg
sources_img/croquis_2_chambre.jpg
sources_img/croquis_3_chambre.jpg
sources_img/egalite_cover.jpg
sources_img/egalite_p1.jpg
sources_img/egalite_p2.jpg
sources_img/feminicides_2022.jpg
sources_img/hdf.jpg
sources_img/hdf_page.jpg
sources_img/logo_feministe.png
sources_img/sources.md
sources_img/spicspan.jpg
sources_img/v_25novembre.png
sources_img/v_aide_urgence.png
sources_img/v_fnvf.png
sources_img/v_manif.png
sources_img/v_mirabal.png
sources_img/v_numeros.png
sources_img/v_orangez.png
sources_img/v_temoins.png
sources_img/vanheusen_1951.jpg
sources_img/vanheusen_crop.jpg
textes_a_valider.md
textures
textures/Без названия147_20260823142157.png
textures/Без названия147_20260823150459.png
textures/Без названия147_20260823150727.png
tools
tools/build_scene.py
tools/crop_image.py
tools/enhance_images.py
tools/export_single_html.py
tools/export_site.sh
tools/key_logo.py
tools/make_ambience.py
tools/make_voice.py
tools/recolor_logo.py
vercel.json
web
web/README.md
web/audio
web/docs
web/img
web/index.html
web/room.glb
web/room.txt
🌸 Hebra Cherry Blossom Tree｜Sleep & Study Ambience｜Zelda Tears of the Kingdom｜Relaxing BGM.mp3
```
<!-- AUTO:END -->
