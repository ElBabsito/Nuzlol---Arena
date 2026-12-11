# Tests de Nuzlocke Arena (Playwright, Python)

À lancer depuis ce dossier, avant chaque envoi :

    pip install playwright && playwright install chromium
    NZFONTS=/chemin/vers/fontsource/cinzel/files python3 t_fiche.py   # fiche + surnom (63 vérifs)
    python3 t_skins.py   # choix des skins (54 vérifs)
    python3 t_build.py   # build : données, tirage (Enclume 1/5), pastilles sur les 5 écrans, chevauchements (967 vérifs, ~3 min)
    python3 t_paliers.py # paliers : verrou, 1 changement à 3, à volonté à 5, légende à 7, relance seulement au top 1 (129 vérifs)
    python3 t_sons.py    # sons : bon son à chaque moment, file des jingles, ambiance/vent/feu du camp, Options (curseurs), hors connexion (74 vérifs, ~1 min)
    python3 t_pwa.py     # appli installable + hors ligne
    python3 t_runs.py    # runs complets aléatoires (camps, Journal, Équipe, fiches, skins, builds, changements de build) : ~9 min
    NZSND=1 python3 t_runs.py  # les mêmes runs avec effets et ambiance activés (compte les sons joués)

Les images Riot (ddragon) sont servies depuis le réseau et gardées dans .cache/ ; les captures vont dans captures/.
