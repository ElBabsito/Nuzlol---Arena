# Tests de Nuzlocke Arena (Playwright, Python)

À lancer depuis ce dossier, avant chaque envoi :

    pip install playwright && playwright install chromium
    NZFONTS=/chemin/vers/fontsource/cinzel/files python3 t_fiche.py   # fiche + surnom (61 vérifs)
    python3 t_skins.py   # choix des skins (54 vérifs)
    python3 t_pwa.py     # appli installable + hors ligne
    python3 t_runs.py    # runs complets aléatoires (camps, Journal, Équipe, fiches, skins) : ~9 min

Les images Riot (ddragon) sont servies depuis le réseau et gardées dans .cache/ ; les captures vont dans captures/.
