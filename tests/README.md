# Tests de Nuzlocke Arena (Playwright, Python)

À lancer depuis ce dossier, avant chaque envoi.
Les anciens tests tournent sans les événements (srv.routes(ctx) pose window.__nzNoEv) ; t_evenements et t_runs les gardent (routes(ctx, ev=True)).


    pip install playwright && playwright install chromium
    NZFONTS=/chemin/vers/fontsource/cinzel/files python3 t_fiche.py   # fiche + surnom (63 vérifs)
    python3 t_skins.py   # choix des skins (54 vérifs)
    python3 t_build.py   # build : données, tirage (Enclume 1/5), pastilles sur les 5 écrans, chevauchements (967 vérifs, ~3 min)
    python3 t_paliers.py # paliers : verrou, 1 changement à 3, à volonté à 5, légende à 7, relance seulement au top 1 (129 vérifs)
    python3 t_sons.py    # sons : bon son à chaque moment, file des jingles, ambiance/vent/feu du camp, Options (curseurs), hors connexion (74 vérifs, ~1 min)
    python3 t_pwa.py     # appli installable + hors ligne
    python3 t_insp.py    # note « Inspiration » (Splinter) dans Options : texte, place, 360/390 px (26 vérifs)
    python3 t_apk.py     # appli Android : projet android/ + fabrication (41 vérifs) ; NZAPK=nuzlocke.apk python3 t_apk.py pour analyser l'APK (52 vérifs, pip install androguard)
    python3 t_fatigue.py # fatigue et délaissement : montée, épuisement, repos, gel, départs, partis, camp, mort, solo, tous épuisés, paliers, 360/390 px (204 vérifs, ~4 min)
    python3 t_montagne.py # montagne B : paysage à la taille de l'écran, sentier sous chaque rond et médaillon, cairns = captures, tentes dégagées, lanternes/lune/marches, neige dès la game 40, cache et redimensionnement, 360/390 px ; sommet sans étiquette : drapeau 34×41 planté sur la pointe (mât centré sur la pointe, enfoncé de 3 à 8 px), halo, hors du titre et des boutons en 320/360/390/412 px et après redimensionnement ; capture = pastille du champion en haut à droite de son médaillon, prochaines captures = petit rond en pointillés (652 vérifs, ~2 min)
    python3 t_pantheon.py # Panthéon : run en cours = n°1, chute/sommet/abandon gardés une seule fois, abandon sans garder, liste + records, fiche (chiffres, pilier, moments forts, cordée, carnet), aperçu et montagne souvenir en lecture seule (ton sépia, « Tombé ici »), Rejouer l'ascension (game par game, bulle du champion, vraie vitesse 0,6 s / game, arrêt au toucher), retrait, 320/360/412 px, 300 runs (175 vérifs, ~3 min)
    python3 t_starters.py  # 2 starters : 1er parmi 3, 2e parmi 3 nouveaux (aucun de la 1re rangée), rappel du 1er, écran « Ta cordée » (builds, ne se ferme pas d'un toucher à côté), run lancée avec les 2 (builds, numéro), annulation au 1er et au 2e écran, game 1 au choix entre les 2, rechargement, ancienne run à 1 starter inchangée ; 320/360/390/412 px (402 vérifs, ~2 min)
    python3 t_capvictoire.py  # round de capture (toutes les 3 games) : capture seulement s'il est gagné (victoire ou 1re place) ; perdu = pas de recrue (confirmation de défaite, fiche de la game), décompte juste ensuite (games 6, 9, 12), rechargement, fin de run, anciennes sauvegardes ; 320/360 px (36 vérifs, ~1 min)
    python3 t_sommet.py  # sommet : drapeau agrandi planté sur la pointe, sans étiquette « Sommet · 50 », pointe sans replat, sur la montagne, l'aperçu et le souvenir sépia du Panthéon (chute et sommet) ; fiche d'une game sans la phrase sur l'API (date, capture), aussi depuis le souvenir ; 320/360/390/412 px (184 vérifs, ~1 min)
    python3 t_skinpack.py # skins rangés dans le jeu (skins/, 6 101 images, ~67 Mo) : fichiers lisibles et complets, téléchargement en arrière-plan avec le service worker (champions du run d'abord, ~45 s en local), ligne « Skins hors connexion » des Options, relance sans retéléchargement, grille et médaillons hors connexion, pause/reprise sans connexion (22 vérifs, ~2 min)
    python3 t_skinpartout.py # skin choisi partout : vignette du skin sur la montagne (skin figé par game, anciennes games = skin actuel, captures en Classique), Journal, cimetière, choix du champion, fenêtre de chute, camp, Panthéon (liste, fiche, aperçu, souvenir, bulle de Rejouer), portrait de base si l'image du skin manque, 360/390 px (120 vérifs, ~1 min)
    python3 t_evenements.py # événements : symboles du sentier (sanctuaire 2/8/14…, défi 5/11/17…, surprise possible 4/7/10…, gros médaillon 30 px), sanctuaire (3 offrandes, non fermable, rechargement, réserve pleine = bonus déjà tenus), réserve (pastilles, double, négatif, fiche du bonus), défis (facile/difficile, refus gratuit, champion imposé, build tiré, réussi/échoué, −1 puis remboursement, inapplicable), bouclier, grâce, large choix (4), stratège, étendard, réconciliation, surprises une fois sur deux, mentor, brouillard, voyageur (refus, échange, journal, jamais recapturé), anciennes sauvegardes, Panthéon sans symboles ; 360/390 px (~240 vérifs, ~4 min)
    python3 t_sauvegarde.py  # exporter / importer : code NZ1 (et NZ0, JSON brut), fichier .json, run remplacée, Panthéon fusionné sans doublons ni conflit de numéros, copie de secours et « Revenir à avant l'import », mauvais code/fichier refusé, aller-retour téléphone ↔ PC (59 vérifs)
    python3 t_pc.py      # version PC (≥ 1024 px) : colonne de 720 px, décor nuit étoilée (lune, étoiles, 2 chaînes), cordée en médaillons en bas à gauche (fatigue, épuisé, délaissé, bulle au survol, clic = fiche), bulle au survol d'une game, molette, 3 touches (Échap = Options, Tab = Équipe en bascule, Espace = retour à la montagne) et cas interdits (bouton qui a le focus, fenêtres obligatoires, champ de saisie), fenêtres grand format sans débordement, passage téléphone ↔ PC, plein écran F11 gardé, manifest ; 1280×720, 1440×900, 1920×1080 (312 vérifs, ~3 min)
    python3 t_runs.py    # runs complets aléatoires (Panthéon : chaque run finie bien gardée ; camps, Journal, Équipe, fiches, skins, builds, changements de build, fatigue, délaissement, départs ; 70 % des games avec le 1er champion jouable pour provoquer épuisements et départs) : ~9 min
    NZVP=1440 python3 t_runs.py  # les runs complets sur PC (1440×900)
    NZSND=1 python3 t_runs.py  # les mêmes runs avec effets et ambiance activés (compte les sons joués)

Les images Riot (ddragon) sont servies depuis le réseau et gardées dans .cache/ ; les captures vont dans captures/.

## Appli Android (APK)

Le dossier `android/` est le projet Android (TWA, généré avec Bubblewrap). À chaque envoi sur main qui touche `android/` ou `.github/workflows/apk.yml`, GitHub Actions construit l'APK, le signe avec les secrets `NZ_KEYSTORE` / `NZ_KEY_PASSWORD` et le publie dans la Release « apk » (lien fixe : https://github.com/ElBabsito/Nuzlol---Arena/releases/latest/download/nuzlocke.apk), avec le journal build.log. En cas d'échec, le journal est publié dans la pré-release « apk-echec ».
Pour récupérer l'APK depuis l'espace de Claude : `gh api repos/ElBabsito/Nuzlol---Arena/releases/tags/apk` puis `gh api -H "Accept: application/octet-stream" repos/ElBabsito/Nuzlol---Arena/releases/assets/ID > nuzlocke.apk` (gh release download passe par GraphQL, bloqué).
Le fichier de vérification du domaine est dans le dépôt ElBabsito/elbabsito.github.io (`.well-known/assetlinks.json`). Le jeu lui-même n'est pas dans l'APK : il se met à jour avec le site.
